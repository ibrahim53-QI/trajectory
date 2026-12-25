# ADR-001: Modular monolith

Status: Accepted

Decision: Build a modular monolith with a Next.js frontend and FastAPI backend.

Rationale: One developer and an unvalidated product do not justify distributed deployment complexity. Clear module boundaries preserve an evolution path.

Consequences: Modules share a deployment and database initially. Enforce boundaries in code and tests; extract services only when operational or organizational needs justify it.
