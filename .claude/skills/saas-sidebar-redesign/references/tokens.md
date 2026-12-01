# Design tokens

Adapt these defaults to the app's existing palette. Slate neutrals with one accent is a safe baseline for a professional look. Put them on `:root` once.

```css
:root {
  /* Spacing: 4px base. Use these everywhere instead of ad hoc px values. */
  --space-1: 4px;
  --space-2: 8px;
  --space-3: 12px;
  --space-4: 16px;
  --space-5: 20px;
  --space-6: 24px;
  --space-8: 32px;
  --space-10: 40px;

  /* Type */
  --font-sans: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, Roboto, sans-serif;
  --text-xs: 12px;
  --text-sm: 14px;
  --text-base: 15px;
  --text-lg: 18px;
  --text-xl: 22px;
  --text-2xl: 28px;
  --weight-regular: 400;
  --weight-medium: 500;
  --weight-semibold: 600;

  /* Neutrals (slate) */
  --color-bg: #f8fafc;
  --color-surface: #ffffff;
  --color-border: #e2e8f0;
  --color-text: #0f172a;
  --color-text-muted: #64748b;

  /* Sidebar */
  --sidebar-width: 240px;
  --sidebar-bg: #0f172a;
  --sidebar-text: #cbd5e1;
  --sidebar-text-active: #ffffff;
  --sidebar-item-hover: rgba(255, 255, 255, 0.06);
  --sidebar-item-active: rgba(255, 255, 255, 0.12);

  /* Accent and status */
  --color-accent: #2563eb;
  --color-success: #16a34a;
  --color-warning: #d97706;
  --color-danger: #dc2626;
  --color-info: #0284c7;

  /* Shape and depth */
  --radius-sm: 6px;
  --radius-md: 10px;
  --radius-lg: 14px;
  --shadow-sm: 0 1px 2px rgba(15, 23, 42, 0.06);
  --shadow-md: 0 4px 12px rgba(15, 23, 42, 0.08);
  --shadow-lg: 0 12px 32px rgba(15, 23, 42, 0.16);

  /* Layering: keep modals above the sidebar and its mobile backdrop. */
  --z-sidebar: 30;
  --z-backdrop: 40;
  --z-modal: 50;

  --transition: 150ms ease;
}
```

## Rules of use

- Layout gaps and padding come from `--space-*`. A raw `13px` or `22px` in a view is a sign it was missed.
- Page padding: `--space-8` on desktop, `--space-4` on mobile. Gap between cards: `--space-6`. Padding inside cards: `--space-6`.
- Body text `--text-sm` or `--text-base`; page titles `--text-xl` semibold; section titles `--text-lg` semibold; labels and captions `--text-xs` muted.
- Status colors only carry meaning (good, caution, bad, informational). Do not use them decoratively.
