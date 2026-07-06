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

# 01 — Project Overview

## What is Superset?

Apache Superset is an open-source, enterprise-ready **business intelligence (BI)
and data exploration** platform. It lets users connect to SQL databases, explore
data, build interactive charts, and assemble them into dashboards — all through a
web UI, with no code required for most workflows.

It ships two major surfaces:

- **Explore / Dashboards** — a no-code chart builder and dashboard composer for
  analysts and business users.
- **SQL Lab** — a web-based SQL IDE for writing and running ad-hoc queries.

## Technology stack

| Layer | Technology |
| --- | --- |
| Backend web framework | Flask + [Flask-AppBuilder](https://flask-appbuilder.readthedocs.io) (auth, RBAC, CRUD scaffolding) |
| ORM / metadata DB | SQLAlchemy (metadata stored in Postgres/MySQL/SQLite) |
| Query engine access | SQLAlchemy + DBAPI drivers, abstracted by `db_engine_specs` |
| Async / background jobs | Celery (+ Redis/RabbitMQ broker) |
| Caching | Flask-Caching (Redis, Memcached, filesystem, etc.) |
| Frontend | React + TypeScript, Redux, Ant Design (via `@superset-ui/core`) |
| Charts | ECharts, deck.gl, and a pluggable visualization framework |
| Build | Webpack (frontend), setuptools/pip (backend) |
| Packaging | Docker, Helm chart |

## Core concepts / glossary

- **Database (connection)** — a registered connection to an external SQL data
  source. Modeled by `Database` in [`superset/models/core.py`](../superset/models/core.py).
- **Dataset (a.k.a. datasource / table)** — a logical table or SQL view built on
  top of a database connection, enriched with **columns**, **metrics**,
  calculated columns, and metadata. This is the unit charts are built from.
- **Chart (a.k.a. slice)** — a single visualization. Modeled by `Slice` in
  [`superset/models/slice.py`](../superset/models/slice.py).
- **Dashboard** — a collection of charts arranged on a grid with filters and
  layout. Modeled by `Dashboard` in [`superset/models/dashboard.py`](../superset/models/dashboard.py).
- **Explore** — the chart-authoring experience (pick a dataset + viz type +
  controls → render).
- **SQL Lab** — the SQL IDE; queries run through Celery for long-running work and
  results are stored in a results backend.
- **Metric** — a saved SQL aggregate expression (e.g. `SUM(sales)`) attached to a
  dataset.
- **Feature flag** — a toggle gating optional/experimental behavior; defaults
  live in `DEFAULT_FEATURE_FLAGS` in [`superset/config.py`](../superset/config.py).
- **Role / Permission** — RBAC primitives from Flask-AppBuilder; see
  [Security](09-Security.md).
- **SIP** — *Superset Improvement Proposal*, the design-doc process
  ([`docs/`](../docs) and the project GitHub wiki/issues).

## Repository layout at a glance

```
superset/               # Python backend package (Flask app, models, APIs, commands)
superset-frontend/      # React/TypeScript SPA, UI packages, and chart plugins
superset-core/          # Shared core artifacts
superset-embedded-sdk/  # SDK for embedding dashboards into other apps
superset-websocket/     # Node.js websocket server for async query events
superset-extensions-cli/# CLI for building/managing Superset extensions
docs/                   # Docusaurus documentation site (user/admin/dev docs)
helm/                   # Helm chart for Kubernetes deployment
docker/                 # Docker build + compose assets
tests/                  # Python unit + integration tests
```

See the [Directory Guide](15-Directory-Guide.md) for a fuller annotated map.

## Where to read the canonical docs

- [`README.md`](../README.md) — project intro, feature highlights, quick links.
- [`CONTRIBUTING.md`](../CONTRIBUTING.md) — contributor workflow.
- [`AGENTS.md`](../AGENTS.md) / [`CLAUDE.md`](../CLAUDE.md) — LLM/contributor
  conventions and ongoing refactors.
- [`SECURITY.md`](../SECURITY.md) — authoritative security model.
- [`docs/`](../docs) — the published documentation site (user, admin, developer).
