# Trajectory engineering session · revision 0004

The inventory compares source files with their contents at the start of this
session, including files already untracked in Git. No files were deleted, no
dependencies changed and no work was staged or committed. The existing
PostgreSQL volume and goal were preserved.

## Baseline

The working tree contained M0.4 goal management on top of commit `558fc91`.
Next.js 15 and React 19 call FastAPI, which uses SQLAlchemy and psycopg with
PostgreSQL 17. The original schema at revision `0002` stored one open goal per
workspace. The API supported create, current, detail and patch. Default tests
passed 48 with nine skips. With Docker running, 57 passed. Ruff, TypeScript
and ESLint passed.

Docker Desktop was stopped and port 5432 had no listener. Health returned 200
while readiness and goal reads returned 503. Starting Docker Desktop restored
the existing container and all three checks returned 200. No credential or
CORS change was needed. This reproduces a database outage. The cause of the
earlier reported incident is unknown.

## Change inventory

Each path appears once under the phase that first changed it.

| Phase | Created | Modified |
| --- | --- | --- |
| Reliability | `frontend/lib/api.ts` | `README.md`, `backend/app/api/application.py`, `backend/tests/test_health.py`, `frontend/lib/goals.ts` |
| Goals | `backend/alembic/versions/0003_goal_deletion.py` | `backend/app/api/goals.py`, `backend/app/models/goal.py`, `backend/app/services/goals.py`, `backend/tests/conftest.py`, `backend/tests/test_goals.py`, `frontend/components/goal-card.tsx`, `frontend/components/goal-card.css` |
| Catalog | `backend/alembic/versions/0004_role_catalog.py`, `backend/app/api/catalog.py`, `backend/app/models/catalog.py`, `backend/app/schemas/catalog.py`, `backend/app/services/catalog.py`, `backend/tests/test_catalog.py` | `backend/alembic/env.py`, `backend/app/schemas/goal.py` |
| Dashboard | `frontend/lib/catalog.ts`, `frontend/components/role-intelligence.tsx`, `frontend/components/role-intelligence.css` | `frontend/components/dashboard.tsx`, `frontend/components/career-orbit.tsx`, `frontend/tests/goals.mjs` |
| Verification and handoff | `docs/ENGINEERING_SESSION.md` | `frontend/next.config.ts`, `docs/03_DATABASE_DESIGN.md`, `docs/PROJECT_STATE.md` |

## Outcomes by phase

1. Readiness checks mapped columns with zero-row queries. The shared browser
   client validates the origin and reports database, response and timeout
   failures. Integration-enabled tests passed 58. The first formatting check
   flagged one test line, corrected before the next check.
2. Revision `0003` retains deleted rows and excludes them from reads and edits.
   The [goal contract](../README.md#career-goals) adds collection GET and
   confirmed DELETE. All 58 tests passed with expanded lifecycle assertions.
   Type checking passed after resolving a local build-cache permission error.
3. Revision `0004` adds three [catalog tables](03_DATABASE_DESIGN.md), optional
   goal links and five [read-only endpoints](../README.md#role-intelligence).
   All 61 tests passed. A local backup restored into a temporary database
   matched all original goal fields. The upgrade transaction checked the
   original fields again before committing.
4. The dashboard displays stored requirements, distinguishes required and
   optional skills, and opens the goal editor for review. Lint, types and
   production build passed. The initial build warned about an unrelated
   lockfile. Setting the frontend tracing root resolved it.
5. Final checks below include malformed-response handling, permission failures
   and duplicate submission protection. No additional schema or API changes.

## Final verification

| Check | Result |
| --- | --- |
| `uv pip check`, Ruff lint and format | Passed |
| `uv run --locked pytest -q` | 50 passed, 12 integration skips |
| `uv run --locked pytest --integration -q` | 62 passed, including migration cycles on disposable databases |
| Alembic current and check | Local `0004 (head)`, no drift |
| `npm run lint`, `npm run typecheck`, `npm run build` | Passed with Node 24.22.3 and npm 11.19.1 |
| [Chrome workflow](../README.md#browser-verification) | One test passed across two launches. Network failure, 503, invalid response, retry, validation, saving, keyboard edit, refresh, restart, lifecycle, history, deletion, role selection and mobile layout |
| Local read-only smoke check | HTTP 200 for dashboard, health, readiness, goals, roles and backend skills. Chrome rendered the saved goal and switched roles. No horizontal page overflow at 1366, 768, 390 or 360 px. |

Starlette warns about HTTPX test-client compatibility. The example requirements
have no external market evidence. Soft deletion has no in-app undo. A useful
next milestone is to attach learner evidence to target skills and distinguish
self-reported familiarity from assessed work.
