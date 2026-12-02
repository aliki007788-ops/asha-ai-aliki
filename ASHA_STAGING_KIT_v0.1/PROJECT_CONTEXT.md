# ASHA — Project Context

## Vision

Build ASHA as an independent, general-purpose, multi-skill AI product for the public: conversational, reasoning-capable, extensible, learnable through controlled memory and skill improvement, economical, and adaptable to weak and powerful hardware.

The governing principle is: **All-purpose capability is the goal; lightweight execution is the method.**

ASHA must not require ChatGPT, DeepSeek, Claude, or a paid external API for its core local operation. Open-weight local models and replaceable engines may be used. The project must be honest about capability limits on very weak machines.

## Required capability families

1. Conversation, language understanding and reasoning
2. Research, retrieval and knowledge management
3. Programming, code review, testing and debugging
4. PDF, Word, Excel, CSV, JSON and data analysis
5. Creative writing and content generation
6. Image understanding and generation through optional engines
7. Speech recognition and speech generation through optional engines
8. Planning, task management and safe automation
9. Persistent memory with user consent, review and deletion
10. Installable skills and replaceable model/runtime adapters

These are product goals, not a claim that every feature already exists in the Legacy Lite build.

## Hardware reference — owner-reported

- OS: Microsoft Windows 7 Ultimate SP1, build 7601, x64
- CPU: Intel Core 2 Duo E8400 @ 3.00 GHz, 2 cores / 2 logical processors
- RAM: 3 GB installed; approximately 708–842 MB available in reported snapshots
- GPU: NVIDIA GeForce 210, 1 GB reported by System Information/DxDiag
- Python: 3.8.10 x64
- Disk free: approximately 14.3 GB in the reported system snapshot

Design implication: use a small native local core and optional, replaceable engines. Do not assume modern GPU acceleration, AVX/AVX2, or enough RAM for 0.8B/4B models on this reference system. A local language model must be benchmarked on the actual device before it is advertised as supported.

## Current observed/reported state

- ASHA Legacy Lite v0.3.1 was reported uploaded to the existing GitHub repository and launched on the owner’s Windows 7 machine.
- The interface showed `offline-core` and `language_model_active: false`.
- `/status` and `/system` reported OS/CPU/RAM/disk details.
- `/skills` listed calculator, CSV, document, JSON, local memory, text tools and file tools.
- The owner reported successful `/consent`, `/remember`, `/memories`, and retrieval after closing and reopening the application.
- The owner also reported successful `/consent-off-delete` followed by no retrievable memory.

Important: these results are reported by the owner from the running application; they are not independently reproduced here. The app is a local core, not yet a full general-purpose language model assistant.

## Development rules

- Keep the existing architecture and contracts; do not casually rewrite them.
- Build actual capabilities; do not present Echo, fixed commands or simple extraction as general intelligence.
- Separate shared core from hardware-specific engines.
- Preserve portability of memory and skills when moving from Legacy to Standard/Advanced.
- Default-deny permissions; require user approval for external side effects.
- Treat every model, skill and plugin as replaceable and versioned.
- Measure memory, CPU, latency, quality and failure rates on target hardware.
- Mark all untested behavior as unverified.

## Release tracks

- Legacy Lite: minimum-resource local core for old Windows/CPU-only machines; capability limits are explicit.
- Standard: ordinary modern PCs with more RAM and optional light GPU.
- Advanced: high-RAM/GPU or home-server deployment, with heavier language, vision and audio engines.

All tracks should share compatible data formats, contracts, skill manifests and export/import mechanisms.
