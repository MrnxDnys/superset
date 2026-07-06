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

# 06 — Charts & Visualization Plugins

Superset renders every chart type through a **pluggable visualization
framework**. Each chart is a self-contained plugin that declares its metadata,
control panel, query building, data transformation, and React component. This
lets new visualizations be added without touching the core.

## Where plugins live

- [`superset-frontend/plugins/`](../superset-frontend/plugins) — chart plugins,
  each an `@superset-ui/plugin-chart-*` (modern) or `legacy-*` (older) package.
- [`superset-frontend/packages/superset-ui-core/src/chart`](../superset-frontend/packages/superset-ui-core/src/chart)
  — the chart framework itself (`SuperChart`, `ChartPlugin`, `ChartMetadata`,
  `ChartClient`, registries).
- [`superset-frontend/packages/superset-ui-chart-controls`](../superset-frontend/packages/superset-ui-chart-controls)
  — reusable control-panel building blocks.

Most modern charts are consolidated in
[`plugin-chart-echarts`](../superset-frontend/plugins/plugin-chart-echarts)
(BigNumber, BoxPlot, Funnel, Gauge, Graph, Heatmap, Histogram, Timeseries, ...)
and [`preset-chart-deckgl`](../superset-frontend/plugins/preset-chart-deckgl)
(geospatial). `legacy-plugin-chart-*` and `legacy-preset-chart-nvd3` are older
D3/NVD3 charts being phased out.

## Anatomy of a chart plugin

Using the Word Cloud plugin as a minimal example
([`plugins/plugin-chart-word-cloud/src`](../superset-frontend/plugins/plugin-chart-word-cloud/src)):

```
src/
├── index.ts          # exports the plugin class + types
├── types.ts          # TypeScript types for props/form data
├── plugin/
│   ├── index.ts        # ChartPlugin subclass: wires metadata + parts together
│   ├── controlPanel.tsx# Explore control-panel definition
│   ├── buildQuery.ts   # form data  ->  QueryContext sent to /chart/data
│   ├── transformProps.ts # raw query results -> React component props
│   └── controls/       # custom controls (optional)
├── chart/            # the React rendering component
└── stories/          # Storybook stories
```

The four moving parts every plugin defines:

1. **`ChartMetadata`** — name, description, tags, thumbnail, supported features.
2. **`controlPanel`** — which Explore controls (metrics, groupby, options) the
   chart exposes, grouped into sections.
3. **`buildQuery`** — translates the Explore form data into a **QueryContext**
   (query object) that the backend `/api/v1/chart/data` endpoint understands.
4. **`transformProps`** — maps the backend's query response into the props your
   React component renders.

The `ChartPlugin` class in `plugin/index.ts` bundles these together:

```ts
new ChartPlugin({
  metadata,        // ChartMetadata
  controlPanel,    // control panel config
  buildQuery,      // form data -> query context
  transformProps,  // query result -> component props
  loadChart: () => import('../chart/WordCloud'),
});
```

## Registration & rendering

- Plugins are **registered** (given a unique key) and then rendered by
  `<SuperChart chartType="..." />` from `@superset-ui/core`. Registration for the
  main app is done in the frontend setup code
  ([`superset-frontend/src/setup`](../superset-frontend/src/setup) /
  `visualizations`), and dynamically via
  [`superset-ui-core/src/dynamic-plugins`](../superset-frontend/packages/superset-ui-core/src/dynamic-plugins)
  for runtime/3rd-party plugins.
- At render time, `SuperChart`:
  1. builds the query (via `buildQuery`),
  2. fetches data through `ChartClient` → `POST /api/v1/chart/data`,
  3. runs `transformProps`, and
  4. renders the chart component.

## The `/chart/data` contract

The backend side of chart data is
[`superset/charts/api.py`](../superset/charts/api.py) (`/api/v1/chart/data`) and
the query context handling in [`superset/common/`](../superset/common). The
frontend's `buildQuery` output and the backend's query context / post-processing
must agree — this is the seam between frontend and backend for analytics.

Post-processing operators (pivot, rolling, resample, cumulative, ...) are applied
server-side; the shaped result is returned per-query and handed to
`transformProps`.

## Adding a new chart plugin (high level)

1. Scaffold a package (see `generator-superset` in
   [`packages/generator-superset`](../superset-frontend/packages/generator-superset)),
   or copy an existing small plugin.
2. Implement `metadata`, `controlPanel`, `buildQuery`, `transformProps`, and the
   React component.
3. Register the plugin in the app's visualization setup.
4. Add Jest tests and a Storybook story.

Follow the [frontend conventions](04-Frontend.md): TypeScript only, UI from
`@superset-ui/core`, no `any`.
