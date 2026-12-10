# Shell pattern: sidebar, top bar, layout

Reference code for step 4. Components are written with `<script setup>`; the root layout is shown in Options API with `setup()` because that's the most common shape for an existing `App.vue`. Match whichever the project uses. Labels go through the project's i18n call (`t(item.label)`); if there's no i18n, use plain strings.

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

## Pick a responsive mode

Ask the user which one they want; it changes the code below.

| | A. Drawer (default) | B. Icon rail |
|---|---|---|
| Desktop | Full sidebar, manual collapse to a rail, saved | Same |
| Below breakpoint | Sidebar leaves the grid; hamburger in the top bar opens a drawer | Sidebar is always a 64px rail; its toggle opens the full sidebar as an overlay |
| Breakpoint | 768px (phones) | Usually 1280px (tablets and phones) |
| Content width on a 390px phone | 390px | ~326px, so every view must survive it |
| Best for | Apps used mainly on phones | Apps where users jump between sections often |

Both modes share the same `AppSidebar` markup and rail CSS. Only the state logic and the small-screen CSS differ.

## Shared pieces

### i18n keys the shell needs

Add every key to **every** locale file before building, or raw keys show up in the UI:

- one per nav item (`nav.overview`, ...) and per group (`nav.groups.operations`, ...)
- `nav.mainNavigation` (sidebar `aria-label`)
- `nav.collapseSidebar`, `nav.expandSidebar` (toggle label, tooltip, `aria-label`)
- the brand name/subtitle if the old header showed them
- mode A only: `nav.openMenu`, `nav.closeMenu`

### Root layout (App.vue, Options API)

```vue
<template>
  <div class="app-shell" :class="{ 'is-collapsed': userCollapsed }">
    <AppSidebar
      ref="sidebarRef"
      :groups="navGroups"
      :show-labels="showLabels"
      :overlay="overlayOpen"
      @toggle="onToggle"
      @close-overlay="closeOverlay"
    />
    <div class="app-main">
      <AppTopbar :title="pageTitle">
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

<script>
import { ref, computed } from 'vue'
import { useRoute } from 'vue-router'
import { useI18n } from './composables/useI18n'
import AppSidebar from './components/AppSidebar.vue'
import AppTopbar from './components/AppTopbar.vue'

const navGroups = [ /* see SKILL.md step 2 */ ]

export default {
  components: { AppSidebar, AppTopbar /* , the existing ones */ },
  setup() {
    const { t } = useI18n()
    const route = useRoute()
    // ...collapse / drawer / rail state from the mode section below...
    const pageTitle = computed(() => {
      if (route.meta?.title) return t(route.meta.title)
      const match = navGroups.flatMap(g => g.items)
        .find(i => (i.exact ? route.path === i.to : route.path.startsWith(i.to)))
      return match ? t(match.label) : ''
    })
    return { navGroups, pageTitle /* , the state, plus everything setup() returned before */ }
  }
}
</script>
```

Keep everything the old `setup()` returned. Moving the header into slots must not drop a listener or a modal flag.

Import the tokens from the root component's **unscoped** style block (`@import './styles/tokens.css';` as its first line) or from `main.js`. An `@import` inside a scoped block is still global, but it's easy to miss, so keep it in the unscoped one.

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
```

Set `--sidebar-width` on `.app-shell` (not `:root`) so the collapsed value is scoped and the transition works.

### AppSidebar

One prop, `showLabels`, decides whether labels show. The parent computes it, so the sidebar doesn't need to know which mode or screen size it's in.

```vue
<template>
  <div class="sidebar-slot">
    <div v-if="overlay" class="sidebar-backdrop" aria-hidden="true" @click="$emit('close-overlay')" />
    <aside
      id="app-sidebar"
      class="sidebar"
      :class="{ collapsed: !showLabels, overlay }"
      :aria-label="t('nav.mainNavigation')"
    >
      <div class="sidebar-brand">
        <span class="brand-mark" aria-hidden="true">{{ initials }}</span>
        <span class="brand-text">{{ t('nav.companyName') }}</span>
      </div>

      <nav class="sidebar-nav">
        <div v-for="group in groups" :key="group.label" class="nav-group">
          <div class="nav-group-label">{{ t(group.label) }}</div>
          <router-link
            v-for="item in group.items"
            :key="item.to"
            :to="item.to"
            custom
            v-slot="{ href, navigate, isActive, isExactActive }"
          >
            <a
              :href="href"
              class="nav-item"
              :class="{ active: item.exact ? isExactActive : isActive }"
              :aria-current="(item.exact ? isExactActive : isActive) ? 'page' : undefined"
              :title="showLabels ? undefined : t(item.label)"
              @click="navigate"
            >
              <NavIcon :name="item.icon" class="nav-icon" />
              <span class="nav-label">{{ t(item.label) }}</span>
            </a>
          </router-link>
        </div>
      </nav>

      <button
        ref="toggleBtn"
        type="button"
        class="sidebar-collapse"
        :aria-label="showLabels ? t('nav.collapseSidebar') : t('nav.expandSidebar')"
        :aria-expanded="showLabels"
        aria-controls="app-sidebar"
        :title="showLabels ? undefined : t('nav.expandSidebar')"
        @click="$emit('toggle')"
      >
        <NavIcon :name="showLabels ? 'chevrons-left' : 'chevrons-right'" class="nav-icon" />
        <span class="nav-label">{{ showLabels ? t('nav.collapseSidebar') : t('nav.expandSidebar') }}</span>
      </button>
    </aside>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import NavIcon from './NavIcon.vue'
import { useI18n } from '../composables/useI18n'

defineProps({
  groups: { type: Array, required: true },
  showLabels: { type: Boolean, default: true },
  overlay: { type: Boolean, default: false }
})
defineEmits(['toggle', 'close-overlay'])

const toggleBtn = ref(null)
defineExpose({ focusToggle: () => toggleBtn.value?.focus() })

const { t } = useI18n()
const initials = computed(() => (t('nav.companyName') || '').trim().charAt(0).toUpperCase())
</script>
```

Notes:
- `isActive` from vue-router's `custom` slot handles nested paths (`/orders/123` highlights Orders). Use `isExactActive` for the root item. This replaces manual `$route.path === '/x'` comparisons.
- When collapsed, labels are visually hidden, but the link still needs an accessible name. Keep the label in the DOM and hide it with the `.nav-label` rule below rather than `v-if`, and add `title` for the hover tooltip.
- The single `.sidebar-slot` root avoids the multi-root fallthrough-attribute warning and is the grid cell. Give it `min-width: 0`.

```css
.sidebar-slot { min-width: 0; }
.sidebar {
  position: sticky; top: 0; height: 100dvh;
  display: flex; flex-direction: column;
  background: var(--color-surface);
  border-right: 1px solid var(--color-border);
  z-index: var(--z-sidebar);
  overflow: hidden;
}
.sidebar-brand {
  flex: none; display: flex; align-items: center; gap: var(--space-3);
  height: var(--topbar-height); padding: 0 var(--space-4);
  border-bottom: 1px solid var(--color-border);
  font-weight: var(--font-semibold); color: var(--color-text); white-space: nowrap;
}
.brand-mark {
  flex: none; width: 32px; height: 32px; border-radius: var(--radius-md);
  display: grid; place-items: center;
  background: var(--color-primary); color: var(--color-text-inverse); font-size: var(--text-sm);
}
.sidebar-nav { flex: 1; overflow-y: auto; overflow-x: hidden; padding: var(--space-4) var(--space-3); }
.nav-group + .nav-group { margin-top: var(--space-5); }
.nav-group-label {
  padding: 0 var(--space-3) var(--space-2);
  font-size: var(--text-xs); font-weight: var(--font-semibold);
  text-transform: uppercase; letter-spacing: 0.06em; color: var(--color-text-muted); white-space: nowrap;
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
.nav-label { overflow: hidden; text-overflow: ellipsis; }
.sidebar-collapse {
  flex: none; display: flex; align-items: center; gap: var(--space-3);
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
/* Group label becomes a thin divider. Use font-size: 0, not visibility: hidden:
   visibility also hides the background, so the divider would disappear. */
.sidebar.collapsed .nav-group-label {
  font-size: 0; overflow: hidden; height: 1px; padding: 0;
  margin: 0 var(--space-2) var(--space-2); background: var(--color-border);
}
.sidebar.collapsed .nav-item,
.sidebar.collapsed .sidebar-collapse { justify-content: center; padding: 0; }
.sidebar.collapsed .sidebar-brand { justify-content: center; padding: 0; }
```

## Mode A: drawer on phones

### State

```js
const STORAGE_KEY = 'sidebar-collapsed'
const readCollapsed = () => { try { return localStorage.getItem(STORAGE_KEY) === '1' } catch { return false } }
const userCollapsed = ref(readCollapsed())
const mobileOpen = ref(false)
// On phones the drawer always shows labels; on desktop the saved preference decides.
const isMobile = ref(false)  // from matchMedia('(max-width: 767px)'), wired like mode B below
const showLabels = computed(() => isMobile.value || !userCollapsed.value)
const onToggle = () => {
  userCollapsed.value = !userCollapsed.value
  try { localStorage.setItem(STORAGE_KEY, userCollapsed.value ? '1' : '0') } catch {}
}
watch(() => route.fullPath, () => { mobileOpen.value = false })
watch(mobileOpen, open => { document.body.style.overflow = open ? 'hidden' : '' })
// Esc closes the drawer; clean up the listener and body overflow in onBeforeUnmount.
```

Pass `:overlay="mobileOpen"` and listen to `@close-overlay`. The top bar gets a menu button (`aria-label` from `nav.openMenu`) that sets `mobileOpen = true`. Put a close button (`nav.closeMenu`, `x` icon) at the top of the drawer, because the collapse toggle is hidden on phones.

### CSS

```css
@media (max-width: 767px) {
  .app-shell { grid-template-columns: minmax(0, 1fr); }
  .sidebar {
    position: fixed; inset: 0 auto 0 0; width: 280px; max-width: 85vw;
    transform: translateX(-100%); visibility: hidden;
    transition: transform var(--duration-normal) var(--ease-standard), visibility var(--duration-normal);
    z-index: var(--z-drawer); box-shadow: var(--shadow-lg);
  }
  .sidebar.overlay { transform: translateX(0); visibility: visible; }
  .sidebar .sidebar-collapse { display: none; }
  .sidebar-backdrop { position: fixed; inset: 0; background: rgba(15, 23, 42, 0.4); z-index: var(--z-overlay); }
}
```

The closed drawer is only moved off-screen by `transform`, so without `visibility: hidden` (or the `inert` attribute) its links stay in the Tab order and screen readers still find them.

## Mode B: icon rail below a breakpoint

The sidebar never leaves the grid. Below the breakpoint the column is pinned to 64px, and expanding floats the full sidebar over the content, so nothing reflows. There's no hamburger and no drawer.

### State

```js
// Keep in sync with the @media (max-width: 1279px) rules in App.vue and AppSidebar.vue.
const COMPACT_QUERY = '(max-width: 1279px)'

const sidebarRef = ref(null)
const userCollapsed = ref(readCollapsed())  // desktop preference only; never written in compact mode
const isCompact = ref(false)
const overlayOpen = ref(false)
const showLabels = computed(() => (isCompact.value ? overlayOpen.value : !userCollapsed.value))

const closeOverlay = () => { overlayOpen.value = false }
const onToggle = () => {
  if (isCompact.value) { overlayOpen.value = !overlayOpen.value; return }
  userCollapsed.value = !userCollapsed.value
  try { localStorage.setItem(STORAGE_KEY, userCollapsed.value ? '1' : '0') } catch {}
}
watch(() => route.fullPath, closeOverlay)

const onKeydown = e => {
  if (e.key === 'Escape' && overlayOpen.value) {
    closeOverlay()
    nextTick(() => sidebarRef.value?.focusToggle())  // give focus back to the toggle
  }
}
let mql = null
const onMqlChange = e => { isCompact.value = e.matches; if (!e.matches) closeOverlay() }
onMounted(() => {
  window.addEventListener('keydown', onKeydown)
  if (typeof window.matchMedia === 'function') {
    mql = window.matchMedia(COMPACT_QUERY)
    isCompact.value = mql.matches
    mql.addEventListener('change', onMqlChange)
  }
})
onBeforeUnmount(() => {
  window.removeEventListener('keydown', onKeydown)
  mql?.removeEventListener('change', onMqlChange)
})
```

The overlay is not saved, and toggling it never overwrites the desktop preference. Crossing back to desktop width closes it.

### CSS

```css
/* App.vue */
@media (max-width: 1279px) {
  .app-shell, .app-shell.is-collapsed { --sidebar-width: var(--sidebar-width-collapsed); }
}

/* AppSidebar.vue */
.sidebar.overlay {
  position: fixed; inset: 0 auto 0 0;
  width: var(--sidebar-width-expanded); max-width: 85vw;
  z-index: var(--z-drawer); box-shadow: var(--shadow-lg);
}
.sidebar-backdrop { position: fixed; inset: 0; background: rgba(15, 23, 42, 0.4); z-index: var(--z-overlay); }
@media (min-width: 1280px) { .sidebar-backdrop { display: none; } }
```

Because the rail takes 64px on phones, a 390px phone leaves about 326px for content. Run the sideways-scroll check from SKILL.md step 6 on every route at 390px before calling it done.

Focus isn't trapped inside the overlay: Tab can reach the content behind the backdrop. If the project needs a strict modal, add a focus trap or set `inert` on `.app-main` while `overlayOpen` is true.

## AppTopbar

```vue
<template>
  <header class="topbar">
    <!-- mode A only: -->
    <button type="button" class="topbar-menu" @click="$emit('open-menu')" :aria-label="t('nav.openMenu')">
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
.topbar-title { min-width: 0; font-size: var(--text-base); font-weight: var(--font-semibold); color: var(--color-text); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.topbar-actions { margin-left: auto; display: flex; align-items: center; gap: var(--space-2); }
.topbar-menu { display: none; }
@media (max-width: 767px) {
  .topbar-menu {
    display: grid; place-items: center; width: 36px; height: 36px;
    border: 0; border-radius: var(--radius-md); background: transparent; color: var(--color-text); cursor: pointer;
  }
}
```

On phones the controls in `#actions` must shrink, or they push the title off-screen. In each control's own styles, hide its text label below 768px and keep the icon or initials (for example `.language-label { display: none }`, `.profile-name { display: none }`). Keep an `aria-label` on the button so it still has a name.

If the page already shows a large `.page-header h2` with the same text, the top bar title is still useful: it stays visible while scrolling and on mobile. Keep both unless the user objects.

## Things that commonly break

- **Sticky elements under the old header** (filter bars, table headers) used `top: 70px` or similar. Change them to `top: var(--topbar-height)` and give them `z-index: var(--z-sticky)` so they slide under the top bar and dropdowns.
- **Sticky filter bars on phones** take half the screen once their controls wrap. Make them `position: static` below 768px and lay the controls out in a 2-column grid.
- **Dropdowns inside the top bar** (profile menu, language switcher) get clipped if an ancestor has `overflow: hidden`. The top bar must not set overflow. Give dropdowns `z-index: var(--z-dropdown)`.
- **Modals** need a z-index above `--z-drawer`; set them to `var(--z-modal)`.
- **`100vh` on iOS** includes the address bar. Use `100dvh`.
- **Wide tables** push the grid wider than the viewport unless `.app-main` has `min-width: 0`.
- **Grid columns** written as `1fr 1fr` or `repeat(2, 1fr)` can't shrink below their content's width, so a wide chart or table makes the whole page scroll sideways. Use `minmax(0, 1fr)`. Check modals too.
- **Fixed widths** on charts, legends and inputs (`width: 480px`, `min-width: 400px`) overflow narrow screens. Use `width: min(480px, 100%)`.
- **Scoped copies of shared classes.** Views often re-declare `.card`, `.stat-card` or `.badge` in their scoped styles, which overrides the new global look on that page only. Grep views for the shared class names and delete those blocks (or keep only page-specific properties).
- **Old nav CSS** (`.top-nav`, `.nav-tabs`...) left in the global stylesheet. Delete it once nothing references it.
