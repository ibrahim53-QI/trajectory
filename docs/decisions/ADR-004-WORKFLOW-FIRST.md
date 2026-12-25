# ADR-004: Workflow-first AI architecture

Status: Accepted

Decision: Use deterministic workflows with bounded model calls rather than a free-form multi-agent system.

Rationale: Career data, schedules, assessments, and user state require traceability and predictable control. LLMs are useful for interpretation and dialogue, not authoritative state mutation.
