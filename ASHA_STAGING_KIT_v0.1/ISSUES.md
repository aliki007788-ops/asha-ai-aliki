# ISSUES — ASHA Staging

| ID | Severity | Issue | Status |
|---|---|---|---|
| STG-I01 | HIGH | Repository visibility was shown as Public in an earlier screenshot; current visibility must be checked before conversation archives or private data are uploaded. | OPEN |
| STG-I02 | HIGH | No direct automatic sync exists between ChatGPT/DeepSeek/Claude conversations and GitHub in the current workflow. | KNOWN LIMITATION |
| STG-I03 | HIGH | The target Windows 7 machine has only 3 GB RAM and about 0.7–0.8 GB free in reported snapshots; modern LLM inference may not fit. | OPEN / BENCHMARK |
| STG-I04 | HIGH | Vercel function filesystem is not a durable database location. | DESIGN CONSTRAINT |
| STG-I05 | MEDIUM | Full raw conversation logs may contain credentials, personal information or copyrighted/third-party material; sanitize before commit. | OPEN |
| STG-I06 | MEDIUM | Large model weights and generated binary artifacts can bloat Git history. | DESIGN CONSTRAINT |

Add one row per verified defect. Do not close an issue without a reproduction or test result.
