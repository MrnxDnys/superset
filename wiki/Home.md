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

# Apache Superset — Codebase Wiki

A developer-oriented wiki for the Apache Superset codebase. It explains how the
project is organized, how the major subsystems fit together, and where to look
when working on a given area.

> Superset is a modern, enterprise-ready business intelligence web application.
> The backend is **Flask/Python** (built on Flask-AppBuilder + SQLAlchemy) and
> the frontend is a **React/TypeScript** single-page app. See the top-level
> [`README.md`](../README.md) and [`AGENTS.md`](../AGENTS.md) for the canonical
> project intro and contributor conventions.

## Start here

- New to the codebase? Read [Project Overview](01-Overview.md) then
  [Architecture](02-Architecture.md).
- Working on Python? See [Backend Architecture](03-Backend.md),
  [Data Model](05-Data-Model.md) and [REST API](11-REST-API.md).
- Working on the UI? See [Frontend Architecture](04-Frontend.md) and
  [Charts & Visualization Plugins](06-Charts-and-Plugins.md).
- Setting up locally? See [Development Setup](12-Development-Setup.md) and
  [Testing](13-Testing.md).

## Table of contents

| Page | What it covers |
| --- | --- |
| [01 — Project Overview](01-Overview.md) | What Superset is, core concepts, glossary |
| [02 — Architecture](02-Architecture.md) | High-level system diagram and request lifecycle |
| [03 — Backend Architecture](03-Backend.md) | Flask app, layered design (API → Command → DAO → Model) |
| [04 — Frontend Architecture](04-Frontend.md) | React SPA, Redux, packages, build |
| [05 — Data Model](05-Data-Model.md) | Databases, datasets, charts, dashboards, ownership |
| [06 — Charts & Visualization Plugins](06-Charts-and-Plugins.md) | Plugin system, chart registration |
| [07 — SQL Lab & Query Execution](07-SQL-Lab.md) | SQL IDE, query lifecycle, results backend |
| [08 — Database Connectors](08-Database-Connectors.md) | `db_engine_specs`, adding a new database |
| [09 — Security & Access Control](09-Security.md) | RBAC, roles, permissions, guest tokens |
| [10 — Async, Caching & Tasks](10-Async-Caching-Tasks.md) | Celery, caches, alerts & reports, thumbnails |
| [11 — REST API](11-REST-API.md) | API conventions, OpenAPI, auth |
| [12 — Development Setup](12-Development-Setup.md) | Running Superset locally |
| [13 — Testing](13-Testing.md) | Python, Jest, Playwright/Cypress strategy |
| [14 — Deployment](14-Deployment.md) | Docker, Helm, configuration |
| [15 — Directory Guide](15-Directory-Guide.md) | Annotated map of the repo |

## Conventions used in this wiki

- File and directory references are relative to the repository root (e.g.
  [`superset/config.py`](../superset/config.py)).
- Where a subsystem has authoritative in-repo docs (e.g.
  [`SECURITY.md`](../SECURITY.md), [`docs/`](../docs)), this wiki links to them
  rather than duplicating them.

> This wiki was generated from a snapshot of the codebase. Directory layouts and
> file names can drift; when in doubt, trust the source tree and the linked
> canonical docs.
