# ASHA Legacy Lite 0.2.0 — Validation Report

## Checks performed in the build environment

- Unit tests: **20 passed, 0 failed** using Python 3.13.5 on Linux.
- Python grammar compatibility: all `.py` files parsed with `ast.parse(..., feature_version=(3, 8))`.
- Tkinter module import: passed in the build environment.
- Workspace path traversal checks: passed, including Windows-style `..\\` path input.
- Memory tests: consent-required write, revocation-gated retrieval, deletion, deletion after older revoked consents, and restart session-resume tests passed.
- External URL rejection in local model adapter: passed.

## Not verified

- The package has **not** been executed on the user's actual Windows 7 SP1 / Core 2 Duo / 3GB RAM computer.
- Python 3.8.10 on Windows 7 was not available in the build environment. Grammar validation is not a substitute for a real CPython 3.8 Windows run.
- Tkinter rendering, Persian glyph shaping, and screen layout have not been visually verified on Windows 7.
- No LLM model or inference runtime is included; free-form generative conversation is not available in default mode.
- PDF, DOCX, XLSX, image, audio, video, OCR, third-party skill execution, and automatic model training are not implemented in 0.2.0.
- CPU/RAM/latency on the target machine have not been measured.

## Release classification

Runnable local core / early MVE. **Not the finished all-purpose ASHA product and not yet a general-purpose AI competitor.**
