# Milestones

What was done at each step of the course, newest last.

## Step 1: Install and run the app (2026-12-10)
- Installed backend dependencies (`uv sync` in `server/`) and frontend dependencies (`npm install` in `client/`).
- Started both servers with `./scripts/start.sh`: frontend http://localhost:3000, backend http://localhost:8001 (API docs at `/docs`). Stop them with `./scripts/stop.sh`.

## Step 2: `/init` and CLAUDE.md (2026-12-10)
- The root `CLAUDE.md` already existed, so it was improved rather than replaced:
  - Added a Commands section and the correct test command: `cd tests && uv run --project ../server pytest`. A bare `uv run pytest` in `tests/` doesn't use the server's environment.
  - Added architecture notes: shared filter state, month/quarter filter rules, i18n and currency, in-memory data.
  - Listed the missing endpoints and the frontend calls that have no backend route.
- Found but not fixed yet:
  - `server/CLAUDE.md` and `tests/README.md` give the broken test command.
  - `tests/README.md` lists a `test_orders.py` that doesn't exist.
  - `.claude/hooks/README.md` refers to config files that aren't in the repo.

## Step 3: Architecture page (2026-12-10)
- Created `docs/architecture.html`, a single self-contained page with:
  - a system diagram (Vue → `api.js` → FastAPI → JSON data)
  - the tech stack
  - the data flow for a filter change, in 6 steps
  - a view → endpoint table
  - known gaps: `/api/tasks` and `/api/purchase-orders` are called by the frontend but not implemented, and `Backlog.vue` has no route.

## Step 4: Restocking tab, using plan mode (2026-12-10)
Plan file: `~/.claude/plans/recursive-spinning-iverson.md`.

Decisions taken with AskUserQuestion:
- Prices and lead times are added to the demand forecast data.
- Recommendations fill the budget in priority order.
- Submitted orders are saved to a JSON file.
- An order's lead time is its slowest item's.

**Backend (done):**
- `server/data/demand_forecasts.json`: added `unit_cost` and `lead_time_days` to all 9 items. `PSU-501` reuses its inventory price of 18.99.
- `server/mock_data.py`: loads the new `server/data/submitted_orders.json` (starts as `[]`) and adds `save_json_file()`.
- `server/main.py`:
  - `GET /api/restock/recommendations?budget=`: quantity = forecasted − current demand; `increasing` items first, then largest gap; whole lines only, skipping any line that no longer fits.
  - `POST /api/restock-orders`: prices come from the server. Returns 400 for an empty order, unknown SKU, quantity ≤ 0, duplicate SKU, or a total over budget. Lead time is the slowest item's. The order is saved to the JSON file.
  - `GET /api/restock-orders`: newest first.
- `tests/backend/test_restock.py`: 22 new tests, which write to a temp file so the repo's data is never touched. Full suite: 62 passed.

**Frontend (done):**
- `client/src/api.js`: 3 new calls.
- `client/src/locales/`: en/ja translations.
- `client/src/views/Restocking.vue` (new, built by a subagent following vue-expert's rules):
  - budget slider and a matching number input; recommendations refresh 250 ms after the last change
  - 5 summary cards and the recommendations table
  - Place Order button, with a success banner linking to Orders
- `main.js` and `App.vue`: `/restocking` route and nav link, after Demand Forecast.
- `Orders.vue`: "Submitted Orders" card above "All Orders" showing lead time and expected delivery. It isn't affected by filters. `formatDate` now shows "—" for invalid dates.
- Review fix: Place Order is disabled while the item list is refreshing, and sends the budget the items were calculated for. Before this, lowering the slider and clicking right away got a "total exceeds budget" error.

**Checked:**
- `npm run build` passes and all 62 backend tests pass.
- The endpoints were tested with curl. The subagent's test order was removed (file reset to `[]`, backend restarted).
- Not yet checked in a browser: Playwright MCP wasn't loaded in this session. To do after restarting Claude Code from `claude-training/`:
  - move the slider
  - place an order and check it shows on Orders
  - switch to 日本語 and check prices show in ¥
  - reset `server/data/submitted_orders.json` to `[]` afterwards

## Step 5: `vue-saas-redesign` skill (2026-12-10)
Built with the skill-creator workflow. Choices made with AskUserQuestion: works on any Vue 3 app (this repo is the test bed); covers the layout shell and design tokens, not a restyle of every view; sidebar collapses to icons, becomes a drawer on mobile, has grouped sections and inline SVG icons; stored in the project's `.claude/skills/`.

Files in `.claude/skills/vue-saas-redesign/`:
- `SKILL.md`: 7 steps: survey the app → plan the nav (one `navGroups` array) → add tokens → build the shell → fix what the move broke → check in a browser at 3 widths → report. Project rules (CLAUDE.md, the vue-expert rule) take priority over the skill.
- `assets/tokens.css`: CSS variables for color, a 4px spacing scale, type, radius, shadow, layout, z-index and motion.
- `references/design-tokens.md`: how to map the existing brand onto the tokens, specs for each shared surface, and a polish checklist.
- `references/shell-pattern.md`: code for App.vue, AppSidebar and AppTopbar (collapse saved in localStorage, mobile drawer, `router-link custom` for active links), plus a list of things that commonly break.
- `references/icons.md`: a `NavIcon` component with about 20 icons drawn for this skill, and a table for choosing them.

Not done:
- Tests: skipped at the user's request. The skill hasn't been run on an app yet.
- The skill hasn't been applied to `client/` yet.
- Optional: improve the skill's description so it triggers more reliably.

## Step 6: SaaS redesign with the skill (2026-12-10)
Branch `redesign-saas-ui`, made from `new_features` after committing Steps 4–5 (`d26d3c0`, `8a617d0`). `new_features` is pushed to the fork. The PR into `main` was dropped for now: the GitHub MCP token reaches GitHub, but creating a PR fails with "Resource not accessible by personal access token". The token probably only has read access to public repos. It is stored in the macOS Keychain (`github-mcp`) and loaded by `~/.zshrc`.

Choices made with AskUserQuestion: use `vue-saas-redesign` (there's no `frontend-design` skill); nav groups Operations (Overview, Inventory, Orders) / Planning (Demand Forecast, Restocking) / Finance (Finance, Reports); shared styles plus a pass through each view.

Done by `vue-expert`, committed in `e2bcad1` together with the responsive sidebar below:
- New `AppSidebar.vue`, `AppTopbar.vue`, `NavIcon.vue` and `styles/tokens.css`. `App.vue` is now a grid layout and keeps every task handler, modal and listener.
- Global page-header, card, KPI, table, badge, `.btn` and `.form-control` styles use the tokens. The views' scoped copies of `.card`, `.stat-card` and `.badge` were removed.
- 9 new i18n keys in en/ja, including `nav.reports` (it was hardcoded before).
- Only CSS changed in the views (I checked the diff: no script, template or emit changes).
- Checked in Playwright on all 7 pages, expanded and collapsed, at phone width and in Japanese. Fixed 3 pages that scrolled sideways at 390px. `npm run build` passes.

Left as is: chart colors on Dashboard and Spending; Demand trend cards; the popup dialog components. Existing bugs noticed but not fixed: `++50.0%` on Demand, the missing `PurchaseOrderModal` on Dashboard, hardcoded English in FilterBar and Reports.

Fixed in the skill in Step 7 (from the first run): an Options API + i18n example; a list of the i18n keys the shell needs; the collapsed divider is hidden because `visibility: hidden` also hides its background; the closed drawer can still be focused (needs `inert` or `visibility` and a close button); a step to check for sideways scroll per page, including charts; sticky elements must use `--z-sticky`; remove view styles that re-declare shared class names; a `--color-warning-text` token; KPI grid `minmax(180px,1fr)`.

Responsive sidebar (2026-12-10, committed in `e2bcad1`): at 1280px and up the sidebar is unchanged (manual collapse saved in `sidebar-collapsed`). Below 1280px, phones included, it is always a 64px icon rail with tooltips; the hamburger, drawer, `mobileOpen` and the `nav.openMenu`/`nav.closeMenu` keys were removed. The rail's toggle opens the full 240px sidebar as an overlay (backdrop `--z-overlay`, panel `--z-drawer`, content doesn't move) that closes on navigation, backdrop click, Esc (focus back on the toggle) and widening to 1280px or more; it isn't saved and doesn't change the desktop preference. One `matchMedia('(max-width: 1279px)')` drives it; the 1279px value is repeated in `App.vue` and `AppSidebar.vue` (comment in `tokens.css`). Also fixed Dashboard's two-column grids (`minmax(0,1fr)`), which made Overview scroll 186px sideways at 768px. Verified with Playwright at 1440/1279/1024/768/390, a resize with the overlay open, and Japanese at 390: no sideways scroll on any route at 390, 768 and 1279 (1024 not swept), no new console errors, build passes. Left to do: focus isn't trapped in the overlay; the two detail modals still use `repeat(2, 1fr)`; Reports and the FilterBar tooltip stay English in Japanese; currency formatting differs between pages.

## Step 7: Follow-ups, no PR (2026-12-10)
The user asked to do every open task except the PR.

- **Commits on `redesign-saas-ui`**: `e2bcad1` redesign and responsive sidebar; `d1dc669` skill update; `669975d` orders tests and docs. `submitted_orders.json` was left out (see below). Nothing pushed.
- **`vue-saas-redesign` skill**: added a "Pick a responsive mode" choice, A (drawer on phones) or B (icon rail below 1280px with an overlay), with the code from this app for B. Also added an Options API root example, the i18n keys checklist, the `font-size: 0` divider, a drawer hidden from the Tab order with a close button, per-route `scrollWidth - innerWidth` checks at 390/768/1024, sticky `--z-sticky`, static filter bar on phones, top-bar labels hidden on phones, `minmax(0,1fr)` and `min(Npx,100%)`, a grep for scoped copies of shared classes, `--color-warning-text`, KPI `minmax(180px,1fr)`, choosing `--content-max-width`, and where to put the `@import`.
- **Tests and docs**: `tests/README.md` listed a `test_orders.py` that didn't exist. Added it with 16 tests (filters, month and quarter, 404, item structure, statuses, dates, totals). Full suite: 78 passed. `tests/README.md`, `server/CLAUDE.md` and the `backend-api-test` skill now use `uv run --project ../server pytest`; the skill's category list now matches the data (Actuators and Controllers instead of Connectors and Mechanical Components). Noticed: `?month=Q1-2026` (a quarter not in `QUARTER_MAP`) returns every order unfiltered.
- **Restocking browser check (Playwright)**: budget slider and input match the API (500 gives $379.98, 5 items, 21 days; 20000 gives $4,034.98, 8 items); placing an order shows the banner and the order on Orders with the right lead time and delivery date; a budget of 0 shows an empty state and disables Place Order; Japanese shows ¥ at ×150 with no raw keys; no new console errors. `submitted_orders.json` was reset to `[]` (this also removed the old RST-2026-0001 test order) and the servers were restarted.
- **Bugs found**: the Restocking table's Item column collapsed at 390px and 1024px (`table-layout: fixed` with 740px of fixed columns); Place Order stayed enabled after a submit, so a second click made a duplicate; a negative budget stayed visible in the input. Fixed by `vue-expert` in `Restocking.vue`: the table has `min-width: 900px` and scrolls inside its wrapper (Item column at least 160px, no page sideways scroll at 1440/1024/390); Place Order stays disabled after a submit until the budget changes; a negative budget is clamped to 0 in the input. Checked in Playwright with one order placed, then the orders file reset to `[]` and the servers restarted; build passes. Typing "-50" key by key leaves the input empty (budget 0) instead of showing 0.
- **Still open**: the PR (token needs write access); Orders "All Orders" totals use `toLocaleString()` without conversion, so Japanese shows the USD number with ¥ (already on `main`); some product names, Reports and the FilterBar tooltip stay English in Japanese; focus isn't trapped in the sidebar overlay; the two detail modals still use `repeat(2, 1fr)`; `++50.0%` on Demand; missing `PurchaseOrderModal` on Dashboard.

## Notes
- Claude Code was started from the parent folder, so this repo's `.claude/` agents, commands and skills and its `.mcp.json` weren't loaded. Start Claude Code from `claude-training/` from now on.
