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

# 11 — REST API

Superset exposes a versioned REST API under **`/api/v1/`** that powers the SPA and
is available for external integrations. It is built on Flask-AppBuilder's
`ModelRestApi` / `BaseApi`, wrapped by Superset base classes.

## Conventions

Every resource module follows the same shape (see [Backend](03-Backend.md)):

- **`api.py`** — the REST resource class (routes, decorators, OpenAPI docstrings).
- **`schemas.py`** — Marshmallow schemas for request validation and response
  serialization; these also generate the OpenAPI spec.
- **`commands/`** — business logic invoked by the routes.
- **`filters.py`** — list/query filters (search, ownership, etc.).

Example resource (charts) in [`superset/charts/api.py`](../superset/charts/api.py):

```python
class ChartRestApi(BaseSupersetModelRestApi):
    datamodel = SQLAInterface(Slice)
    resource_name = "chart"          # -> /api/v1/chart
    class_permission_name = "Chart"  # -> RBAC binding
    allow_browser_login = True
    include_route_methods = RouteMethod.REST_MODEL_VIEW_CRUD_SET | { ... }
```

This yields standard CRUD routes plus custom ones:

```
GET    /api/v1/chart/            # list (with filtering, sorting, pagination)
POST   /api/v1/chart/            # create
GET    /api/v1/chart/{pk}        # read
PUT    /api/v1/chart/{pk}        # update
DELETE /api/v1/chart/{pk}        # delete
POST   /api/v1/chart/data        # compute chart data (query context)
...                              # export, related, favorites, etc.
```

## Discovering all endpoints

The full API surface is the set of `*/api.py` modules registered in the app
initializer ([`superset/initialization/__init__.py`](../superset/initialization/__init__.py)).
Major resources include: `chart`, `dashboard`, `dataset`, `database`, `query`,
`saved_query`, `sqllab`, `report`, `annotation_layer`, `tag`, `css_template`,
`explore`, `advanced_data_type`, `embedded_dashboard`, `menu`, and more.

## OpenAPI / Swagger

- Interactive docs are served at **`/swagger/v1`** (and the raw spec via the FAB
  OpenAPI endpoint).
- The spec is generated from route **docstrings** + **Marshmallow schemas** —
  keep both accurate when changing endpoints.

## Authentication

- **Session (browser) auth** — used by the SPA (`allow_browser_login = True`).
- **Token auth** — `POST /api/v1/security/login` returns a JWT access token; use
  `Authorization: Bearer <token>`. `POST /api/v1/security/refresh` refreshes it.
- **Guest tokens** — short-lived JWTs for embedded dashboards (see
  [Security](09-Security.md)).
- **CSRF** — mutating requests need a CSRF token (`GET /api/v1/security/csrf_token/`)
  when using session auth.

## Authorization

- Routes are protected with `@protect()` and bound to permissions via
  `class_permission_name` + method permission names.
- Data-bearing endpoints additionally call
  `security_manager.raise_for_access(...)`. See [Security](09-Security.md) and
  [`SECURITY.md`](../SECURITY.md).

## Errors

Errors are returned as structured JSON. Backend error types live in
[`superset/errors.py`](../superset/errors.py) and exceptions in
[`superset/exceptions.py`](../superset/exceptions.py); command-layer exceptions
map to HTTP status codes at the API boundary.

## Import / export

Most content resources support portable **import/export** of YAML bundles (for
moving dashboards/charts/datasets between environments), implemented under
[`superset/commands/`](../superset/commands) importers and exposed as
`export`/`import` routes on the resource APIs.
