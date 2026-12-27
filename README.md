# FL Studio Producer Skill

A local, model-agnostic agent skill for producing editable FL Studio projects from musical ideas, including original beatbox recordings, humming, MIDI and existing projects. Designed for GPT-6.3 Astra in Codex, with fallbacks for agents without native audio input.

**Status: research-backed initial skill, not a tested end-to-end integration.** The upstream interfaces have been inspected; the Windows/FL Studio/Serum and Codex audio-return tests still need to run on a real production workstation.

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

## Research and decisions

- [Research, sources and interface selection](docs/research.md)
- [Astra audio/prompting and capability boundaries](.agents/skills/fl-studio-producer/references/astra-audio.md)
- [FL Studio interface and workflow](.agents/skills/fl-studio-producer/references/fl-studio.md)
- [Beatbox interpretation](.agents/skills/fl-studio-producer/references/beatbox.md)
- [Sound design, sampling and library inventory](.agents/skills/fl-studio-producer/references/sound-design.md)
- [Rendering, mixing and resource management](.agents/skills/fl-studio-producer/references/verification.md)
- [Acceptance tests](.agents/skills/fl-studio-producer/references/acceptance.md)

The repository contains instructions and research, not a replacement DAW, a proprietary plugin, a licensed sound library or a separate music model. All third-party components remain independent.
