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
      <span class="brand-text">
        <span class="brand-name">{{ t('nav.companyName') }}</span>
        <span class="brand-sub">{{ t('nav.subtitle') }}</span>
      </span>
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

<style scoped>
.sidebar-slot { min-width: 0; }
.sidebar {
  position: sticky;
  top: 0;
  height: 100dvh;
  display: flex;
  flex-direction: column;
  background: var(--color-surface);
  border-right: 1px solid var(--color-border);
  z-index: var(--z-sidebar);
  overflow: hidden;
}
.sidebar-brand {
  flex: none;
  display: flex;
  align-items: center;
  gap: var(--space-3);
  height: var(--topbar-height);
  padding: 0 var(--space-3);
  border-bottom: 1px solid var(--color-border);
  white-space: nowrap;
}
.brand-mark {
  flex: none;
  width: 32px;
  height: 32px;
  margin-left: var(--space-1);
  border-radius: var(--radius-md);
  display: grid;
  place-items: center;
  background: var(--color-text);
  color: var(--color-text-inverse);
  font-size: var(--text-sm);
  font-weight: var(--font-bold);
}
.brand-text { display: flex; flex-direction: column; min-width: 0; line-height: var(--leading-tight); }
.brand-name {
  font-size: var(--text-sm);
  font-weight: var(--font-semibold);
  color: var(--color-text);
  overflow: hidden;
  text-overflow: ellipsis;
}
.brand-sub {
  font-size: var(--text-xs);
  color: var(--color-text-muted);
  overflow: hidden;
  text-overflow: ellipsis;
}
.sidebar-nav { flex: 1; overflow-y: auto; overflow-x: hidden; padding: var(--space-4) var(--space-3); }
.nav-group + .nav-group { margin-top: var(--space-5); }
.nav-group-label {
  padding: 0 var(--space-3) var(--space-2);
  font-size: var(--text-xs);
  font-weight: var(--font-semibold);
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--color-text-muted);
  white-space: nowrap;
}
.nav-item {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  height: 36px;
  padding: 0 var(--space-3);
  border-radius: var(--radius-md);
  color: var(--color-text-secondary);
  font-size: var(--text-sm);
  font-weight: var(--font-medium);
  text-decoration: none;
  white-space: nowrap;
  transition: background var(--duration-fast), color var(--duration-fast);
}
.nav-item + .nav-item { margin-top: 2px; }
.nav-item:hover { background: var(--color-surface-muted); color: var(--color-text); }
.nav-item.active { background: var(--color-primary-soft); color: var(--color-primary); }
.nav-item:focus-visible,
.sidebar-collapse:focus-visible { outline: 2px solid var(--color-focus-ring); outline-offset: -2px; }
.nav-icon { flex: none; width: 18px; height: 18px; }
.nav-label { overflow: hidden; text-overflow: ellipsis; }
.sidebar-collapse {
  flex: none;
  display: flex;
  align-items: center;
  gap: var(--space-3);
  margin: var(--space-3);
  height: 36px;
  padding: 0 var(--space-3);
  border: 0;
  border-radius: var(--radius-md);
  background: transparent;
  color: var(--color-text-muted);
  font: inherit;
  font-size: var(--text-sm);
  cursor: pointer;
}
.sidebar-collapse:hover { background: var(--color-surface-muted); color: var(--color-text); }

/* collapsed rail */
.sidebar.collapsed .nav-label,
.sidebar.collapsed .brand-text {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip: rect(0 0 0 0);
  white-space: nowrap;
}
.sidebar.collapsed .nav-group-label {
  font-size: 0;
  overflow: hidden;
  height: 1px;
  padding: 0;
  margin: 0 var(--space-2) var(--space-2);
  background: var(--color-border);
}
.sidebar.collapsed .nav-item,
.sidebar.collapsed .sidebar-collapse { justify-content: center; padding: 0; }
.sidebar.collapsed .sidebar-brand { justify-content: center; padding: 0; }
.sidebar.collapsed .brand-mark { margin-left: 0; }

/* Expanded overlay (compact mode only): floats over content, grid column stays 64px.
   Breakpoint must match COMPACT_QUERY in App.vue. */
.sidebar.overlay {
  position: fixed;
  inset: 0 auto 0 0;
  width: var(--sidebar-width-expanded);
  max-width: 85vw;
  z-index: var(--z-drawer);
  box-shadow: var(--shadow-lg);
}
.sidebar-backdrop {
  position: fixed;
  inset: 0;
  background: rgba(15, 23, 42, 0.4);
  z-index: var(--z-overlay);
}
@media (min-width: 1280px) {
  .sidebar-backdrop { display: none; }
}
</style>
