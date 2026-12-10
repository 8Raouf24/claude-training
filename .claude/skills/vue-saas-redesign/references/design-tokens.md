# Design tokens and surface specs

How to use `assets/tokens.css` and what the shared surfaces should look like after the redesign.

## Mapping the existing brand

1. Collect the colors the app already uses (grep for `#` hex values and `rgb(` in the global stylesheet and a couple of views). Count them; the most frequent neutrals are the gray scale, the most frequent saturated color is the primary.
2. Put those values into the token file. If the app uses Tailwind-like slate grays, the defaults are already right.
3. Set `--content-max-width` on purpose. Data-heavy pages usually want more width than the default 1440px, and the sidebar now takes up to 240px of it.
4. If the project docs name a palette (e.g. "Colors: Slate #0f172a, #64748b, #e2e8f0; status green/blue/yellow/red"), those are the values. Don't introduce a new accent.

## Rules for using the scale

- **Spacing comes only from `--space-*`.** Inside a component, related things sit `--space-2`–`--space-3` apart; separate blocks sit `--space-6` apart; page sections `--space-8`. If you can't decide between two steps, pick the smaller one.
- **One radius per kind of surface**: `--radius-md` for controls (buttons, inputs, nav items, badges use `--radius-full` or `--radius-sm`), `--radius-lg` for cards and modals. Mixing 6/8/10/12px across cards is the most common "unpolished" tell.
- **Borders first, shadows second.** Cards: `1px solid var(--color-border)` with `--shadow-xs`. Reserve `--shadow-md`/`--shadow-lg` for things that float (dropdowns, modals, the mobile drawer).
- **Type scale**: body and table text `--text-sm`, labels/badges/table headers `--text-xs`, card titles `--text-lg` semibold, page titles `--text-2xl` bold. Avoid sizes like `0.938rem` or `0.813rem`, which are one-offs; snap them to the nearest token.
- **Color for text**: `--color-text` for headings and values, `--color-text-secondary` for body, `--color-text-muted` for captions. Never use the primary color for large blocks of text.

## Surface specs

Apply these to the **existing** global class names the app uses (`.card`, `.stat-card`, `.btn`, `table`, `.badge`, `.page-header`...). Don't rename classes that views depend on; restyle them.

### Page header
```css
.page-header { margin-bottom: var(--space-6); }
.page-header h2 {
  font-size: var(--text-2xl); font-weight: var(--font-bold);
  color: var(--color-text); letter-spacing: -0.02em; line-height: var(--leading-tight);
}
.page-header p { margin-top: var(--space-1); color: var(--color-text-muted); font-size: var(--text-sm); }
```

### Card
```css
.card {
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-xs);
  padding: var(--space-6);
}
.card-header {
  display: flex; align-items: center; justify-content: space-between;
  gap: var(--space-4); margin-bottom: var(--space-4);
}
.card-title { font-size: var(--text-lg); font-weight: var(--font-semibold); color: var(--color-text); }
```

### Stat / KPI card
Label `--text-xs` uppercase or `--text-sm` muted, value `--text-3xl` bold with `font-variant-numeric: tabular-nums`, optional delta as a small badge. Use a grid of `repeat(auto-fit, minmax(180px, 1fr))` with `gap: var(--space-5)`. 220px looks fine on desktop but leaves one card per row on tablets once the sidebar takes its share.

### Table
```css
table { width: 100%; border-collapse: collapse; font-size: var(--text-sm); }
thead th {
  text-align: left; font-size: var(--text-xs); font-weight: var(--font-semibold);
  text-transform: uppercase; letter-spacing: 0.04em; color: var(--color-text-muted);
  background: var(--color-surface-muted); padding: var(--space-3) var(--space-4);
  border-bottom: 1px solid var(--color-border);
}
tbody td { padding: var(--space-3) var(--space-4); border-bottom: 1px solid var(--color-border); color: var(--color-text-secondary); }
tbody tr:hover { background: var(--color-surface-muted); }
td.num, th.num { text-align: right; font-variant-numeric: tabular-nums; }
```
Wrap wide tables in a container with `overflow-x: auto` so the page itself never scrolls sideways on mobile.

### Buttons
Height 36px (`padding: var(--space-2) var(--space-4)`), `--radius-md`, `--text-sm` medium.
- primary: `--color-primary` background, inverse text, hover `--color-primary-hover`
- secondary: surface background, `--color-border` border, `--color-text` text, hover `--color-surface-muted`
- ghost: transparent, muted text, hover `--color-surface-muted`
- all: `:focus-visible { outline: 2px solid var(--color-focus-ring); outline-offset: 2px; }`, `:disabled { opacity: .5; cursor: not-allowed; }`

### Badges / status pills
`--text-xs` medium, `padding: 2px var(--space-2)`, `--radius-full`, soft background + strong text from the same status pair (`--color-success-soft` / `--color-success`, etc.). For warnings use `--color-warning-text` on `--color-warning-soft`: the yellow `--color-warning` fails contrast as text.

### Inputs and selects
Height 36px, `1px solid var(--color-border-strong)`, `--radius-md`, `--text-sm`; focus: border `--color-primary` + `box-shadow: 0 0 0 3px var(--color-focus-ring)`.

## Polish checklist

- Numbers in tables and KPI cards use `tabular-nums` and right alignment.
- Every interactive element has a visible `:focus-visible` style.
- Hover transitions use `--duration-fast`; nothing animates layout on page load.
- Empty and loading states use the same card surface, not bare text.
- No raw hex values remain in the global stylesheet, only tokens.
