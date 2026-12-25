# System Architecture

## Architectural style
A modular monolith with a Next.js frontend and FastAPI backend. PostgreSQL is the source of truth. Ollama is accessed through a provider adapter. External data ingestion is explicit, cached, rate-limited, and provenance-preserving.

## Logical modules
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

## Request flow
UI -> FastAPI route -> application service/use case -> domain logic -> repository -> PostgreSQL. When interpretation is required, application service calls the AI adapter with a constrained schema and validates the result before persistence.

## Agent/workflow design
Use deterministic workflows with bounded model calls. The model may extract, classify, explain, or conduct an interview. It cannot directly mutate critical state. Tool calls are validated and authorized by the backend. Roadmap changes require constraint validation and user approval.

## Local deployment
- Next.js development server.
- FastAPI development server.
- PostgreSQL with pgvector via Docker Compose.
- Ollama as a host service.
- Optional isolated code-runner container, disabled until sandbox controls are implemented.

## Scale path
Only after measured need: background worker, durable workflow engine, managed database, dedicated inference, object storage, centralized telemetry, multi-tenant authorization. No scale component is assumed in V1.
