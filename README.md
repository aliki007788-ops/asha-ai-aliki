# ASHA v0.3.1 — Minimal security and contract patches

**Status:** `PROPOSED_FOR_CLAUDE_PATCH_REVIEW`  
**Owner approval of OQ-1..OQ-5:** received (recommendations accepted)  
**Product code:** none  
**Runtime security tests:** not run  

## Main changes
- N-01..N-07 and N-10 patched at schema/architecture level.
- Shared operation request/response envelope applied across the five contracts.
- Machine-readable state-transition table added.
- Deletion authorization issuer and one-time target-bound authorization added.
- Sandbox hard resource ceilings and inherited capability broker pipe declared.
- `models/registry.json` populated with pinned upstream Qwen3.5-0.8B and Qwen3.5-4B candidate entries. Both remain `load_allowed=false` until local snapshot hash, runtime test, hardware benchmark and owner approval.
- OQ-1..OQ-5 recorded as owner-approved in `DECISIONS.md`.

## Contents
- `ASHA_MASTER.md`, `DECISIONS.md`, `HANDOFF.md`, `ISSUES.md`.
- `contracts/*.schema.json` — JSON Schema Draft 2020-12.
- `contracts/state_transition_table.json`.
- `contracts/examples/EX-01.json` ... `EX-14.json`.
- `models/registry.json` and `models/registry.schema.json`.
- `SHA256SUMS.txt`, `VALIDATION_REPORT.md`.

## Important limitation
Passing schema/example validation does not prove security enforcement. Authenticated transport, immutable UI proofs, atomic grant consumption, broker isolation, deletion completeness and OS sandbox quotas require runtime implementation and independent tests. Windows 7 sandboxed code execution remains disabled pending real-machine validation.
