# Trajectory

Trajectory is a local-first project for self-directed learners preparing for
early-career software and AI engineering roles in India. The goal is to connect
job requirements with evidence of skill, practice plans and feedback.

Today you can run a dashboard prototype, a FastAPI health endpoint and local
PostgreSQL. The [project state](docs/PROJECT_STATE.md) records what works,
what has been verified and which work is authorized. Read the
[product requirements](docs/01_PRODUCT_REQUIREMENTS.md) for the intended user
journey and [AGENTS.md](AGENTS.md) before making changes.

## V1 principles

- Local-first development; no paid model API required.
- Modular monolith, not premature microservices.
- Deterministic application logic for state, scheduling, scoring, and constraints.
- LLMs for bounded interpretation, explanation, and dialogue.
- Every market claim should retain provenance and freshness metadata.
- Measure demonstrated capability, not content consumption.
- High-quality, responsive UI with purposeful motion and optional 3D visualization; performance and accessibility come first.

## Repository guide

- [Frontend](frontend/) uses Next.js, TypeScript, Tailwind CSS, Framer Motion
  and React Three Fiber. See the [package scripts](frontend/package.json).
- [Backend](backend/) uses Python, FastAPI, Pydantic Settings and pytest.
  [Dependencies](backend/pyproject.toml) include SQLAlchemy, psycopg and Alembic.
- [Infrastructure](infrastructure/compose.yaml) runs PostgreSQL with pgvector.
- [Architecture](docs/02_SYSTEM_ARCHITECTURE.md) explains the component
  boundaries and decisions. The Ollama adapter, shadcn/ui and Playwright are
  planned options outside the current implementation.

## Local development (M0.2)

Start each command block in the repository root, the directory containing
`AGENTS.md`. Examples use PowerShell. The first install and image pull need
network access. No paid API key is required.

### Prerequisites

- Git, [uv](https://docs.astral.sh/uv/getting-started/installation/) (tested
  with 0.13.9) and Python 3.12. The root `.python-version` pins 3.12.14.
  uv can download Python and manages `backend/.venv` without activation.
- Docker Desktop running Linux containers with Docker Compose supporting
  `up --wait`. Only PostgreSQL runs in Docker. The API and UI run on the host.
- Node.js 24.22.3 (`.nvmrc`) and npm 11.19.1 for the frontend.
- Ollama is optional. API startup and health checks make no model requests.

### Configure the project once

For a **new** database, run this once. It creates an ignored root `.env`
from the template with a random password. Exclusive creation preserves an
existing file. If you already have a database volume, use its original
credentials instead. Keep this file private, including in synced folders.

```powershell
@'
from pathlib import Path
from secrets import token_hex

template = Path(".env.example").read_text(encoding="utf-8")
with Path(".env").open("x", encoding="utf-8") as env:
    env.write(template.replace("POSTGRES_PASSWORD=", "POSTGRES_PASSWORD=" + token_hex(32)))
'@ | uv run --python 3.12.14 python -
```

[Settings](backend/app/core/config.py) resolves the root file from the module
location. Pass the same file explicitly to Compose. Process environment
variables override file values, so use the same shell and uppercase names.
Restart the API after edits. Never print a full Compose configuration or
share the contents of `.env`.

| Setting | Behavior |
| --- | --- |
| `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` | Required by the API and Compose. The example uses `trajectory` for both database and user and leaves the password blank. |
| `APP_NAME`, `APP_ENV`, `DEBUG` | The API title defaults to Trajectory API. The environment is `development`, `test` or `production`. Debug defaults to false. |
| `API_HOST`, `API_PORT`, `LOG_LEVEL` | The Python launcher defaults to `127.0.0.1`, `8000` and `info`. Levels are `debug`, `info`, `warning`, `error` and `critical`. |
| `CORS_ORIGINS` | JSON array of exact HTTP(S) origins. Defaults allow localhost and 127.0.0.1 on port 3000. Use `[]` to disable cross-origin access. |
| `OLLAMA_BASE_URL`, `OLLAMA_MODEL`, `OLLAMA_EMBEDDING_MODEL` | The endpoint defaults to `http://127.0.0.1:11434`. Omit credentials, query and fragment. Leave model names unset until needed. |

The backend builds `Settings().database_url` as a SQLAlchemy
`postgresql+psycopg` URL for `127.0.0.1:5432`. Use the three PostgreSQL
values above in a desktop SQL client. Avoid surrounding whitespace in the
user and database names. Remove any old `DATABASE_URL` entry
from the root file to avoid duplicate credentials. The settings loader
rejects unknown file keys. Keep frontend settings separate.

### Start and verify PostgreSQL

```powershell
docker version
docker compose version
docker ps -a
docker volume ls
docker compose --env-file .env -f infrastructure/compose.yaml config --quiet
docker compose --env-file .env -f infrastructure/compose.yaml up -d --wait postgres
docker compose --env-file .env -f infrastructure/compose.yaml ps
docker compose --env-file .env -f infrastructure/compose.yaml port postgres 5432
```

Expect `healthy` and only `127.0.0.1:5432`. The container runs
`pg_isready` over TCP. Verify authentication separately through the host
port with the API's settings. The following block installs the locked
backend packages and enables the bundled vector extension once per database.

```powershell
cd backend
uv sync --locked
@'
from sqlalchemy import create_engine
from app.core.config import Settings

with create_engine(Settings().database_url).begin() as db:
    print(db.exec_driver_sql("SELECT current_database(), current_user, 1").one())
    db.exec_driver_sql("CREATE EXTENSION IF NOT EXISTS vector")
    print(db.exec_driver_sql("SELECT oid, extversion FROM pg_extension WHERE extname='vector'").one())
'@ | uv run --locked python -
```

For a persistence check, record the extension ID and version. Restart the
container, wait for health and read the existing entry without recreating it.

```powershell
docker compose --env-file .env -f infrastructure/compose.yaml restart postgres
docker compose --env-file .env -f infrastructure/compose.yaml up -d --wait postgres
cd backend
@'
from sqlalchemy import create_engine
from app.core.config import Settings

with create_engine(Settings().database_url).connect() as db:
    print(db.exec_driver_sql("SELECT oid, extversion FROM pg_extension WHERE extname='vector'").one())
'@ | uv run --locked python -
```

Both results should match. No application tables or migrations are required.

### Run and test the API

```powershell
cd backend
uv sync --locked
uv pip check
uv run --locked pytest -q
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked python -m app.main
```

Open [API health](http://127.0.0.1:8000/health) at the default address.
It checks the API process only. The API validates database settings on
startup without opening a connection. Tests use isolated settings and can
run without a local `.env`, Docker or Ollama. Stop Uvicorn with Ctrl+C.

### Storage and shutdown

| Term | Meaning here |
| --- | --- |
| Image | `pgvector/pgvector:pg17` packages PostgreSQL 17 and the pgvector extension files. |
| Container | `trajectory-postgres` runs the database server from that image. Its restart policy is `unless-stopped`. |
| Volume | Docker stores cluster files in the named `trajectory_pgdata` volume mounted at `/var/lib/postgresql/data`. With the default project name Docker calls it `infrastructure_trajectory_pgdata`. |
| Database | The logical database named by `POSTGRES_DB` lives inside the cluster and has its own extensions and schemas. |
| Environment variables | Named inputs to a process. Compose passes only the three required PostgreSQL settings into the container. |

Stop the service while keeping its container and data. Run the startup
command again to resume. Keep the same Compose project and volume names.

```powershell
docker compose --env-file .env -f infrastructure/compose.yaml stop postgres
```

### Troubleshooting

- **Engine unavailable** — start Docker Desktop, select Linux containers and
  retry `docker version` until it reports a server.
- **Missing settings or login failure** — check the root file and shell
  overrides. The image uses the credentials to initialize an empty volume.
  Editing the file does not change an existing role's password. Restore
  matching credentials and preserve the volume.
- **Port 5432 occupied** — check `docker ps` and
  `Get-NetTCPConnection -LocalPort 5432`. Resolve the local conflict before
  starting Compose. Keep the loopback binding.
- **Unhealthy container** — inspect
  `docker compose --env-file .env -f infrastructure/compose.yaml logs --tail 50 postgres`
  locally. Redact any sensitive details before sharing.
- **Browser request blocked** — confirm that the browser's exact origin is
  in `CORS_ORIGINS` and restart the API.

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
