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

# 03 — Backend Architecture

The backend is the Python package [`superset/`](../superset). It is a Flask
application built on **Flask-AppBuilder (FAB)**, which provides authentication,
RBAC, and CRUD/REST scaffolding.

## App construction

- `create_app()` — [`superset/app.py`](../superset/app.py) builds the `SupersetApp`
  (a `Flask` subclass), loads the config module, and hands off to the initializer.
- `SupersetAppInitializer` — [`superset/initialization/__init__.py`](../superset/initialization/__init__.py)
  performs ordered setup: config, extensions (cache, Celery, event logger, feature
  flags), the security manager, blueprints, middleware, and registration of all
  views and REST APIs.
- Shared singletons (db session, cache, celery app, feature flag manager, etc.)
  live in [`superset/extensions/__init__.py`](../superset/extensions/__init__.py)
  and are imported throughout as e.g. `from superset import db, security_manager`.

## Configuration

- [`superset/config.py`](../superset/config.py) is the single source of default
  configuration — feature flags (`DEFAULT_FEATURE_FLAGS`), cache configs
  (`CACHE_CONFIG`, `DATA_CACHE_CONFIG`, `FILTER_STATE_CACHE_CONFIG`, ...),
  Celery config (`CeleryConfig`), SQL Lab limits, security options, and much more.
- Operators override defaults with their own `superset_config.py`; never edit
  `config.py` for deployment-specific values.

## The layered pattern (API → Command → DAO → Model)

Almost every feature module (chart, dashboard, dataset, database, report, tag,
...) follows the same shape. Using **charts** as the worked example:

| Layer | File | Responsibility |
| --- | --- | --- |
| REST API | [`superset/charts/api.py`](../superset/charts/api.py) | Routes, decorators, OpenAPI, calls commands |
| Schemas | [`superset/charts/schemas.py`](../superset/charts/schemas.py) | Marshmallow validation + serialization |
| Commands | [`superset/commands/chart/`](../superset/commands/chart) | Create/update/delete/export business logic |
| DAO | [`superset/daos/chart.py`](../superset/daos/chart.py) | Queries over the `Slice` model |
| Model | [`superset/models/slice.py`](../superset/models/slice.py) | `Slice` SQLAlchemy ORM model |

### REST API layer

REST APIs subclass `BaseSupersetModelRestApi` (a Superset wrapper over FAB's
`ModelRestApi`). Example from `ChartRestApi`:

```python
class ChartRestApi(BaseSupersetModelRestApi):
    datamodel = SQLAInterface(Slice)
    resource_name = "chart"
    allow_browser_login = True
    class_permission_name = "Chart"
    include_route_methods = RouteMethod.REST_MODEL_VIEW_CRUD_SET | {...}
```

Key conventions:

- `resource_name` sets the URL prefix (`/api/v1/chart`).
- `class_permission_name` ties routes to FAB permissions for RBAC.
- Docstrings on route methods are OpenAPI fragments (rendered at `/swagger/v1`).
- Authorization decorators: `@protect()` for REST routes; legacy views use
  `@has_access` / `@has_access_api`. Object-level checks use
  `security_manager.raise_for_access(...)`. See [Security](09-Security.md).

### Command layer

Commands live under [`superset/commands/`](../superset/commands) and derive from
`BaseCommand` ([`superset/commands/base.py`](../superset/commands/base.py)):

```python
class BaseCommand(ABC):
    @abstractmethod
    def run(self) -> Any: ...
    @abstractmethod
    def validate(self) -> None: ...
```

- A command represents **one** operation and owns its transaction (see the
  `@transaction()` decorator usage in command modules).
- Mixins like `CreateMixin` / `UpdateMixin` provide shared helpers (e.g.
  `populate_owners`).
- Validation raises typed exceptions from `exceptions.py` modules, which the API
  layer maps to HTTP status codes.

### DAO layer

DAOs live under [`superset/daos/`](../superset/daos) and extend `BaseDAO`
([`superset/daos/base.py`](../superset/daos/base.py)):

- Generic over a model type; subclasses set `model_cls`.
- Provide `find_by_id`, `find_by_ids`, `find_all`, `create`, `update`,
  `delete`/`soft_delete`/`hard_delete`, plus `find_by_id_or_uuid` (part of the
  ongoing [UUID migration](../AGENTS.md)).
- Support **base filters** applied to all queries — the backbone of
  ownership/RLS scoping at the data-access layer.

### Model layer

- SQLAlchemy models in [`superset/models/`](../superset/models). Core entities:
  `Database`, `Slice`, `Dashboard`, plus SQL Lab (`superset/models/sql_lab.py`)
  and helpers in `superset/models/helpers.py`.
- Datasets/columns/metrics live under the SQLA connector
  ([`superset/connectors/sqla/`](../superset/connectors/sqla)).
- Schema changes require **Alembic migrations** in
  [`superset/migrations/versions/`](../superset/migrations/versions); use helpers
  from `superset.migrations.shared.utils` for cross-DB compatibility.

## Other notable backend modules

- [`superset/security/`](../superset/security) — the custom `SupersetSecurityManager`.
- [`superset/db_engine_specs/`](../superset/db_engine_specs) — per-database SQL
  dialect adapters (see [Database Connectors](08-Database-Connectors.md)).
- [`superset/sqllab/`](../superset/sqllab) & [`superset/sql_lab.py`](../superset/sql_lab.py)
  — SQL Lab execution (see [SQL Lab](07-SQL-Lab.md)).
- [`superset/tasks/`](../superset/tasks) — Celery tasks (async queries, cache
  warmup, thumbnails, scheduler).
- [`superset/reports/`](../superset/reports) — alerts & reports.
- [`superset/cli/`](../superset/cli) — the `superset` command-line interface
  (`superset db upgrade`, `superset init`, `superset load-examples`, ...).
- [`superset/jinja_context.py`](../superset/jinja_context.py) — Jinja templating
  available inside SQL (parameterized queries, macros).
- [`superset/commands/`](../superset/commands) also hosts import/export
  ("importers") logic for portable YAML bundles.

## Coding conventions (backend)

From [`CLAUDE.md`](../CLAUDE.md) / [`AGENTS.md`](../AGENTS.md):

- **Type hints required**; MyPy-clean (`pre-commit run mypy`).
- Prefer **UUID** primary keys / external identifiers for new models.
- New files need the **Apache license header**.
- Use `~Model.field` instead of `Model.field == False` (avoids ruff `E712`).
- Always run `pre-commit run --all-files` before pushing.
