# MIGRATION TO HOSTING OR HOME SERVER

## Goal

Move ASHA from temporary GitHub staging and the old Windows 7 device to a home server or hosting environment without losing approved memories, skills, settings, project history or release reproducibility.

## Keep these layers separate

1. **Source of truth:** Git repository (source code, contracts, docs, tests, sanitized conversation history, manifests).
2. **Runtime state:** database and user files in a persistent data store (local SQLite for Legacy; server database such as PostgreSQL for a multi-user server deployment).
3. **Large artifacts:** model weights, embeddings, generated media and backups in a dedicated artifact/object store or controlled file storage; do not put them in ordinary Git history.
4. **Secrets:** environment variables or operating-system/server secret store; never in Git.

## Portability requirements before migration

- Database schema migrations are versioned and tested.
- Export/import is implemented for user-approved memory, preferences, skills, settings and required metadata.
- Exports have a manifest with schema version, timestamp, item count and SHA-256 hashes.
- A restore test is performed on a clean target machine.
- File paths are relative or stored as managed artifact references, not absolute Windows paths.
- Model registry entries include model ID, source, exact revision, license, quantization, runtime compatibility and SHA-256.
- Skills declare version, dependencies, permissions and checksum.
- The same contracts and acceptance tests run on desktop and server profiles.

## Suggested migration sequence

1. Freeze a tagged release and record the commit hash.
2. Create an encrypted backup of the runtime database and managed user files outside GitHub.
3. Export portable memory/skills/settings through the ASHA export interface.
4. Verify hashes and record a migration manifest.
5. Provision the home server and persistent database/storage.
6. Install the same ASHA release and apply schema migrations.
7. Import the encrypted/portable backup through the restore tool.
8. Run health checks, isolation tests, memory retrieval/deletion tests and skill permission tests.
9. Compare record counts and hashes; do not switch production until restore is proven.
10. Keep the old machine backup read-only until owner approves retirement.

## Vercel staging note

Vercel can host the web interface and suitable stateless API functions. Its function filesystem is read-only apart from temporary `/tmp` scratch storage, so it must not be used as the durable home of SQLite or user files. Connect a persistent database/object store. Later, the same backend can be moved to a home server if the storage and engine interfaces remain portable.

## Home-server target

The final home-server OS, CPU, RAM, GPU, database and deployment method are intentionally not fixed yet. Select them only after the ASHA workload and model benchmark results exist.
