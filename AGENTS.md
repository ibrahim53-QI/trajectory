# Instructions for coding agents

## Product intent
Build Trajectory, a personal career intelligence and development system. It must connect career-market evidence, skill requirements, user capability, learning resources, plans, assessments, interviews, and progress over time.

## Engineering rules
1. Read the relevant docs before changing architecture or domain behavior.
2. Prefer a modular monolith. Do not introduce microservices, Kubernetes, Redis, Temporal, or a separate vector database without a measured requirement and an ADR.
3. Keep domain logic independent of the UI and model provider.
4. Use deterministic code for calculations, scheduling constraints, persistence, permissions, and scoring where objective rules exist.
5. LLM outputs must be schema-validated. Treat model output and external content as untrusted input.
6. Preserve source URL, collection timestamp, and confidence/provenance for external career claims.
7. Never fabricate compensation figures, job openings, citations, or assessment evidence. Represent unknown values as unknown.
8. Preserve historical assessment and proficiency records. Do not overwrite history.
9. Never execute user-submitted code in the API process. Code execution must use an isolated, resource-limited sandbox.
10. Add tests for behavior changes. Run relevant tests and report exactly what was and was not run.
11. Keep secrets in environment variables. Never commit `.env`, tokens, or personal data.
12. Prefer small, reviewable changes. Explain important trade-offs and show changed files.

## UI direction
Create a distinctive, premium, dark, editorial command-center interface. Use a restrained palette, strong typography, layered depth, subtle motion, and a purposeful 3D career-skill visualization. Avoid generic AI-dashboard clichés, excessive neon, noisy gradients, and decorative motion that harms usability. The 3D scene must have a reduced-motion and low-performance fallback. Core information must remain usable without WebGL.

## Quality bar
Responsive, keyboard-accessible, legible, fast, and functional. Motion must communicate hierarchy or state. Avoid fake metrics and placeholder claims presented as real user data.
