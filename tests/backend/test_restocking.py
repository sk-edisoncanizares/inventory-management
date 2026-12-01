"""
Tests for restocking API endpoints (recommendations and submitted orders).
"""
from datetime import date, timedelta

import pytest

import main


@pytest.fixture(autouse=True)
def clean_restock_orders():
    """Restock orders are stored in a module-level list; reset it so tests stay independent."""
    main.restock_orders.clear()
    yield
    main.restock_orders.clear()


class TestRestockRecommendations:
    """Test suite for GET /api/restocking/recommendations."""

    def test_recommendations_structure(self, client):
        """Test the response shape for a normal budget."""
        response = client.get("/api/restocking/recommendations?budget=5000")
        assert response.status_code == 200

        data = response.json()
        for key in ("budget", "items", "total_cost", "remaining_budget", "lead_time_days"):
            assert key in data
        assert len(data["items"]) > 0

        item = data["items"][0]
        for key in ("sku", "name", "category", "trend", "current_stock", "forecasted_demand",
                    "shortfall", "unit_cost", "quantity", "line_cost", "lead_time_days"):
            assert key in item

    def test_recommendations_never_exceed_budget(self, client):
        """Test that total cost stays within the budget for a range of budgets."""
        for budget in (50, 500, 2500, 5000, 20000, 1000000):
            data = client.get(f"/api/restocking/recommendations?budget={budget}").json()
            assert data["total_cost"] <= budget
            assert abs(data["remaining_budget"] - (budget - data["total_cost"])) < 0.01

    def test_recommendations_zero_budget(self, client):
        """Test that a zero budget recommends nothing."""
        data = client.get("/api/restocking/recommendations?budget=0").json()
        assert data["items"] == []
        assert data["total_cost"] == 0
        assert data["lead_time_days"] == 0

    def test_recommendations_negative_budget_rejected(self, client):
        """Test that a negative budget fails validation."""
        response = client.get("/api/restocking/recommendations?budget=-1")
        assert response.status_code == 422

    def test_recommendations_ranked_by_shortfall(self, client):
        """Test that items are ordered by shortfall, largest first."""
        data = client.get("/api/restocking/recommendations?budget=1000000").json()
        shortfalls = [i["shortfall"] for i in data["items"]]
        assert shortfalls == sorted(shortfalls, reverse=True)

    def test_recommendations_quantity_capped_at_shortfall(self, client):
        """Test that with a huge budget each item is ordered up to its shortfall, no more."""
        data = client.get("/api/restocking/recommendations?budget=1000000").json()
        for item in data["items"]:
            assert 0 < item["quantity"] <= item["shortfall"]
            assert abs(item["line_cost"] - item["quantity"] * item["unit_cost"]) < 0.01

    def test_recommendations_skip_items_without_shortfall(self, client):
        """Test that items already stocked above forecast are not recommended."""
        data = client.get("/api/restocking/recommendations?budget=1000000").json()
        skus = {i["sku"] for i in data["items"]}
        # PSU-501 (stock 420 vs forecast 252) and MTR-304 (stock 40 vs forecast 35) are overstocked
        assert "PSU-501" not in skus
        assert "MTR-304" not in skus

    def test_recommendations_grow_with_budget(self, client):
        """Test that a bigger budget never recommends less spend."""
        small = client.get("/api/restocking/recommendations?budget=1000").json()
        large = client.get("/api/restocking/recommendations?budget=10000").json()
        assert large["total_cost"] >= small["total_cost"]

    def test_recommendations_lead_time_is_longest_item(self, client):
        """Test that the overall lead time is the longest among recommended items."""
        data = client.get("/api/restocking/recommendations?budget=1000000").json()
        assert data["lead_time_days"] == max(i["lead_time_days"] for i in data["items"])


class TestRestockOrders:
    """Test suite for POST and GET /api/restocking/orders."""

    def test_no_orders_initially(self, client):
        """Test that the list starts empty."""
        response = client.get("/api/restocking/orders")
        assert response.status_code == 200
        assert response.json() == []

    def test_create_order(self, client):
        """Test submitting a valid order."""
        payload = {"budget": 5000, "items": [{"sku": "WDG-001", "quantity": 10}]}
        response = client.post("/api/restocking/orders", json=payload)
        assert response.status_code == 201

        order = response.json()
        assert order["status"] == "Submitted"
        assert order["order_number"].startswith("RST-")
        assert order["items"][0]["sku"] == "WDG-001"
        assert order["items"][0]["quantity"] == 10
        assert abs(order["total_cost"] - 10 * 42.50) < 0.01

    def test_create_order_lead_time_and_delivery_date(self, client):
        """Test lead time is the longest item lead time and drives the delivery date."""
        payload = {
            "budget": 10000,
            "items": [{"sku": "SNR-420", "quantity": 5}, {"sku": "CTL-330", "quantity": 5}],
        }
        order = client.post("/api/restocking/orders", json=payload).json()

        # Sensors 7 days, Controllers 21 days
        assert order["lead_time_days"] == 21
        expected = date.fromisoformat(order["order_date"]) + timedelta(days=21)
        assert order["expected_delivery"] == expected.isoformat()

    def test_created_order_appears_in_list_newest_first(self, client):
        """Test that submitted orders are listed, newest first."""
        client.post("/api/restocking/orders", json={"budget": 5000, "items": [{"sku": "WDG-001", "quantity": 1}]})
        client.post("/api/restocking/orders", json={"budget": 5000, "items": [{"sku": "GSK-203", "quantity": 1}]})

        orders = client.get("/api/restocking/orders").json()
        assert len(orders) == 2
        assert orders[0]["items"][0]["sku"] == "GSK-203"
        assert orders[0]["order_number"] != orders[1]["order_number"]

    def test_create_order_does_not_touch_existing_orders(self, client):
        """Test that restock orders stay out of the main orders endpoint."""
        before = len(client.get("/api/orders").json())
        client.post("/api/restocking/orders", json={"budget": 5000, "items": [{"sku": "WDG-001", "quantity": 1}]})
        assert len(client.get("/api/orders").json()) == before

    def test_create_order_over_budget(self, client):
        """Test that an order exceeding the budget is rejected."""
        payload = {"budget": 100, "items": [{"sku": "WDG-001", "quantity": 10}]}
        response = client.post("/api/restocking/orders", json=payload)
        assert response.status_code == 400
        assert "budget" in response.json()["detail"].lower()
        assert client.get("/api/restocking/orders").json() == []

    def test_create_order_unknown_sku(self, client):
        """Test that an unknown SKU is rejected."""
        payload = {"budget": 5000, "items": [{"sku": "NOPE-999", "quantity": 1}]}
        response = client.post("/api/restocking/orders", json=payload)
        assert response.status_code == 400
        assert "unknown sku" in response.json()["detail"].lower()

    @pytest.mark.parametrize("quantity", [0, -5])
    def test_create_order_invalid_quantity(self, client, quantity):
        """Test that zero or negative quantities fail validation."""
        payload = {"budget": 5000, "items": [{"sku": "WDG-001", "quantity": quantity}]}
        response = client.post("/api/restocking/orders", json=payload)
        assert response.status_code == 422

    def test_create_order_empty_items(self, client):
        """Test that an order with no items fails validation."""
        response = client.post("/api/restocking/orders", json={"budget": 5000, "items": []})
        assert response.status_code == 422

    def test_recommendation_can_be_submitted_as_order(self, client):
        """Test the full flow: recommend within a budget, then place that order."""
        budget = 3000
        rec = client.get(f"/api/restocking/recommendations?budget={budget}").json()
        assert len(rec["items"]) > 0

        payload = {
            "budget": budget,
            "items": [{"sku": i["sku"], "quantity": i["quantity"]} for i in rec["items"]],
        }
        response = client.post("/api/restocking/orders", json=payload)
        assert response.status_code == 201
        order = response.json()
        assert abs(order["total_cost"] - rec["total_cost"]) < 0.01
        assert order["lead_time_days"] == rec["lead_time_days"]
