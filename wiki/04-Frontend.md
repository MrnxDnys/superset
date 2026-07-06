<!--
Licensed to the Apache Software Foundation (ASF) under one
or more contributor license agreements.  See the NOTICE file
distributed with this work for additional information
regarding copyright ownership.  The ASF licenses this file
to you under the Apache License, Version 2.0 (the
"License"); you may not use this file except in compliance
with the License.  You may obtain a copy of the License at

  http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing,
software distributed under the License is distributed on an
"AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
KIND, either express or implied.  See the License for the
specific language governing permissions and limitations
under the License.
-->

# 04 — Frontend Architecture

The frontend lives in [`superset-frontend/`](../superset-frontend). It is a
**React + TypeScript single-page app** with **Redux** for global state, bundled
by **Webpack**, and styled with **Ant Design** (accessed through
`@superset-ui/core`, not imported directly).

## Layout

```
superset-frontend/
├── src/            # The main SPA application code
├── packages/       # Shared, publishable libraries (@superset-ui/*)
├── plugins/        # Chart/visualization plugins (@superset-ui/plugin-chart-*)
├── spec/           # Jest test helpers and shared specs
├── cypress-base/   # Cypress E2E tests (deprecated, migrating to Playwright)
├── playwright/     # Playwright E2E tests (preferred)
├── webpack.config.js
└── package.json    # Scripts: dev, build, test, lint, ...
```

## `src/` — the application

Key directories under [`superset-frontend/src/`](../superset-frontend/src):

| Directory | Purpose |
| --- | --- |
| `views/` | App shell: `App.tsx`, routing (`routes.tsx`, `routePaths.ts`), Redux `store.ts`, top-level context providers, menu |
| `pages/` | Route-level page components |
| `components/` | Reusable UI components (Chart, Datasource, DatabaseSelector, DynamicPlugins, ...) |
| `explore/` | The chart builder — control panels, controls, reducers, actions |
| `dashboard/` | Dashboard view/editor — layout, filters, reducers, containers |
| `SqlLab/` | The SQL Lab IDE |
| `features/` | Feature-scoped modules (CRUD list views, etc.) |
| `dataMask/` | Cross-filter / filter state management |
| `filters/` | Native dashboard filters |
| `visualizations/` | Built-in visualization glue and time-series/table wiring |
| `core/` | App-level core utilities (commands, menus, navigation, extensions) |
| `middleware/`, `hooks/`, `utils/`, `theme/` | Cross-cutting concerns |
| `embedded/` | Embedded-dashboard entrypoint |
| `preamble.ts`, `public-path.ts`, `setup/` | Bootstrapping the bundle |

### App shell & routing

- `src/views/App.tsx` mounts the app; `src/views/routes.tsx` and
  `routePaths.ts` define the client-side routes.
- `src/views/store.ts` configures the Redux store; `RootContextProviders.tsx`
  wraps the tree in theme/query/router providers.

### State management

- **Redux** for global/shared state (explore form data, dashboard layout &
  filters, SQL Lab state). Reducers/actions live inside each feature dir
  (`explore/reducers`, `dashboard/reducers`, ...).
- **React hooks / local state** for component-local concerns.
- `dataMask/` coordinates cross-filtering between charts and native filters.

## `packages/` — shared libraries

Published under the `@superset-ui/*` scope; the most important is
**[`superset-ui-core`](../superset-frontend/packages/superset-ui-core)**, the
foundational library used everywhere:

- `components/` — the shared component library (wraps Ant Design). **Import UI
  from here, not from `antd` directly.**
- `chart/`, `chart-composition/` — the chart framework (`ChartClient`,
  `SuperChart`, metadata, query building).
- `query/` — query context / form-data ↔ query-object translation.
- `connection/` — the `SupersetClient` HTTP layer.
- `dynamic-plugins/` — runtime plugin registration.
- `color/`, `number-format/`, `time-format/`, `currency-format/`,
  `validator/`, `translation` — formatting and i18n primitives.

Other packages: `superset-ui-chart-controls` (control-panel building blocks),
`superset-ui-switchboard` (iframe messaging for embedding), `superset-core`, and
`generator-superset` (a Yeoman generator for scaffolding plugins).

## `plugins/` — visualizations

Each chart type is a self-contained plugin package. See
[Charts & Visualization Plugins](06-Charts-and-Plugins.md) for how they are
structured and registered. Modern charts largely live in
`plugin-chart-echarts` and `preset-chart-deckgl`; `legacy-*` packages are older
NVD3/D3-era charts being phased out.

## Build & scripts

Common `package.json` scripts (run from `superset-frontend/`):

| Command | Purpose |
| --- | --- |
| `npm run dev` | Webpack dev server (proxies API to the Flask backend; port 9000) |
| `npm run build` | Production bundle |
| `npm run test` | Jest unit/component tests |
| `npm run lint` | ESLint |
| `npm run playwright:test` | Playwright E2E tests |

The dev server proxies API calls to the backend — see
[Development Setup](12-Development-Setup.md).

## Coding conventions (frontend)

From [`CLAUDE.md`](../CLAUDE.md) / [`.cursor/rules/dev-standard.mdc`](../.cursor/rules/dev-standard.mdc):

- **No `any` types**; **no new `.js` files** — use `.ts`/`.tsx`.
- Import UI from **`@superset-ui/core`** (Ant Design wrappers), prefer **antd
  theming tokens**, avoid custom CSS.
- Functional components with hooks.
- Testing: **Jest + React Testing Library** (Enzyme fully removed); prefer
  `test()` over nested `describe()`. E2E: **Playwright** (Cypress deprecated).
- Test helpers: `spec/helpers/testing-library.tsx` provides a custom `render()`
  with Redux/Router/Theme providers.
