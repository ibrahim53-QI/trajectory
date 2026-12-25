# Trajectory

An AI-powered personal career intelligence and development system.

Trajectory turns a career objective into an evidence-backed pathway: market discovery, role and skill intelligence, learning resources, adaptive planning, assessments, mock interviews, and longitudinal progress analysis.

## V1 principles

- Local-first development; no paid model API required.
- Modular monolith, not premature microservices.
- Deterministic application logic for state, scheduling, scoring, and constraints.
- LLMs for bounded interpretation, explanation, and dialogue.
- Every market claim should retain provenance and freshness metadata.
- Measure demonstrated capability, not content consumption.
- High-quality, responsive UI with purposeful motion and optional 3D visualization; performance and accessibility come first.

## Planned stack

- Frontend: Next.js, TypeScript, Tailwind CSS, shadcn/ui, Motion, React Three Fiber.
- Backend: Python, FastAPI, Pydantic, SQLAlchemy, Alembic.
- Data: PostgreSQL + pgvector.
- Local inference: Ollama, behind a provider adapter.
- Tests: Pytest, Playwright.
- Local infrastructure: Docker Compose.

## Repository

- `frontend/`: web application.
- `backend/`: API and domain logic.
- `docs/`: product, architecture, security, evaluation, and decisions.
- `evaluation/`: fixtures and evaluation datasets.
- `infrastructure/`: local infrastructure configuration.

## Development setup (M0.1)

Start each section at the repository root. The dashboard and API health test run
independently. Neither requires Docker, a database, an environment file, Ollama
or an API key. The first installation requires network access.

### Frontend

Use Node.js 24.22.3 (`.nvmrc`) and npm 11.19.1. With
[nvm](https://github.com/nvm-sh/nvm), run `nvm install` and `nvm use` at the
root. Otherwise install the matching Node release directly. Verify the versions
with `node -v` and `npm -v`.

```sh
cd frontend
npm ci
npm run lint
npm run typecheck
npm run build
npm run dev -- --hostname 127.0.0.1
```

Open [the dashboard](http://localhost:3000). Stop the server with Ctrl+C
before building again since both commands write to `.next`.

### Backend

Install [uv](https://docs.astral.sh/uv/getting-started/installation/)
(tested with 0.13.9). The root `.python-version` selects CPython 3.12.14.
uv can download that interpreter if missing. It manages `backend/.venv`
without manual activation.

```sh
cd backend
uv sync --locked
uv pip check
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked pytest -q
uv run --locked uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Open [API health](http://127.0.0.1:8000/health). This checks the API process
only. To apply formatting, run `uv run --locked ruff format .`.

### Updating dependencies

- In `frontend/`, use `npm install <package>` for intentional additions.
  Commit `package.json` and `package-lock.json` together. Use `npm ci` for
  routine installs so manifest and lock mismatches fail immediately.
- In `backend/`, edit `pyproject.toml` and run `uv lock`, then `uv sync --locked`.
  Keep development tools in the dev group. Regenerate the pip compatibility
  file with `uv export --locked --no-emit-project --no-hashes -o requirements.txt`.
  Commit all three files together. Use `uv.lock` for hash-verified installs.
- Rerun the checks above before committing updates.

See [the roadmap](docs/07_DEVELOPMENT_ROADMAP.md) for the build sequence.
Do not add external model API dependencies without an explicit decision.
