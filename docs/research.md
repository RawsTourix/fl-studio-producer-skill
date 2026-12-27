# Research report and interface decision

Research snapshot: 2026-12-27. This is a source audit, not a claim of successful testing on a Windows production workstation. Third-party feature claims below are attributed to upstream maintainers; exact local behavior must pass acceptance. The project does not vendor proprietary plugins, samples, music or upstream code.

## Executive decision

Adopt **FL-MCP** as the provisional main integration because it covers the most relevant production operations in a compact interface and has explicit evidence for routes beyond the MIDI scripting API. Keep the skill independent of backend details through capability discovery. Use **serum-mcp** optionally when Serum 2 sound-design controls need deeper access than FL exposes. Use a focused FL-MCP desktop path before a general desktop MCP. Use existing audio/DSP tools and render routes first; do not build a custom VST host or a monolithic MCP server until the acceptance suite identifies a concrete gap. The unknown critical path is audio returned to the running Astra agent.

The goal is an AI producer with a DAW, not an automatic track generator that replaces the user's creative ideas. The author's audio sketch supplies musical decisions; the agent performs sound design and arrangement in editable FL Studio project format. Generic genre generators and automatic harmony correction are not the default composition path.

## 1. Compare candidate FL Studio interfaces

| Candidate | Evidence and strengths | Limitations / decision |
|---|---|---|
| [Rtur2003/FL-MCP](https://github.com/Rtur2003/FL-MCP), [reviewed commit](https://github.com/Rtur2003/FL-MCP/tree/fc76f5b6bb1c9c0f4cc1833585c585b909c1489a), v0.7.1, MIT | 14 always-on tools + opt-in desktop, contract, 18 upstream guides, real-unit parameters/batches, note bridge, FLP score/clip edits, library index, DSP & hidden render, backups/rollback and live change feed. Maintainer reports 26/26 deep tests on FL 25.2.5 build 5319 with API 40 / Windows 11. | Many routes remain version- and plugin-dependent. Binary FLP edits save/reload and reset undo history; exact GUI and VST parameter coverage varies. JSON/metrics do not imply native audio. **Primary; validate locally.** |
| [rosasynthesiz/flstudio-mcp](https://github.com/rosasynthesiz/flstudio-mcp), MIT | Live MIDI bridge, patterns, mixer, Piano Roll, playlist, routing, mix checks, undo, optional Basic Pitch and screenshots; Windows/macOS. | README notes plugin/file loading and rendering UI-only, Windows manual MIDI setup. Broad catalog, useful alternative if FL-MCP bridge fails. **Fallback/reference.** |
| [Zierax/fl-studio-mcp](https://github.com/Zierax/fl-studio-mcp), README v1.4.0, MIT | Broad FL scripting coverage through virtual MIDI trigger/JSON or SysEx fallback; transport/mixer/notes and raw discovery; maintainer reports FL 21 / 2025 Windows tests. | Larger catalog (~164 tools per README) and still constrained by FL API; investigate effect of raw calls and file channel on safety. No comparable complete render/FLP/library evidence located in reviewed source. **Fallback for API coverage.** |
| [CryptoJones/FL-Studio-MCP-Server](https://github.com/CryptoJones/FL-Studio-MCP-Server), Apache-2.0 | Offline project read/write/diff with reverse-engineered FL 2025 playlist support, optional live Flapi and Piano Roll scripts. | FL 25.x template / format constraints, Python 3.11–3.12; runtime claims should be tested. **Alternative for offline FLP-specific work, not full production default.** |
| [PyFLP](https://github.com/demberto/PyFLP) | FLP parsing/editing library; useful for inspection/experiments, used by an alternative. | Undocumented binary formats, no direct synth audio or live DAW orchestration by itself. Use only when verified against target version and round-trip; not main dependency. |
| WindowsMCP / desktop automation | Can operate functions outside exposed API (complex GUI-only synth configuration, loading state). | Focus, menus, screen scaling, language, changing plugin GUI and interruption make it expensive/fragile; no concurrent mutations. **Last resort.** |

Avoid selecting by tool count or stars alone. FL-MCP's tool schemas are compact (upstream caps 16,250 JSON characters for the always-on catalog; README estimates about 4k tokens). Its `contract.json` records tool and bridge protocol but **not** stable output schemas, underlying FL raw API or CLI behavior. Upstream contract version 1.0.0 does not make package 0.7.1 itself a stable 1.0 release. Inspect the live installed contract; keep versions pinned initially, retest after changes. The primary interface decision is conditional on tests B/C in the skill.

### Evidence inspected in the FL-MCP repository

- [README](https://github.com/Rtur2003/FL-MCP/blob/fc76f5b6bb1c9c0f4cc1833585c585b909c1489a/README.md), [capability matrix](https://github.com/Rtur2003/FL-MCP/blob/fc76f5b6bb1c9c0f4cc1833585c585b909c1489a/docs/CAPABILITIES.md), [contract policy](https://github.com/Rtur2003/FL-MCP/blob/fc76f5b6bb1c9c0f4cc1833585c585b909c1489a/docs/CONTRACT.md), [tool contract](https://github.com/Rtur2003/FL-MCP/blob/fc76f5b6bb1c9c0f4cc1833585c585b909c1489a/src/fl_mcp/data/contract.json), [package dependencies](https://github.com/Rtur2003/FL-MCP/blob/fc76f5b6bb1c9c0f4cc1833585c585b909c1489a/pyproject.toml), [guides](https://github.com/Rtur2003/FL-MCP/tree/fc76f5b6bb1c9c0f4cc1833585c585b909c1489a/src/fl_mcp/data/guides).
- The library has optional audio/AI/listen extras (NumPy, SciPy, soundfile, Pedalboard, ONNX Runtime, etc.). Don't install all extras by default.
- Hidden render uses a separate Win32 desktop/project copy on Windows according to upstream. This is much closer to the required noninterrupting workflow than a sequence of visible clicks.
- The explicit score path lets the agent supply notes, tempo map, sections and automation rather than ask a genre engine to compose. File-edit path can place/edit playlist and several automation targets; precise support differs by FL release/template. Do not promise all plugin-state or automation cases from raw file access. The inspected compose playbook documents distinct coordinate/row formats, and v0.7.1 avoids enabling automatic harmony changes by default.
- The sound playbook prefers starting from known presets. Our producer workflow intentionally diverges for the user's preferred from-init synthesis, using upstream playbooks as tool mechanics, not creative policy.
- The safe playbook notes limitations of rollback, file reload, Piano Roll undo and real-unit knob calibration. A separate copy remains necessary; a checkpoint is not a universal transaction.

## 2. Official FL and VST interfaces

Primary FL documentation:
- [MIDI Scripting reference](https://www.image-line.com/fl-studio-learning-content/fl-studio-online-manual/html/midi_scripting.htm): controller scripts, channels, mixer, transport and exposed plugins, normalized values and optional display strings.
- [Piano Roll scripting](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/pianoroll_scripting_api.htm): score/note objects and PPQ scripting, different from the direct MIDI-controller API.
- [Exporting Audio and MIDI](https://www.image-line.com/fl-studio-learning-content/fl-studio-online-manual/html/fformats_save_export.htm): Windows command-line FL render.

The official API does not amount to complete DAW remote control: direct arbitrary Piano Roll writing, playlist clip manipulation, loading all plugins and rendering need other routes. FL-MCP combines controller scripts, Piano Roll scripting, file manipulation, CLI render and GUI. The skill maps actions accordingly instead of assuming a single API.

[VST3 parameters and automation](https://steinbergmedia.github.io/vst3_dev_portal/pages/Technical%2BDocumentation/Parameters%2BAutomation/Index.html) establishes host control of parameters the plugin exports; internal graph/matrix shapes may be opaque. [Spotify Pedalboard](https://github.com/spotify/pedalboard) offers VST3/AU hosting and MIDI render, useful for prototype-level isolated instrument auditions. [Pedalboard issue #394](https://github.com/spotify/pedalboard/issues/394) illustrates possible editor/host-threading challenges with some plugins; test rather than assume every plugin can render headlessly. [JUCE](https://juce.com/) and VST3 SDK are potential lower-level host implementation paths, not required dependencies at this stage. Verify plugin state round-trip into FL, especially parameter scaling, plugin ID/version, external dependencies and sample timing.

### Serum-specific finding

[Celian-mrc/serum-mcp](https://github.com/Celian-mrc/serum-mcp) (MIT; package 0.1.0 alpha, [reviewed commit](https://github.com/Celian-mrc/serum-mcp/tree/7d76936897e80f1b46aa4e111d4f2da67b457acb)) provides a typed mapping into a reverse-engineered Serum 2 preset format. [README](https://github.com/Celian-mrc/serum-mcp/blob/7d76936897e80f1b46aa4e111d4f2da67b457acb/README.md), [parameter schema](https://github.com/Celian-mrc/serum-mcp/blob/7d76936897e80f1b46aa4e111d4f2da67b457acb/docs/PARAMETER_SCHEMA.md) and [server](https://github.com/Celian-mrc/serum-mcp/blob/7d76936897e80f1b46aa4e111d4f2da67b457acb/src/serum_mcp/server.py) explain its boundaries and provenance. It allows from-init patch generation, edit, describe and parameter lookup without a second LLM; no DAW interaction, no audio audition, no MIDI. It may write external wavetables/sample dependencies. It is valuable as an optional synth authoring module, paired with FL playback/render and verified state loading. Serum 1 needs a different route. No need to adopt a separate paid AI preset generator.

## 3. Audio understanding and prompts (official OpenAI)

Sources inspected:
- [Introducing GPT-6.3 Astra](https://openai.com/index/introducing-gpt-6-3-astra/), [API model](https://developers.openai.com/api/docs/models/gpt-6.3-astra), [audio understanding](https://developers.openai.com/api/docs/guides/audio-understanding), [ChatGPT help](https://help.openai.com/en/articles/20001743-analyze-uploaded-audio-with-audio-understanding).
- [Using GPT-6.3](https://developers.openai.com/api/docs/guides/latest-model?model=gpt-6.3-astra), [prompt engineering](https://developers.openai.com/api/docs/guides/prompt-engineering), [Responses schema](https://developers.openai.com/api/reference/resources/responses/methods/create).
- [Codex audio attachment implementation PR 59234](https://github.com/openai/codex/pull/59234), [duration budgeting PR 59268](https://github.com/openai/codex/pull/59268), [Codex changelog](https://learn.chatgpt.com/docs/changelog).
- [Codex MCP](https://learn.chatgpt.com/docs/extend/mcp?surface=cli), [skill discovery](https://learn.chatgpt.com/docs/build-skills), [MCP audio result spec](https://modelcontextprotocol.io/specification/2025-11-25/server/tools).

Native audio perception makes a producer feedback loop plausible, but audio timing may be estimated, overlaps missed and music-specific competence is not established by the official capability announcement. The research did not find proof of automatic native audio perception of a local MCP result in the installed Codex CLI. Test it rather than assume file paths or a tool named listen send audio. API audio input is a distinct path and can carry extra billing; local MCP control does not mean the selected model runs locally.

Adapt the official prompting approach: role + concrete outcome, evidence/provenance, tool choices and safety constraints, verification and bounded independent judgment. Progressive skill references reduce context and avoid repeating huge instruction sets. Compare prompt variants with held-out sketches, authors' assessments and measured resource usage instead of claiming specific token savings. Use the same model/same reasoning effort for baseline comparison where possible. No need for a separate AI provider or second model call inside each MCP tool.

## 4. Deterministic audio support

Use existing FL-MCP audio and library primitives first. In a measured fallback, use [librosa beat tracking](https://librosa.org/doc/latest/_modules/librosa/beat.html), NumPy/SciPy/soundfile and optional [Basic Pitch](https://github.com/spotify/basic-pitch). Beat/pitch/transient estimators are useful for exact measurements and candidate features; Basic Pitch works best on one instrument at a time. Neither can reliably infer author intention or all simultaneous roles in a vocal sketch. Generic source separation models trained on conventional mixes do not guarantee beatbox separation. No mandatory denoising, quantization, pitch correction, or genre-driven replacement.

## 5. Proposed component architecture

```mermaid
flowchart TD
    U[Author and original audio] --> A[Codex / Astra]
    A --> S[Producer skill and compact working score]
    S --> F[FL-MCP: primary DAW bridge]
    S --> P[Optional Serum 2 preset MCP]
    S --> D[Local audio / library analysis]
    P --> F
    F --> FL[FL Studio and installed instruments]
    FL --> R[Saved-copy background FL render]
    S -. tested fallback .-> V[Isolated VST host]
    V --> R2[Short candidate audio]
    R --> Q[Verify and compare]
    R2 --> Q
    D --> Q
    Q -->|native audio if confirmed; otherwise measured or user feedback| A
    FL --> O[Verified editable FLP and linked assets]
```

Primary workflow: discover → protect project → assess audio and intended form → explicit musical score → controlled sound design and shortlist → audition core groove → arrange and automate → mix and render → reopen/verify → clean owned temporary files. Keep one DAW writer; isolated workers are conditional. Keep the same creative model for reasoning rather than make a separately billed model orchestrate every backend call.

## 6. Implementation status and decision gates

This first repository iteration contains the skill, references, and a minimal diagnostic MCP audio server. No FL Studio or Serum installation/configuration has been performed; upstream source inspected but not executed on the user's workstation. The probe has a real local MCP-protocol test (SDK client received native audio content, decoded valid WAV and matched three randomized expected sequences). That only validates the probe, not Astra's ability to hear it. No audio content from user was included in the repository.

Next priority: (A) verify real Codex audio attachment and MCP return; (B) validate FL-MCP on target Windows build; (C) make a scratch editable FLP with note placement, automation and isolated WAV render; (D) determine Serum generation/control/state transfer; (E) test the user's original beatbox, document quality metrics and actual budget. Add a production audio-return bridge or adapter only if the probe confirms the client can consume it and there is a demonstrated need. If primary tool fails a gate, choose the small verified fallback, not a speculative complete rewrite.
