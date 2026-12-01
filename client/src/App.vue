<template>
  <div class="app-shell" :class="{ collapsed: sidebarCollapsed }">
    <!-- Mobile drawer backdrop; only rendered while the drawer is open -->
    <div v-if="sidebarOpen" class="sidebar-backdrop" @click="sidebarOpen = false" />

    <aside id="app-sidebar" class="sidebar" :class="{ open: sidebarOpen }">
      <div class="sidebar-brand">
        <svg class="brand-mark" viewBox="0 0 24 24" fill="none" stroke="currentColor"
             stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <path d="M21 8l-9-5-9 5v8l9 5 9-5V8zM3 8l9 5 9-5M12 13v8" />
        </svg>
        <div class="brand-text">
          <span class="brand-name">{{ t('nav.companyName') }}</span>
          <span class="brand-subtitle">{{ t('nav.subtitle') }}</span>
        </div>
      </div>

      <nav class="sidebar-nav" aria-label="Main">
        <!-- router-link adds aria-current="page" and router-link-exact-active on the matching route -->
        <router-link
          v-for="item in navItems"
          :key="item.to"
          :to="item.to"
          class="nav-link"
          :title="sidebarCollapsed ? item.label : null"
          :aria-label="item.label"
        >
          <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor"
               stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path :d="item.icon" />
          </svg>
          <span class="nav-label">{{ item.label }}</span>
        </router-link>
      </nav>

      <div class="sidebar-footer">
        <LanguageSwitcher />
        <ProfileMenu
          @show-profile-details="showProfileDetails = true"
          @show-tasks="showTasks = true"
        />
        <button
          type="button"
          class="collapse-toggle"
          :aria-label="sidebarCollapsed ? 'Expand sidebar' : 'Collapse sidebar'"
          :title="sidebarCollapsed ? 'Expand sidebar' : 'Collapse sidebar'"
          :aria-expanded="!sidebarCollapsed"
          aria-controls="app-sidebar"
          @click="sidebarCollapsed = !sidebarCollapsed"
        >
          <svg class="nav-icon collapse-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor"
               stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M15 6l-6 6 6 6" />
          </svg>
        </button>
      </div>
    </aside>

    <div class="main-column">
      <header class="app-header">
        <button
          type="button"
          class="menu-button"
          aria-label="Open navigation"
          aria-controls="app-sidebar"
          :aria-expanded="sidebarOpen"
          @click="sidebarOpen = true"
        >
          <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor"
               stroke-width="1.75" stroke-linecap="round" aria-hidden="true">
            <path d="M4 6h16M4 12h16M4 18h16" />
          </svg>
        </button>
        <h1 class="app-title">{{ pageTitle }}</h1>
      </header>

      <main class="page-content">
        <FilterBar />
        <router-view />
      </main>
    </div>

    <ProfileDetailsModal
      :is-open="showProfileDetails"
      @close="showProfileDetails = false"
    />

    <TasksModal
      :is-open="showTasks"
      :tasks="tasks"
      @close="showTasks = false"
      @add-task="addTask"
      @delete-task="deleteTask"
      @toggle-task="toggleTask"
    />
  </div>
</template>

<script>
import { ref, onMounted, onBeforeUnmount, computed, watch } from 'vue'
import { useRoute } from 'vue-router'
import { api } from './api'
import { useAuth } from './composables/useAuth'
import { useI18n } from './composables/useI18n'
import FilterBar from './components/FilterBar.vue'
import ProfileMenu from './components/ProfileMenu.vue'
import ProfileDetailsModal from './components/ProfileDetailsModal.vue'
import TasksModal from './components/TasksModal.vue'
import LanguageSwitcher from './components/LanguageSwitcher.vue'

export default {
  name: 'App',
  components: {
    FilterBar,
    ProfileMenu,
    ProfileDetailsModal,
    TasksModal,
    LanguageSwitcher
  },
  setup() {
    const { currentUser } = useAuth()
    const { t } = useI18n()
    const route = useRoute()
    const showProfileDetails = ref(false)
    const showTasks = ref(false)
    const apiTasks = ref([])

    // Merge mock tasks from currentUser with API tasks
    const tasks = computed(() => {
      return [...currentUser.value.tasks, ...apiTasks.value]
    })

    const loadTasks = async () => {
      try {
        apiTasks.value = await api.getTasks()
      } catch (err) {
        console.error('Failed to load tasks:', err)
      }
    }

    const addTask = async (taskData) => {
      try {
        const newTask = await api.createTask(taskData)
        // Add new task to the beginning of the array
        apiTasks.value.unshift(newTask)
      } catch (err) {
        console.error('Failed to add task:', err)
      }
    }

    const deleteTask = async (taskId) => {
      try {
        // Check if it's a mock task (from currentUser)
        const isMockTask = currentUser.value.tasks.some(t => t.id === taskId)

        if (isMockTask) {
          // Remove from mock tasks
          const index = currentUser.value.tasks.findIndex(t => t.id === taskId)
          if (index !== -1) {
            currentUser.value.tasks.splice(index, 1)
          }
        } else {
          // Remove from API tasks
          await api.deleteTask(taskId)
          apiTasks.value = apiTasks.value.filter(t => t.id !== taskId)
        }
      } catch (err) {
        console.error('Failed to delete task:', err)
      }
    }

    const toggleTask = async (taskId) => {
      try {
        // Check if it's a mock task (from currentUser)
        const mockTask = currentUser.value.tasks.find(t => t.id === taskId)

        if (mockTask) {
          // Toggle mock task status
          mockTask.status = mockTask.status === 'pending' ? 'completed' : 'pending'
        } else {
          // Toggle API task
          const updatedTask = await api.toggleTask(taskId)
          const index = apiTasks.value.findIndex(t => t.id === taskId)
          if (index !== -1) {
            apiTasks.value[index] = updatedTask
          }
        }
      } catch (err) {
        console.error('Failed to toggle task:', err)
      }
    }

    // Nav definition: icons are 24x24 stroke paths (rendered with currentColor).
    // Reports label is intentionally hardcoded (no i18n key exists for it).
    const navItems = computed(() => [
      { to: '/', label: t('nav.overview'), icon: 'M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z' },
      { to: '/inventory', label: t('nav.inventory'), icon: 'M21 8l-9-5-9 5v8l9 5 9-5V8zM3 8l9 5 9-5M12 13v8' },
      { to: '/orders', label: t('nav.orders'), icon: 'M9 4h6a1 1 0 011 1v1H8V5a1 1 0 011-1zM8 6H6a1 1 0 00-1 1v13a1 1 0 001 1h12a1 1 0 001-1V7a1 1 0 00-1-1h-2M9 12h6M9 16h6' },
      { to: '/spending', label: t('nav.finance'), icon: 'M12 3v18M16 7.5C16 6.1 14.2 5 12 5S8 6.1 8 7.5 9.8 10 12 10s4 1.1 4 2.5-1.8 2.5-4 2.5-4-1.1-4-2.5' },
      { to: '/demand', label: t('nav.demandForecast'), icon: 'M3 17l6-6 4 4 8-8M15 7h6v6' },
      { to: '/restocking', label: t('nav.restocking'), icon: 'M20 11a8 8 0 00-14.9-3M4 4v4h4M4 13a8 8 0 0014.9 3M20 20v-4h-4' },
      { to: '/reports', label: 'Reports', icon: 'M14 3H7a1 1 0 00-1 1v16a1 1 0 001 1h10a1 1 0 001-1V7l-4-4zM14 3v4h4M9 13h6M9 17h6' }
    ])

    // Page title comes from the active route's nav label so views need no changes.
    const pageTitle = computed(() => {
      const match = navItems.value.find(item => item.to === route.path)
      return match ? match.label : t('nav.companyName')
    })

    // Mobile drawer state. Closed on navigation so it never covers the new page.
    const sidebarOpen = ref(false)
    watch(() => route.path, () => { sidebarOpen.value = false })

    const onKeydown = (e) => {
      if (e.key === 'Escape') sidebarOpen.value = false
    }

    // Desktop icon-rail state, remembered across reloads. localStorage can throw
    // (private mode, blocked storage), so both read and write are guarded.
    const COLLAPSE_KEY = 'sidebar-collapsed'
    const readCollapsed = () => {
      try {
        return localStorage.getItem(COLLAPSE_KEY) === '1'
      } catch (err) {
        return false
      }
    }
    const sidebarCollapsed = ref(readCollapsed())
    watch(sidebarCollapsed, (value) => {
      try {
        localStorage.setItem(COLLAPSE_KEY, value ? '1' : '0')
      } catch (err) {
        // Preference just isn't persisted
      }
    })

    onMounted(() => {
      loadTasks()
      window.addEventListener('keydown', onKeydown)
    })
    onBeforeUnmount(() => window.removeEventListener('keydown', onKeydown))

    return {
      t,
      navItems,
      pageTitle,
      sidebarOpen,
      sidebarCollapsed,
      showProfileDetails,
      showTasks,
      tasks,
      addTask,
      deleteTask,
      toggleTask
    }
  }
}
</script>

<style>
/*
 * GLOBAL DESIGN TOKENS AND SHARED CLASSES (reuse these in views and components)
 *
 * Tokens (all on :root):
 *   Spacing  --space-1..--space-6, --space-8, --space-10 (4px scale)
 *   Type     --font-sans, --text-xs/sm/base/lg/xl/2xl/3xl, --weight-regular/medium/semibold/bold
 *   Color    --color-bg, --color-surface, --color-border, --color-border-strong, --color-text,
 *            --color-text-body, --color-text-muted, --color-accent, --color-accent-hover,
 *            --color-accent-soft, --color-focus; status: --color-{success,warning,danger,info}
 *            with -bg / -text variants (tinted pill colors); --color-neutral-bg/-text
 *   Shape    --radius-sm/md/lg, --shadow-sm/md/lg, --transition
 *   Layers   --z-sticky, --z-sidebar, --z-backdrop, --z-modal
 *   Shell    --sidebar-width, --sidebar-width-collapsed, --control-height (36px)
 *
 * Shared classes: .card, .card-header, .card-title, .stat-card (+ .warning/.success/.danger/.info),
 *   .stats-grid, .table-container + table/th/td, .badge (+ .success/.warning/.danger/.info and
 *   .increasing/.decreasing/.stable/.high/.medium/.low), .loading, .error, .empty-state,
 *   .btn with .btn-primary / .btn-secondary / .btn-ghost, .form-control (inputs and selects),
 *   .page-header (in-view heading block: h2 + p).
 *   Added in the QA pass: .btn-sm (30px compact button); .num / .text-right (right-aligned
 *   numeric cells, use alongside views' own :nth-child rules); .card-grid > .card cancels the
 *   .card bottom margin so grid gaps are the only spacing; .card-header wraps with a gap on
 *   narrow widths; .table-container th/td default padding (space-3 / space-4).
 *   Extra tokens: --color-text-secondary (th), --color-border-subtle (td rules),
 *   --color-surface-hover (ghost hover), --color-danger-soft (.error bg).
 * The shell title is .app-title in .app-header; views do not need their own page <h1>.
 */
:root {
  /* Spacing: 4px base */
  --space-1: 4px;
  --space-2: 8px;
  --space-3: 12px;
  --space-4: 16px;
  --space-5: 20px;
  --space-6: 24px;
  --space-8: 32px;
  --space-10: 40px;

  /* Type */
  --font-sans: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
  --text-xs: 0.75rem;
  --text-sm: 0.875rem;
  --text-base: 0.938rem;
  --text-lg: 1.125rem;
  --text-xl: 1.375rem;
  --text-2xl: 1.75rem;
  --text-3xl: 2.25rem;
  --weight-regular: 400;
  --weight-medium: 500;
  --weight-semibold: 600;
  --weight-bold: 700;

  /* Neutrals (slate) */
  --color-bg: #f8fafc;
  --color-surface: #ffffff;
  --color-border: #e2e8f0;
  --color-border-strong: #cbd5e1;
  --color-text: #0f172a;
  --color-text-body: #334155;
  --color-text-muted: #64748b;
  --color-text-secondary: #475569;
  --color-border-subtle: #f1f5f9;
  --color-surface-hover: #f1f5f9;
  --color-danger-soft: #fef2f2;

  /* Accent */
  --color-accent: #2563eb;
  --color-accent-hover: #1d4ed8;
  --color-accent-soft: #eff6ff;
  --color-focus: #3b82f6;

  /* Status (solid) and tinted pill variants */
  --color-success: #059669;
  --color-success-bg: #d1fae5;
  --color-success-text: #065f46;
  --color-warning: #ea580c;
  --color-warning-bg: #fed7aa;
  --color-warning-text: #92400e;
  --color-danger: #dc2626;
  --color-danger-bg: #fecaca;
  --color-danger-text: #991b1b;
  --color-info: #2563eb;
  --color-info-bg: #dbeafe;
  --color-info-text: #1e40af;
  --color-neutral-bg: #e0e7ff;
  --color-neutral-text: #3730a3;

  /* Sidebar */
  --sidebar-width: 240px;
  --sidebar-width-collapsed: 72px;
  --sidebar-bg: #0f172a;
  --sidebar-text: #cbd5e1;
  --sidebar-text-muted: #94a3b8;
  --sidebar-text-active: #ffffff;
  --sidebar-border: rgba(255, 255, 255, 0.1);
  --sidebar-item-hover: rgba(255, 255, 255, 0.08);

  /* Shape and depth */
  --radius-sm: 6px;
  --radius-md: 10px;
  --radius-lg: 14px;
  --shadow-sm: 0 1px 2px rgba(15, 23, 42, 0.06);
  --shadow-md: 0 4px 12px rgba(15, 23, 42, 0.08);
  --shadow-lg: 0 12px 32px rgba(15, 23, 42, 0.16);
  --transition: 150ms ease;
  --control-height: 36px;

  /* Layering: modal must sit above the sidebar and its mobile backdrop */
  --z-sticky: 20;
  --z-sidebar: 30;
  --z-backdrop: 40;
  --z-modal: 50;
}

* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: var(--font-sans);
  background: var(--color-bg);
  color: #1e293b;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

/* ---------- Shell ---------- */
.app-shell {
  /* Current sidebar width; the collapsed rail overrides it (desktop only, see media query) */
  --sidebar-w: var(--sidebar-width);
  display: flex;
  min-height: 100vh;
  min-height: 100dvh;
}

.sidebar {
  position: fixed;
  inset: 0 auto 0 0;
  width: var(--sidebar-w);
  display: flex;
  flex-direction: column;
  background: var(--sidebar-bg);
  padding: var(--space-4) var(--space-3);
  z-index: var(--z-sidebar);
  /* No overflow here: the footer dropdowns must be able to extend past the sidebar edge */
  transition: width var(--transition);
}

.sidebar-brand {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding: var(--space-1) var(--space-2) var(--space-4);
  border-bottom: 1px solid var(--sidebar-border);
  color: var(--sidebar-text-active);
  min-height: 56px;
}

.brand-mark {
  width: 28px;
  height: 28px;
  flex-shrink: 0;
  color: var(--color-focus);
}

.brand-text {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.brand-name {
  font-size: var(--text-base);
  font-weight: var(--weight-bold);
  letter-spacing: -0.025em;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.brand-subtitle {
  font-size: var(--text-xs);
  color: var(--sidebar-text-muted);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.sidebar-nav {
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
  margin-top: var(--space-4);
  flex: 1;
  min-height: 0;
  overflow-y: auto;
}

.nav-link {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  height: 40px;
  padding: 0 var(--space-3);
  border-radius: var(--radius-sm);
  color: var(--sidebar-text);
  text-decoration: none;
  font-size: var(--text-sm);
  font-weight: var(--weight-medium);
  white-space: nowrap;
  transition: background var(--transition), color var(--transition);
}

.nav-link:hover {
  background: var(--sidebar-item-hover);
  color: var(--sidebar-text-active);
}

/* Exact match so "/" is not highlighted on every route */
.nav-link.router-link-exact-active {
  background: var(--color-accent);
  color: var(--sidebar-text-active);
}

.nav-link:focus-visible,
.collapse-toggle:focus-visible,
.menu-button:focus-visible {
  outline: 2px solid var(--color-focus);
  outline-offset: 2px;
}

.nav-icon {
  width: 20px;
  height: 20px;
  flex-shrink: 0;
}

.sidebar-footer {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
  padding-top: var(--space-4);
  border-top: 1px solid var(--sidebar-border);
}

.collapse-toggle {
  display: flex;
  align-items: center;
  justify-content: center;
  height: var(--control-height);
  background: transparent;
  border: 1px solid var(--sidebar-border);
  border-radius: var(--radius-sm);
  color: var(--sidebar-text);
  cursor: pointer;
  transition: background var(--transition), color var(--transition);
}

.collapse-toggle:hover {
  background: var(--sidebar-item-hover);
  color: var(--sidebar-text-active);
}

.collapse-icon {
  transition: transform var(--transition);
}

.main-column {
  flex: 1;
  /* Without min-width: 0, wide tables/charts push the page into horizontal scroll */
  min-width: 0;
  margin-left: var(--sidebar-w);
  display: flex;
  flex-direction: column;
  transition: margin-left var(--transition);
}

.app-header {
  display: flex;
  align-items: center;
  gap: var(--space-4);
  height: 64px;
  padding: 0 var(--space-8);
  background: var(--color-surface);
  border-bottom: 1px solid var(--color-border);
}

.app-title {
  font-size: var(--text-xl);
  font-weight: var(--weight-semibold);
  color: var(--color-text);
  letter-spacing: -0.025em;
}

.menu-button {
  display: none;
  align-items: center;
  justify-content: center;
  width: var(--control-height);
  height: var(--control-height);
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-sm);
  color: var(--color-text);
  cursor: pointer;
}

.sidebar-backdrop {
  display: none;
}

.page-content {
  flex: 1;
  width: 100%;
  max-width: 1600px;
  min-width: 0;
  margin: 0 auto;
  padding: var(--space-6) var(--space-8) var(--space-8);
}

/* Desktop icon rail: icons only, labels hidden (names stay available via title/aria-label) */
@media (min-width: 901px) {
  .app-shell.collapsed {
    --sidebar-w: var(--sidebar-width-collapsed);
  }

  .app-shell.collapsed .brand-text,
  .app-shell.collapsed .nav-label {
    display: none;
  }

  .app-shell.collapsed .sidebar-brand {
    justify-content: center;
    padding-left: 0;
    padding-right: 0;
  }

  .app-shell.collapsed .nav-link {
    justify-content: center;
    padding: 0;
  }

  .app-shell.collapsed .collapse-icon {
    transform: rotate(180deg);
  }

  /* Footer controls (LanguageSwitcher / ProfileMenu): their root classes are scoped in
     the components, but these descendant selectors are defined here so the rail rules
     live next to the shell. Do not use :global() with selector lists in the components;
     the SFC compiler drops the descendant part and hides the whole shell. */
  .app-shell.collapsed .language-label,
  .app-shell.collapsed .profile-name,
  .app-shell.collapsed .sidebar-footer .chevron {
    display: none;
  }

  .app-shell.collapsed .language-button {
    justify-content: center;
    padding: 0;
  }

  .app-shell.collapsed .profile-button {
    justify-content: center;
    padding: var(--space-2) 0;
  }
}

@media (max-width: 900px) {
  .app-shell {
    --sidebar-w: 0px;
  }

  /* Off-canvas drawer; always full width regardless of the saved collapsed state */
  .sidebar {
    width: var(--sidebar-width);
    transform: translateX(-100%);
    /* Hide after the slide-out finishes so closed-drawer links are not tabbable */
    visibility: hidden;
    transition: transform 200ms ease, visibility 0s linear 200ms;
  }

  .sidebar.open {
    transform: none;
    visibility: visible;
    /* The drawer must sit above its own backdrop (--z-backdrop) but below modals (--z-modal) */
    z-index: calc(var(--z-backdrop) + 1);
    box-shadow: var(--shadow-lg);
    transition: transform 200ms ease;
  }

  .sidebar-backdrop {
    display: block;
    position: fixed;
    inset: 0;
    background: rgba(15, 23, 42, 0.5);
    z-index: var(--z-backdrop);
  }

  .main-column {
    margin-left: 0;
  }

  .menu-button {
    display: inline-flex;
  }

  .collapse-toggle {
    display: none;
  }

  .app-header {
    padding: 0 var(--space-4);
  }

  .page-content {
    padding: var(--space-4);
  }
}

/* ---------- Page blocks ---------- */
.page-header {
  margin-bottom: var(--space-6);
}

.page-header h2 {
  font-size: var(--text-2xl);
  font-weight: var(--weight-bold);
  color: var(--color-text);
  margin-bottom: var(--space-1);
  letter-spacing: -0.025em;
}

.page-header p {
  color: var(--color-text-muted);
  font-size: var(--text-base);
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: var(--space-5);
  margin-bottom: var(--space-6);
}

.stat-card {
  background: var(--color-surface);
  padding: var(--space-5);
  border-radius: var(--radius-md);
  border: 1px solid var(--color-border);
  box-shadow: var(--shadow-sm);
  transition: border-color var(--transition), box-shadow var(--transition);
}

.stat-card:hover {
  border-color: var(--color-border-strong);
  box-shadow: var(--shadow-md);
}

.stat-label {
  color: var(--color-text-muted);
  font-size: var(--text-xs);
  font-weight: var(--weight-semibold);
  text-transform: uppercase;
  letter-spacing: 0.05em;
  margin-bottom: var(--space-2);
}

.stat-value {
  font-size: var(--text-3xl);
  font-weight: var(--weight-bold);
  color: var(--color-text);
  letter-spacing: -0.025em;
}

.stat-card.warning .stat-value { color: var(--color-warning); }
.stat-card.success .stat-value { color: var(--color-success); }
.stat-card.danger .stat-value { color: var(--color-danger); }
.stat-card.info .stat-value { color: var(--color-info); }

.card {
  background: var(--color-surface);
  border-radius: var(--radius-md);
  padding: var(--space-6);
  border: 1px solid var(--color-border);
  box-shadow: var(--shadow-sm);
  margin-bottom: var(--space-6);
}

/* Inside a grid the grid gap provides spacing; the card's own bottom margin would double it */
.card-grid > .card {
  margin-bottom: 0;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: var(--space-3);
  margin-bottom: var(--space-4);
  padding-bottom: var(--space-3);
  border-bottom: 1px solid var(--color-border);
}

.card-title {
  font-size: var(--text-lg);
  font-weight: var(--weight-semibold);
  color: var(--color-text);
  letter-spacing: -0.025em;
}

/* ---------- Tables ---------- */
.table-container {
  overflow-x: auto;
}

/* Default cell padding inside scroll containers (equal specificity to td/th, but listed later) */
.table-container th,
.table-container td {
  padding: var(--space-3) var(--space-4);
}

/* Right-aligned numeric columns */
.num,
.text-right {
  text-align: right;
}

table {
  width: 100%;
  border-collapse: collapse;
}

thead {
  background: var(--color-bg);
  border-top: 1px solid var(--color-border);
  border-bottom: 1px solid var(--color-border);
}

th {
  text-align: left;
  padding: var(--space-2) var(--space-3);
  font-weight: var(--weight-semibold);
  color: var(--color-text-secondary);
  font-size: var(--text-xs);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

td {
  padding: var(--space-2) var(--space-3);
  border-top: 1px solid var(--color-border-subtle);
  color: var(--color-text-body);
  font-size: var(--text-sm);
}

tbody tr {
  transition: background-color var(--transition);
}

tbody tr:hover {
  background: var(--color-bg);
}

/* ---------- Badges ---------- */
.badge {
  display: inline-block;
  padding: var(--space-1) var(--space-3);
  border-radius: var(--radius-sm);
  font-size: var(--text-xs);
  font-weight: var(--weight-semibold);
  text-transform: uppercase;
  letter-spacing: 0.025em;
}

.badge.success,
.badge.increasing {
  background: var(--color-success-bg);
  color: var(--color-success-text);
}

.badge.warning,
.badge.medium {
  background: var(--color-warning-bg);
  color: var(--color-warning-text);
}

.badge.danger,
.badge.decreasing,
.badge.high {
  background: var(--color-danger-bg);
  color: var(--color-danger-text);
}

.badge.info,
.badge.low {
  background: var(--color-info-bg);
  color: var(--color-info-text);
}

.badge.stable {
  background: var(--color-neutral-bg);
  color: var(--color-neutral-text);
}

/* ---------- Buttons and inputs (opt-in via .btn / .form-control) ---------- */
.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-2);
  height: var(--control-height);
  padding: 0 var(--space-4);
  border: 1px solid transparent;
  border-radius: var(--radius-sm);
  font-family: inherit;
  font-size: var(--text-sm);
  font-weight: var(--weight-medium);
  cursor: pointer;
  transition: background var(--transition), border-color var(--transition), color var(--transition);
}

.btn.btn-sm {
  height: 30px;
  padding: 0 var(--space-3);
  font-size: var(--text-sm);
}

.btn:focus-visible {
  outline: 2px solid var(--color-focus);
  outline-offset: 2px;
}

.btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.btn.btn-primary {
  background: var(--color-accent);
  color: #ffffff;
}

.btn.btn-primary:hover:not(:disabled) {
  background: var(--color-accent-hover);
}

.btn.btn-secondary {
  background: var(--color-surface);
  border-color: var(--color-border-strong);
  color: var(--color-text-body);
}

.btn.btn-secondary:hover:not(:disabled) {
  background: var(--color-bg);
}

.btn.btn-ghost {
  background: transparent;
  color: var(--color-text-body);
}

.btn.btn-ghost:hover:not(:disabled) {
  background: var(--color-surface-hover);
}

.form-control {
  height: var(--control-height);
  padding: 0 var(--space-3);
  border: 1px solid var(--color-border-strong);
  border-radius: var(--radius-sm);
  background: var(--color-surface);
  color: var(--color-text);
  font-family: inherit;
  font-size: var(--text-sm);
}

.form-control:focus {
  outline: none;
  border-color: var(--color-focus);
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.15);
}

/* ---------- States ---------- */
.loading,
.empty-state {
  text-align: center;
  padding: var(--space-10) var(--space-6);
  color: var(--color-text-muted);
  font-size: var(--text-base);
}

.error {
  background: var(--color-danger-soft);
  border: 1px solid var(--color-danger-bg);
  color: var(--color-danger-text);
  padding: var(--space-4);
  border-radius: var(--radius-sm);
  margin: var(--space-4) 0;
  font-size: var(--text-base);
}
</style>
