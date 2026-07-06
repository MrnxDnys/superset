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

# 05 — Data Model

Superset stores its own **metadata** (dashboards, charts, datasets, connections,
users, permissions, saved queries, ...) in a metadata database via SQLAlchemy.
This is distinct from the **analytical databases** users connect to for their
actual data.

## Core entities and relationships

```
Database (connection)
   │  1─*
   ▼
Dataset / SqlaTable  ──*  TableColumn (dimensions, calculated columns)
   │                 ──*  SqlMetric   (saved aggregate expressions)
   │  1─*
   ▼
Slice (chart)  *──*  Dashboard   (a chart can appear on many dashboards)
                        │
                        ├─ layout / position metadata (JSON)
                        ├─ native filters & filter sets
                        └─ CSS / metadata
```

### Database

- Model: `Database` in [`superset/models/core.py`](../superset/models/core.py).
- Represents a connection to an external SQL data source (SQLAlchemy URI +
  extras: engine params, security, SSH tunnel, allowed schemas, etc.).
- Feature toggles per connection: allow DML, allow CTAS/CVAS, cost estimation,
  async queries, etc.
- Delegates dialect-specific behavior to `db_engine_specs` (see
  [Database Connectors](08-Database-Connectors.md)).
- Managed via [`superset/databases/`](../superset/databases) (API/schemas) and
  [`superset/commands/database/`](../superset/commands/database).

### Dataset (SqlaTable)

- Model: `SqlaTable` and related in
  [`superset/connectors/sqla/models.py`](../superset/connectors/sqla/models.py).
- A logical table or SQL view on top of a `Database`, enriched with:
  - **`TableColumn`** — columns, including calculated/virtual columns, with
    types, labels, descriptions, and flags (groupable, filterable, temporal).
  - **`SqlMetric`** — named SQL aggregate expressions (e.g. `SUM(sales)`), with
    formatting and metadata.
- Datasets are the **dataset-centric** unit charts are built from: they encode
  the analytics context (which dimensions/metrics are meaningful), enabling
  self-service exploration. See [`AGENTS.md`](../AGENTS.md) → *Dataset-Centric
  Approach*.
- Managed via [`superset/datasets/`](../superset/datasets) and
  [`superset/commands/dataset/`](../superset/commands/dataset).

### Chart (Slice)

- Model: `Slice` in [`superset/models/slice.py`](../superset/models/slice.py).
- Stores: the viz type, the datasource reference, and **`params`** — a JSON blob
  of Explore control values (metrics, groupby, filters, colors, ...).
- Rendered by the matching frontend chart plugin.
- Managed via [`superset/charts/`](../superset/charts) and
  [`superset/commands/chart/`](../superset/commands/chart).

### Dashboard

- Model: `Dashboard` in [`superset/models/dashboard.py`](../superset/models/dashboard.py).
- Composes many charts with:
  - **`position_json`** — the grid/layout tree.
  - **`json_metadata`** — native filters, filter scopes, color schemes,
    cross-filter config, default filter state, etc.
  - Optional CSS.
- Managed via [`superset/dashboards/`](../superset/dashboards) and
  [`superset/commands/dashboard/`](../superset/commands/dashboard).

## Ownership, tagging, and auditing

- Most content entities have **owners** (`created_by`, `changed_by`, `owners`
  many-to-many) — used for permissions and "created by me" filtering. See
  `CreateMixin` / `UpdateMixin` in
  [`superset/commands/base.py`](../superset/commands/base.py).
- **Tags** ([`superset/tags/`](../superset/tags), `superset/models`) allow
  cross-cutting organization/search across charts, dashboards, and datasets.
- **Audit columns** (`created_on`, `changed_on`, `created_by_fk`,
  `changed_by_fk`) come from FAB mixins; mixins in
  [`superset/models/helpers.py`](../superset/models/helpers.py) add
  import/export, UUID, and other shared behavior.

## SQL Lab entities

- `Query` and `SavedQuery` in
  [`superset/models/sql_lab.py`](../superset/models/sql_lab.py) capture executed
  and saved SQL Lab queries. See [SQL Lab](07-SQL-Lab.md).

## Other metadata

- **Annotations & annotation layers** ([`superset/annotation_layers/`](../superset/annotation_layers),
  `superset/models/annotations.py`).
- **CSS templates**, **key-value store**, **dynamic plugins**, **embedded
  dashboards**, **row-level security rules**, **reports/alerts** — each has its
  own model + API + command + DAO set, following the same layering described in
  [Backend Architecture](03-Backend.md).

## Migrations

Any change to these models requires an **Alembic migration** under
[`superset/migrations/versions/`](../superset/migrations/versions). Use the helpers
in `superset.migrations.shared.utils` for cross-database compatibility, and follow
the naming convention `YYYY-MM-DD_HH-MM_hash_description.py`.
