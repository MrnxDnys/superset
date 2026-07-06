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

# 14 — Deployment

Superset is deployed as a set of cooperating processes: the **web (WSGI) app**,
one or more **Celery workers**, **Celery beat** (scheduler), plus external
**metadata DB**, **cache/broker (Redis)**, and optionally the **websocket
server**. This page maps the deployment artifacts in the repo.

> Authoritative operator docs: the [Administrator Guide](https://superset.apache.org/admin-docs/)
> and [`docs/`](../docs). This page is an in-repo map, not a full ops guide.

## Processes

| Process | Command (typical) | Purpose |
| --- | --- | --- |
| Web app | `gunicorn ... "superset.app:create_app()"` | Serves the SPA + REST API |
| Celery worker | `celery --app=superset.tasks.celery_app:app worker` | Async queries, thumbnails, reports |
| Celery beat | `celery --app=superset.tasks.celery_app:app beat` | Schedules alerts/reports & periodic jobs |
| Websocket (optional) | Node server in [`superset-websocket/`](../superset-websocket) | Pushes async query events |

External dependencies: metadata DB (Postgres/MySQL), Redis (cache + broker +
results backend).

## Docker

- [`Dockerfile`](../Dockerfile) — the production/dev image build.
- [`docker/`](../docker) — entrypoints, config, and supporting scripts
  (bootstrap, run-server, requirements-local, etc.).
- Compose files at the repo root:
  - [`docker-compose.yml`](../docker-compose.yml) — dev stack (hot reload).
  - [`docker-compose-non-dev.yml`](../docker-compose-non-dev.yml) — prebuilt image.
  - [`docker-compose-light.yml`](../docker-compose-light.yml) — minimal.
  - [`docker-compose-image-tag.yml`](../docker-compose-image-tag.yml) — pin to a
    published image tag.

See [Development Setup](12-Development-Setup.md) for local compose usage.

## Kubernetes (Helm)

- [`helm/`](../helm) contains the official **Helm chart(s)** for deploying Superset
  to Kubernetes: separate deployments for web, worker, and beat, plus values for
  the metadata DB, Redis, ingress, and configuration overrides.

## Configuration in production

- Provide a `superset_config.py` (mounted/baked in) or set
  `SUPERSET_CONFIG_PATH`. It overrides [`superset/config.py`](../superset/config.py).
- Must-set items:
  - `SECRET_KEY` — strong random value (do **not** use the default).
  - `SQLALCHEMY_DATABASE_URI` — metadata DB.
  - `CACHE_CONFIG` / `DATA_CACHE_CONFIG` / `RESULTS_BACKEND` — Redis/Memcached.
  - `CELERY_CONFIG` — broker + result backend.
  - `FEATURE_FLAGS` — enable `ALERT_REPORTS`, `GLOBAL_ASYNC_QUERIES`,
    `THUMBNAILS`, etc. as needed.
  - Security: auth type, CORS, Talisman/CSP, guest-token secret.
- Sensitive values should come from the environment/secret store, not source.

## Database migrations on deploy

Run `superset db upgrade` (and `superset init` when permissions change) as part of
the release process before starting the new app version. Migrations are in
[`superset/migrations/versions/`](../superset/migrations/versions).

## Scaling notes

- The web app is stateless — scale horizontally behind a load balancer; store
  sessions/filter-state in a shared cache.
- Scale Celery workers by queue/task type; run a **single** beat instance (or use
  distributed locks — see [Async, Caching & Tasks](10-Async-Caching-Tasks.md)).
- Use a shared **results backend** so any web node can serve async query results.
- Thumbnails/reports need a headless browser available to the workers.

## Releasing

The project's release process (Apache release policy, signing, voting) is
documented under [`RELEASING/`](../RELEASING).
