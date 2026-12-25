# Security Model

- Keep secrets in environment variables and `.env` files excluded from Git.
- Validate all API inputs and all model outputs.
- Treat job descriptions, webpages, documents, and retrieved text as untrusted data (prompt-injection risk).
- Do not allow model output to directly execute shell commands or arbitrary SQL.
- Use allowlisted tools with least privilege, timeouts, and bounded retries.
- Do not execute submitted code in the FastAPI process.
- A future code runner must use isolated containers, non-root users, no network, CPU/memory/process/time limits, read-only base filesystem, and ephemeral storage. Docker alone is not a complete security boundary against a determined attacker.
- Avoid collecting sensitive personal information not needed for career planning.
- Provide export and deletion mechanisms before multi-user deployment.
- Keep audit events for consequential state changes.
