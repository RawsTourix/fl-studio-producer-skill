# Render, mix, compare and control resources

## Render strategy

Use full-quality saved FLP as the source of truth; test candidates in separate temporary FLPs or isolated plugin host state. FL-MCP's Windows hidden-desktop CLI render is the preferred background route, with explicit saved project path. Upstream invokes FL's documented render CLI ([Image-Line export documentation](https://www.image-line.com/fl-studio-learning-content/fl-studio-online-manual/html/fformats_save_export.htm)); verify it does not alter the main project/focus and handles installed plugins. Do not assume parallel FL instances are safe just because rendering is hidden.

Use one DAW writer. Run one isolated FL render by default, and only increase to two independent VST workers after measuring CPU, memory, plugin license/instance limits and verifying no path/shared-state conflicts. Return actual PID/job IDs if supported. Cap concurrency per workstation, runtime, file size, free disk, candidate batches. Do not launch unbounded subprocesses or duplicates after a timeout. If a render is stuck, terminate only the owned worker after appropriate grace period, never user's open FL process.

Suggested phases:
1. Instrument/one-shot audition with fixed comparison context; render a handful of alternatives only.
2. Core 4–8-bar groove, combined critical roles; refine rhythm and sound design.
3. Key transitions/sections or stems; inspect sidechain, filters, movement in actual context.
4. Whole saved arrangement final QC and, if needed, split mixer stems (routing/tails must match).
5. Reopen the final FLP and verify plugin state, media dependencies and a short render again.

Use full sample-rate/bit-depth project output for delivery; use separate short previews for analysis. Preserve stereo, tails and exact timing where comparison needs them. Avoid raising loudness to hide defects. Match loudness for A/B, align the same passage and don't make destructive normalization to production audio.

## Verification is multi-layered

- **Structural:** FL version/tempo/meter, note count/start/pitch/duration, PPQ/time units, named patterns and playlist placements, markers, intended rests, automation targets/point ranges, mixer inserts/sends, live plugin identity and state. Read back, inspect and reopen. Run offline audit for empty or missing sources; a parseable file is not proof of playable project.
- **Objective audio:** non-silence, clipping/sample or true peaks as appropriate, RMS/loudness (BS.1770 when supported), duration/tails, pitch/tempo plausibility, stereo/mono correlation and low-end masking; compare at fixed reference gain. Check source-vs-render only for intended acoustic traits. No universal LUFS, EQ or compressor chain suits every genre.
- **Musical:** heard motif and phrasing, groove and transitions, appropriate sound role, intentional mutes/tempo deviations, controlled attacks/decays, balance, depth and dynamics. Native listening is optional only if the user accepts a metrics-only result; report the modality honestly. Do not claim phase correction, sidechain, automation or perceptual quality from a command's success alone.
- **Sidechain:** check signal path, actual key input, gain reduction/envelope and whether kick retains its attack while bass recovers on time. FL-MCP directly supports Fruity Limiter routing; effects such as FabFilter require a tested key-input route or manual interaction. A tempo-synced volume shape is not the same as keyed sidechain and should be named accurately.
- **Effects:** use EQ/filters to solve role overlap, compression for needed dynamics, saturation for timbral weight, delay/reverb for controlled space and transitions. Prefer shared send effects where useful. Choose attack/release from audio and tempo, not genre stereotypes. Verify any latency/tail and check mono when relevant. Leave headroom and preserve a pre-master; no forced mastering unless requested.

## Efficient feedback loop

Use local calculations for reject/shortlist, audio model for uncertain musical judgments, and a reproducible change log. Define the next concrete question before rendering. Cache relevant descriptors by source hash, plugin ID/version/state and processing settings; invalidate stale entries. Query only changed tracks instead of dumping the project each time. Use short excerpts where hearing the full track anew is unnecessary; compare selected A/B and then in context. Do not re-analyze every sample on every request. Keep a small, explicit default budget (e.g. 3 candidates and 2 refinements per critical sound, 1–2 render workers only after tests); adapt or ask approval before a substantial extension. These are performance defaults, not fixed musical rules.

Stop once the agreed musical/technical gates pass. If they cannot pass, give a working partial project and state exact limits, test evidence and what needs user input.

## Temporary artifacts and cleanup

Define a unique run directory under an approved local workspace or private temp root. Keep a manifest of owned, disposable artifacts with canonical path, type, creation time, dependency status and state: temporary, selected dependency, deliverable, safe-to-delete. Direct supported `out_dir` options there. Some upstream tools create files in their own cache/out/backups directories or Serum Tables/Samples; record actual returned paths. Do not assume they are disposable. Avoid broad cleanup of `~/.fl-mcp`, FL backup folders, presets, system temp or sample roots. Retain useful descriptor cache separately with size cap; prompts and hashes should not include private music in the public repo.

Keep short in-memory buffers if supported by an isolated renderer; dispose plugin objects and close workers in finally/termination paths. For audio required by model attachment, don't clean before confirmed consumption; selected synth states plus linked media remain durable. Ensure chosen external wavetables, samples and IRs are not removed. Use bounded cleanup on both success and failure: only manifest-owned paths inside approved dirs after resolving symlinks/junctions, only when not referenced by deliverable or retained recovery point. Move uncertain files to a review list; never delete them automatically. Keep compact QC results and accepted change history even after temporary WAVs go away.

## Deliverables

Minimum: verified playable editable .flp, required linked assets/preset state, and a concise handoff with source interpretation, important artistic assumptions, plugin requirements/version, files/locations, actual checks, remaining limitations. Offer WAV pre-master or zip with licensed dependencies if requested. A bounced audio file alone is not a substitute for MIDI, patterns, synth state or automation. A project is not complete solely because it saved; if reopening fails, report it and preserve the last known-good version.
