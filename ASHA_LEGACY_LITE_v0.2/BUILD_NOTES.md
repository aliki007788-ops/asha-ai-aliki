# Build notes — ASHA Legacy Lite 0.2.0

## Target
- Windows 7 SP1 x64 compatibility target.
- CPython 3.8.10 x64 target on Windows 7.
- Standard library only; no third-party runtime dependency.
- Target reference hardware: Intel Core 2 Duo E8400, 3 GB RAM, NVIDIA GeForce 210 (reported 1 GB).

## Scope
This is a low-resource, extensible local assistant core with a Tkinter GUI and CLI fallback. It includes SQLite sessions, explicit-consent memory, preference examples, a safe calculator, restricted workspace file access, text helpers, CSV descriptive statistics, JSON validation, and an optional localhost OpenAI-compatible model adapter.

## Important honesty boundary
No language model weights are bundled. The default engine is not an LLM and does not provide free-form general reasoning. User preference examples are retrieval/context data, not model-weight training. Image/audio/video/PDF/Office ingestion and third-party skill execution are not yet implemented.

## Security boundaries
- No shell execution, Python eval, or arbitrary plugin loading.
- Workspace path checked after realpath resolution.
- Workspace file size limit: 256 KiB.
- Local model adapter permits only loopback HTTP endpoints.
- Memory writes require active explicit consent (up to 30 days).
- SQLite secure_delete and VACUUM are best-effort for managed DB pages; backup, swap, SSD wear-leveling, and external copies are out of scope.

## Validation
Run `python -m unittest discover -s tests -v` on the target Python runtime. On non-Windows development hosts, run the same suite there too, but do not treat that as Windows 7 compatibility proof. Perform a separate manual test on the actual E8400 / Windows 7 system.
