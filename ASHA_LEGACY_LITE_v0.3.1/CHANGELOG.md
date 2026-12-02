# Changelog

## 0.3.1 — Chat Copy & Read-only Selection

- Added explicit buttons to copy selected chat text and the full conversation.
- Added right-click context menu for chat copy actions.
- Added Ctrl+C, Ctrl+Insert and Ctrl+A support in the chat transcript.
- Kept the transcript selectable while blocking edits, paste and cut.
- Preserved existing chat, storage, document and engine behavior.


## 0.3.0 — Document Skills & Safer Local Engine

- Added standard-library DOCX text extraction and DOCX export.
- Added standard-library XLSX reading and XLSX export using inline strings.
- Added a user-selected file import flow for TXT, MD, CSV, JSON, LOG, DOCX, XLSX and PDF into the bounded workspace.
- Added optional PDF text extraction through separately installed `pypdf`; no OCR is claimed.
- Added `/doc`, `/pdf`, `/docx`, `/xlsx`, `/import`, `/export-docx` and `/export-xlsx` commands.
- Added limited Persian natural-language routing for calculator, extractive summary and word count requests.
- Added `/system` resource profile using standard-library APIs.
- Fixed command parsing so `/consent-off` and `/consent-off-delete` no longer match the `/consent` grant command.
- Hardened local model adapter: literal loopback IPs only, proxy use disabled, HTTP redirects blocked, and request/response sizes capped.
- Added GUI document import and preview.
- Expanded automated tests for document round trips, import restrictions and consent command routing.

## 0.2.0 — ASHA Legacy Lite Core

- Added lightweight Tkinter desktop UI and CLI fallback.
- Added resumable SQLite sessions with absolute and idle expiration.
- Added explicit-consent memory with 30-day maximum consent window.
- Added memory retrieval gating after consent revocation.
- Added deletion of all managed memory records for the local scope when requested.
- Added explicit user preference examples (`/teach`); no model-weight training implied.
- Added safe calculator, restricted workspace I/O, text statistics, extractive summary, CSV descriptive analysis, and JSON validation.
- Added optional loopback-only OpenAI-compatible model adapter.
- Added 20 unit tests.

## 0.1.0

- Previous bootstrap prototype; superseded by this package.
