# FL Studio Producer Skill

A local, model-agnostic agent skill for producing editable FL Studio projects from musical ideas, including original beatbox recordings, humming, MIDI and existing projects. Designed for GPT-6.3 Astra in Codex, with fallbacks for agents without native audio input.

**Status: research-backed skill with tested portable bootstrap helpers, not a tested end-to-end Windows integration.** The upstream interfaces have been inspected; the Windows/FL Studio/Serum and Codex audio-return tests still need to run on a real production workstation.

## Design

- Treat a recording as a musical sketch, not a rigid transcription.
- Use FL-MCP as the first-choice DAW interface, pending local acceptance tests.
- Design sounds from an initialized synthesizer patch where practical. Serum 1 is the primary Serum compatibility target (VST2/VST3 as actually installed); no synth is mandatory. No Serum 2 upgrade or serum-mcp dependency is required.
- Keep music editable: notes, instruments, automation, mixer routing and effects inside the FLP.
- Use deterministic local analysis and short audition renders to support the producer's judgment, not replace it.
- Keep the skill usable for environment deployment, library inventory, production, revisions and handoff.

## Get started

Clone this repository and open Codex in its root. Its project-scoped skill is discoverable under [`.agents/skills/fl-studio-producer`](.agents/skills/fl-studio-producer/SKILL.md). Invoke it explicitly with `$fl-studio-producer`.

For reuse in another music workspace, copy only the complete skill directory to that workspace's `.agents/skills/` or to your user-level `$HOME/.agents/skills/`. Do not copy only SKILL.md; its relative references are required. The installed skill can guide setup even when no FL MCP tool is connected yet.

Example requests:

- `$fl-studio-producer Check my environment and set up only the missing components safely.`
- `$fl-studio-producer Inventory my Serum preset banks and sample packs; make recommendations, do not delete anything.`
- `$fl-studio-producer Analyze my attached original beatbox sketch and reconstruct its intended arrangement in FL Studio, using Serum where appropriate.`
- `$fl-studio-producer Improve the bass sound and sidechain in a copy of this existing project; keep the musical idea intact.`

Read [environment setup](.agents/skills/fl-studio-producer/references/setup.md) before installing anything. Run the [acceptance suite](.agents/skills/fl-studio-producer/references/acceptance.md) before claiming a working audio-feedback pipeline. Never upload private recordings or plugin libraries to this public repository.

## One-pass local Windows setup and test

- [Codex bootstrap prompt (Russian)](prompts/bootstrap-windows.md) — paste into the local Codex session from the repository root.
- [Windows deployment runbook](docs/local-bootstrap.md) — inventory, scoped approval, setup, real acceptance gates, resume checkpoint and cleanup.
- [Private run report template](templates/run-report.json) and [report consistency checker](scripts/check_run_report.py) — record actual evidence, not just installation status.
- [Read-only preflight](scripts/preflight.py) — gathers bounded workstation/FL/plugin candidates with standard-library Python. Confirm paths and versions in FL itself.
- [Field-test notes](docs/field-tests/README.md) — contribute reproducible, sanitized results after real tests.

From the repository root with Python 3.10+ available (no third-party dependencies for the first test):

```powershell
python tests/test_bootstrap_helpers.py
python scripts/preflight.py --help
python scripts/check_run_report.py templates/run-report.json
```

Run `python tests/test_audio_probe.py` only in an environment where the MCP Python SDK is installed. This verifies protocol serialization, **not** Astra's audio perception. No Windows/FL/Serum configuration is changed by these tests.

## Research and decisions

- [Research, sources and interface selection](docs/research.md)
- [Astra audio/prompting and capability boundaries](.agents/skills/fl-studio-producer/references/astra-audio.md)
- [FL Studio interface and workflow](.agents/skills/fl-studio-producer/references/fl-studio.md)
- [Beatbox interpretation](.agents/skills/fl-studio-producer/references/beatbox.md)
- [Sound design, sampling and library inventory](.agents/skills/fl-studio-producer/references/sound-design.md)
- [Rendering, mixing and resource management](.agents/skills/fl-studio-producer/references/verification.md)
- [Acceptance tests](.agents/skills/fl-studio-producer/references/acceptance.md)

The repository contains instructions and research, not a replacement DAW, a proprietary plugin, a licensed sound library or a separate music model. All third-party components remain independent.
