# GPT-6.3 Astra: audio, prompting and feedback

## Evidence and limits (research snapshot 2026-12-27)

OpenAI's [model page](https://developers.openai.com/api/docs/models/gpt-6.3-astra) and [audio guide](https://developers.openai.com/api/docs/guides/audio-understanding) describe native audio input and text outputs in the Responses API, including music/non-speech analysis. [ChatGPT audio help](https://help.openai.com/en/articles/20001743-analyze-uploaded-audio-with-audio-understanding) describes recording attachments in Work/Codex and warns of missed overlapping/quiet sounds and unreliable timing estimates. Access varies by account and surface. No published benchmark found establishes beatbox-to-multitrack reconstruction, sound-design competence, exact MIDI transcription or the ability to recover an unperformed melody.

Codex [changelog](https://learn.chatgpt.com/docs/changelog) and [PR 59234](https://github.com/openai/codex/pull/59234) confirm accepted uploaded audio with a capable model; [PR 59268](https://github.com/openai/codex/pull/59268) describes duration-aware attachment budgeting. Neither establishes that reading a filename in shell or receiving an MCP audio response gives the model native audio. Verify the actual client, session, input channel and tool-result handling; do not infer a CLI flag without inspecting installed help.

[MCP tool specification](https://modelcontextprotocol.io/specification/2025-11-25/server/tools) supports audio content blocks (base64 plus MIME type). FL-MCP's upstream tools are primarily JSON reports and rendered file paths; its listen function returns metrics. A custom small local audio-return helper may be sufficient **if** Codex forwards MCP audio content into model audio context. Do not assume that because the MCP protocol can represent media, the client does deliver it to Astra. A render path, a spectrogram, audio played through speakers, a shell stdout base64 string and PCM numbers are not equivalent to native audio input.

## Verify before promising an autonomous hearing loop

Use the acceptance probe with an original diagnostic recording whose properties are unknown to the agent. Test these channels separately:

1. User-attached original recording in the selected Astra session. Ask for a short timestamped, qualitative answer about an actual non-speech change.
2. Agent-produced audition via the MCP result `type: audio` (not JSON/base64 as text, no meaningful file names or metric hints).
3. If (2) fails, use supported user attachment of the render as a separate step. If a different client supports it, use that only with the user's agreement.
4. Optional paid Responses API integration only when explicitly approved. The API supports `input_audio` with file ID or base64 data URL and audio in certain custom/function outputs ([reference](https://developers.openai.com/api/reference/resources/responses/methods/create)). This is not evidence about Codex MCP or Plus billing. Never use private API keys without consent, and never send files to another provider silently.

Record the result as `native_in`, `native_return`, `metrics_only` or `unknown`, with separate flags for each surface. If return is unverified, present the decision as measured/inferred and request listening confirmation where important. Do not write pretend auditory critique.

## Prompting strategy

Follow the [GPT-6.3 prompting guidance](https://developers.openai.com/api/docs/guides/latest-model?model=gpt-6.3-astra) and [prompt engineering guide](https://developers.openai.com/api/docs/guides/prompt-engineering): define the desired outcome, verification, autonomy boundary and meaningful progress checkpoints; keep task-specific conventions, remove generic redundant rules, compare prompt changes on representative tasks. Model role alone is not a skill. Use clear inputs, concrete musical evidence and an output contract, not a demand for excessive reasoning or a fake numerical certainty threshold.

Use a short prompt scaffold for a production task:

> Reconstruct the author's intended original track from the attached sketch. Start with the whole musical idea, then analyze only ambiguous sections. Preserve the motif, groove, expressive changes and form; distinguish performance artifacts from deliberate events. For each important decision identify evidence and classify it as observed, inferred or added. Build an editable FL Studio copy, design suitable sounds, audition short representative sections, and revise issues with musical impact. Use measured data for precise timing/levels and actual native audio when available. Ask only for decisions that materially change the intended track or require permission. Verify the saved project, disclose unresolved assumptions and stop when the requested acceptance criteria are satisfied.

Use a render critique prompt focused on one comparison:

> Compare target and candidate at the same musical passage, note register, tempo and matched perceived level. Identify the two or three most consequential differences in attack, body, spectral character, modulation and musical function. Recommend the smallest parameter changes, predict their effect, and verify the next render. If audio is unavailable, label conclusions as metrics-only.

Focus feedback on a decision, not a full new arrangement. Keep a compact timestamped musical brief and accepted decisions across compaction; revisit original audio for details if needed.

## Token and media budget

The Responses API documentation estimates ~600 context tokens per minute of audio, with a separate ~1,200 input-token pricing estimate; do not equate that with Codex subscription usage. Current API limits documented at research time: per recording 20 min, uploaded file 100 MiB, inline data URL 50 MiB, decoded audio per request 64 MiB including retained audio/tool results. These are API limits, not asserted Codex CLI caps. Recheck before engineering a client.

Begin with a whole-sketch audition if it fits; subsequent auditions target the relevant few seconds or phrase (e.g. 4–16 s). Retain stereo and a suitable sample rate when stereo/high-end judgment matters; keep production renders full quality and separate audition copies. Compare 2–3 finalists, not every sample in a pack. Batch only independent reads/renders, not speculative model calls. Record actual latency, token usage if available, number of calls, candidates and audio seconds. Do not automatically use a second LLM within any tool.
