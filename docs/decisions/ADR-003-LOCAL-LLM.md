# ADR-003: Local LLM through an adapter

Status: Accepted

Decision: Use Ollama for initial local inference behind a provider-neutral adapter.

Rationale: Avoid paid inference during the experiment and avoid coupling domain code to one runtime.

Consequences: Small local models may have quality/latency limits. Keep core product workflows usable without model availability and benchmark models on representative tasks.
