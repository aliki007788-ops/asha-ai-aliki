# Validation report — ASHA v0.3.1

- JSON Schema Draft 2020-12: 6 schema documents passed meta-schema validation.
- Model registry: schema validation passed; both Qwen entries remain candidates with `load_allowed=false`.
- Examples: 14 machine-readable examples checked.
- Envelopes: 28 request/response envelopes passed common envelope validation.
- Payloads: 28 request/expected-response payload checks passed, including expected negative fixtures.
- C-01..C-07: represented in contracts/examples; runtime enforcement remains unimplemented and unproven.
- N-01..N-07 and N-10: patched at contract/schema level; runtime tests remain required.
- M-09: forensic/out-of-band deletion (backups, swap, filesystem journal, exported copies) remains explicitly DEFERRED.
- OQ-1..OQ-5: owner-approved and recorded in ADR-047.
- No product runtime or security integration tests were run. Passing schema/example validation is not proof of sandbox, principal-authentication, IPC, atomicity or deletion security.
