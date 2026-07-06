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

# 15 — Directory Guide

An annotated map of the repository to help you find things quickly. Paths are
relative to the repo root.

## Top level

```
superset/                 # Python backend package (Flask app)
superset-frontend/        # React/TypeScript SPA, packages, chart plugins
superset-core/            # Shared core artifacts
superset-embedded-sdk/    # SDK for embedding dashboards in external apps
superset-websocket/       # Node.js websocket server (async query events)
superset-extensions-cli/  # CLI for building Superset extensions
docs/                     # Docusaurus documentation site
helm/                     # Helm chart(s) for Kubernetes
docker/                   # Docker build assets & entrypoints
tests/                    # Python unit + integration tests
requirements/             # Python dependency pins
scripts/                  # Dev/CI/release helper scripts
RELEASING/                # Apache release process docs
ASF/  RESOURCES/  NOTICE  LICENSE.txt   # Apache project governance/legal
```

Key root files:

| File | Purpose |
| --- | --- |
| [`README.md`](../README.md) | Project intro |
| [`CONTRIBUTING.md`](../CONTRIBUTING.md) | Contributor workflow |
| [`AGENTS.md`](../AGENTS.md) / [`CLAUDE.md`](../CLAUDE.md) / `GEMINI.md` / `GPT.md` | LLM/contributor context & conventions |
| [`SECURITY.md`](../SECURITY.md) | Authoritative security model |
| [`UPDATING.md`](../UPDATING.md) | Breaking changes log |
| [`Makefile`](../Makefile) | Dev/ops shortcuts |
| [`setup.py`](../setup.py) / [`pyproject.toml`](../pyproject.toml) | Python packaging & tooling |
| [`.pre-commit-config.yaml`](../.pre-commit-config.yaml) | Pre-commit hooks |
| `docker-compose*.yml`, [`Dockerfile`](../Dockerfile) | Containerized run/build |

## `superset/` — backend

```
app.py                 # create_app() — Flask app factory
config.py              # ALL default configuration (feature flags, caches, celery...)
initialization/        # SupersetAppInitializer — wires everything up
extensions/            # Shared singletons (db, cache, celery, feature flags, ...)
cli/                   # `superset` command-line interface

# Feature modules (each: api.py, schemas.py, filters.py + commands/ + daos/ + models)
charts/  dashboards/  datasets/  databases/  datasource/  explore/
queries/  saved queries  sqllab/  reports/  annotation_layers/  tags/
css_templates/  themes/  embedded/  embedded_dashboard/  row_level_security/
advanced_data_type/  available_domains/  key_value/  temporary_cache/

commands/              # Business-logic command classes (grouped by resource)
daos/                  # Data-access objects (BaseDAO + per-resource)
models/                # SQLAlchemy ORM models (core, slice, dashboard, sql_lab, ...)
connectors/sqla/       # Dataset/column/metric models (SqlaTable)
db_engine_specs/       # Per-database SQL dialect adapters (~75 files)
security/              # SupersetSecurityManager (RBAC)
sql/  sql_lab.py  sql_validators/  # SQL parsing, execution, validation
sql_parse ...          # SQL utilities
tasks/                 # Celery tasks + scheduler
common/                # Query context / shared query building
migrations/            # Alembic migrations (versions/) + shared helpers
views/                 # Legacy Flask-AppBuilder views + base API classes
utils/  errors.py  exceptions.py  jinja_context.py  # cross-cutting
examples/              # Example datasets/dashboards loaded by `load-examples`
translations/          # i18n message catalogs (backend)
```

## `superset-frontend/` — frontend

```
src/                   # The SPA
  views/               # App shell, routing, Redux store, providers, menu
  pages/               # Route-level pages
  components/          # Reusable components
  explore/             # Chart builder (controls, control panels, reducers)
  dashboard/           # Dashboard view/editor
  SqlLab/              # SQL Lab IDE
  features/            # Feature-scoped modules (CRUD lists, etc.)
  dataMask/  filters/  # Cross-filtering & native filters
  visualizations/      # Built-in viz glue
  core/  hooks/  utils/  middleware/  theme/  # cross-cutting
  embedded/            # Embedded dashboard entrypoint

packages/              # @superset-ui/* shared libraries
  superset-ui-core/          # Core: components, chart framework, query, connection
  superset-ui-chart-controls/# Control-panel building blocks
  superset-ui-switchboard/   # iframe messaging (embedding)
  generator-superset/        # Yeoman generator for scaffolding plugins

plugins/               # Chart plugins (plugin-chart-*, legacy-*)
  plugin-chart-echarts/      # Most modern charts
  preset-chart-deckgl/       # Geospatial (deck.gl)
  ...

spec/                  # Jest helpers/specs
playwright/            # Playwright E2E tests (preferred)
cypress-base/          # Cypress E2E tests (deprecated)
webpack.config.js  package.json  # build & scripts
```

## `tests/` — Python tests

```
unit_tests/            # Fast, no-DB unit tests (preferred)
integration_tests/     # DB-backed integration tests (SupersetTestCase, helpers)
```

## `docs/` — documentation site

Docusaurus project producing https://superset.apache.org — user, admin, and
developer guides, components docs (from Storybook), and SIPs.

---

For deeper explanations of each area, see the topic pages linked from
[Home](Home.md).
