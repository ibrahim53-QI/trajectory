# ADR-002: PostgreSQL as source of truth

Status: Accepted

Decision: Use PostgreSQL for structured product data and pgvector for embeddings where semantic retrieval is needed.

Rationale: The domain is relational and needs durable history, constraints, joins, and transactional updates. A separate vector database is unnecessary for the initial scale.
