# ASHA project session summary — 2026-12-02

- Provider: ChatGPT
- Record type: summary, not verbatim transcript
- Project line: ASHA / ASHA Legacy Lite
- Repository: `aliki007788-ops/asha-ai-aliki` (owner-provided)
- Sanitized: yes; device-specific account identifiers and unrelated personal details omitted

## Product vision agreed

ASHA is intended to become an independent, general-purpose, all-purpose AI product for public use: conversation and reasoning, research, programming, document/data processing, creative work, image/audio capabilities, memory, skills, controlled improvement and extensibility. Lightweight execution is the means to broaden access; it is not the product's capability ceiling.

Core product principles:
- Core operation must not require a paid third-party AI API.
- Models, runtimes, routers, memory backends and skills must be replaceable.
- Memory and skills must be portable between Legacy, Standard and Advanced deployments.
- Learning means controlled memory/skill improvement and evaluated updates; do not claim model-weight training unless it actually occurs.
- Every security-sensitive action is least-privilege and owner/user-approved.
- Capabilities must be measured and honestly labeled as implemented, experimental or planned.

## Collaboration and source of truth

- GitHub repository is the versioned source of truth for source, docs, contracts, decisions, tests and sanitized development records.
- Agorai and Roundtable were explicitly not selected for installation.
- `HANDOFF.md` is the concise owner-mediated handoff channel.
- ChatGPT: architecture, integration, implementation and quality review.
- DeepSeek: optional implementation contributor.
- Claude: independent security/quality reviewer when available.
- Owner handles GitHub uploads/commits and local machine tests.
- No automatic synchronization of ChatGPT/DeepSeek/Claude conversations to GitHub is assumed; the owner manually exports/copies sanitized records.

## Architecture direction

- Shared ASHA core plus replaceable engines and skills.
- Legacy Lite, Standard and Advanced are deployment profiles of one product, not separate products.
- GitHub is not the live database; Vercel may host the web UI/API preview but durable data needs a persistent database/storage service.
- Eventual migration target is a hosting provider or powerful home server, with export/import for data, skills and settings.

## Legacy reference machine (owner-reported)

- Windows 7 Ultimate SP1, build 7601, x64
- Intel Core 2 Duo E8400 @ 3.00 GHz, 2 cores / 2 logical processors
- 3 GB installed RAM; free RAM varied around 708–842 MB in reported snapshots
- NVIDIA GeForce 210, 1 GB reported
- Python 3.8.10 x64
- Disk free approximately 14.3 GB in the reported snapshot

Design consequence: do not assume AVX/AVX2, modern GPU acceleration, or enough RAM for a local 0.8B/4B model. A language model must be benchmarked on this machine; keep the engine optional if it does not fit.

## Legacy Lite milestones reported by owner

- ASHA Legacy Lite v0.3.1 GUI launched on the Windows 7 machine.
- `/help`, `/status`, `/system`, `/skills` responded.
- App reported `offline-core` and `language_model_active: false`.
- Local SQLite memory: `/consent`, `/remember`, `/memories` returned a memory ID and retrieved the saved item.
- After quitting and restarting, `/memories` still returned the saved item.
- `/consent-off-delete` followed by `/memories` reported no retrievable memory.
- These are owner-reported local observations, not an independent test reproduced by ChatGPT in this session.

## Current limitations acknowledged

- No general-purpose language model is connected in the tested Legacy Lite build.
- The current tested core is command/skill-driven, not yet a full conversational intelligence.
- Image/audio/video and advanced OCR are not verified on the reference machine.
- Windows 7 is unsupported by modern toolchains; compatibility must be tested with pinned legacy builds.

## Next engineering priorities

1. Preserve and audit the exact Legacy Lite source corresponding to the running v0.3.1 build.
2. Reproduce key memory, consent, delete and restart tests with exact commands and results.
3. Implement a portable, versioned export/import path for user-approved memory, settings and skills.
4. Add a replaceable language-engine interface and benchmark tiny CPU models against the actual E8400/3 GB constraints.
5. Keep the web UI/API separate from durable storage; prepare a migration path to a persistent server database.
6. Add broader skills incrementally, each with tests, permissions, provenance and explicit capability status.

## Important note

This file summarizes key project decisions and user-reported milestones available in this conversation. It is not a full transcript of all previous ChatGPT conversations and does not include any DeepSeek or Claude transcript. Those must be exported or supplied by the owner and archived separately.
