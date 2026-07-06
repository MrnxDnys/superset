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

# 08 — Database Connectors (`db_engine_specs`)

Superset connects to dozens of SQL databases through **SQLAlchemy**, but SQL
dialects differ in ways SQLAlchemy doesn't fully abstract (time-grain functions,
LIMIT syntax, type mapping, cost estimation, error parsing, ...). Superset's
extra abstraction layer for this is the **DB engine spec**.

> Canonical reference: [`superset/db_engine_specs/README.md`](../superset/db_engine_specs/README.md).

## Where it lives

- [`superset/db_engine_specs/`](../superset/db_engine_specs) — one module per
  database (e.g. `postgres.py`, `bigquery.py`, `snowflake.py`, `trino.py`,
  `mysql.py`, `sqlite.py`, ...). There are ~75 specs.
- `base.py` defines `BaseEngineSpec`, the class all specs subclass.
- `METADATA_STATUS.md` tracks the maturity/metadata of each connector.

## What a DB engine spec does

`BaseEngineSpec` ([`superset/db_engine_specs/base.py`](../superset/db_engine_specs/base.py))
is a large class of mostly **class methods and class attributes** that customize
per-database behavior. Highlights:

- `engine` / `engine_name` — the SQLAlchemy engine key and human-readable name.
- **Time grains** — `get_time_grain_expressions()` / `_time_grain_expressions`
  map a grain (day, week, month, ...) to the dialect's SQL. This was the original
  motivation for engine specs.
- **Type handling** — mapping database column types to Superset generic types.
- **LIMIT / query mutation** — applying row limits, escaping, and SQL rewriting.
- **Cost estimation** — `get_allow_cost_estimate()` / EXPLAIN handling.
- **Error handling** — `get_dbapi_exception_mapping()` and error message parsing
  to produce friendly, actionable errors.
- **Catalog/schema** — `get_default_catalog()`, `get_default_schema()`, schema
  discovery.
- **OAuth2 / auth** — `get_oauth2_config()` and related for databases that use
  OAuth (e.g. some cloud warehouses).
- **RLS** — `get_rls_method()` for how row-level security is injected.
- **Feature support flags** — whether the engine supports file uploads, DML,
  time zones, function names, etc.

## How it's used

- A `Database` connection (see [Data Model](05-Data-Model.md)) resolves its spec
  from the SQLAlchemy engine of its URI.
- When building chart/SQL Lab queries, Superset asks the spec for dialect-correct
  SQL (time grains, limits, quoting) rather than hard-coding SQL.
- Metadata inspection (list schemas/tables/columns) and error normalization also
  route through the spec.

## Adding support for a new database

At a high level (see the README for details):

1. Ensure a SQLAlchemy dialect + DBAPI driver exists for the database and add it
   to the appropriate [`requirements/`](../requirements) extra / `setup.py`.
2. Create `superset/db_engine_specs/<db>.py` with a `BaseEngineSpec` subclass:
   set `engine`, `engine_name`, time-grain expressions, type mappings, and any
   overrides needed.
3. Implement/override error mapping and feature flags as appropriate.
4. Add tests under [`tests/unit_tests/db_engine_specs/`](../tests/unit_tests) (and
   integration tests where relevant).
5. Update connector documentation and `METADATA_STATUS.md`.

Many specs are thin subclasses of a closely related database (e.g. Postgres
derivatives), so start from the closest existing spec.
