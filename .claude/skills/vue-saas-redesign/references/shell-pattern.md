# Shell pattern: sidebar, top bar, layout

Reference code for step 4. It's written with `<script setup>`; convert it to Options API (`setup()` returning bindings) if that's what the project uses. Replace the plain string labels with the project's i18n call (`t(item.label)`) when it has one.

## Layout

```
┌──────────┬──────────────────────────────────────┐
│ Brand    │ [≡] Page title          [lang][user] │  ← AppTopbar (sticky, --topbar-height)
│          ├──────────────────────────────────────┤
│ GROUP    │ (filter bar / banner, if any)        │
│ ▸ Item   ├──────────────────────────────────────┤
│ ▸ Item   │                                      │
│ GROUP    │   <router-view />                    │
│ ▸ Item   │   (max-width: --content-max-width)   │
│          │                                      │
│ [«]      │                                      │
└──────────┴──────────────────────────────────────┘
  AppSidebar (sticky, 100dvh)
```

Below 768px the sidebar leaves the grid and becomes a fixed drawer that slides in from the left over a dimmed overlay. The top bar shows a menu button.

## Root layout (App.vue)

```vue
<template>
  <div class="app-shell" :class="{ 'is-collapsed': collapsed }">
    <AppSidebar
      :groups="navGroups"
      :collapsed="collapsed"
      :mobile-open="mobileOpen"
      @toggle-collapse="toggleCollapse"
      @close-mobile="mobileOpen = false"
    />
    <div class="app-main">
      <AppTopbar :title="pageTitle" @open-menu="mobileOpen = true">
        <template #actions>
          <!-- everything that lived on the right of the old header, with its listeners intact -->
        </template>
      </AppTopbar>
      <!-- whatever sat between the old header and router-view goes here -->
      <main class="app-content">
        <router-view />
      </main>
    </div>
    <!-- modals stay at the root, unchanged -->
  </div>
</template>
```

```css
.app-shell {
  display: grid;
  grid-template-columns: var(--sidebar-width) minmax(0, 1fr);
  min-height: 100dvh;
  background: var(--color-bg);
  transition: grid-template-columns var(--duration-normal) var(--ease-standard);
}
.app-shell.is-collapsed { --sidebar-width: var(--sidebar-width-collapsed); }
.app-main { min-width: 0; display: flex; flex-direction: column; }  /* min-width:0 stops wide tables blowing out the grid */
.app-content {
  width: 100%;
  max-width: var(--content-max-width);
  margin: 0 auto;
  padding: var(--content-padding-y) var(--content-padding-x);
}
@media (max-width: 767px) {
  .app-shell { grid-template-columns: minmax(0, 1fr); }
}
```

Set `--sidebar-width` on `.app-shell` (not `:root`) so the collapsed value is scoped and the transition works.

### Page title

Derive it from the route instead of hardcoding it: `route.meta.title` if routes have it, otherwise look up the matching nav item's label. Fall back to an empty string; never show `undefined`.

```js
const route = useRoute()
const allItems = computed(() => navGroups.flatMap(g => g.items))
const pageTitle = computed(() => {
  if (route.meta?.title) return t(route.meta.title)
  const match = allItems.value.find(i => i.exact ? route.path === i.to : route.path.startsWith(i.to))
  return match ? t(match.label) : ''
})
```

### Collapsed state and drawer

```js
const STORAGE_KEY = 'sidebar-collapsed'
const readCollapsed = () => { try { return localStorage.getItem(STORAGE_KEY) === '1' } catch { return false } }
const collapsed = ref(readCollapsed())
const toggleCollapse = () => {
  collapsed.value = !collapsed.value
  try { localStorage.setItem(STORAGE_KEY, collapsed.value ? '1' : '0') } catch {}
}

const mobileOpen = ref(false)
watch(() => route.fullPath, () => { mobileOpen.value = false })
watch(mobileOpen, open => { document.body.style.overflow = open ? 'hidden' : '' })
const onKeydown = e => { if (e.key === 'Escape') mobileOpen.value = false }
onMounted(() => window.addEventListener('keydown', onKeydown))
onBeforeUnmount(() => {
  window.removeEventListener('keydown', onKeydown)
  document.body.style.overflow = ''
})
```

Collapse only applies on desktop. On mobile the drawer always shows full labels.

## AppSidebar

```vue
<template>
  <div v-if="mobileOpen" class="sidebar-overlay" @click="$emit('close-mobile')" aria-hidden="true" />
  <aside class="sidebar" :class="{ collapsed, 'mobile-open': mobileOpen }" aria-label="Main navigation">
    <div class="sidebar-brand">
      <span class="brand-mark" aria-hidden="true"><!-- initials or small logo --></span>
      <span class="brand-text">App name</span>
    </div>

    <nav class="sidebar-nav">
      <div v-for="group in groups" :key="group.label || 'default'" class="nav-group">
        <div v-if="group.label" class="nav-group-label">{{ group.label }}</div>
        <router-link
          v-for="item in group.items"
          :key="item.to"
          :to="item.to"
          custom
          v-slot="{ href, navigate, isActive, isExactActive }"
        >
          <a
            :href="href"
            @click="navigate"
            class="nav-item"
            :class="{ active: item.exact ? isExactActive : isActive }"
            :aria-current="(item.exact ? isExactActive : isActive) ? 'page' : undefined"
            :title="collapsed ? item.label : undefined"
          >
            <NavIcon :name="item.icon" class="nav-icon" />
            <span class="nav-label">{{ item.label }}</span>
          </a>
        </router-link>
      </div>
    </nav>

    <button
      type="button"
      class="sidebar-collapse"
      @click="$emit('toggle-collapse')"
      :aria-label="collapsed ? 'Expand sidebar' : 'Collapse sidebar'"
      :aria-expanded="!collapsed"
    >
      <NavIcon :name="collapsed ? 'chevrons-right' : 'chevrons-left'" />
      <span class="nav-label">Collapse</span>
    </button>
  </aside>
</template>
```

Notes:
- `isActive` from vue-router's `custom` slot handles nested paths (`/orders/123` highlights Orders). Use `isExactActive` for the root item. This replaces manual `$route.path === '/x'` comparisons.
- When collapsed, labels are visually hidden, but the link still needs an accessible name. Keep the label in the DOM and hide it with the `.nav-label` rule below rather than `v-if`, and add `title` for the hover tooltip.
- Group labels are hidden when collapsed. Replace them with a thin divider so groups stay visually separate.

```css
.sidebar {
  position: sticky; top: 0; height: 100dvh;
  display: flex; flex-direction: column;
  background: var(--color-surface);
  border-right: 1px solid var(--color-border);
  z-index: var(--z-sidebar);
  overflow: hidden;
}
.sidebar-brand {
  display: flex; align-items: center; gap: var(--space-3);
  height: var(--topbar-height); padding: 0 var(--space-4);
  border-bottom: 1px solid var(--color-border);
  font-weight: var(--font-semibold); color: var(--color-text); white-space: nowrap;
}
.brand-mark {
  flex: none; width: 32px; height: 32px; border-radius: var(--radius-md);
  display: grid; place-items: center;
  background: var(--color-primary); color: var(--color-text-inverse); font-size: var(--text-sm);
}
.sidebar-nav { flex: 1; overflow-y: auto; padding: var(--space-4) var(--space-3); }
.nav-group + .nav-group { margin-top: var(--space-5); }
.nav-group-label {
  padding: 0 var(--space-3) var(--space-2);
  font-size: var(--text-xs); font-weight: var(--font-semibold);
  text-transform: uppercase; letter-spacing: 0.06em; color: var(--color-text-muted);
}
.nav-item {
  display: flex; align-items: center; gap: var(--space-3);
  height: 36px; padding: 0 var(--space-3);
  border-radius: var(--radius-md);
  color: var(--color-text-secondary); font-size: var(--text-sm); font-weight: var(--font-medium);
  text-decoration: none; white-space: nowrap;
  transition: background var(--duration-fast), color var(--duration-fast);
}
.nav-item + .nav-item { margin-top: 2px; }
.nav-item:hover { background: var(--color-surface-muted); color: var(--color-text); }
.nav-item.active { background: var(--color-primary-soft); color: var(--color-primary); }
.nav-item:focus-visible, .sidebar-collapse:focus-visible { outline: 2px solid var(--color-focus-ring); outline-offset: -2px; }
.nav-icon { flex: none; width: 18px; height: 18px; }
.sidebar-collapse {
  display: flex; align-items: center; gap: var(--space-3);
  margin: var(--space-3); height: 36px; padding: 0 var(--space-3);
  border: 0; border-radius: var(--radius-md); background: transparent;
  color: var(--color-text-muted); font: inherit; font-size: var(--text-sm); cursor: pointer;
}
.sidebar-collapse:hover { background: var(--color-surface-muted); color: var(--color-text); }

/* collapsed rail */
.sidebar.collapsed .nav-label,
.sidebar.collapsed .brand-text {
  position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap;
}
.sidebar.collapsed .nav-group-label { visibility: hidden; height: 1px; padding: 0; margin: 0 var(--space-2) var(--space-2); background: var(--color-border); }
.sidebar.collapsed .nav-item,
.sidebar.collapsed .sidebar-collapse { justify-content: center; padding: 0; }

/* mobile drawer */
.sidebar-overlay { display: none; }
@media (max-width: 767px) {
  .sidebar {
    position: fixed; inset: 0 auto 0 0; width: 280px; max-width: 85vw;
    transform: translateX(-100%);
    transition: transform var(--duration-normal) var(--ease-standard);
    z-index: var(--z-drawer); box-shadow: var(--shadow-lg);
  }
  .sidebar.mobile-open { transform: translateX(0); }
  .sidebar .sidebar-collapse { display: none; }
  /* the drawer always shows labels, even if the desktop rail is collapsed */
  .sidebar.collapsed .nav-label, .sidebar.collapsed .brand-text { position: static; width: auto; height: auto; clip: auto; }
  .sidebar.collapsed .nav-group-label { visibility: visible; height: auto; background: none; padding: 0 var(--space-3) var(--space-2); }
  .sidebar.collapsed .nav-item { justify-content: flex-start; padding: 0 var(--space-3); }
  .sidebar-overlay {
    display: block; position: fixed; inset: 0;
    background: rgba(15, 23, 42, 0.4); z-index: var(--z-overlay);
  }
}
```

The overlay is a sibling rendered before `<aside>`, so the component has two root nodes. That's fine in Vue 3: the overlay is `position: fixed` and doesn't take a grid cell. But don't pass `class` or other fallthrough attributes to `<AppSidebar>`, because Vue can't tell which root they belong to and warns.

## AppTopbar

```vue
<template>
  <header class="topbar">
    <button type="button" class="topbar-menu" @click="$emit('open-menu')" aria-label="Open menu">
      <NavIcon name="menu" />
    </button>
    <h1 class="topbar-title">{{ title }}</h1>
    <div class="topbar-actions"><slot name="actions" /></div>
  </header>
</template>
```

```css
.topbar {
  position: sticky; top: 0; z-index: var(--z-topbar);
  display: flex; align-items: center; gap: var(--space-3);
  height: var(--topbar-height); padding: 0 var(--content-padding-x);
  background: rgba(255, 255, 255, 0.85); backdrop-filter: blur(8px);
  border-bottom: 1px solid var(--color-border);
}
.topbar-title { font-size: var(--text-base); font-weight: var(--font-semibold); color: var(--color-text); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.topbar-actions { margin-left: auto; display: flex; align-items: center; gap: var(--space-2); }
.topbar-menu { display: none; }
@media (max-width: 767px) {
  .topbar-menu {
    display: grid; place-items: center; width: 36px; height: 36px;
    border: 0; border-radius: var(--radius-md); background: transparent; color: var(--color-text); cursor: pointer;
  }
}
```

If the page already shows a large `.page-header h2` with the same text, the top bar title is still useful: it stays visible while scrolling and on mobile. Keep both unless the user objects.

## Things that commonly break

- **Sticky elements under the old header** (filter bars, table headers) used `top: 70px` or similar. Change them to `top: var(--topbar-height)`.
- **Dropdowns inside the top bar** (profile menu, language switcher) get clipped if an ancestor has `overflow: hidden`. The top bar must not set overflow.
- **Modals** need a z-index above `--z-drawer`; set them to `var(--z-modal)`.
- **`100vh` on iOS** includes the address bar. Use `100dvh`.
- **Wide tables** push the grid wider than the viewport unless `.app-main` has `min-width: 0`.
- **Old nav CSS** (`.top-nav`, `.nav-tabs`...) left in the global stylesheet. Delete it once nothing references it.
