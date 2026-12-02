# DECISIONS — ASHA Staging

| ID | Decision | Status | Notes |
|---|---|---|---|
| ADR-STG-001 | GitHub private repository is the temporary source of truth for source, docs, contracts and sanitized development records. | PROPOSED | Owner must verify repository is Private. |
| ADR-STG-002 | Do not use GitHub as a live database or secrets store. | ACCEPTED | Runtime state must use local DB or a managed/server DB. |
| ADR-STG-003 | Store AI conversation exports manually; no automatic ingestion is assumed. | ACCEPTED | ChatGPT/DeepSeek/Claude sessions are not automatically synchronized. |
| ADR-STG-004 | Keep model metadata and hashes in Git; keep large model weights outside normal Git history. | ACCEPTED | Use a separate artifact store or approved LFS workflow when needed. |
| ADR-STG-005 | Use a portable storage abstraction and export/import path for eventual home-server migration. | PROPOSED | Validate against desktop and web deployments. |
| ADR-STG-006 | Vercel may host the web UI/API preview but not the durable local SQLite database. | ACCEPTED | Durable state needs external DB/storage. |
| ADR-STG-007 | Do not commit API keys, passwords, private user documents or live DB files. | ACCEPTED | Review `.gitignore` and enable push protection where available. |

## Owner decisions pending

- Confirm the repository is Private before uploading conversation archives.
- Decide whether raw transcripts or only summaries should be archived by default.
- Choose eventual home-server OS and database only after the web/desktop portability tests.
