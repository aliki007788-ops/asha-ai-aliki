# ASHA Legacy Lite 0.3.1 — Validation Report

## Automated checks
- Python compilation: passed.
- Unit tests: 39 passed, 0 failed.
- GUI source compilation: passed.
- Python 3.8 grammar compatibility check: performed separately with AST feature_version=8.

## GUI copy patch
- Chat transcript now uses a selectable Text widget.
- Text editing, cut and paste are blocked by a key guard / virtual-event bindings.
- Copy selected text and copy all conversation actions are provided as buttons.
- Right-click menu provides both copy actions.
- Ctrl+C, Ctrl+Insert and Ctrl+A are handled.

## Not verified here
- Interactive clipboard integration on Windows 7 SP1.
- Actual performance on the user's Core 2 Duo E8400 / 3GB RAM device.
- Local LLM inference (no model is bundled).

The 39 automated tests cover existing core, storage, document and engine-security tests. They do not prove GUI clipboard behavior on Windows; that requires the user's device test.
