# Model registry source evidence — ASHA v0.3.1

- Lite candidate: [`Qwen/Qwen3.5-0.8B`](https://huggingface.co/Qwen/Qwen3.5-0.8B/tree/2fc06364715b967f1860aea9cf38778875588b17), pinned revision `2fc06364715b967f1860aea9cf38778875588b17`; upstream page reports Apache-2.0, 0.8B parameters and a 1.77 GB repository snapshot. The model card describes prototype/research/development-oriented uses.
- Standard candidate: [`Qwen/Qwen3.5-4B`](https://huggingface.co/Qwen/Qwen3.5-4B/tree/851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a), pinned revision `851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a`; upstream page reports Apache-2.0, 4B parameters and a 9.34 GB repository snapshot.
- Snapshot sizes are download/repository sizes, **not RAM/VRAM requirements**. They do not prove compatibility with llama.cpp, Windows 7, or ASHA benchmarks.
- Both entries are metadata candidates only; local complete-snapshot hashes are not available in this package, so `load_allowed=false`. Do not load either model until a local snapshot manifest, per-file hashes, runtime compatibility tests, hardware benchmarks and owner approval are recorded. No quantized derivative is implicitly approved.
