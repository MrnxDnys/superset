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

# 12 — Development Setup

This page summarizes how to run Superset locally for development. The
authoritative, up-to-date instructions are in
[`CONTRIBUTING.md`](../CONTRIBUTING.md), the [developer docs](https://superset.apache.org/docs/contributing/development),
and the [`Makefile`](../Makefile).

## Option A — Docker Compose (fastest)

Best for quickly running a full stack (backend, frontend, Postgres, Redis,
Celery).

```bash
# from the repo root
docker compose up            # or: make up
```

Then open http://localhost:8088 (default admin credentials are created by the
compose setup; see the compose files / docs). Useful compose files:

- [`docker-compose.yml`](../docker-compose.yml) — full dev stack (hot reload).
- [`docker-compose-non-dev.yml`](../docker-compose-non-dev.yml) — prebuilt, no
  live reload.
- [`docker-compose-light.yml`](../docker-compose-light.yml) — lighter footprint.

Makefile helpers wrap these: `make up`, `make up-detached`, `make down`,
`make logs`, `make ps`, `make nuke` (see [`Makefile`](../Makefile)).

## Option B — Native (backend + frontend separately)

`make install` (see [`Makefile`](../Makefile)) performs the full backend
bootstrap. The individual steps it runs:

```bash
# 1. Install the project's installer + Python deps into your virtualenv
pip install uv
uv pip install -r requirements/development.txt
uv pip install -e .

# 2. Create an admin user
superset fab create-admin

# 3. Run metadata DB migrations
superset db upgrade

# 4. Create default roles & permissions
superset init

# 5. (optional) Load example data
superset load-examples

# 6. Install frontend deps
cd superset-frontend && npm ci
```

Run the two servers:

```bash
# Backend (Flask), port 8088
superset run -p 8088 --with-threads --reload --debugger
# or: make flask-app

# Frontend dev server (Webpack), port 9000 — proxies API calls to :8088
cd superset-frontend && npm run dev
# or: make node-app
```

During development you typically browse the **frontend dev server at
http://localhost:9000**, which proxies API requests to the Flask backend on
`:8088` (see [`superset-frontend/webpack.proxy-config.js`](../superset-frontend/webpack.proxy-config.js)).

## Python dependencies

- Managed under [`requirements/`](../requirements) (`base.txt`,
  `development.txt`, plus database-driver extras) and [`setup.py`](../setup.py) /
  [`pyproject.toml`](../pyproject.toml).
- The project uses **uv** as the installer (a fast `pip` replacement).

## Metadata database

- Defaults to SQLite in dev; production uses Postgres/MySQL. Configure via
  `SQLALCHEMY_DATABASE_URI` in your `superset_config.py`.
- Apply schema changes with `superset db upgrade` after pulling new migrations.

## Configuration overrides

Create a `superset_config.py` on your `PYTHONPATH` (or point
`SUPERSET_CONFIG_PATH` at it) to override anything in
[`superset/config.py`](../superset/config.py) — feature flags, caches, secret
key, DB URI, etc. Never edit `config.py` for local/deploy settings.

## Pre-commit hooks (required)

Superset uses **pre-commit**; CI fails if checks don't pass.

```bash
pip install pre-commit      # if not already installed
pre-commit install          # install the git hooks
git add .                   # stage changes (pre-commit checks staged files)
pre-commit run --all-files  # run all hooks
```

Hooks include black, ruff, pylint, mypy (Python) and prettier, eslint
(frontend). See [`.pre-commit-config.yaml`](../.pre-commit-config.yaml).

## CLI

The `superset` CLI ([`superset/cli/`](../superset/cli)) exposes many dev/ops
commands: `superset db upgrade`, `superset init`, `superset load-examples`,
`superset fab create-admin`, `superset shell`, thumbnail/export utilities, and
more. Run `superset --help`.

## Health check

```bash
curl -f http://localhost:8088/health
```

If this fails, the app isn't set up correctly — see the
[Working with LLMs / development setup docs](https://superset.apache.org/docs/contributing/development).
