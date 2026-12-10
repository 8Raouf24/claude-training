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

## Notes
- Claude Code was started from the parent folder, so this repo's `.claude/` agents, commands and skills and its `.mcp.json` weren't loaded. Start Claude Code from `claude-training/` from now on.
