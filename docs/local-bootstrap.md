# Windows deployment and acceptance runbook

Goal: prepare a minimally invasive, reproducible local environment (Codex + FL-MCP + installed Serum 1), verify it on the actual workstation, and leave an exact continuation point. Target one coordinated run, not a promise of one uninterrupted terminal process. Works with other installed instruments and supported FL builds; discover rather than assume.

**Status:** workflow and local diagnostics are authored; Windows, live FL and Astra-specific gates have not yet been executed on the target machine.

## 0. Start in the right place

Clone this repository in an ordinary development directory, not the FL Studio installation, plugin or sample directories. Start Codex on the native Windows workstation in the checkout. In an existing clone, check `git status` and inspect the current revision before fetching/pulling (do not overwrite existing work).

Use [the copyable bootstrap prompt](../prompts/bootstrap-windows.md). Before spending Astra budget on installation, confirm availability of the model via `/model`. A less costly model may handle setup; only a verified audio-capable Astra session can pass native perception tests. Use the account's real authorization; no API key or second paid model is required by default. The user chooses model and approval settings.

## 1. Separate storage and ownership

Choose local paths from the actual machine and available disk. Prefer a private work directory outside synchronized folders. A workable layout (examples, not required locations):

```text
<development>/fl-studio-producer-skill/  # public skill clone; no private assets
<private-work>/fl-producer/
  config/                              # capability profile and private state
  backups/                             # config/script backups + restoration notes
  tools/                               # pinned source checkouts if needed
  runs/<run-id>/
    preflight.json
    report.json                        # authoritative gates and evidence
    resume.md                          # concise next action and approvals
    logs/                              # private, bounded logs
    scratch/                           # disposable FLPs, audition WAVs
    deliverables/                      # accepted test FLP/FXP/WAV if kept
```

Use an ignored `runs/<id>/` inside the clone if that is simpler. Do not move existing plugin installations, sample libraries or user-data folders. Use uv's isolated package environments (and an optional separate diagnostic environment); do not create multiple Python installations when a compatible one exists. Reuse existing bridges and DAW settings where safe. Never make public or remotely reachable MCP listeners for this local setup.

Create the run directory explicitly. Save a manifest of created files, installations, config patches and backups. Check free space. Do not store license keys, cookies, raw auth/config dumps or API tokens in logs. Keep any necessary config backup private.

## 2. Read-only preflight — no installation yet

Read `.agents/skills/fl-studio-producer/references/setup.md`, `acceptance.md`, and the research report. Use the actual Windows workstation; if the executor cannot see local FL, stop at a documented blocker.

Run `codex --version`, `git --version`, `codex mcp list` when available; `/mcp` checks tools active in the current TUI. Inspect local tool paths, not secrets. Use `Get-Command` for Python/uv/FL if Python is not available yet; do not install Python just for inventory without approval. If Python 3.10+ is already available:

```powershell
python scripts/preflight.py --out "<private-run-directory>\preflight.json"
```

Use the actual interpreter if Windows aliases or multiple Python versions exist. The script is a read-only candidate collector (except writing the requested new JSON file): installed FL executables in common paths, bounded plugin paths, a few relevant registry uninstall entries, tool presence, resource and folder information. Confirm actual FL edition/build, user data path, current project, installed Serum 1 build/format/bitness, MIDI availability and plugin licenses in the DAW. Do not infer availability from filenames alone; custom paths and redirection may not be found. Do not scan the entire drive, discover audio libraries without permission, or close an active FL session.

Collect all missing actions into **one plan**: chosen primary backend, exact reviewed/pinned revision, dependencies and expected changes, proposed paths, backup and revert strategy, user-interaction points, optional work deferred, estimated disk/RAM needs. Present a consolidated approval request for the scope of installs/downloads, config merge, MIDI setup and disposable project testing. Ask anew only for out-of-scope changes (e.g. elevation/driver install, unsaved project close, GUI automation, downloading optional models or paid API access) and follow any host prompts. Never assume one user approval overrides permissions.

## 3. Install only what is missing

Use the pinned upstream FL-MCP v0.7.1 baseline in the setup reference unless local evidence justifies a different reviewed revision. Record actual package version, source revision and installed scripts' hash. If a compatible existing installation works, do not replace it. Review installation scripts, dependencies and source provenance before execution. Use official downloads and package managers; no random scripts or execution-policy bypass.

- uv / compatible Python if missing; FL-MCP audio extra if required for local DSP. Avoid broad `onboard` that configures unrelated clients or services. Do not install all extras automatically.
- FL MIDI controller and Piano Roll scripts, via official upstream install command after locating the actual user-data folder. Back up existing files; do not overwrite unrelated scripts.
- Reuse an available loopback MIDI solution; for loopMIDI, get explicit approval for installation and port creation. Enable FL input/output on the same port number, correct controller type, no duplicate port contention. Do not edit registry blindly; prefer UI and show exactly what is needed.
- Register FL-MCP only in the chosen local Codex scope. Prefer stdio with absolute local executable path, project config if appropriate. Inspect existing config before merging and back it up. Use distinct temporary names for probes. Keep approvals and other MCP servers intact.
- Do not install serum-mcp. Serum 1 uses the existing FL wrapper; verify its VST2 or VST3 identity before deciding on an optional host. DawDreamer and Pedalboard are not requirements; defer until normal FL render workflow is measured.
- Do not install GUI automation, model weights, extra sample packs or external API clients unless a concrete unmet gate requires them and user agrees.

Use upstream `fl-mcp doctor`, then `selftest` in a new saved disposable project. For `--deep`, explicitly confirm any user interaction/plugin load/playback. A passing upstream test is valuable but does not automatically pass all skill gates. If setup fails, gather a targeted log, make one evidence-based correction, retest; avoid repeated reinstall loops. Preserve logs privately and record recovery steps.

## 4. Handle MCP registration in the same coordinated run

The Codex [MCP guide](https://learn.chatgpt.com/docs/extend/mcp?surface=cli) distinguishes configured servers from active tools; the [CLI reference](https://learn.chatgpt.com/docs/cli/reference) documents resume. After adding any server, verify `codex mcp list` and active `/mcp` / actual callable tools. Do not assume the current session will dynamically discover new tools. Follow the installed CLI's documented mechanism if available.

If a new session is needed, before yielding write a private `resume.md` with run directory, current repository revision, exact completed gates, pending tests and already-approved actions; include the command to resume from the same checkout, e.g. `codex resume --last` after checking the saved session. If a normal resume still does not activate the tools, start a new session and give it the same continuation document. Request only the minimum user action. Resume at the first incomplete gate; do not reinstall or rescan unnecessarily. Do not start another competing Codex/DAW writer inside the current session just to avoid a restart.

A standalone MCP client can prove protocol connectivity, but cannot prove the tools are active in Codex or audio is perceived by the model. Do not use it to circumvent capability/approval checks.

## 5. Run gates in dependency order

Use the full table in [acceptance](../.agents/skills/fl-studio-producer/references/acceptance.md). Update the private report after each gate. Stop writes if project identity or bridge status is uncertain; continue unrelated safe diagnostics.

| Phase | Gates | Concrete test |
|---|---|---|
| Client | A0, A1, A2 | Model/tools, user-attached blind audio, actual native MCP audio result (three randomized trials, evaluator verifies after answer) |
| FL connection | B1 | Upstream doctor/selftest + live status/query with verified DAW version |
| Project editing | B2, B3, B4 | New disposable scratch FLP, a short pattern including deliberately off-grid note, placement at known beat, visible automation points, mixer routing and an effect; readback/reopen |
| Render | C1 | Saved-copy background FL render, non-silent WAV, expected duration/pitch/tails; current project and focus unaffected |
| Sound design | C2, C3 | Init Serum 1 patch (or other installed synth for C2), clear audible parameter change, one meaningful internal modulation, native FXP and FLP reopen; compare same short phrase |
| Optional optimization | C4, C5 | Only if needed: compatible external host and state recreation/transfer; at most two isolated workers after resource measurement |
| Cleanup | D3 | Remove only owned disposable outputs, preserve accepted patch/project and backups, verify no owned render worker remains |

A0 records actual model and active tool state. B1 is a precondition for B2–B4; C1 requires a known saved scratch project; C3 is mandatory for claiming Serum 1 ready, not for generic FL if Serum is absent. Do not run D1/D2 (author's actual beatbox and complete track) as part of initial deployment unless the user explicitly supplies a recording and requests production. A small original diagnostic musical phrase/loop is sufficient to test notes and effects, not to establish creative production quality.

For A1 use a user-supplied or independent blinded diagnostic clip. For A2 run the repository protocol smoke test using the MCP SDK if needed, then register the diagnostic server per acceptance. The agent should answer from audio before the evaluator reveals the random sequence; no metadata/text substitution or hidden truth access. Document each actual trial. If the selected model cannot perceive the block, report A2 failed/blocked; retain a manual reattach or metrics-only workflow for the other tests. Do not spend repeated attempts on the same unavailable modality. A1 native upload and A2 actual MCP result are independent.

Keep sound checks conservative in volume. Verify actual FL notes/clip positions/automation by readback rather than screenshot alone. Check after reopen; save a tiny editable, non-user test project only if requested. Do not run a real composition, scan an entire library or use external reference music by default.

## 6. Report and reproducible improvement

Copy `templates/run-report.json` into the private run directory. Update gates using `pass`, `fail`, `blocked`, `skipped`, or `not_run`; use precise evidence, not optimistic descriptions. Mark skipped tests with a reason. Record local component identities and observations, timing and estimated or measured resource metrics with units. Use `python scripts/check_run_report.py "<private-run-directory>\report.json"` for structural/gate consistency; the script cannot attest to truth of the evidence. Keep a brief actual log and resume checkpoint after every phase.

Distinguish at least:
- **DAW ready:** bridge, notes, playlist/automation, routing, render, synth, and cleanup pass.
- **Serum 1 ready:** DAW ready plus actual Serum 1 from-init native patch/reopen test.
- **Audio feedback ready:** Astra model/attached audio plus blinded MCP audio return pass on the installed CLI. This does not prove musical interpretation quality.
- **Manual/metrics fallback:** audio return not verified; accurately state whether manual attachment or only objective measurement is verified.
- **Production quality:** a separate user-approved beatbox reconstruction (D1/D2); not implied by setup success.

When a tested finding improves the general project, add a small reproducible test, bug fix, or sanitized research note under `docs/field-tests/` as appropriate: component versions, exact non-sensitive repro steps, observed output, expected vs actual result, useful workaround, confidence and portability. Keep machine inventory, user audio, private paths, screenshots, full logs, installed plugin or preset state and local report out of Git. Check `git status`, review diff and run relevant tests; stage only relevant source/docs. Do not automatically push local research; request review/approval. Keep local-only findings private and no claim based on one machine is generalized without qualification.

## 7. Final handoff

Give the user a compact readiness matrix, versions and interfaces actually selected, verified capabilities, blockers and next manual step (if any). Distinguish package install, protocol pass, live DAW pass, audio return and artistic evaluation. Provide private paths of run report, recovery manifest and retained diagnostic project. List exactly what was changed and how to reverse it, what was deliberately left alone, and which tests remain optional. If tests pass, stop at a stable state ready for a dedicated music-production request.
