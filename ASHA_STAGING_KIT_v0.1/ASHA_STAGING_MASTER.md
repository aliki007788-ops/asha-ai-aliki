# ASHA STAGING MASTER

- Version: 0.1
- Purpose: temporary, versioned development archive before migration to a hosting provider or a powerful home server.
- Repository: `aliki007788-ops/asha-ai-aliki` (as supplied in project conversation)
- Repository visibility: must be verified by owner; set to **Private** before adding private conversation records or project data.
- Owner: user
- Technical coordinator in this conversation: ChatGPT
- Implementation/review collaborators: DeepSeek and Claude, working through owner-mediated handoff

## Single entry point

Start with:
1. `PROJECT_CONTEXT.md` for current project state.
2. `HANDOFF.md` for the next task.
3. `DECISIONS.md` for approved decisions.
4. `PROGRESS.md` for completed work and actual test results.
5. `ISSUES.md` for unresolved defects and risks.

## Archive map

| Material | Location | Policy |
|---|---|---|
| Project conversations | `conversations/<assistant>/` | Manual export/copy; sanitize before commit |
| Releases and packages | `artifacts/releases/` | Prefer source + release manifest; avoid duplicate large binaries |
| Benchmarks | `artifacts/benchmarks/` | Store reproducible results, hardware and software context |
| Model metadata | `models/` | Store name, version, license, source, hash and compatibility only |
| Runtime database | local app data / secure backup | Do not commit the live database |
| Secrets | local secret store / host environment | Never commit |
| Home-server migration | `MIGRATION_TO_HOME_SERVER.md` | Update at each architecture change |

## Current release posture

- Current legacy desktop work has been reported at ASHA Legacy Lite v0.3.1.
- User-reported target machine: Windows 7 SP1 x64, Intel Core 2 Duo E8400, 3 GB RAM, NVIDIA GeForce 210 (reported 1 GB), about 0.7–0.8 GB available RAM at the time of inspection.
- User-reported app state: offline core active; language model not connected; SQLite memory tested for save/retrieve and persistence after app restart.
- These are user-reported observations, not a fresh independent runtime verification by this archive generator.

## Non-goals of GitHub staging

GitHub is not the live database, not the model-serving host, and not a secure secrets vault. Vercel preview deployments are for the web UI/API layer; persistent runtime state must live in a proper database or storage service.
