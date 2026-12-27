# Sound design, sample selection and library inventory

## Instrument choice

Favor the simplest available controllable instrument that fits the role. For drums and one-shots, FL Sampler or an equivalent is normally sufficient. For synthesized tones prefer the installed Serum 1 if suitable; choose another available stock or VST synth (3x Osc, Sytrus, Harmor where licensed, etc.) if that lowers complexity or better fits the sound. Do not require Serum, FabFilter or Valhalla, or silently substitute a different sound. Prefer an initialized patch and intentional synthesis over searching hundreds of genre presets. Existing presets are useful when requested or when they already solve the problem.

### Design from a sound target

Translate audible intent into a small spec before touching knobs:

- Role, pitch range, relative loudness, mono/polyphony/voice behavior and glide.
- Source (sine/triangle/saw/pulse, wavetable, FM, noise, sample or mixed layers).
- Envelope topology, transient and body, harmonics/formant motion, stereo image.
- Modulations (wave position, filter, amplitude, pitch, drive, rate, phase, depth), per-note vs tempo-synced vs section-level.
- Effects necessary to solve a defined problem; desired behavior in the arrangement.

For a Reese-like bass, start with detuned oscillators and controlled filter/midrange movement; add a separate stable sub if the musical role warrants it. Use mono low end, but check phase and crossover between layers. For a wobble/growl, map heard rate and accent to tempo-synced or free modulation, not random wobble. For a sub, prioritize pitch and stable envelope over unnecessary effects. For plucks/leads/pads, use envelope and register to establish function before FX. These are starting hypotheses, not fixed recipes or presets.

## Programmatic synth control: choose the narrowest route

1. **FL Studio live controls.** Enumerate the loaded plugin and parameter subset using FL-MCP `fl_param`. FL's official Plugins module exposes count/name/get/set normalized parameters; some return displayed values. [VST3 Parameters and Automation](https://steinbergmedia.github.io/vst3_dev_portal/pages/Technical%2BDocumentation/Parameters%2BAutomation/Index.html) lets plugins export parameter IDs/values/automation, not every internal graph or UI feature. Never assume oscillator table selection, custom LFO drawing, mod-matrix routing, plugin browser, macro assignments or vendor preset handling are fully exposed.
2. **Serum 1 internal controls.** Serum 1 uses .fxp presets (see [Xfer support](https://support.xferrecords.com/article/62-can-i-still-purchase-serum-1)); both VST2 and VST3 builds existed, but inspect the actual installed one and keep the wrapper identity stable. Work from Init or a self-created neutral test state. For unexposed modulation routing, custom LFO shapes, wavetables, oscillator warp selectors or internal FX, use FL-MCP focused UI/desktop and then WindowsMCP only if necessary and authorized. Prefer creating a reusable Init-derived owned patch with the required internal routing/macros, then use host-exposed parameter batches and macros for subsequent candidate variations. Verify actual modulation depth, tempo sync, waveform and state via short renders. Save a native .fxp using Serum's own save function if needed, plus the loaded channel state in FLP; verify both reload. Preserve external dependencies. Do not edit the user's preset banks.
3. **Optional offline host for Serum 1.** [DawDreamer](https://github.com/DBraun/DawDreamer/blob/main/docs/user_guide/plugin_processor.rst) is a candidate for VST2 DLL and VST3 instruments. It exposes parameter enumeration, normalized set/get, MIDI, rendering and state save/load. Its state format is host-specific; get_patch/set_patch snapshots exposed parameters only, not necessarily internal modulation routing. A [Windows Serum 1 user report](https://github.com/DBraun/DawDreamer/issues/199) describes successful VST2 FXP loads but failures in the VST3 FXP path. Treat these as reports, not a guarantee. For an installed VST3, [Pedalboard](https://github.com/spotify/pedalboard) is another option, but cannot load a VST2 DLL. Use FL background render first; expand only when a concrete performance problem warrants an external host and validate state transfer into the same FL wrapper (or recreate the verified patch there). Never silently replace VST2 with VST3.
4. **Do not confuse file formats or promise raw preset generation.** serum-mcp is for Serum 2 (.SerumPreset) only, not the baseline. [serum2vital](https://github.com/btesser/serum2vital/blob/main/docs/FORMATS.md) has a reverse-engineered Serum 1 FXP reader; it converts to Vital, not a tested Serum 1 patch writer. Keep it research-only, do not switch synths or modify opaque preset chunks on this basis. Consider a custom Serum 1 writer only if real GUI/host tests reveal a material gap and safe scratch-only round-trip validation is feasible.

## Efficient audition loop

Work on a disposable instance/project. Compare candidate patches under identical MIDI phrase, note register, tempo, velocity, rate, render quality and gain alignment. Include sustained notes, short articulation and target modulation where relevant; for randomized phase/unison, render enough notes or use a reproducible state if available.

Start with one reasoned patch. Make at most two meaningfully different alternatives if uncertain, not random parameter sweeps. Use a short representative phrase (usually 4–16 s) or one-shot; compare attack/transient/body, harmonic and noise character, pitch contour, modulation trajectory and low-end compatibility. Use measured metrics to reject broken outputs (silence, clipping, wrong pitch, invalid state), then native audio to judge the musically useful finalists. Do not optimize to minimum spectral distance from a vocal sound: the target is an instrumental translation, not a voice clone.

Change one functional group at a time (source/osc, envelope, filter/modulation, drive, space), batch parameter writes within it and read values back. Test the selected patch in the real groove with kick/bass/lead before further polish. For each candidate store a compact state ID, parameter delta, settings, render metadata, evaluation and decision. Reuse accepted patches across sections and automate their macros instead of repeatedly generating independent patches. Stop when the core character and arrangement interaction are correct or budget exhausted; explain uncertain choices.

## Sample selection

Use the user's approved sample roots. Start with FL-MCP `fl_library` scan/find/similar/info/kit where supported; it already indexes samples and ranks by name/acoustic descriptors. Supplement with local indexes only if incomplete. Build persistent metadata keyed by canonical path + size/mtime/hash (hash only when needed): pack provenance, type, duration, peak/RMS, spectral brightness/bands, decay, transient shape, pitch confidence, stereo and tags. Never assume filename BPM/key/role is correct. Retain original path and license information.

- Filter by intended role, register, length, transient character, tuning, dry/wet, genre or texture where actually relevant.
- Rank locally without sending the full library to the model. Return a small diverse shortlist (e.g. 5–8 metadata rows), audition 2–3 strongest candidates with a consistent phrase and level.
- Compare kick/bass separately and together; hats and percussion by articulation, stereo and groove; tonal samples by reliable root note and loop quality.
- Read embedded root/loop metadata where present; check measured pitch and playback root by listening. Trim silence or shape sampler envelope only when useful, preserve sample source; avoid destructive normalization.
- Never copy an entire library to a project or upload it for analysis. Copy selected dependencies only when required for reproducibility and permitted. Do not fetch copyrighted songs or redistribute licensed packs.

## Read-only inventory workflow

An inventory is not a production session. First ask for or discover approved preset and sample roots; do not recursively scan unrelated disks. Identify banks/packs, file tree, manifest/license, plugin generation/version, count, approximate size, duplicate hashes (exact duplicates only), date, likely roles/genres and whether referenced by current projects if dependencies can actually be resolved. Use metadata, names and a small representative variant sample; consult official vendor/product descriptions if a bank is identified; cite URLs and mark uncertain classifications. Do not infer irrelevance solely from a folder name or label all dubstep presets as useless; reusable filters/basses/percussion and cross-genre sounds can matter.

Return table/CSV with pack, path (private), size/count, plugin/version, roles/genre, evidence/source, confidence, keep/inspect/candidate-for-removal, reason, duplicate/known dependency notes. Prioritize `inspect` if ownership, identity, usage or sonic value is unknown. Distinguish exact file duplicates from similar timbres. Nested banks may share dependencies (wavetables, samples); flag them. Never conclude that a file is unused just because the scan cannot inspect proprietary project state.

Offer targeted gaps to fill by the user's genres and existing library, not an indiscriminate downloading list. New downloads require user choice and legitimate licensing. **Do not delete, move, rename, overwrite or uninstall anything in inventory mode.** A recommendation is not approval for deletion; user decides after audition.
