# Development Roadmap

This roadmap describes sequencing and acceptance criteria. Check
[project state](PROJECT_STATE.md) for verified progress and authorization
before starting implementation.

## M0 Engineering foundation

- **M0.1** — repository baseline, frontend and backend skeletons, API process
  health, locked dependencies, linting, tests and local startup.
- **M0.2** — centralized settings, local credential handling, Compose,
  PostgreSQL health and persistence verification, and setup documentation.
- **M0.3** — synchronous persistence, restricted runtime permissions, readiness,
  isolated database tests and a schema-only Alembic baseline.
- **M0.4** — single-user career goal creation, retrieval, editing and lifecycle
  changes through the dashboard, FastAPI and PostgreSQL.

## M1 Career intelligence
Career goal profile, job posting import, source provenance, extraction schema, role/skill normalization, market dashboard.

## M2 Skill and resource intelligence
Skill catalog, dependency graph, user baseline, resource catalog, search/retrieval, explainable ranking.

## M3 Planning and execution
Gap analysis, constraint-aware roadmap, task tracking, learning sessions, versioned plans.

## M4 Evaluation and interviews
Question bank, timed tests, deterministic grading, safe coding sandbox, text mock interviews, rubric feedback, mistake records.

## M5 Adaptive analytics
Weekly/monthly/quarterly reports, retention checks, adaptive plan proposals, regression suite, observability.

## M0 acceptance criteria across all foundation milestones
- Frontend and backend start from documented commands.
- PostgreSQL starts through Docker Compose.
- API health endpoint responds.
- Database migration can be applied.
- Frontend has a responsive shell and a functional dashboard prototype.
- Unit tests run locally.
- No paid API key is required.
