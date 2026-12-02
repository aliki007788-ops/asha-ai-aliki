# ASHA Legacy Lite 0.3.0 — Validation Report

## Automated checks completed in the build environment

- Unit tests: **39 passed, 0 failed**.
- Python source grammar: all `.py` files parse with Python 3.8 grammar (`ast.parse(feature_version=(3, 8))`).
- DOCX write/read round-trip: passed.
- DOCX independent-reader check using python-docx in the build environment: passed.
- XLSX write/read round-trip: passed.
- XLSX interoperability: files created by ASHA opened with openpyxl; workbooks created by openpyxl were read by ASHA — passed.
- Local model adapter: external host, credentials, query parameters, `localhost` alias and HTTP redirects rejected — passed.
- Workspace import: allowed document import passed; executable extension rejected.
- Persian deterministic calculation intent and exact consent-off command routing passed.

The development-only libraries used for cross-reader validation are **not runtime dependencies** and are not included in this package.

## Not verified

- The package has **not** been executed on the user's actual Windows 7 SP1 / Core 2 Duo E8400 / 3GB RAM computer.
- Python 3.8.10 on Windows 7 was not available in the build environment. Grammar validation is not a substitute for a real CPython 3.8 Windows run.
- Tkinter rendering, Persian glyph shaping, and screen layout have not been visually verified on Windows 7.
- No LLM model or inference runtime is included; free-form generative conversation is not available in default mode.
- PDF text extraction requires optional pypdf and has not been verified on the user's system; scanned PDF OCR is not provided.
- CPU/RAM/latency on the target machine have not been measured.
- Image, audio, video, OCR, third-party skill execution, and automatic model training are not implemented.

## Release classification

A local assistant core with practical deterministic tools and DOCX/XLSX document handling, plus a secured optional loopback model adapter. **Not the finished all-purpose ASHA product and not yet a general-purpose AI competitor.** Manual verification on the target Windows 7 computer remains required.
