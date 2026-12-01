<template>
  <div class="restocking">
    <div class="page-header">
      <p>{{ t('restocking.description') }}</p>
    </div>

    <div class="card">
      <div class="budget-row">
        <label for="budget-slider" class="budget-label">{{ t('restocking.budget') }}</label>
        <span class="budget-value">{{ formatMoney(budget) }}</span>
      </div>
      <input
        id="budget-slider"
        v-model.number="budget"
        class="budget-slider"
        type="range"
        :min="MIN_BUDGET"
        :max="MAX_BUDGET"
        :step="STEP"
        :style="{ '--fill': fillPercent + '%' }"
      />
      <div class="budget-scale">
        <span>{{ formatMoney(MIN_BUDGET) }}</span>
        <span>{{ formatMoney(MAX_BUDGET) }}</span>
      </div>
      <p class="budget-hint">{{ t('restocking.budgetHint') }}</p>
    </div>

    <div v-if="loading" class="loading">{{ t('common.loading') }}</div>
    <div v-else-if="error" class="error">{{ error }}</div>
    <div v-else>
      <div class="stats-grid">
        <div class="stat-card">
          <div class="stat-label">{{ t('restocking.budget') }}</div>
          <div class="stat-value">{{ formatMoney(budget) }}</div>
        </div>
        <div class="stat-card info">
          <div class="stat-label">{{ t('restocking.recommendedSpend') }}</div>
          <div class="stat-value">{{ formatMoney(totalCost) }}</div>
        </div>
        <div class="stat-card success">
          <div class="stat-label">{{ t('restocking.remaining') }}</div>
          <div class="stat-value">{{ formatMoney(remainingBudget) }}</div>
        </div>
        <div class="stat-card warning">
          <div class="stat-label">{{ t('restocking.leadTime') }}</div>
          <div class="stat-value">{{ t('restocking.days', { count: leadTimeDays }) }}</div>
        </div>
      </div>

      <div class="card">
        <div class="card-header">
          <h3 class="card-title">
            {{ t('restocking.recommendations') }} ({{ items.length }})
            <span v-if="refreshing" class="refreshing">{{ t('restocking.updating') }}</span>
          </h3>
          <button
            type="button"
            class="btn btn-primary"
            :disabled="items.length === 0 || submitting || refreshing"
            @click="placeOrder"
          >
            {{ submitting ? t('restocking.placing') : t('restocking.placeOrder') }}
          </button>
        </div>

        <div v-if="orderSuccess" class="feedback feedback-success" role="status">{{ orderSuccess }}</div>
        <div v-if="orderError" class="feedback feedback-error" role="alert">{{ orderError }}</div>

        <div v-if="items.length === 0" class="empty-state">{{ t('restocking.noItems') }}</div>
        <div v-else class="table-container">
          <table class="restock-table">
            <thead>
              <tr>
                <th>{{ t('restocking.table.sku') }}</th>
                <th>{{ t('restocking.table.name') }}</th>
                <th>{{ t('restocking.table.category') }}</th>
                <th>{{ t('demand.table.trend') }}</th>
                <th>{{ t('restocking.table.stock') }}</th>
                <th>{{ t('restocking.table.forecast') }}</th>
                <th>{{ t('restocking.table.quantity') }}</th>
                <th>{{ t('restocking.table.unitCost') }}</th>
                <th>{{ t('restocking.table.lineCost') }}</th>
                <th>{{ t('restocking.table.leadTime') }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in items" :key="item.sku">
                <td><strong>{{ item.sku }}</strong></td>
                <td>{{ translateProductName(item.name) }}</td>
                <td>{{ item.category }}</td>
                <td>
                  <span :class="['badge', item.trend]">{{ t(`trends.${item.trend}`) }}</span>
                </td>
                <td>{{ item.current_stock }}</td>
                <td>{{ item.forecasted_demand }}</td>
                <td><strong>{{ item.quantity }}</strong></td>
                <td>{{ formatMoney(item.unit_cost) }}</td>
                <td><strong>{{ formatMoney(item.line_cost) }}</strong></td>
                <td>{{ t('restocking.days', { count: item.lead_time_days }) }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, watch, onMounted, onBeforeUnmount } from 'vue'
import { api } from '../api'
import { useI18n } from '../composables/useI18n'
import { formatCurrency, formatCurrencyWithDecimals } from '../utils/currency'

const MIN_BUDGET = 0
const MAX_BUDGET = 20000
const STEP = 100
const DEBOUNCE_MS = 250

export default {
  name: 'Restocking',
  setup() {
    const { t, currentCurrency, currentLocale, translateProductName } = useI18n()

    const budget = ref(5000)
    const loading = ref(true)
    const refreshing = ref(false)
    const error = ref(null)
    const items = ref([])
    const totalCost = ref(0)
    const remainingBudget = ref(0)
    const leadTimeDays = ref(0)

    const submitting = ref(false)
    const orderSuccess = ref('')
    const orderError = ref('')

    let timer = null
    let requestId = 0

    const fillPercent = computed(() =>
      ((budget.value - MIN_BUDGET) / (MAX_BUDGET - MIN_BUDGET)) * 100
    )

    const formatMoney = (amount) => {
      const value = Number(amount)
      if (!Number.isFinite(value)) return formatCurrency(0, currentCurrency.value)
      // Unit costs can have cents; show them in USD only
      if (currentCurrency.value === 'USD' && !Number.isInteger(value)) {
        return formatCurrencyWithDecimals(value, 'USD', 2)
      }
      return formatCurrency(value, currentCurrency.value)
    }

    const formatDate = (dateString) => {
      const date = new Date(dateString)
      if (isNaN(date.getTime())) return dateString
      return date.toLocaleDateString(currentLocale.value === 'ja' ? 'ja-JP' : 'en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
      })
    }

    const loadRecommendations = async () => {
      const myId = ++requestId
      refreshing.value = true
      try {
        const data = await api.getRestockRecommendations(budget.value)
        if (myId !== requestId) return // stale response
        items.value = data.items || []
        totalCost.value = data.total_cost || 0
        remainingBudget.value = data.remaining_budget ?? 0
        leadTimeDays.value = data.lead_time_days || 0
        error.value = null
      } catch (err) {
        if (myId !== requestId) return
        error.value = t('restocking.loadFailed') + ': ' + err.message
        console.error('Recommendations load error:', err)
      } finally {
        if (myId === requestId) {
          loading.value = false
          refreshing.value = false
        }
      }
    }

    watch(budget, () => {
      orderSuccess.value = ''
      orderError.value = ''
      clearTimeout(timer)
      timer = setTimeout(loadRecommendations, DEBOUNCE_MS)
    })

    const placeOrder = async () => {
      if (items.value.length === 0 || submitting.value) return
      submitting.value = true
      orderSuccess.value = ''
      orderError.value = ''
      try {
        const order = await api.createRestockOrder({
          budget: budget.value,
          items: items.value.map(i => ({ sku: i.sku, quantity: i.quantity }))
        })
        orderSuccess.value = t('restocking.orderSuccess', {
          orderNumber: order.order_number,
          date: formatDate(order.expected_delivery)
        })
      } catch (err) {
        const detail = err.response?.data?.detail
        orderError.value = typeof detail === 'string'
          ? detail
          : t('restocking.orderFailed')
        console.error('Order error:', err)
      } finally {
        submitting.value = false
      }
    }

    onMounted(loadRecommendations)
    onBeforeUnmount(() => {
      clearTimeout(timer)
      requestId++ // invalidate in-flight responses
    })

    return {
      t,
      MIN_BUDGET,
      MAX_BUDGET,
      STEP,
      budget,
      loading,
      refreshing,
      error,
      items,
      totalCost,
      remainingBudget,
      leadTimeDays,
      submitting,
      orderSuccess,
      orderError,
      fillPercent,
      formatMoney,
      translateProductName,
      placeOrder
    }
  }
}
</script>

<style scoped>
.budget-row {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: var(--space-4);
  margin-bottom: var(--space-4);
}

.budget-label {
  font-size: var(--text-xs);
  font-weight: var(--weight-semibold);
  color: var(--color-text-muted);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.budget-value {
  font-size: var(--text-2xl);
  font-weight: var(--weight-semibold);
  color: var(--color-text);
}

.budget-slider {
  -webkit-appearance: none;
  appearance: none;
  width: 100%;
  height: 6px;
  border-radius: 3px;
  outline: none;
  cursor: pointer;
  background: linear-gradient(to right, var(--color-accent) 0%, var(--color-accent) var(--fill, 0%), var(--color-border) var(--fill, 0%), var(--color-border) 100%);
}

.budget-slider::-webkit-slider-thumb {
  -webkit-appearance: none;
  appearance: none;
  width: 20px;
  height: 20px;
  border-radius: 50%;
  background: var(--color-accent);
  border: 3px solid var(--color-surface);
  box-shadow: var(--shadow-md);
}

.budget-slider::-moz-range-thumb {
  width: 14px;
  height: 14px;
  border-radius: 50%;
  background: var(--color-accent);
  border: 3px solid var(--color-surface);
  box-shadow: var(--shadow-md);
}

.budget-slider::-moz-range-track {
  height: 6px;
  border-radius: 3px;
  background: var(--color-border);
}

.budget-slider::-moz-range-progress {
  height: 6px;
  border-radius: 3px;
  background: var(--color-accent);
}

.budget-slider:focus-visible {
  outline: 2px solid var(--color-focus);
  outline-offset: 4px;
}

.budget-scale {
  display: flex;
  justify-content: space-between;
  margin-top: var(--space-2);
  font-size: var(--text-xs);
  color: var(--color-text-muted);
}

.budget-hint {
  margin: var(--space-3) 0 0;
  font-size: var(--text-xs);
  color: var(--color-text-muted);
}

/* Title and action button wrap on narrow screens instead of overflowing */
.card-header {
  gap: var(--space-4);
  flex-wrap: wrap;
}

.refreshing {
  margin-left: var(--space-3);
  font-size: var(--text-xs);
  font-weight: var(--weight-medium);
  color: var(--color-text-muted);
}

/* The card now supplies its own padding, so feedback only needs a bottom margin */
.feedback {
  margin: 0 0 var(--space-4);
  padding: var(--space-3) var(--space-4);
  border-radius: var(--radius-sm);
  font-size: var(--text-sm);
}

.feedback-success {
  background: var(--color-success-bg);
  color: var(--color-success-text);
  border: 1px solid var(--color-success);
}

.feedback-error {
  background: var(--color-danger-bg);
  color: var(--color-danger-text);
  border: 1px solid var(--color-danger);
}

.restock-table {
  min-width: 960px;
}

.restock-table th,
.restock-table td {
  padding: var(--space-3) var(--space-4);
  white-space: nowrap;
}

/* Numeric columns: stock, forecast, quantity, unit cost, line cost, lead time */
.restock-table th:nth-child(n+5),
.restock-table td:nth-child(n+5) {
  text-align: right;
}
</style>
