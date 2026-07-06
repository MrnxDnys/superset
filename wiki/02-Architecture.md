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

# 02 — Architecture

This page gives a high-level view of how the pieces fit together and what happens
during a typical request.

## System overview

```
                          ┌─────────────────────────────────────────┐
                          │            Browser (SPA)                 │
                          │  React + Redux  (superset-frontend/src)  │
                          └───────────────┬──────────────────────────┘
                                          │  HTTPS / REST + JSON
                                          ▼
┌───────────────────────────────────────────────────────────────────────────┐
│                         Flask app  (superset/)                              │
│                                                                             │
│   Views / REST API  ──►  Commands  ──►  DAOs  ──►  SQLAlchemy Models        │
│   (superset/*/api.py)    (business    (data       (superset/models/*)       │
│                           logic)       access)                              │
│                                                                             │
│   Security Manager (Flask-AppBuilder RBAC)                                  │
│   db_engine_specs (per-DB SQL dialects)                                     │
└───────┬───────────────────────────┬───────────────────────┬────────────────┘
        │                           │                        │
        ▼                           ▼                        ▼
┌───────────────┐        ┌──────────────────┐      ┌────────────────────┐
│ Metadata DB   │        │  Cache backends  │      │  Celery workers     │
│ (Postgres/... │        │  (Redis/Memcache)│      │  (async queries,    │
│  via SQLAlchemy)        │  data/results    │      │   alerts, reports,  │
└───────────────┘        └──────────────────┘      │   thumbnails)       │
                                                    └─────────┬──────────┘
        ┌────────────────────────────────────────────────────┘
        ▼
┌──────────────────────────────────────────────────────────┐
│   Analytical databases (user-registered data sources)     │
│   accessed via SQLAlchemy + DBAPI, abstracted by          │
│   superset/db_engine_specs/*                              │
└──────────────────────────────────────────────────────────┘
```

Supporting services:

- **`superset-websocket/`** — a Node.js server that pushes async query
  completion events to the browser (used with the Global Async Queries feature).
- **`superset-embedded-sdk/`** — client SDK for embedding dashboards in external
  apps via guest tokens.

## The layered backend

Superset's backend follows a consistent layering. Understanding it makes almost
every feature easy to navigate:

1. **View / REST API layer** (`superset/**/api.py`, `superset/views/`) —
   HTTP routing, request/response marshalling, authorization decorators,
   OpenAPI docs. Built on Flask-AppBuilder `ModelRestApi` / `BaseApi`.
2. **Schema layer** (`superset/**/schemas.py`) — Marshmallow schemas validate
   input and shape output; they also drive the OpenAPI spec.
3. **Command layer** (`superset/commands/`) — encapsulates a single business
   operation (create chart, refresh dataset, execute report, ...). Commands
   `validate()` then `run()`, and are the transactional unit.
4. **DAO layer** (`superset/daos/`) — data-access objects wrapping SQLAlchemy
   queries with shared base-filter/ownership logic.
5. **Model layer** (`superset/models/`) — SQLAlchemy ORM models = the metadata
   schema.

Read more in [Backend Architecture](03-Backend.md).

## Request lifecycle (example: rendering a chart's data)

1. The SPA calls `POST /api/v1/chart/data` with a **query context** describing the
   dataset, metrics, filters, and viz post-processing.
2. Flask-AppBuilder routes to `ChartDataRestApi`; auth decorators
   (`@protect()`) and the **Security Manager** verify the user may access the
   underlying datasource.
3. A **Command** builds the query, delegating SQL generation to the dataset model
   and the appropriate **`db_engine_specs`** entry for the target database's
   dialect.
4. Results may be served from the **data cache**, or executed against the
   analytical database (synchronously, or asynchronously via **Celery** for the
   Global Async Queries feature).
5. Post-processing (pivoting, rolling windows, etc.) is applied, then the shaped
   payload is returned as JSON and rendered by the chart plugin in the browser.

## Configuration & bootstrapping

- Everything configurable lives in [`superset/config.py`](../superset/config.py)
  (feature flags, cache configs, Celery config, security options, ...). Operators
  override it via a `superset_config.py` on the `PYTHONPATH` or the
  `SUPERSET_CONFIG_PATH` env var.
- The Flask app is constructed by `create_app()` in
  [`superset/app.py`](../superset/app.py), which delegates to
  `SupersetAppInitializer` in
  [`superset/initialization/__init__.py`](../superset/initialization/__init__.py)
  — this wires up blueprints, the security manager, Celery, caching, event
  logging, and registers all the REST APIs and views.

See [Development Setup](12-Development-Setup.md) and [Deployment](14-Deployment.md)
for how these run in practice.
