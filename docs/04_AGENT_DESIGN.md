# AI and Agent Design

This is the planned product behavior for bounded model calls. See
[project state](PROJECT_STATE.md) for integration status and
[AGENTS.md](../AGENTS.md) for instructions to coding agents.

## Principle
Workflow-first, bounded model calls. The LLM is not the source of truth and cannot bypass application validation.

## Initial capabilities
- Job description extraction and skill normalization.
- Resource metadata interpretation and relevance explanation.
- Learning concept explanation and difficulty diagnosis.
- Interview dialogue and rubric-based qualitative feedback.
- Roadmap change proposals.

## Deterministic responsibilities
- Authentication and authorization.
- Database writes and state transitions.
- Schedule feasibility and prerequisite checks.
- Numeric scoring and completion calculations.
- Timers and attempt boundaries.
- Code execution orchestration.
- Provenance and audit records.

## Model adapter
Define a provider-neutral interface for chat completion and embeddings. First adapter: Ollama. All responses are validated using Pydantic schemas. Record model name, prompt version, latency, and outcome.

## Tool safety
Tools have explicit schemas, allowlists, timeouts, bounded retries, and authorization checks. External content is untrusted and cannot redefine system policy. Consequential changes require user approval.

## Interview policy
Use a fixed interview plan and rubric. The interviewer can ask follow-ups but must not reveal solutions prematurely. Feedback must cite transcript evidence. Scores are estimates and require calibration against human-reviewed examples.
