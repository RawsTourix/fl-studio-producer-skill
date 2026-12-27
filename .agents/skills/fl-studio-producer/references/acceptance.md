# Acceptance tests: from tool connectivity to musical work

Run in a disposable project with permission. Never use the only copy of an existing song. Record versions, exact test inputs, observed results, logs/paths (private), and pass/fail/blocked; claims from other authors are not local passes. Repeat affected tests after changing runtime, FL, plugin or MCP versions.

| Gate | Test | Pass condition | Failure/fallback |
|---|---|---|---|
| A0 | Codex model picker + tool discovery | Astra selected if available; active tools match installed schemas | Use compatible model for setup; do not claim hearing |
| A1 | Original audio attachment | Blind non-speech test recognizes count/order and a rough timestamp | User attachment in supported client or metrics-only |
| A2 | Native MCP audio return | Independent blind test through MCP gives correct sound/order, no text hints | Manual reattachment or approved API; no autonomous listening claims |
| B1 | FL bridge | Doctor, selftest, status confirm exact version/API and round-trip read | Correct script/port; no write attempts if bridge down |
| B2 | Notes & editability | Create saved copy, pattern with off-grid notes, read exact times/pitches/durations, verify after reopen | Piano Roll script/manual MIDI import, actual verification |
| B3 | Playlist & automation | Place pattern at specified beat, automate known target from two values with expected curve, save/reload, verify readback and audible change | Supported template or approved manual route |
| B4 | Routing/effect | Load simple instrument/effect, route insert, adjust named parameter, verify after save/reopen | Focused UI/manual with consent |
| C1 | Hidden FL render | Non-silent WAV from disposable saved project, no user focus or open project mutation; duration/tails correct | One approved foreground render |
| C2 | Synth design | Initialize installed synth, program a tone and modulated variant; hear/measure difference, preserve state after reopen | Other synth; calibrated parameters/UI |
| C3 | Serum 1 from-init patch | Discover actual VST2/VST3 identity and parameter names; create scratch patch, change exposed parameters and one meaningful internal LFO/matrix mapping, verify audio, save native FXP via Serum and reopen FLP; compare the same phrase after reload | FL wrapper + focused GUI; document missing controls, no Serum 2 upgrade |
| C4 | Offline VST state (optional) | Test the same Serum 1 VST2/VST3 format with a compatible host (DawDreamer candidate; Pedalboard only for VST3); parameter set/read, MIDI render, state transfer or verified recreation in FL; compare consistent phrase | Stay inside FL; no arbitrary state injection |
| C5 | Parallel isolation | Two bounded independent jobs if resources allow; verify correct outputs and no cross-state/focus conflicts | Single worker |
| D1 | Beatbox test set | Author rates motif, groove, expressive gestures, layers, form and sound; repeated artifacts omitted only when justified | Adjust prompt or route ambiguous segments to user |
| D2 | Complete production | Reopened playable FLP with named tracks, editable notes, intentional automation, stable routing, linked deps and meaningful audio QC | Deliver partial and exact blocker |
| D3 | Cleanup/cancellation | Temporary run artifacts removed when eligible; dependencies and unrelated sentinel files intact; no remaining owned worker | Do not broad-delete; inventory remaining files |

## Audio-return diagnostic (A2)

An included minimal probe intentionally emits non-musical test tones in an MCP AudioContent result, without revealing the signal in its first textual result. It does not read the filesystem, access network providers or render music. It is a diagnostic, not a production audio bridge.

Install the Python MCP SDK into a dedicated environment only if needed. Register the script as a separate temporary stdio MCP server, checking the actual paths:

```powershell
# From the skill directory. Use an existing isolated Python with mcp installed.
$Probe = (Resolve-Path '.\scripts\audio_probe.py').Path
$Python = (Get-Command python -ErrorAction Stop).Source
codex mcp add fl-audio-probe -- $Python $Probe
```

Open a new Astra session. Have the model call `probe_audio` once and describe count/order of pulses (low/high), any noise and approximate duration based only on audio. Do not call `reveal_last_probe`, inspect code/process memory or infer a sequence from metadata before committing an answer. The user/test runner reveals the truth after recording the answer; repeat several times with random sequences. The script generates chirpless short fixed-frequency tones separated by silence; the event count and order change. A correct guess once is not sufficient. A text-only or dropped result means MCP audio is unverified, even though the server sent valid data. Also test a regular user-attached original recording separately, since those transports differ.

When testing is complete, remove exactly the temporary probe registration if authorized (`codex mcp remove fl-audio-probe`, verify available CLI command first). It requires no file cleanup. The local test of script serialization does *not* establish end-to-end audio perception. Re-run the protocol-only test from the repository root with the Python MCP SDK installed: `python tests/test_audio_probe.py`.

## Musical evaluation protocol

Use a private benchmark of user-owned sketches held out from prompt tuning. Include straight and syncopated drums, intentional/off-tempo execution, repeated failed takes, musical vs accidental breathing, bass liproll and vocal modulation, melody/bass/drum layer switches, and a complex sketch. If possible obtain the author's independent note/role/intent annotations before model output, without showing them to the agent until after initial interpretation. Use uncertainty flags and alternatives.

For each skill/prompt revision compare the same recordings, environment and reasoning setting. Score 0–4 each (0 missing, 1 wrong, 2 partial, 3 close, 4 author-confirmed) for rhythm/groove, pitch/motif, structure, expressive gestures, inferred role appropriateness, sound design and editable production quality. Record severe failures separately (lost motif, invented genre drop, unintended breath or quantization, missing project media). Averages must not hide severe failures. Have the author listen to level-matched excerpts without knowing version when convenient. Track runtime, calls, audio duration, render count, storage, memory peak and tool failures. Compare baseline with new prompt on held-out material before generalizing results. Do not claim a benchmark result until actual samples were evaluated.
