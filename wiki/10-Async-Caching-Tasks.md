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

# 10 — Async, Caching & Background Tasks

Superset uses **Celery** for background/async work and **Flask-Caching** for
several distinct caches. These are optional for a bare dev setup but essential for
production features (alerts & reports, thumbnails, async queries, cache warmup).

## Celery

- Celery app: [`superset/tasks/celery_app.py`](../superset/tasks/celery_app.py).
- Configuration: `CeleryConfig` / `CELERY_CONFIG` in
  [`superset/config.py`](../superset/config.py) — broker URL, result backend,
  task routes, and the **beat schedule** for periodic jobs.
- Task modules in [`superset/tasks/`](../superset/tasks):
  - `async_queries.py` — run chart/SQL Lab queries asynchronously (Global Async
    Queries).
  - `cache.py` — dashboard/chart **cache warmup**.
  - `thumbnails.py` — render chart/dashboard **thumbnails** (Selenium/Playwright
    screenshots).
  - `scheduler.py` — schedules alerts & reports via Celery beat.
  - `slack.py`, `context.py`, `locks.py`, `registry.py`, `cron_util.py`,
    `manager.py` — supporting utilities.

Run workers with `celery --app=superset.tasks.celery_app:app worker` and beat with
`celery ... beat` (the Makefile has `report-celery-worker` / `report-celery-beat`
helpers).

## Caches

Superset defines several **independent** caches, each configurable via
[`superset/config.py`](../superset/config.py). All use Flask-Caching backends
(Redis, Memcached, filesystem, etc.); defaults are `NullCache` (disabled).

| Config key | Caches |
| --- | --- |
| `CACHE_CONFIG` | General app/metadata cache |
| `DATA_CACHE_CONFIG` | Chart query **results** (the analytics data cache) |
| `FILTER_STATE_CACHE_CONFIG` | Dashboard native-filter state |
| `EXPLORE_FORM_DATA_CACHE_CONFIG` | Explore form-data (short-lived) |
| `THUMBNAIL_CACHE_CONFIG` | Rendered thumbnails |
| `RESULTS_BACKEND` | SQL Lab async query results (see [SQL Lab](07-SQL-Lab.md)) |

Cache key logic and invalidation live in
[`superset/cachekeys/`](../superset/cachekeys) and model-level cache helpers.
Cache middleware for extensions is in
[`superset/extensions/cache_middleware.py`](../superset/extensions/cache_middleware.py).

## Global Async Queries (GAQ) & websockets

For fully async chart data, results are computed in Celery and delivery is pushed
to the browser via the Node.js **websocket server**
([`superset-websocket/`](../superset-websocket)). Events flow:

```
API request ──► Celery task computes result ──► result cached
                                              └► event published ──► superset-websocket ──► browser
```

Gated by feature flags (e.g. `GLOBAL_ASYNC_QUERIES`) and requires a results
backend + broker.

## Alerts & Reports

- Code: [`superset/reports/`](../superset/reports) (models, API, notifications)
  and [`superset/commands/report/`](../superset/commands/report).
- A scheduled report renders a chart/dashboard (via thumbnails/screenshots) and
  delivers it through **notifications** (`superset/reports/notifications/` —
  email, Slack, etc.).
- **Alerts** run a SQL query on a schedule and notify when a condition is met.
- Scheduling is driven by Celery beat (`superset/tasks/scheduler.py`); enable via
  the `ALERT_REPORTS` feature flag and related config.

## Distributed locks

[`superset/distributed_lock/`](../superset/distributed_lock) and
`superset/tasks/locks.py` provide locking primitives so periodic tasks (cache
warmup, scheduler) don't double-run across workers.

## Feature flags

Many async/caching features are gated by **feature flags**
(`DEFAULT_FEATURE_FLAGS` in [`superset/config.py`](../superset/config.py),
overridable via `FEATURE_FLAGS`). Examples: `ALERT_REPORTS`,
`GLOBAL_ASYNC_QUERIES`, `THUMBNAILS`. `GET_FEATURE_FLAGS_FUNC` allows dynamic /
progressive rollouts.
