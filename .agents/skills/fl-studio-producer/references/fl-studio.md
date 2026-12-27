# FL Studio interface and production workflow

## Capabilities and routes

Baseline: [FL-MCP 0.7.1 capability matrix](https://github.com/Rtur2003/FL-MCP/blob/fc76f5b6bb1c9c0f4cc1833585c585b909c1489a/docs/CAPABILITIES.md), [contract](https://github.com/Rtur2003/FL-MCP/blob/fc76f5b6bb1c9c0f4cc1833585c585b909c1489a/src/fl_mcp/data/contract.json), [Image-Line MIDI API](https://www.image-line.com/fl-studio-learning-content/fl-studio-online-manual/html/midi_scripting.htm), [Piano Roll API](https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/pianoroll_scripting_api.htm). All capabilities here are upstream evidence, not local validation.

| Job | Prefer | Boundary |
|---|---|---|
| State, transport, tempo | fl_status, fl_list, fl_transport | Inspect first; MIDI script runs in FL |
| Channels, inserts, sends, faders | fl_set, fl_list | Read current indices and routing |
| Plugin load | fl_ui load, then focused desktop | Browser matching can be ambiguous; verify identity |
| Plugin controls | fl_param | Only host-exposed parameters; read real units or normalized 0–1 |
| Drum steps | fl_steps | Grid convenience; explicit notes for irregular placement |
| Piano Roll | fl_notes | Script bridge, not MIDI API; verify applied |
| Whole score from explicit notes | fl_produce score | Validate supported template/channel types and round-trip |
| Playlist / automation clips | fl_produce edit | Saves/reloads via binary FLP, resets FL undo history |
| Offline rendering | fl_audio render with saved project | Windows hidden desktop; test plugin licenses/UI and isolation |
| Audio DSP / sample search | fl_audio, fl_library | Metrics, not guaranteed native audio to Astra |
| Sidechain | fl_mix sidechain for Fruity Limiter | Third-party sidechain inputs require tested routing/UI |
| Unsupported controls | fl_desk then WindowsMCP | Opt-in, verify focus, stop on ambiguity |

Get live schema before invoking. `fl_api(module="guide", query="compose")` and other playbooks are useful for schema and mechanics; prefer `compose`, `automation`, `plugins`, `safe`, `mix`, `deliver` as appropriate. Do not follow upstream genre composition or preset-first advice where it conflicts with fidelity to the author's original source. Do not load all 18 guides at once. A tool profile or newer release may hide/change functions.

Illustrative calls from the inspected contract (names/action values, not universal executable Python):

```text
fl_status(include="summary,probe")
fl_list(kind="plugins")
fl_api(module="guide", query="compose")
fl_transport(action="checkpoint")
fl_library(action="plugins", query="synthesizer")
fl_param(target="channel", index=<verified channel>, find="cat:Filter")
fl_produce(action="inspect", template=<saved flp or score>)
fl_produce(action="score", template=<saved template>, plan=<score JSON path>)
fl_audio(action="render", project=<saved flp>, fmt="wav", out_dir=<owned temp dir>)
fl_produce(action="audit", template=<saved flp>)
```

Check the result shape and source before depending on it. Some operations depend on desktop opt-in, registered presets, currently armed Piano Roll script or nonstandard FL build. Do not use raw calls to bypass undo/permissions. For multiple settings, use batch API only after identifying actual parameter names, units and effects. Plugin parameter calibration sweeps can change sound temporarily; perform on a disposable instance while stopped and verify restoration.

## Producer's project lifecycle

1. **Inspect and protect.** For existing projects, verify active title/path and that this is the intended project. Save a separate version or user-approved baseline. Preserve original recordings and dependencies. Never overwrite a template. Check `changed` on FL-MCP before writing; if user edited in parallel, reread the affected state and reconcile.
2. **Plan.** Create sections and roles from the musical brief, timebase and explicit note-level score. Prefer a core section first, then expand only after confirming sound and groove. Avoid using `fl_produce make` as the principal composer for a sketch: it generates genre material and may not preserve motifs.
3. **Use a tested template or create channels.** A named initialized instrument per role can be more reliable than raw third-party state injection. Choose matching available plugins, validate mixer routing and note names; FL's octave UI convention differs across hosts, so verify numeric MIDI note and audible register.
4. **Write notes in batches.** FL Piano Roll has PPQ, pitch, duration and expressive metadata. Keep an intermediate score with exact intended notes and beat times; use explicit origin and units. For `fl_notes`, upstream row order is `[midi_note, start_beat, length_beats, velocity]`. For upstream score channel events it is `[start, length, midi_note, velocity]`. Do not interchange them. Read score guide for limits, velocity units and format. Keep harmony solver disabled unless explicitly choosing it; FL-MCP 0.7.1 no longer automatically adjusts score harmony by default, but channel modes can still change note data. Validate readback. MIDI alone cannot preserve every FL-specific glide, automation or VST state.
5. **Arrange.** Create distinct patterns with intentional names and variations and place them in Playlist with section markers; don't treat Playlist tracks as instrument channels. Use score builder for compatible sampler/template workflows, or live loaded plugin + explicit pattern placement and tested edit route. A score's supported sampler/SoundFont channels do not imply arbitrary third-party plugin construction; preserve known plugin state through a real template/copy or load live and save.
6. **Automate.** Read target IDs and range, establish mapping (musical unit vs normalized 0–1), set desired values and validate playback. Prefer internal envelopes/LFO for recurring per-note gestures, macros for coordinated motion, and FL automation clips for song-position gestures, section changes, tempo and effects. Verify sync division, polarity, modulation depth, curve/tension and plugin parameter identity. FL's native slide notes do not automatically work for every VST; use tested portamento, pitch bend/MPE or note automation.
7. **Mix.** Assign independent mixer inserts, key bass ducking by kick as needed, use actual attack/release, and verify key signal and gain reduction. Try FabFilter/Valhalla only when installed and controllable. Stock effects are sufficient; do not claim generic automatic sidechain source selection. Do not place effects simply to fill a chain.
8. **Round-trip.** Save owned FLP and render. For edited clips or curves, require reported successful reload plus independent readback; FL undo restarts after a reload, and not every action is covered by the journal. Backup and rollback paths are different for live edits, Piano Roll notes and file edits. Reopen and verify edits survived, dependencies exist and audio is non-silent.

### Intermediate musical data contract (not an MCP API)

Use a private JSON or compact table when it helps repeatability: project ID, source hash, recording start time, tempo map/time signatures, section boundaries, roles, instrument intent, notes (MIDI integer, start/duration in beats, normalized or 0–127 velocity explicitly specified), per-note expressions, pattern identity, placement, automation target/version/unit/points, provenance, caveats. Map it into the real backend schema after checking that schema. Keep source timestamps distinct from musical score times. Do not rely on automatic quantization to align these two clocks. Retain genuinely irregular meter/tempo rather than force a generic grid.
