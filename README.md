# Trajectory

Trajectory is a local-first project for self-directed learners preparing for
early-career software and AI engineering roles in India. The goal is to connect
job requirements with evidence of skill, practice plans and feedback.

The dashboard saves a single learner's career goals through FastAPI to local
PostgreSQL and links them to [curated role examples](#role-intelligence).
The [skill profile](#personal-skill-profile) tracks self-reports and compares
them with a saved target.
The [project state](docs/PROJECT_STATE.md) records what works,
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
  boundaries and decisions. The browser suite uses Playwright Core with Chrome.

## Local development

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
    for key in ("POSTGRES_PASSWORD", "APP_DB_PASSWORD"):
        template = template.replace(key + "=", key + "=" + token_hex(32))
    env.write(template)
'@ | uv run --python 3.12.14 python -
```

**Upgrading an existing M0.2 volume** — keep the root `.env` and all three
`POSTGRES_*` values unchanged. Run this once from the root to append a new
API login. Then run the migration and provisioning commands below. This does
not rotate any existing password.

```powershell
@'
from pathlib import Path
from secrets import token_hex

path = Path(".env")
keys = {line.partition("=")[0].strip() for line in path.read_text(encoding="utf-8").splitlines()}
if keys & {"APP_DB_USER", "APP_DB_PASSWORD"}:
    raise SystemExit("Runtime settings already present. Preserve the existing credentials.")
with path.open("a", encoding="utf-8") as env:
    env.write("\nAPP_DB_USER=trajectory_app\nAPP_DB_PASSWORD=" + token_hex(32) + "\n")
'@ | uv run --python 3.12.14 python -
```

[Settings](backend/app/core/config.py) resolves the root file from the module
location. Pass the same file explicitly to Compose. Process environment
variables override file values, so use the same shell and uppercase names.
Restart the API after edits. Never print a full Compose configuration or
share the contents of `.env`.

| Setting | Behavior |
| --- | --- |
| `POSTGRES_DB` | Shared database name. The example uses `trajectory`. |
| `POSTGRES_USER`, `POSTGRES_PASSWORD` | Existing Compose bootstrap login, reserved for provisioning, migrations and disposable test setup. |
| `APP_DB_USER`, `APP_DB_PASSWORD` | Separate restricted API login. Use a lowercase PostgreSQL identifier and a unique random password. |
| `APP_NAME`, `APP_ENV`, `DEBUG` | The API title defaults to Trajectory API. The environment is `development`, `test` or `production`. Debug defaults to false. |
| `API_HOST`, `API_PORT`, `LOG_LEVEL` | The Python launcher defaults to `127.0.0.1`, `8000` and `info`. Levels are `debug`, `info`, `warning`, `error` and `critical`. |
| `CORS_ORIGINS` | JSON array of exact HTTP(S) origins. Defaults allow localhost and 127.0.0.1 on port 3000. Use `[]` to disable cross-origin access. |
| `OLLAMA_BASE_URL`, `OLLAMA_MODEL`, `OLLAMA_EMBEDDING_MODEL` | The endpoint defaults to `http://127.0.0.1:11434`. Omit credentials, query and fragment. Leave model names unset until needed. |

The backend builds `Settings().database_url` as a SQLAlchemy
`postgresql+psycopg` URL for `127.0.0.1:5432` using only the runtime login.
Settings consumes recognized keys only. Administration commands use
`AdminSettings().admin_url`. Keep both passwords out of frontend settings.
Remove any legacy `DATABASE_URL` entry. To run the API without an admin
credential file, supply the database name and runtime credentials via the
process environment and keep the admin file outside the checkout.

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
`pg_isready` over TCP. Check application connectivity separately via `/ready`.

### Apply migrations and provision the runtime login

Run this on a fresh database or when upgrading an older checkout. Use the original
Compose owner. Stop if a command fails. Before upgrading a database containing
personal data, take a backup and verify it in a separate database.

```powershell
cd backend
uv sync --locked
uv run --locked alembic upgrade head
uv run --locked python -m app.database.provision
uv run --locked alembic current
uv run --locked alembic check
```

Revision `0001` creates the `trajectory` schema. Revision `0002` adds
`trajectory.career_goals`. Alembic tracks revisions in `public.alembic_version`.
Revision `0003` adds soft deletion. Revision `0004` seeds the role catalog and
adds an optional role link. Existing free-text targets stay unchanged.
Revision `0005` adds personal skill history without seeding learner data.
Expect `0005 (head)`. Rerun provisioning after upgrading so the runtime
login has only SELECT and INSERT on the history table. Provisioning enables
pgvector if needed, creates a restricted login if absent and grants schema
usage, table reads and writes, and sequence access. Default privileges cover
future objects created in that schema by this same migration owner.
Setup can be repeated. An existing login must
authenticate with the configured password. Setup never resets credentials.

For future changes, register models with [Base](backend/app/database/base.py)
and import them in [Alembic](backend/alembic/env.py) before autogeneration.
Review generated operations, especially data loss and grants. Use
`uv run --locked alembic history` from `backend/` to inspect revisions.
Practice downgrade and re-upgrade only in disposable databases. Revision
`0005` refuses to downgrade if any personal history exists. Downgrading
`0004` removes the catalog and refuses to discard goal links. Downgrading
`0003` refuses to expose deleted goals. Downgrading
`0002` drops the goals table and all its data. The initial
downgrade refuses to drop a nonempty schema and leaves pgvector alone.

### Sessions and integration tests

[The application](backend/app/api/application.py) creates one synchronous
psycopg engine per app, opens connections lazily and disposes its pool at
shutdown. Inject a SQLAlchemy `Session` via `Depends(get_session)` from
[the session module](backend/app/database/session.py). Begin each write use
case with `with session.begin():` before its first query. A successful block
commits. Exceptions roll it back. Share that session across the operation.
The request dependency closes the session and discards unfinished work.
It never implicitly commits at response time.

Default tests use isolated settings. To include live database checks, use
the local Compose cluster and bootstrap credentials with permission to create
databases and roles. Run from the project root.

```powershell
cd backend
uv run --locked pytest --integration -q
```

The suite connects to the maintenance database `postgres` to create a unique
`trajectory_test_` database. It performs migration cycling, grants and
transaction checks there with a temporary `test_app_` login. Cleanup removes
only the database and login created by that run. If interrupted, inspect
leftovers by exact name before any cleanup. Never reset the development volume.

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

Open [API health](http://127.0.0.1:8000/health) and
[database readiness](http://127.0.0.1:8000/ready). Health checks only the API
process. Startup validates settings without connecting. Readiness returns 200
when the runtime login can read the mapped application tables and columns.
It returns 503 for an unavailable database, a privileged login or missing
schema access. Use Alembic to verify the exact revision. Stop Uvicorn with Ctrl+C.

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

- **Dashboard offline** — check `http://127.0.0.1:8000/health` first. If it
  cannot connect, start the API in its own terminal and check the configured
  port. If health works, check `/ready`. A 503 means the API is running but
  storage is unavailable. Start Docker Desktop, run the Compose startup
  command and check migrations and provisioning. Use **Retry** after recovery.
  If both checks pass, verify the public API origin, restart or rebuild Next.js
  after changing it, and check the browser port (Next.js may select 3001 if
  3000 is occupied).
- **Engine unavailable** — start Docker Desktop, select Linux containers and
  retry `docker version` until it reports a server.
- **Readiness returns 503** — check Compose health and the migration revision,
  verify the runtime login and rerun provisioning. Never substitute the
  administrator credentials for the application login.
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

Open [the dashboard](http://127.0.0.1:3000). Stop the server with Ctrl+C
before building again since both commands write to `.next`.

### Career goals

Start both servers and choose **Configure career goal** on the dashboard.
The [browser client](frontend/lib/goals.ts) uses `http://127.0.0.1:8000`.
For a different backend origin, set `NEXT_PUBLIC_API_BASE_URL` in the frontend
shell before starting or building Next.js. Keep database credentials out of
public variables. Allow the frontend origin in the API's `CORS_ORIGINS`.

Enter a title (1–120 characters), role (1–100), weekly hours (0.5–168 in
half-hour steps) and a future calendar date measured on the local API host.
Description is optional (up to 2,000 characters). **Edit goal** saves only
changed fields. Select a status and confirm the action to change the lifecycle.

| Route | Behavior |
| --- | --- |
| `GET /api/v1/goals` | Lists the open goal first, then previous goals newest first. An empty workspace returns `[]`. |
| `POST /api/v1/goals` | Creates an active goal (201). |
| `GET /api/v1/goals/current` | Returns the latest goal, including a closed one until replaced (200), or 404 for an empty workspace. |
| `GET /api/v1/goals/{goal_id}` | Retrieves a saved goal by UUID, including archived goals. |
| `PATCH /api/v1/goals/{goal_id}` | Returns the updated goal (200). Send `description: null` to clear the description. |
| `DELETE /api/v1/goals/{goal_id}` | Soft-deletes the goal (204). Subsequent reads and edits return 404. |

Active goals can be paused, completed or archived. Resume a paused goal before
completing it, or archive it directly. One active or paused goal is allowed.
Completion and archival free the slot for a new goal. Closed details are
read-only. The API also allows completed goals to be archived. There is no
permanent delete action. **Previous goals** shows older records. **Delete goal**
requires confirmation and removes the goal from normal reads, including history.
The database retains the archived row with a deletion timestamp. The UI has no undo.
Errors include a `detail` message with 404 for a
missing goal, 409 for a lifecycle conflict, 422 for invalid input or 503
for a database failure.

### Role intelligence

Open **Role intelligence** to browse example roles. Select one to see its
skills and suggested practice priorities. **Use as target role** opens the goal
editor. Review and save to link the current goal or create one. The skill map
follows the role being explored and defaults to the saved open target on reload.
The list works without WebGL. These are curated examples, with no verified
labor-market evidence or measurements of your ability.

Read-only routes under `/api/v1` include `GET /roles`, `GET /roles/{role_id}`,
`GET /roles/{role_id}/skills`, `GET /skills` and `GET /skills/{skill_id}`.
Try [backend skills](http://127.0.0.1:8000/api/v1/roles/backend/skills).
Each requirement includes a skill, required flag, importance and suggested
proficiency. The source is `curated_example`.

For goal creation include the role name in `target_role` and optionally its
matching `target_role_id`. A PATCH with just the ID updates the name.
A conflicting pair returns 409. A custom name alone or a null ID detaches
the link. Other changes preserve it.

### Personal skill profile

Open **Skill profile** in the sidebar. Set a level and choose **Save level**.
**View history** shows each revision, newest first. Select **Unknown** and
**Clear level** to remove the current rating while keeping past entries.
One profile covers all roles in this local workspace. Ratings are unverified
self-reports. There are no assessment results or practical evidence records.

For gap analysis, use **Role intelligence** to link a role to an active or
paused goal and save the goal. **Target skills** shows only its requirements.
**All skills** includes the rest of the catalog. Browsing roles alone leaves
the saved target unchanged. Custom titles without a role link have no targets.

| Level | Self-report | Example role label |
| --- | --- | --- |
| 1 | Beginner | |
| 2 | Basic | foundation |
| 3 | Intermediate | working |
| 4 | Advanced | advanced |
| 5 | Expert | |

The [Python comparison](backend/app/services/gaps.py) subtracts the current
level from the target. An unknown level yields a null gap and `unassessed`.
A zero or negative gap yields `met` on the self-report scale. A positive
required gap takes the role's importance (high, medium or low). A positive
optional gap stays `optional`. Each result includes the reason. These
judgments describe curated examples and do not establish readiness for a job.

| Profile route | Result |
| --- | --- |
| `GET /api/v1/profile` | All catalog skills, latest levels, sources, versions, timestamps and applicable comparisons. |
| `GET /api/v1/profile/target/gaps` | Only the saved target's skills and comparisons. Returns 404 without a linked open goal. |
| `PUT /api/v1/profile/skills/{skill_id}` | Save a self-report and return the refreshed full profile. |
| `GET /api/v1/profile/skills/{skill_id}/history` | Revisions for this skill, including clears. An untouched skill returns an empty list. |

Send `{"level": 2, "expected_version": 0}` for a first report. On later
writes use the version returned for that skill. Send JSON null for a clear.
Submitting the current value at its current version adds no revision. A stale
version returns 409. Reload the profile before retrying. Unknown skill IDs
return 404. Invalid fields, types and out-of-range levels return 422.

### Browser verification

Install Google Chrome, use the pinned Node and npm versions and run `npm ci`
and `npm run build` in `frontend/` using the default backend address. Leave
ports 3000 and 8000 free. Keep the local Compose database running.
From the project root run

```powershell
cd backend
uv run --locked pytest --integration tests/browser_goals.py -q -s
```

This explicit test uses Playwright Core with installed Chrome. It starts and
stops the production frontend and API twice against a disposable database.
It checks loading, failed requests, retry, validation, creation, refresh,
keyboard editing, persistence after server restarts, status changes and
replacement at mobile width. It also covers role selection, role and goal
request failures, previous goals, confirmed deletion and persistence of links.
The same test exercises self-report failure and retry, recalculation, reload,
history, switching roles, and clearing a rating.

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
