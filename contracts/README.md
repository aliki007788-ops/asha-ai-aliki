# ASHA v0.3.1 — Contract schema registry

The five v0.3 contracts are canonical **JSON Schema Draft 2020-12** documents (`*.schema.json`). The former v0.2 YAML pseudo-schema files are superseded and must not be used as implementation authority.

- `common.schema.json`: shared definitions and trusted transport context.
- `cognitive_core.schema.json`
- `memory_api.schema.json`
- `skill_runtime.schema.json`
- `adaptive_router.schema.json`
- `evolution_api.schema.json`
- `examples/`: 12 machine-readable request/response cases plus manifest.

All service requests use versioned envelopes. Authenticated principal context is injected out-of-band by a trusted local transport; it is not accepted from untrusted payload fields. `user_scope` is always derived from that context. JSON Schema validates shape; security invariants such as atomic grant consumption, trusted UI identity, descriptor-derived permissions, manifest enumeration and sandbox enforcement must also be tested at runtime.

## Validation

Use a JSON Schema Draft 2020-12 validator and register `common.schema.json` at `https://asha.local/contracts/v0.3.1/common.schema.json`. Format checking should be enabled. For each example, resolve `request_schema_ref` and `expected_schema_ref` to the corresponding contract `$defs` and validate the payloads. A schema-valid example does not prove its runtime security invariant; those remain acceptance tests.

Canonical hashing of action inputs MUST use RFC 8785 JSON Canonicalization Scheme (JCS), reject duplicate object keys and non-JSON numeric values, then SHA-256 the canonical UTF-8 bytes.
