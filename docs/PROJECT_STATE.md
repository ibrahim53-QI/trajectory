# Trajectory project state

**Implementation baseline** — M1.1 personal skill profiles and gap analysis through
revision `0005` in the working tree on top of M0.2 (`558fc91`).
[Setup and commands](../README.md) · [Agent instructions](../AGENTS.md) ·
[Roadmap](07_DEVELOPMENT_ROADMAP.md)

## Scope and authorization

- **Foundation** — M0.1 established the
  skeleton and M0.2 delivered configuration and local infrastructure. M0.3
  adds the database foundation. M0.4 delivers career goal management.
- **Current scope** — local reliability, goal history and soft deletion, curated
  roles, skills, requirements, goal links, self-report history and deterministic
  comparisons for the active or paused target. Assessment, market ingestion,
  planning and AI integrations remain future work.

## What runs today

The dashboard reads, creates and edits goals through the restricted PostgreSQL
login via FastAPI. The API starts independently of database availability.

| Component | Implementation evidence | Boundary today |
| --- | --- | --- |
| Web | [Dashboard](../frontend/components/dashboard.tsx), [goal form](../frontend/components/goal-card.tsx), [client](../frontend/lib/api.ts) | Goal creation, editing, history and confirmed soft deletion. The map reflects the browsed role. The skill list works without 3D. |
| Role intelligence | [Browser](../frontend/components/role-intelligence.tsx), [API](../backend/app/api/catalog.py), [migration](../backend/alembic/versions/0004_role_catalog.py) | Four curated roles, ten skills and nineteen links. Optional goal associations retain custom targets. No verified market data. |
| Personal skills | [Profile](../frontend/components/skill-profile.tsx), [API](../backend/app/api/profile.py), [gap rules](../backend/app/services/gaps.py), [migration](../backend/alembic/versions/0005_skill_reports.py) | Ratings are unverified self-reports. Unknown values stay null. The [profile contract](../README.md#personal-skill-profile) describes history, version conflicts and priorities. |
| Goals | [Routes](../backend/app/api/goals.py), [schemas](../backend/app/schemas/goal.py), [service](../backend/app/services/goals.py), [migration](../backend/alembic/versions/0002_career_goals.py) | One open goal per local workspace. Closed goals are retained. See the [API contract](../README.md#career-goals). |
| API | [FastAPI entry point](../backend/app/main.py), [factory](../backend/app/api/application.py) | `GET /health` reports process health. `GET /ready` checks database connectivity and read access to mapped tables and columns. CORS is configured. |
| Configuration | [Settings](../backend/app/core/config.py), [template](../.env.example) | The API uses a restricted login. Alembic and provisioning use separate administrator credentials. Ollama fields provide configuration only. |
| Persistence | [Sessions](../backend/app/database/session.py), [Base](../backend/app/database/base.py), [migration](../backend/alembic/versions/0001_database_foundation.py) | Synchronous SQLAlchemy with psycopg, request-scoped sessions, explicit transaction blocks and a dedicated application schema. |
| Local database | [Compose](../infrastructure/compose.yaml) | A single PostgreSQL 17 service uses a pgvector image, loopback port 5432, a named volume and a TCP readiness check. Run the [README setup](../README.md#start-and-verify-postgresql) to enable the extension per database. |

## Missing functionality

- The broader [product journey](01_PRODUCT_REQUIREMENTS.md) remains planned, including
  compensation and location preferences, market ingestion, evidence-backed skill mapping, learning resources, planning,
  assessments, interviews and progress tracking. There is no authentication
  flow, model adapter, embedding pipeline or isolated code runner.
- There is no product evaluation corpus.
  [Evaluation strategy](05_EVALUATION_STRATEGY.md)
  defines future measurements.

## Verification record

These results describe checks at the baseline above. Recheck local service
availability before relying on it.

| Evidence | Result and limits |
| --- | --- |
| M1.1 [backend](../backend/tests/test_profile.py) | 74 default tests passed with 16 skips. All 90 passed with PostgreSQL. Coverage includes conflicts, rollback, source and level constraints, append-only runtime permissions, history and signed gaps. Ruff and dependency checks passed. Revision `0005` has no Alembic drift. |
| M1.1 [Chrome](../frontend/tests/goals.mjs) | Desktop and mobile workflow passed on disposable PostgreSQL, including goal lifecycle, failed save and retry, rating, refresh, gap change, history, restart, switching targets and clearing. Frontend lint, type check and production build passed. |
| Revision `0004` [catalog tests](../backend/tests/test_catalog.py) and backend suite | 50 default tests passed, 12 integration skips. All 62 passed with PostgreSQL, including migration cycling, denied access, relationship constraints, goal links and soft deletion. Ruff and dependency checks passed. Local upgrade preserved original goal fields. Alembic reported no drift. |
| Revision `0004` [browser suite](../frontend/tests/goals.mjs) | Chrome passed desktop and mobile flows with a disposable PostgreSQL database, including failure recovery, review and save of target roles, refresh, restarts, history and deletion. Lint, TypeScript and production build passed. |
| M0.4 [goal tests](../backend/tests/test_goals.py) | 48 default tests passed. All 57 passed with PostgreSQL integration enabled, including migration cycling, validation, status transitions, constraints and rollback. Development database at `0002` with no Alembic drift. Ruff lint and formatting passed. |
| M0.4 [browser check](../backend/tests/browser_goals.py) | One separate Chrome test passed on an isolated database, including failure recovery, refresh, both server restarts, editing, completion and archival. TypeScript, lint and production build passed. |
| M0.3 [backend tests](../backend/tests/) | 24 default tests passed. With `--integration`, 31 passed including disposable migration upgrade, downgrade and re-upgrade, runtime permission checks, transaction rollback and request cleanup. Ruff lint and format passed. |
| M0.3 local database | Revision `0001` applied, pgvector retained, restricted role verified and both API checks returned 200. A refused database connection produced readiness 503 and health 200 in testing. |
| M0.2 manual API and database checks | The API returned HTTP 200 with Ollama unreachable. Compose rejected empty required values. A host SQLAlchemy connection authenticated, ran SQL and enabled pgvector. The same extension ID and version were observed after container restart. This tested extension persistence only. |
| M0.2 frontend checks | Lint, TypeScript and production build passed on a byte-matched verification copy using the pinned Node and npm versions. These checks do not establish browser usability. |

**Unverified** — machine reboot, comprehensive accessibility, WebGL failure
behavior, full reduced-motion support and live Ollama inference.
No product outcomes or readiness estimates have been
validated.

## Technical debt and open decisions

- The [stylesheet](../frontend/app/globals.css) includes responsive and
  reduced-motion rules and imports remote fonts. The 3D preview uses a static
  alternative for reduced motion or missing WebGL2. Offline typography and
  low-performance behavior still need review.
- Starlette warns about the current HTTPX test client. Review compatibility
  during the next dependency update.
- The local Compose owner still runs migrations and provisioning. Keep that
  login separate from the restricted runtime. Revisit grants as domain tables
  and historical records are introduced.

Update this file when implementation or authorization changes. Record the
revision checked, evidence and limits of each verification. Keep future design
in the linked documents.
