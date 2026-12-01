# Sidebar shell: markup and CSS

Adapt names, routes, and the translation function to the app. This is a starting point, not a drop-in.

## Template (App.vue)

```vue
<template>
  <div class="app-shell">
    <div v-if="sidebarOpen" class="sidebar-backdrop" @click="sidebarOpen = false" />

    <aside class="sidebar" :class="{ open: sidebarOpen }">
      <div class="sidebar-brand">
        <!-- Existing logo / app title goes here -->
      </div>

      <nav class="sidebar-nav" aria-label="Main">
        <!-- Keep the existing route list and labels (e.g. $t('nav.dashboard')). -->
        <router-link v-for="item in navItems" :key="item.to" :to="item.to" class="nav-link">
          <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor"
               stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path :d="item.icon" />
          </svg>
          <span>{{ item.label }}</span>
        </router-link>
      </nav>

      <div class="sidebar-footer">
        <!-- Move existing ProfileMenu / LanguageSwitcher here -->
      </div>
    </aside>

    <div class="main-column">
      <header class="page-header">
        <button class="menu-button" type="button" aria-label="Open navigation"
                :aria-expanded="sidebarOpen" @click="sidebarOpen = true">
          <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor"
               stroke-width="1.75" aria-hidden="true"><path d="M4 6h16M4 12h16M4 18h16" /></svg>
        </button>
        <h1 class="page-title">{{ pageTitle }}</h1>
        <div class="page-actions"><!-- optional --></div>
      </header>

      <main class="page-content">
        <router-view />
      </main>
    </div>
  </div>
</template>
```

Script notes:

```js
const sidebarOpen = ref(false)
const route = useRoute()
// The drawer only exists on small screens; close it after navigating so it
// doesn't cover the new page.
watch(() => route.path, () => { sidebarOpen.value = false })
// Escape closes the drawer (add on mount, remove on unmount).
```

Derive `pageTitle` from the route (`route.meta.title` or the matching nav label) so each page keeps a visible title without editing every view.

## CSS

```css
body { margin: 0; font-family: var(--font-sans); background: var(--color-bg); color: var(--color-text); }

.app-shell { display: flex; min-height: 100dvh; }

.sidebar {
  position: fixed; inset: 0 auto 0 0;
  width: var(--sidebar-width);
  display: flex; flex-direction: column;
  background: var(--sidebar-bg);
  padding: var(--space-4);
  z-index: var(--z-sidebar);
}
.sidebar-nav { display: flex; flex-direction: column; gap: var(--space-1); margin-top: var(--space-6); flex: 1; overflow-y: auto; }
.nav-link {
  display: flex; align-items: center; gap: var(--space-3);
  padding: var(--space-2) var(--space-3);
  border-radius: var(--radius-sm);
  color: var(--sidebar-text); text-decoration: none;
  font-size: var(--text-sm); font-weight: var(--weight-medium);
  transition: background var(--transition), color var(--transition);
}
.nav-link:hover { background: var(--sidebar-item-hover); }
/* Exact match so "/" is not active on every route. */
.nav-link.router-link-exact-active { background: var(--sidebar-item-active); color: var(--sidebar-text-active); }
.nav-link:focus-visible { outline: 2px solid var(--color-accent); outline-offset: 2px; }
.nav-icon { width: 20px; height: 20px; flex-shrink: 0; }
.sidebar-footer { padding-top: var(--space-4); border-top: 1px solid var(--sidebar-item-hover); }

.main-column { flex: 1; min-width: 0; margin-left: var(--sidebar-width); display: flex; flex-direction: column; }
.page-header {
  display: flex; align-items: center; gap: var(--space-4);
  padding: var(--space-5) var(--space-8);
  background: var(--color-surface); border-bottom: 1px solid var(--color-border);
}
.page-title { margin: 0; font-size: var(--text-xl); font-weight: var(--weight-semibold); }
.page-content { padding: var(--space-8); max-width: 1440px; width: 100%; box-sizing: border-box; }
.menu-button { display: none; }
.sidebar-backdrop { display: none; }

@media (max-width: 900px) {
  .sidebar { transform: translateX(-100%); transition: transform 200ms ease; box-shadow: var(--shadow-lg); }
  .sidebar.open { transform: none; }
  .sidebar-backdrop { display: block; position: fixed; inset: 0; background: rgba(15, 23, 42, 0.4); z-index: var(--z-backdrop); }
  .main-column { margin-left: 0; }
  .menu-button { display: inline-flex; }
  .page-header, .page-content { padding-left: var(--space-4); padding-right: var(--space-4); }
}
```

`min-width: 0` on `.main-column` matters: without it, wide tables and charts push the page into horizontal scroll instead of scrolling inside their container.
