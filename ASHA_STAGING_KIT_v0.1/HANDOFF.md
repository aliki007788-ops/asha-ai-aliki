# HANDOFF — ASHA Staging

## Current status

The owner has launched ASHA Legacy Lite v0.3.1 on Windows 7 SP1 x64. The user-reported local core is running offline, with SQLite memory. The language model is not connected yet. See `PROJECT_CONTEXT.md` and `PROGRESS.md`.

## Next objective

Build the next real capability increment without losing the Legacy constraints:
1. Inspect the exact v0.3.1 source tree and reproduce the owner-reported behavior.
2. Fix any verified defects in memory/consent/session handling before extending it.
3. Define a replaceable language-engine adapter and a benchmark harness; do not choose a model solely by parameter count.
4. Benchmark candidate tiny CPU models against the actual E8400/3 GB/Windows 7 environment. If the machine cannot run one within a safe memory budget, keep the engine optional and preserve the core.
5. Add portable export/import for settings, skills and user-approved memory. Do not place live personal database files in GitHub.

## Handoff rules

- ChatGPT: architecture, integration, implementation proposals and test review in this conversation.
- DeepSeek: optional implementation/review contributor through owner-mediated handoff.
- Claude: optional independent security and quality reviewer.
- Owner: GitHub uploads, local execution, approvals and final release decisions.

## Required report for every work round

- Files changed
- Behavior added or fixed
- Exact test commands and results
- Hardware/OS tested
- Known limitations
- Data migration impact
- Decision required from owner (yes/no)

## Next owner action

Keep this file and the repository index updated. For each AI conversation, save a sanitized transcript or summary under `conversations/<assistant>/` and add it to `conversations/index.csv`.
