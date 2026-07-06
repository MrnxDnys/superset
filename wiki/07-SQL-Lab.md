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

# 07 — SQL Lab & Query Execution

**SQL Lab** is Superset's web-based SQL IDE: pick a database + schema, write SQL,
run it, browse results, and optionally save the query or create a dataset from
it. It supports both synchronous execution and asynchronous execution via Celery
for long-running queries.

## Code map

| Concern | Location |
| --- | --- |
| Frontend IDE | [`superset-frontend/src/SqlLab/`](../superset-frontend/src/SqlLab) |
| REST API | [`superset/sqllab/api.py`](../superset/sqllab/api.py) |
| Execution engine | [`superset/sql_lab.py`](../superset/sql_lab.py) |
| Execution orchestration | [`superset/sqllab/`](../superset/sqllab) (context, executors, converters, validators, permalinks) |
| Models | `Query`, `SavedQuery` in [`superset/models/sql_lab.py`](../superset/models/sql_lab.py) |
| Async task | [`superset/tasks/async_queries.py`](../superset/tasks/async_queries.py) & `get_sql_results` in `superset/sql_lab.py` |

Notable files in [`superset/sqllab/`](../superset/sqllab):

- `sqllab_execution_context.py` — assembles the execution context from the
  request (database, schema, sql, template params, limits).
- `sql_json_executer.py` — runs the query synchronously or dispatches it to
  Celery.
- `command_status.py`, `execution_context_convertor.py` — status polling and
  result shaping.
- `validators.py` — optional SQL validation (per-engine, pluggable via
  `superset/sql_validators/`).
- `query_render.py` — renders Jinja-templated SQL.
- `permalink/` — shareable SQL Lab permalinks.

## Query lifecycle

```
Browser (SqlLab)
   │  POST /api/v1/sqllab/execute/
   ▼
SqlLabRestApi ──► SqlJsonExecuteCommand
   │
   ├─ build SqlLabExecutionContext (db, schema, sql, limits, template params)
   ├─ render Jinja template (query_render.py, jinja_context.py)
   ├─ (optional) validate SQL (sql_validators/)
   │
   ├── SYNC path ─────────────► run against DB, return rows inline
   │
   └── ASYNC path ──► Celery task (get_sql_results)
                         │  execute against DB (via db_engine_specs)
                         │  store rows in the RESULTS BACKEND (cache)
                         ▼
                     Browser polls /api/v1/sqllab/results/  (or gets a
                     websocket event via superset-websocket) and fetches
                     the cached results by key
```

## Sync vs. async

- **Synchronous** — the request runs the query and returns rows directly. Simple,
  but bounded by request timeouts; suitable for quick queries.
- **Asynchronous** — enabled when the database has async enabled and a
  **RESULTS_BACKEND** (a cache, e.g. Redis) is configured. The query runs in a
  Celery worker; results are serialized into the results backend and fetched by
  key. Progress/completion can be pushed via
  [`superset-websocket/`](../superset-websocket) (Global Async Queries) or polled.

Relevant config in [`superset/config.py`](../superset/config.py): `RESULTS_BACKEND`,
`SQLLAB_TIMEOUT`, `SQLLAB_ASYNC_TIME_LIMIT_SEC`, row limits (`SQL_MAX_ROW`,
`DEFAULT_SQLLAB_LIMIT`), and CTAS/CVAS options.

## Templating (Jinja) & parameters

SQL Lab (and chart datasets) support **Jinja templating** in SQL, powered by
[`superset/jinja_context.py`](../superset/jinja_context.py):

- URL/parameter substitution, `{{ current_username() }}`, filter values, custom
  macros, and more.
- Extensible via config (`JINJA_CONTEXT_ADDONS`, custom processors).

## Security considerations

- Access to run queries requires the appropriate role (e.g. `sql_lab`) and
  database/schema permissions enforced by the **Security Manager**.
- DML/DDL execution is gated by per-database flags (`allow_dml`, CTAS/CVAS
  options) and feature configuration.
- See [Security](09-Security.md) and [`SECURITY.md`](../SECURITY.md) for the
  authoritative model.

## Related features

- **Saved queries** (`SavedQuery`) — persisted SQL snippets.
- **Query history** (`Query`) — record of executed queries.
- **SQL parsing** — [`superset/sql/`](../superset/sql) provides SQL parsing
  utilities used for permission checks, table extraction, and templating.
- **Create dataset from query** — SQL Lab results can be promoted to a virtual
  dataset for charting.
