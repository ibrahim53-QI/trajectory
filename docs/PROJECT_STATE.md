# Trajectory project state

**Implementation baseline** — M0.2, commit `558fc91`, reviewed 2026-12-25.
[Setup and commands](../README.md) · [Agent instructions](../AGENTS.md) ·
[Roadmap](07_DEVELOPMENT_ROADMAP.md)

## Scope and authorization

- **Current milestone** — M0 engineering foundation. M0.1 established the
  skeleton and M0.2 delivered configuration and local infrastructure. M0 remains
  open because its migration criterion is unmet and dashboard behavior still
  needs verification.
- **Current work** — repository governance and documentation. Feature
  development is paused.
- **Next approved milestone** — no implementation is currently authorized. M0.3 is the
  intended next step for database foundations and migrations. The earlier
  milestone deferred business tables to that stage. Confirm the first migration's
  scope and acceptance criteria before implementing it. The logical schema
  alone does not select which entities to build.

## What runs today

The three local components can run independently. The dashboard renders examples,
the API answers a process health request and Compose runs PostgreSQL. There is no
end-to-end career workflow or application data flowing between them.

| Component | Implementation evidence | Boundary today |
| --- | --- | --- |
| Web | [Home page](../frontend/app/page.tsx), [dashboard](../frontend/components/dashboard.tsx), [3D orbit](../frontend/components/career-orbit.tsx) | Next.js 15 and React 19 render a prototype with a dynamically imported Three.js scene. The date, sample tasks, metrics and “LIVE MODEL” label are static. Navigation and goal/plan controls lack working flows. No API calls. |
| API | [FastAPI entry point](../backend/app/main.py) | The only application route is `GET /health`. It returns process status and service identity. CORS is configured. There is no database or inference probe. |
| Configuration | [Settings](../backend/app/core/config.py), [template](../.env.example) | Required PostgreSQL inputs produce a SQLAlchemy URL. Startup validates settings without opening a connection. Optional Ollama fields provide configuration only. |
| Local database | [Compose](../infrastructure/compose.yaml) | A single PostgreSQL 17 service uses a pgvector image, loopback port 5432, a named volume and a TCP readiness check. Run the [README setup](../README.md#start-and-verify-postgresql) to enable the extension per database. |

## Missing functionality

- The [backend packages](../backend/app/) for API modules, services, schemas,
  models and database access contain empty package initializers. SQLAlchemy and
  Alembic are [declared dependencies](../backend/pyproject.toml). There is no
  application engine, session management, repository, migration setup or business
  schema. [Database design](03_DATABASE_DESIGN.md) is a proposal.
- The [product journey](01_PRODUCT_REQUIREMENTS.md) remains planned, including
  goal capture, market ingestion, skill mapping, learning resources, planning,
  assessments, interviews and progress tracking. There is no authentication
  flow, model adapter, embedding pipeline or isolated code runner.
- No browser test suite, automated database integration suite or product
  evaluation corpus is tracked. [Evaluation strategy](05_EVALUATION_STRATEGY.md)
  defines future measurements.

## Verification record

These results describe checks at the baseline above. Recheck local service
availability before relying on it.

| Evidence | Result and limits |
| --- | --- |
| Governance review, [backend tests](../backend/tests/) | 21 tests passed with locked offline pytest. Ruff lint and format checks passed. Tests exercise isolated configuration, overrides, validation, redaction, URL construction, health and CORS with an unreachable Ollama address. |
| M0.2 manual API and database checks | The API returned HTTP 200 with Ollama unreachable. Compose rejected empty required values. A host SQLAlchemy connection authenticated, ran SQL and enabled pgvector. The same extension ID and version were observed after container restart. This tested extension persistence only. |
| M0.2 frontend checks | Lint, TypeScript and production build passed on a byte-matched verification copy using the pinned Node and npm versions. These checks do not establish browser usability. |

**Unverified** — browser behavior across screen sizes, keyboard access,
low-performance and WebGL failure behavior, full reduced-motion support and
live Ollama inference. No product outcomes or readiness estimates have been
validated.

## Technical debt and open decisions

- The [stylesheet](../frontend/app/globals.css) includes responsive and
  reduced-motion rules and imports remote fonts. The 3D component still animates
  continuously. The dynamic import supplies loading text only. Verify offline
  rendering and provide an accessible fallback when UI work resumes.
- Starlette warns about the current HTTPX test client. The M0.2 Next.js build
  warned about workspace detection with multiple lockfiles. Review both during
  relevant tooling work.
- Decide transaction ownership, the first migration contents, extension setup
  and test database isolation when defining M0.3. No migration has been tested.

Update this file when implementation or authorization changes. Record the
revision checked, evidence and limits of each verification. Keep future design
in the linked documents.
