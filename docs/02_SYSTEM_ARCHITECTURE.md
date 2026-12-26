# System Architecture

This document describes the intended architecture. See [project state](PROJECT_STATE.md)
for the implemented paths and [product requirements](01_PRODUCT_REQUIREMENTS.md)
for the journeys these boundaries support.

## Decisions and data ownership

- [ADR-001](decisions/ADR-001-MODULAR-MONOLITH.md) keeps one modular backend
  so a single developer can evolve the product without distributed deployment.
  Next.js owns presentation, input and transient UI state. FastAPI validates
  requests and application services enforce business rules and write boundaries.
- [ADR-002](decisions/ADR-002-POSTGRESQL.md) puts durable product records,
  history and relationships in PostgreSQL. Backend repositories mediate access.
  pgvector keeps optional embeddings alongside their source records. The browser
  receives API responses and never receives database credentials. Compose owns
  the local database process and storage configuration.
- [ADR-003](decisions/ADR-003-LOCAL-LLM.md) keeps optional local inference
  replaceable and avoids a paid service dependency. An adapter will isolate
  Ollama from domain code. Core operations must tolerate model unavailability.
- [ADR-004](decisions/ADR-004-WORKFLOW-FIRST.md) assigns state transitions to
  deterministic workflows so decisions can be reviewed. The backend validates
  suggestions before use. External ingestion must be explicit, cached,
  rate-limited and preserve source evidence.

## Planned logical modules

These are responsibilities within the monolith. The [logical schema](03_DATABASE_DESIGN.md)
sketches their records. Use [AI design](04_AGENT_DESIGN.md) for model boundaries
and the [security model](06_SECURITY_MODEL.md) for controls.

1. Career Market: job sources, job postings, companies, compensation evidence.
2. Skill Catalog: canonical skills, aliases, dependencies, role mappings.
3. Resource Catalog: resource metadata, retrieval, ranking, provenance.
4. User Model: goals, self-reports, demonstrated proficiency, preferences.
5. Planning: gap analysis, prioritization, schedule constraints, roadmap versions.
6. Execution: tasks, sessions, evidence, reminders.
7. Assessment: question bank, attempts, grading, coding sandbox integration.
8. Interview: session state, interviewer policy, transcripts, rubrics.
9. Analytics: longitudinal comparisons, mistakes, reports.
10. AI Infrastructure: model adapter, prompt/version registry, structured output validation, tool registry.

## Target request flow
UI -> FastAPI route -> application service/use case -> domain logic -> repository -> PostgreSQL. When interpretation is required, application service calls the AI adapter with a constrained schema and validates the result before persistence.

## Agent/workflow design
Use deterministic workflows with bounded model calls. The model may extract, classify, explain, or conduct an interview. It cannot directly mutate critical state. Tool calls are validated and authorized by the backend. Roadmap changes require constraint validation and user approval.

## Local deployment model
- Next.js development server.
- FastAPI development server.
- PostgreSQL with pgvector via Docker Compose.
- Optional Ollama host service for future inference.
- Future isolated code runner, subject to sandbox controls. It is absent from
  the current [Compose file](../infrastructure/compose.yaml).

## Scale path
Only after measured need: background worker, durable workflow engine, managed database, dedicated inference, object storage, centralized telemetry, multi-tenant authorization. No scale component is assumed in V1.
