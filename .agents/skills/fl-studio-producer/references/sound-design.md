# Sound design, sample selection and library inventory

## Instrument choice

Favor the simplest available controllable instrument that fits the role. For drums and one-shots, FL Sampler or an equivalent is normally sufficient. For synthesized tones use Serum if installed and suitable; choose another available stock or VST synth (3x Osc, Sytrus, Harmor where licensed, etc.) if that lowers complexity or better fits the sound. Do not require Serum, FabFilter or Valhalla, or silently substitute a different sound. Prefer an initialized patch and intentional synthesis over searching hundreds of genre presets. Existing presets are useful when requested or when they already solve the problem.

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
2. **Serum 2 file authoring (optional).** [serum-mcp](https://github.com/Celian-mrc/serum-mcp/tree/7d76936897e80f1b46aa4e111d4f2da67b457acb) can write and edit structured `.SerumPreset` files. Use it where it exposes the necessary synth modules. Begin with an initialized patch via `generate_preset`; use `edit_preset` on owned candidates only; `describe_preset` checks returned state and `list_parameters` documents ranges. Its schema is reverse-engineered (alpha), not a vendor guarantee; validate against the particular Serum 2 build and avoid unsupported fields. It does not load/render audio or automate FL. Loading the patch through FL/Serum and rendering are separate operations. Prefer a dedicated subfolder per project, unique names, no edits to user's preset banks. Custom wave/sample dependencies outside the preset must be preserved if selected.
3. **Optional offline VST3 host.** [Pedalboard](https://github.com/spotify/pedalboard) can load instruments and pass MIDI for rendering into buffers, and expose many parameters; plugin-specific behavior can vary. Verify actual plugin load under legitimate license, parameter names/ranges, initial state and repeatability. If necessary investigate a JUCE/VST3 host with correct thread/event handling only after a concrete failure. Do not assume that a raw state or .vstpreset saved outside FL can load into the same wrapper; test state import and a rendered round-trip on the same plugin version/format. Serum state must survive reopen.
4. **Focused GUI.** For unexposed routing, wavetable selection, custom graph, or state import, prefer FL-MCP focused UI/desktop; generic WindowsMCP only if required and approved. Read actual UI and verify the edit. If impossible, report the blocker or use an authorized alternative, not invented parameter access.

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
