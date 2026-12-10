---
name: vue-saas-redesign
description: Redesign a Vue 3 app's UI into a modern SaaS-style interface. It replaces a top navigation bar with a left vertical sidebar (collapsible to an icon rail, a drawer on mobile, grouped sections, inline SVG icons), adds a slim top bar, and sets up design tokens so spacing, color, radius and shadows are consistent across cards, tables, buttons and page headers. Use this skill whenever someone wants to modernize, restyle, polish or "make professional" a Vue app's layout or navigation, move the nav to a sidebar, build an admin or dashboard shell, or make the UI look like Linear, Vercel, Stripe or similar SaaS products, even if they don't say "sidebar" or "redesign".
---

# Vue SaaS redesign

Turn an existing Vue 3 + vue-router app into a SaaS-style app: a left sidebar for navigation, a slim top bar for page context and account controls, and one set of design tokens that every surface uses.

The job is a **visual and structural** redesign. The app must keep working the way it did: same routes, same data, same component events, same i18n. Any change that alters behavior is a regression, however good it looks.

## Scope

In scope:
- the app shell: root layout, sidebar, top bar, content area
- design tokens (CSS custom properties) and the global stylesheet
- shared surface classes that views already use (cards, tables, buttons, badges, page headers, form controls)
- small edits to views **only** where the new shell breaks them (hardcoded header offsets, fixed widths, sticky positions, z-index clashes)

Out of scope unless the user asks: rewriting each view's scoped styles, changing view logic, adding dependencies (icon libraries, UI kits, Tailwind), changing the brand colors.

## Workflow

### 1. Survey before touching anything

Read enough to answer these questions, and note the answers, because the later steps depend on them:

- **Project rules.** Read `CLAUDE.md` / `AGENTS.md` / contributing docs. Follow them: some projects require `.vue` work to go through a specific subagent, forbid emojis, or fix a color palette. Project rules beat this skill.
- **Routes.** Where is the router (`router/index.*`, `main.*`)? List every route with path, name and any `meta`. Routes without a nav link stay without one. Don't add routes.
- **Current nav.** Which component renders the top bar? What else lives in it besides links (logo, subtitle, language switcher, profile menu, notifications, search)? Each of those must have a new home.
- **What sits between the nav and `<router-view>`.** Filter bars, banners, breadcrumbs. They belong in the main column, under the top bar.
- **Styling setup.** Global stylesheet location (often unscoped `<style>` in `App.vue`, or `src/assets/*.css`). Any existing CSS variables? The palette in use, especially the primary/accent color and the neutral grays.
- **Component style.** Options API or `<script setup>`? JS or TS? Match what's there.
- **i18n.** Are nav labels translated (`t('nav.x')`, `$t(...)`)? If so, every new visible string (group labels, "Collapse", "Open menu") needs keys in **every** locale file.
- **Hardcoded layout assumptions.** Grep for the old header height (e.g. `70px`, `64px`), `top:` on sticky elements, `100vh`, `max-width` on the main container, and `z-index` values. These are what break when the nav moves.

### 2. Plan the navigation model

Build one config array that drives the sidebar instead of hand-writing each link. The array is the single source of truth for label, icon, group and order:

```js
const navGroups = [
  { label: 'nav.groups.operations', items: [
    { to: '/', label: 'nav.overview', icon: 'home', exact: true },
    { to: '/inventory', label: 'nav.inventory', icon: 'box' },
  ]},
  // ...
]
```

- Group items into 2–4 sections by what the user does there (for example Operations / Finance / Analytics). Keep the original order inside each group wherever it makes sense. If no grouping is natural, say so and use one untitled group rather than inventing labels.
- Pick an icon per item from `references/icons.md`. Inline SVG only, with no icon package and no emojis.
- Mark the root route `exact: true` so `/` isn't highlighted on every page.

Tell the user the grouping in one or two lines before building. It's the most subjective choice in the redesign and the cheapest to change early.

### 3. Add design tokens

Copy `assets/tokens.css` into the project (for example `src/styles/tokens.css`) and import it once, before other styles. Then **adapt it to the existing brand**: replace the placeholder primary and neutral values with the colors the app already uses. The goal is a more consistent version of *their* app, not a new brand.

Then convert the global stylesheet to use the tokens: spacing, font sizes, radii, shadows, borders, colors. The point is that two cards, two tables or two buttons anywhere in the app now look the same because they read the same variables. Read `references/design-tokens.md` for the scale, the rules for using it, and the surface specs (card, table, button, badge, input, page header).

### 4. Build the shell

Read `references/shell-pattern.md` before writing this. It has the component layout, the CSS grid, and the code for the collapse, drawer and active-state logic, plus the accessibility details that are easy to miss.

In short:
- `AppSidebar` component: brand at top, grouped nav in the middle, collapse toggle at the bottom.
- `AppTopbar` component: mobile menu button and current page title on the left; the controls that used to sit in the old header (language switcher, profile menu, etc.) on the right.
- Root layout: CSS grid with `grid-template-columns: var(--sidebar-width) 1fr`. The sidebar is sticky at full viewport height. The main column holds the top bar, then whatever sat between the old nav and the router view (a filter bar, for example), then `<router-view>`.
- Keep every prop, event and modal the old root component had. If `App.vue` listened to `@show-profile-details` from a profile menu, it still does. Moving a component into the top bar must not drop its listeners.
- Collapsed state is saved in `localStorage` (wrapped in try/catch). The mobile drawer closes on route change, on `Esc` and on overlay click.

### 5. Repair what the move broke

Fix the layout assumptions found in step 1: sticky offsets that referenced the old header height should use `var(--topbar-height)`, and containers capped at a `max-width` meant for a full-width layout may need a new cap now that the sidebar takes space. Check that modals and dropdowns still sit above the sidebar and the overlay (see the z-index scale in the tokens).

Keep view edits small and mechanical. If a view needs more than a few lines changed, list it for the user as a follow-up instead of rewriting it.

### 6. Verify in the running app

A build that passes doesn't prove the layout works. Do all of these:

1. Run the build (`npm run build` or the project's equivalent) and fix any errors.
2. Start the app. If a browser tool is available (Playwright MCP, built-in browser, Chrome), visit **every** route at three widths: desktop ~1440px expanded, desktop collapsed, and mobile ~390px with the drawer open and closed. Take screenshots. Check:
   - the active link matches the current page, and `/` isn't active everywhere
   - the collapse state survives a reload
   - the drawer closes after picking a link
   - nothing scrolls sideways at 390px
   - modals and dropdowns open above the sidebar
   - the browser console shows no new errors
3. If the app has several locales, switch to each and check that the sidebar shows no raw keys like `nav.groups.finance` and no clipped long labels.
4. Run the existing test suite, if there is one.

If you have no browser tool, say so plainly in the report and list these checks for the user to do. Don't claim the layout is verified.

### 7. Report

Keep it short:
- files added and changed, one line each
- the nav grouping you chose
- what you verified and how (with screenshots, if you took any), and what you could not verify
- follow-ups: views that still use one-off styles, and anything you noticed but left alone

## Judgment calls

- **Restraint.** Professional SaaS UIs are quiet: neutral surfaces, one accent color, thin borders instead of heavy shadows, generous but consistent whitespace. If you're tempted to add a gradient, a glow or a second accent color, don't.
- **Density.** Match the app's purpose. Data-heavy dashboards want compact tables (rows ~40px). Avoid inflating padding until less data fits on screen.
- **Existing design system wins.** If the project documents a palette or design rules, the tokens map onto it. Don't replace it.
- **Don't break deep links.** Routes, query params and the URLs people have bookmarked stay the same.
