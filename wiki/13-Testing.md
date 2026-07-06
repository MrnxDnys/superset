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

# 13 — Testing

Superset has Python tests, frontend unit/component tests, and end-to-end tests.
Per [`AGENTS.md`](../AGENTS.md) / [`CLAUDE.md`](../CLAUDE.md), the strategy favors
**unit > integration > E2E**, and E2E is migrating from **Cypress (deprecated)**
to **Playwright**.

## Python tests

- Location: [`tests/`](../tests) — split into `tests/unit_tests/` and
  `tests/integration_tests/`.
- Framework: **pytest** (config in [`pytest.ini`](../pytest.ini)).
- Run:
  ```bash
  pytest                                   # everything
  pytest tests/unit_tests/                 # unit only (no DB needed)
  pytest tests/unit_tests/some_test.py     # a single file
  ```
- **Unit tests** are preferred: fast, no database, mock external state.
- **Integration tests** exercise the app against a real metadata DB. They use
  helpers such as `SupersetTestCase`
  ([`tests/integration_tests/base_tests.py`](../tests/integration_tests)) and
  decorators/utilities like `@with_config`, `@with_feature_flags`,
  `login_as()` / `login_as_admin()`, `create_dashboard()`, `create_slice()`.
  If pytest fails on DB/setup, the test environment needs provisioning first.

Type checking and linting are enforced via pre-commit (mypy, ruff, pylint, black)
— see [Development Setup](12-Development-Setup.md).

## Frontend unit / component tests

- Framework: **Jest + React Testing Library** (Enzyme has been fully removed).
- Location: co-located `*.test.ts(x)` files and [`superset-frontend/spec/`](../superset-frontend/spec).
- Custom render with providers: `spec/helpers/testing-library.tsx`
  (`createWrapper()` supplies Redux/Router/Theme).
- Run (from `superset-frontend/`):
  ```bash
  npm run test                       # all
  npm run test -- MyComponent.test.tsx  # single file
  ```
- Style guidance: prefer `test()` over nested `describe()`; avoid deep nesting.

## End-to-end tests

### Playwright (preferred)

- Location: [`superset-frontend/playwright/`](../superset-frontend/playwright),
  config [`playwright.config.ts`](../superset-frontend/playwright.config.ts).
- Run (from `superset-frontend/`):
  ```bash
  npm run playwright:test        # headless
  npm run playwright:ui          # interactive UI mode
  npm run playwright:headed      # see the browser
  ```

### Cypress (deprecated)

- Location: [`superset-frontend/cypress-base/`](../superset-frontend/cypress-base).
- Being phased out; do not add new Cypress tests. Run existing ones from
  `cypress-base/` (`npm run cypress-run-chrome`).

## What to write

- New Python code: unit tests with proper type hints; integration tests only when
  the behavior spans layers/DB.
- New frontend code: Jest + RTL component tests.
- New API fields/models: update expected columns/fixtures in the corresponding API
  tests.
- Avoid E2E unless a workflow genuinely can't be covered by unit/integration
  tests; prefer Playwright when you must.

## CI

CI runs pre-commit, Python tests, frontend tests, and E2E suites. Always run
`pre-commit run --all-files` before pushing to avoid CI failures (see
[Development Setup](12-Development-Setup.md)).
