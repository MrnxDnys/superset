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

# 09 — Security & Access Control

> ⚠️ **[`SECURITY.md`](../SECURITY.md) is the canonical, authoritative source**
> for Superset's security model, roles, and the in-scope/out-of-scope matrix.
> This page is a developer-oriented map of *where* security is implemented; defer
> to `SECURITY.md` for policy specifics.

## Foundations

Superset builds authentication and RBAC on **Flask-AppBuilder (FAB)**, extended
by Superset's own `SupersetSecurityManager` in
[`superset/security/`](../superset/security). The manager is available app-wide as
`from superset import security_manager`.

## Roles and permissions

- **Permissions** are `(action, view/menu)` pairs auto-generated from views/APIs
  (e.g. `can_read` on `Chart`). REST APIs bind to permissions via
  `class_permission_name`.
- **Roles** aggregate permissions. Built-in roles include:
  - **Admin** — fully trusted operational principal.
  - **Alpha** — can access all data sources and create content, but not manage
    users/roles.
  - **Gamma** — limited; only data sources/content it has been granted access to.
  - **sql_lab** — access to SQL Lab.
  - **Public** — for unauthenticated access (if enabled).
- Custom roles can grant explicit capabilities. See the role/capability matrix in
  [`SECURITY.md`](../SECURITY.md).

## Two levels of authorization

Per [`AGENTS.md`](../AGENTS.md) / [`CLAUDE.md`](../CLAUDE.md):

1. **Route-level** — one of three FAB decorators by route type:
   - `@protect()` for REST API routes (`ModelRestApi` / `BaseApi`).
   - `@has_access_api` for legacy view (JSON) routes.
   - `@has_access` for legacy HTML view routes.
2. **Object-level** — `security_manager.raise_for_access(...)` guards
   **data-bearing** resources: dashboards, charts, datasets/datasources, queries,
   database/table access, and query contexts. Other resources (annotations, tags,
   CSS templates, reports, RLS rules, ...) rely on the route decorator plus DAO
   **`base_filters`** for ownership scoping — by design, not a gap.

When adding an endpoint that returns or mutates a specific data-bearing object,
you must include the appropriate `raise_for_access` gate.

## Data access model

- Access to a chart's/dashboard's data ultimately checks access to the underlying
  **datasource** and **database/schema**.
- **DAO base filters** ([`superset/daos/base.py`](../superset/daos/base.py)) scope
  list/query results to what the current principal may see (ownership, role
  grants).
- **Row-Level Security (RLS)** — SQL predicates injected per role/table; see
  [`superset/row_level_security/`](../superset/row_level_security) and the engine
  spec's `get_rls_method()`.

## Embedding & guest tokens

- Dashboards can be embedded in external apps using **guest tokens** (short-lived
  JWTs) — see [`superset/embedded/`](../superset/embedded),
  [`superset/embedded_dashboard/`](../superset/embedded_dashboard), the
  [`superset-embedded-sdk/`](../superset-embedded-sdk), and
  `superset security guest-token` CLI in
  [`superset/cli/guest_token.py`](../superset/cli/guest_token.py).
- The guest token principal has narrowly scoped, RLS-augmented access.

## Trust boundaries (summary)

From [`SECURITY.md`](../SECURITY.md):

1. **Admin** — fully trusted; anything Admin can do via documented
   config/API/UI is an intended capability.
2. **Operator** — owns deployment decisions (secrets, network, feature flags,
   connectors, notification destinations). Misconfiguration here is a deployment
   defect, not a Superset vulnerability.
3. **Codebase** — must enforce the role/capability matrix at every entry point
   (APIs, commands, DAOs, UI handlers, background jobs).

Operator-controlled infrastructure (metadata DB, caches, brokers, secret stores)
is assumed inside the operator's trust boundary.

## Related config

Security-relevant settings in [`superset/config.py`](../superset/config.py)
include `SECRET_KEY`, `AUTH_TYPE`/`AUTH_ROLES_MAPPING` (FAB auth), `TALISMAN_*`
(CSP/headers), `GUEST_TOKEN_JWT_SECRET`, `PUBLIC_ROLE_LIKE`, CORS options, and
per-database DML/CTAS toggles. Operators set these in `superset_config.py`.
