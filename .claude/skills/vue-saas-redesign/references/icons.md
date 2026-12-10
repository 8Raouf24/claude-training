# Inline SVG icons

A small `NavIcon` component with no dependencies. All icons are 24×24, stroke-based and use `currentColor`, so they inherit the nav item's color (muted, hover or active) with no extra CSS.

Add only the icons the app needs. If none fits a nav item, draw a simple one in the same style (24 viewBox, stroke-width 2, round caps and joins, at most 3–4 shapes) rather than pulling in an icon library.

## Component

```vue
<template>
  <svg
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    stroke-width="2"
    stroke-linecap="round"
    stroke-linejoin="round"
    aria-hidden="true"
    focusable="false"
    v-html="icons[name] || icons.circle"
  />
</template>

<script setup>
defineProps({ name: { type: String, required: true } })

// Static, trusted markup authored here. Never feed user data into this map.
const icons = {
  circle: '<circle cx="12" cy="12" r="8"/>',
  home: '<path d="M3 11l9-7 9 7"/><path d="M5 10v10h14V10"/><path d="M10 20v-6h4v6"/>',
  dashboard: '<rect x="3" y="3" width="7" height="9" rx="1"/><rect x="14" y="3" width="7" height="5" rx="1"/><rect x="14" y="12" width="7" height="9" rx="1"/><rect x="3" y="16" width="7" height="5" rx="1"/>',
  box: '<path d="M21 8l-9-5-9 5 9 5 9-5z"/><path d="M3 8v8l9 5 9-5V8"/><path d="M12 13v8"/>',
  clipboard: '<rect x="5" y="4" width="14" height="17" rx="2"/><path d="M9 4V3h6v1"/><path d="M9 11h6M9 15h4"/>',
  cart: '<circle cx="9" cy="20" r="1"/><circle cx="18" cy="20" r="1"/><path d="M2 3h3l2.5 12h12L22 7H6"/>',
  wallet: '<rect x="3" y="6" width="18" height="14" rx="2"/><path d="M3 10h18"/><path d="M16 15h2"/>',
  dollar: '<path d="M12 2v20"/><path d="M17 6H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/>',
  trending: '<path d="M3 17l6-6 4 4 8-8"/><path d="M15 7h6v6"/>',
  truck: '<path d="M2 6h12v10H2z"/><path d="M14 10h4l3 3v3h-7"/><circle cx="6" cy="18" r="2"/><circle cx="17" cy="18" r="2"/>',
  refresh: '<path d="M20 11a8 8 0 0 0-14.5-4.5L3 9"/><path d="M3 4v5h5"/><path d="M4 13a8 8 0 0 0 14.5 4.5L21 15"/><path d="M21 20v-5h-5"/>',
  chart: '<path d="M3 3v18h18"/><path d="M7 15v3M12 10v8M17 6v12"/>',
  report: '<path d="M14 3H6a1 1 0 0 0-1 1v16a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V8z"/><path d="M14 3v5h5"/><path d="M9 13h6M9 17h6"/>',
  users: '<circle cx="9" cy="8" r="3"/><path d="M3 20a6 6 0 0 1 12 0"/><path d="M16 5a3 3 0 0 1 0 6"/><path d="M18 14a5 5 0 0 1 3 6"/>',
  calendar: '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
  settings: '<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M4.2 4.2l2.1 2.1M17.7 17.7l2.1 2.1M2 12h3M19 12h3M4.2 19.8l2.1-2.1M17.7 6.3l2.1-2.1"/>',
  bell: '<path d="M6 8a6 6 0 0 1 12 0c0 7 3 8 3 8H3s3-1 3-8"/><path d="M10 20a2 2 0 0 0 4 0"/>',
  search: '<circle cx="11" cy="11" r="7"/><path d="M21 21l-4.5-4.5"/>',
  menu: '<path d="M4 6h16M4 12h16M4 18h16"/>',
  x: '<path d="M6 6l12 12M18 6L6 18"/>',
  'chevrons-left': '<path d="M11 17l-5-5 5-5"/><path d="M18 17l-5-5 5-5"/>',
  'chevrons-right': '<path d="M13 17l5-5-5-5"/><path d="M6 17l5-5-5-5"/>',
  logout: '<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><path d="M16 17l5-5-5-5"/><path d="M21 12H9"/>',
}
</script>
```

Using `v-html` here is safe because the strings are fixed in the component. If the project bans `v-html` (some lint configs do), render one `<path>`/`<rect>`/`<circle>` per element from a data structure instead.

## Picking icons

Match the icon to what the page is for, not to the word in its label:

| Page is about | Icon |
|---|---|
| overview, home, dashboard | `home` or `dashboard` |
| stock, inventory, products | `box` |
| orders, purchase orders | `clipboard` or `cart` |
| finance, spending, billing | `wallet` or `dollar` |
| forecasts, trends, growth | `trending` |
| restocking, replenishment, shipping | `truck` or `refresh` |
| reports, exports | `report` |
| analytics, charts | `chart` |
| people, customers, team | `users` |
| settings, admin | `settings` |

Every item in one sidebar should have a different icon. In collapsed mode the icon is the only thing that tells items apart.
