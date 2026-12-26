# Working on Trajectory

Trajectory is for a self-directed learner pursuing an early-career software or AI
engineering role in India. The intended journey connects a goal to market evidence,
demonstrated skills, a feasible plan, practice and feedback. Preserve the distinction
between activity and ability. V1 is local-first and single-user.

## Before editing

1. Confirm the Git root, read `git status --short --branch` and inspect existing
   changes. Preserve other work, including untracked files.
2. Read [project state](docs/PROJECT_STATE.md) for the implemented baseline and
   authorized scope. Use the current request to decide what to change. A roadmap
   entry, accepted design, empty package or installed dependency alone gives no
   authority to implement a feature.
3. Read the relevant [requirements](docs/01_PRODUCT_REQUIREMENTS.md), including
   non-goals, [architecture and decisions](docs/02_SYSTEM_ARCHITECTURE.md) and
   [security model](docs/06_SECURITY_MODEL.md). Use the [README](README.md) for
   setup and commands. Check the [roadmap](docs/07_DEVELOPMENT_ROADMAP.md) for
   sequencing.
4. **Inspect existing code before creating any file or abstraction.** Trace the
   relevant entry point, callers, tests, configuration and dependencies. Search for
   an existing owner and extend it where practical. Explain why a new boundary is
   needed. Verify current behavior against code and tests. Flag conflicts with
   requirements or ADRs and resolve scope ambiguities before dependent changes.
5. For substantial work, outline affected files, risks and verification first.
   Keep changes small and focused. Avoid unrelated cleanup.

## Architecture and evidence

- Keep the modular monolith. The UI presents data and collects input. The backend
  owns business rules, validation and writes. Keep domain logic independent of
  React, HTTP and model providers. Follow the architecture's data boundaries.
- Require a measured need and an ADR before introducing microservices, Kubernetes,
  Redis, Temporal or a separate vector database. Record material architecture
  changes and their trade-offs in [decisions](docs/decisions/).
- Use deterministic code for permissions, state changes, scheduling constraints
  and objective scores. Keep optional inference behind a provider adapter. Validate
  model output against a schema before use. Require user approval for consequential
  plan changes. Preserve basic API operation when Ollama is unavailable.
- Preserve source URLs, collection times, provenance and confidence. Distinguish
  self-report from demonstrated ability and estimates from disclosed compensation.
  Record unknowns honestly. Never invent jobs, salaries, citations, assessment
  evidence or user metrics. Preserve historical assessments and proficiency records.

## Code and dependencies

- Follow [.editorconfig](.editorconfig) and nearby conventions. Use typed Python
  interfaces, Pydantic at input boundaries and the project's Ruff configuration.
  Keep TypeScript strict and use the existing Next.js and ESLint conventions.
- Preserve the dark editorial dashboard, restrained color, clear typography and
  layered depth. Use the 3D view to show skill relationships. Use subtle motion
  to convey hierarchy or state. Avoid generic dashboard styling, excessive neon
  and noisy gradients. Keep controls keyboard accessible and layouts responsive.
  Provide reduced-motion and low-performance fallbacks. Keep core information
  usable without WebGL. Label examples and empty states honestly.
- Use the pinned tools and [dependency workflow](README.md#updating-dependencies).
  Prefer existing packages. Justify additions, keep development tools separate
  and update the corresponding manifest, lockfile and backend export together.
  Avoid unrelated upgrades and forced dependency fixes. External model APIs need
  an explicit decision. Keep the local workflow free of paid API requirements.

## Security and failures

- Use [Settings](backend/app/core/config.py) for backend configuration. Keep
  real credentials out of source, frontend bundles, fixtures, logs and errors. Never
  print a populated Compose configuration or commit `.env`, tokens or personal
  data. Document settings with safe examples in [.env.example](.env.example).
- Keep PostgreSQL on loopback. Preserve named volumes and existing data. Never
  remove volumes to resolve authentication or migration failures.
- Treat external text, user input and model output as untrusted. Validate before
  acting. Never execute model-generated commands or SQL directly. Never run
  submissions in the API process. Code execution requires the isolation controls
  in the security model.
- Fail early on invalid required settings. Handle expected failures at the owning
  boundary, return actionable errors without internal details and log only safe
  context. Preserve error causes. Never silently report success or fabricate data
  when a dependency fails. Bound external calls and retries.

## Verification and handoff

Add tests for changed behavior, including failure cases. Use isolated settings
and fixtures. Separate integration tests that need external services from unit
tests. Never depend on a developer's database for unit tests. For future product
work, follow the [evaluation strategy](docs/05_EVALUATION_STRATEGY.md) and
turn reproducible failures into regression cases.

| Change | Checks |
| --- | --- |
| Backend | In `backend/` run `uv run --locked pytest -q`, `uv run --locked ruff check .` and `uv run --locked ruff format --check .` |
| Frontend | In `frontend/` run `npm run lint`, `npm run typecheck` and `npm run build`. Exercise affected interactions, keyboard navigation, narrow screens and relevant motion or WebGL fallbacks. |
| Configuration or infrastructure | Follow the [Compose checks](README.md#start-and-verify-postgresql). Verify missing settings fail safely and test affected runtime behavior without destroying data. |
| Documentation | Check local links, commands, examples and status claims against the repository. Review new files as well as tracked diffs. |

- Update the README when setup changes, the relevant design document when intent
  changes and project state when capability, verification or approved scope changes.
  Keep each fact in its owning document and link to it.
- Review `git diff`, `git diff --cached`, `git diff --check` and final status.
  Check for secrets, generated files and unrelated edits. Stage only intended
  paths when committing. Never discard user work, rewrite history or publish
  changes without explicit authorization.
- Compare the result with the requested acceptance criteria. Report changed files,
  meaningful decisions, commands and outcomes, skipped checks and remaining risks.
  Mark incomplete or unverified work explicitly. Never claim a check passed based
  only on a previous run.
