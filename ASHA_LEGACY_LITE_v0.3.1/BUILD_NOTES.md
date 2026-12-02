# Build notes — ASHA Legacy Lite 0.3.1

## Target hardware
- Windows 7 SP1 x64 compatibility target.
- Intel Core 2 Duo E8400, 2 cores / 2 threads.
- 3 GB RAM; approximately 842 MB available at the time of user measurement.
- NVIDIA GeForce 210, 1 GB reported adapter memory; not used for modern LLM acceleration.

## Runtime
- CPython 3.8.10 x64 target on Windows 7.
- Standard-library-only core.
- Tkinter for GUI.
- Optional `pypdf` only for text-based PDF extraction; OCR is not provided.

## Added in 0.3.1
- DOCX read/write via ZIP + XML.
- XLSX read/write via ZIP + XML, first-sheet focus, max 50,000 cells.
- User-selected import of supported document formats into workspace, max 12 MB.
- Limited Persian deterministic intent handling.
- Host memory/disk profile.
- Local model adapter blocks proxies and redirects and accepts literal loopback IP addresses only.
- Fixed exact parsing of memory consent revocation commands.

## Security boundaries
- No shell execution, Python eval, or arbitrary plugin loading.
- Workspace paths are canonicalized and constrained.
- Only supported file extensions and bounded file/archive sizes are accepted.
- DTD/entity declarations in Office XML are rejected.
- DOCX/XLSX imported content is treated as data; macros are never executed.
- Local model endpoint is loopback-only; redirects and proxy environment variables are not used.
- Memory writes require active explicit consent (up to 30 days).
- SQLite secure_delete and VACUUM are best-effort; backups, swap, SSD wear-leveling and external copies are out of scope.

## Validation rules
- Run `python -m unittest discover -s tests -v`.
- Parse every Python file with Python 3.8 grammar.
- Validate DOCX and XLSX round-trips with independent readers where available.
- A Linux test run does not prove Windows 7 compatibility. Manual verification on the actual E8400 / Windows 7 computer remains required.


## v0.3.1 UI patch

Chat transcript now supports mouse selection, Ctrl+C, Ctrl+Insert, Ctrl+A, right-click copy menu, and explicit copy buttons. Keyboard edits, paste and cut are blocked.
