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

# Superset Codebase Wiki

This directory is a developer-oriented **wiki for the Apache Superset codebase** —
how it's organized, how the subsystems fit together, and where to look when
working on a given area.

Start at **[Home](Home.md)**.

## Contents

1. [Overview](01-Overview.md)
2. [Architecture](02-Architecture.md)
3. [Backend Architecture](03-Backend.md)
4. [Frontend Architecture](04-Frontend.md)
5. [Data Model](05-Data-Model.md)
6. [Charts & Visualization Plugins](06-Charts-and-Plugins.md)
7. [SQL Lab & Query Execution](07-SQL-Lab.md)
8. [Database Connectors](08-Database-Connectors.md)
9. [Security & Access Control](09-Security.md)
10. [Async, Caching & Background Tasks](10-Async-Caching-Tasks.md)
11. [REST API](11-REST-API.md)
12. [Development Setup](12-Development-Setup.md)
13. [Testing](13-Testing.md)
14. [Deployment](14-Deployment.md)
15. [Directory Guide](15-Directory-Guide.md)

> These pages describe the codebase and link to source files and the canonical
> in-repo docs ([`README.md`](../README.md), [`SECURITY.md`](../SECURITY.md),
> [`docs/`](../docs)). When details drift, trust the source tree.

### Publishing to the GitHub wiki

These files use the GitHub-wiki page-name convention (including `_Sidebar.md`), so
the folder can be pushed as-is to the repository's GitHub wiki (the separate
`*.wiki.git`) if you want it hosted there, or browsed directly here in the repo.
