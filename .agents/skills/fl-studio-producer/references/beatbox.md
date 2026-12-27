# Interpret beatbox and live musical sketches

## Goal

Treat beatbox as a performance of a musical idea through a physically limited instrument. The task is not to imitate the recording's literal voice spectrum or to translate every mouth sound into MIDI. Build the track the author was communicating, preserving their identity. A skilled beatbox performance may be musically complete as is; do not unnecessarily embellish it.

## Pass 1 — hear the whole idea

Use native audio if verified. Listen from start to finish before segmenting. Describe the musical identity (energy, rhythmic feel, motif, register, contrast, section transitions and intended instrumental palette). Consider plausible genre and subdivisions, not a preset decision from BPM alone. DnB may feel like a fast beat with halftime accents; four-on-the-floor, syncopation or double-time textures may imply other interpretations. Do not enforce a genre's conventional BPM or structure against the evidence.

Make a time-stamped section map with approximate times and landmarks. Locate repetitions and variations, tonal center/mode candidates if meaningful, meter and perceived pulse. Record alternative half/double tempo interpretations when relevant, resolve using note grouping and repeated phrase lengths. If a short fragment is genuinely ambiguous, keep it marked unknown.

## Pass 2 — reconstruct what each sound means

For each salient event/phrase, distinguish literal acoustic observation from its proposed musical function. Use the author's terminology where provided; if a liproll, throat bass, vocal tone or breath has several possible meanings, do not force a category. Roles may include:

- Kick, snare/clap, closed/open hats, toms, percussion, ghost hits and fills.
- Pitched bass, sub, harmonic mid-bass, growl/Reese-like movement, glides, rhythmic liprolls, repeated and modulated bass motifs.
- Lead, counter-melody, harmonic support, octave doubling, plucks or sustained textures.
- Riser, impact, sweep, noise, stutter, delay-like repeats, drops, transitions and deliberate silence.

The timbre of a mouth sound is evidence about intended articulation/shape, not a direct synthesizer recipe. A bass liproll may communicate pulse, resonance or vowel/formant movement; a voiced melody may suggest legato, pluck or sustained lead depending on attacks and phrasing. Frequency estimators can lock to an overtone, subharmonic, breath noise or distortion instead of the musical note. Verify pitch in the context of the motif and repetitions. Use isolated tonal segments for F0 or Basic Pitch if needed; never assume polyphonic instrument separation from one mouth recording reliably yields individual tracks.

Track melodic shape (relative contour, pitch anchors, slides, register), rhythmic pattern (accent hierarchy, onsets, swing/microtiming), dynamic envelope, timbre trajectory, and the relationship between bass and drums. Use time ranges and uncertainty rather than false sample-accurate perception.

## Pass 3 — infer author intent while preserving ambiguity

For every important interpretation assign a provenance label:
- **Observed:** directly heard or reliably measured (cite source time and modality).
- **Inferred:** musically justified from repeated phrases/context; not directly performed.
- **Added:** new creative support to fulfill the request; explicitly optional/reversible.
- **Unresolved:** insufficient evidence; do not claim certainty.

Distinguish execution artifacts and intentional gestures without rigid thresholds:

| Case | Evidence to consider | Musical resolution |
|---|---|---|
| Musical inhale/exhale vs accidental breath | repeated timing against pulse, accent, deliberate sound shape, relation to phrase entry | Preserve as breath/noise/percussion role if intentional; otherwise omit from reconstructed score, retain original |
| Tempo drift vs deliberate slowdown/restart | repeated boundaries, collective pulse implied across roles, gesture into drop, phrase durations | Preserve intentional tempo map with appropriate curve; stabilize local slips only when context supports it |
| Repeated attempts or false starts | broken continuity, isolated restart, correction followed by a coherent repeated take | Keep best intended phrase in arrangement; never delete from source |
| Pitch drift vs portamento/vibrato | pitch anchors at note start/end, recurring contour, intentional articulation | Retain musical bends/modulation; correct incidental drift relative to motif |
| Inconsistent long notes/LFO | repeated shape, phrase-level timing, variation that contributes to expression | Recreate stable core and intentional variations; don't copy every vocal fluctuation or flatten all expression |
| Mouth switches between instruments | previously established groove or motif, missing role coincident with another showcased sound, structural transition | Continue only the supported underlying part; distinguish a true break/drop from performance limitation |
| Voice layering, distortion or overtones | consistent register relationships, intentional call-and-response, changes aligned with phrases | Use synth layering/parallel processing only if musically useful; don't count every harmonic as a separate note |
| Silence, rough texture, clipping, room noise | position/recurrence, source microphone, phrase purpose | Preserve compositional pauses/intentional textures; don't replicate recording defects by default |

Repeated patterns are powerful evidence, but a one-time accent may be intentional. Do not set a universal quantization percentage or a fixed time tolerance. Choose the groove by role and context: keep kick/snare relationships and meaningful off-grid accents; stabilize only unstable timekeeping. Do not normalize the whole performance or erase phrasing for simplicity.

## Pass 4 — restore implied layers and arrangement

Construct a sparse role map first. If the author presents a bass motif while drums are absent, ask whether the established groove plausibly continues; infer only supported roles, and preserve genuine stop/start moments. Avoid filling silences, adding chord progressions, octave doubles or FX just to increase density. For uncertain harmony, a sub/root support or no added harmony may be better than a confident new progression. Stable rhythmic continuity may be reconstructed even when not all sounds can be performed simultaneously.

Prefer development that follows the original motifs. Keep the original section proportions and intended groove unless a full track extension is requested. If extending, identify the original core and make related transitions/variation, not a generic intro-build-drop template. For sounds that cannot be uniquely recovered from voice, propose a small number of musically different interpretations and audition the most plausible.

## Pass 5 — author check and implementation brief

Produce a compact private working summary before writing:

| Time span / intended bars | Role & observed gesture | Intended production | Provenance / uncertainty |
|---|---|---|---|
| Example: repeated short phrase | percussive accents followed by tonal liproll | maintain established drum pulse, create bass with rhythmic filter movement | observed role change; underlying continuation inferred |

State candidate tempo/meter, tonal center, sections, core motif, immutable details, sound targets, expressive curves, places to correct execution, and what not to add. For uncertain decisions with large audible consequences, ask a focused question (e.g., whether a pause must be a genuine break or only reflects breath). If useful, provide two short audition alternatives rather than a long questionnaire. Make uncertain edits reversible and document them. Do not request confirmation for every minor mix decision.

## Evaluation

Use representative user-owned sketches: isolated groove, melodic bass with liproll/glide, melody interleaved with percussion, intentionally changing tempo, accidental breaths/false starts, and densely layered suggestions. Compare a short reconstruction with the original by musical identity and author preference, not spectral equality; a voice and instrument naturally sound unlike. Assess motif, accents, groove, section form, intended articulations, adequacy of inferred layers and production quality. The author is final judge of intended meaning. Record what the model got wrong and amend the workflow only when repeated evidence justifies it.
