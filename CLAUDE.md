# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Factory Inventory Management System Demo with GitHub integration - Full-stack application with Vue 3 frontend, Python FastAPI backend, and in-memory mock data (no database).

> ⚠️ **This repository and any fork you create are PUBLIC.** Do not commit credentials, internal hostnames, or private registry URLs. `client/.npmrc` pins the public npm registry and `client/package-lock.json` is gitignored to prevent locally-configured registries from leaking into commits — leave both in place.

## Progress log
`milestone.md` records what was done at each course step. Read it at the start of a session. After finishing a step, append a dated section saying what changed (files, endpoints, decisions, test results) and anything left to do.

## Critical Tool Usage Rules

### Subagents
Use the Task tool with these specialized subagents for appropriate tasks:

- **vue-expert**: Use for Vue 3 frontend features, UI components, styling, and client-side functionality
  - Examples: Creating components, fixing reactivity issues, performance optimization, complex state management
  - **MANDATORY RULE: ANY time you need to create or significantly modify a .vue file, you MUST delegate to vue-expert**
- **code-reviewer**: Use after writing significant code to review quality and best practices
- **Explore**: Use for understanding codebase structure, searching for patterns, or answering questions about how components work
- **general-purpose**: Use for complex multi-step tasks or when other agents don't fit

### Skills
- **backend-api-test** skill: Use when writing or modifying tests in `tests/backend` directory with pytest and FastAPI TestClient

### MCP Tools
- **ALWAYS use GitHub MCP tools** (`mcp__github__*`) for ALL GitHub operations
  - Exception: Local branches only - use `git checkout -b` instead of `mcp__github__create_branch`
- **ALWAYS use Playwright MCP tools** (`mcp__playwright__*`) for browser testing
  - Test against: `http://localhost:3000` (frontend), `http://localhost:8001` (API)

## Stack
- **Frontend**: Vue 3 + Composition API + Vite (port 3000)
- **Backend**: Python FastAPI (port 8001)
- **Data**: JSON files in `server/data/` loaded via `server/mock_data.py`

## Commands

```bash
# Start both servers (installs deps on first run; writes PIDs + logs to /tmp/inventory-*)
./scripts/start.sh
./scripts/stop.sh            # kills via PID files, then anything on ports 8001/3000; deletes the logs

# Backend alone
cd server && uv sync && uv run python main.py     # http://localhost:8001, docs at /docs

# Frontend alone
cd client && npm install && npm run dev           # http://localhost:3000
cd client && npm run build                        # output: client/dist/

# Backend tests (run from tests/; pytest and httpx are dev deps of the server project)
cd tests && uv run --project ../server pytest
cd tests && uv run --project ../server pytest backend/test_inventory.py::TestInventoryEndpoints::<test_name>
```

`tests/` has no `pyproject.toml`, so a bare `uv run pytest` there does not use the server's environment. Always pass `--project ../server`. There is no linter config and no frontend test suite.

## Key Patterns

**Filter System**: 4 filters (Time Period, Warehouse, Category, Order Status) apply to all data via query params
**Data Flow**: Vue filters → `client/src/api.js` → FastAPI → In-memory filtering → Pydantic validation → Computed properties
**Reactivity**: Raw data in refs (`allOrders`, `inventoryItems`), derived data in computed properties
**Shared state**: `useFilters`, `useI18n` and `useAuth` hold module-level refs, so every component that calls them shares one instance. `FilterBar` (in `App.vue`) writes the filters; views read them via `getCurrentFilters()` and refetch.
**Filter semantics** (`server/main.py`): `'all'` or a missing param means no filter. `month` is either `YYYY-MM` (substring match on `order_date`) or a quarter key like `Q3-2025`, mapped through `QUARTER_MAP`, which only covers 2025.
**i18n + currency**: `useI18n` loads `client/src/locales/{en,ja}.js` and saves the choice in localStorage (`app-locale`). Switching to `ja` also switches currency to JPY. `utils/currency.js` converts at a fixed 150 USD→JPY, and all backend amounts are USD.
**Data lifetime**: `mock_data.py` loads the JSON files once at import. Anything changed in memory is lost on restart. `server/generate_data.py` regenerates the JSON.

## API Endpoints
- `GET /api/inventory` - Filters: warehouse, category
- `GET /api/orders` - Filters: warehouse, category, status, month
- `GET /api/dashboard/summary` - All filters
- `GET /api/demand`, `/api/backlog` - No filters
- `GET /api/spending/*` - Summary, monthly, categories, transactions
- `GET /api/inventory/{id}`, `/api/orders/{id}` - 404 if not found
- `GET /api/reports/quarterly`, `/api/reports/monthly-trends` - called directly from `Reports.vue` with hardcoded URLs, not through `api.js`
- `/api/backlog` adds a computed `has_purchase_order` flag by checking `purchase_orders.json`
- `dashboard/summary`'s `total_backlog_items` ignores all filters

**Not implemented on the backend**: `api.js` defines `getTasks`/`createTask`/`deleteTask`/`toggleTask` (`/api/tasks`) and `createPurchaseOrder`/`getPurchaseOrderByBacklogItem` (`/api/purchase-orders`), but `main.py` has no such routes. Calls to them return 404.

## Common Issues
1. Use unique keys in v-for (not `index`) - use `sku`, `month`, etc.
2. Validate dates before `.getMonth()` calls
3. Update Pydantic models when changing JSON data structure
4. Inventory filters don't support month (no time dimension)
5. Revenue goals: $800K/month single, $9.6M YTD all months

## File Locations
- Views: `client/src/views/*.vue`
- API Client: `client/src/api.js`
- Backend: `server/main.py`, `server/mock_data.py`
- Data: `server/data/*.json`
- Styles: `client/src/App.vue`

## Design System
- Colors: Slate/gray (#0f172a, #64748b, #e2e8f0)
- Status: green/blue/yellow/red
- Charts: Custom SVG, CSS Grid for layouts
- No emojis in UI
