# Local environment: discover, deploy and repair

## 1. Inventory before installing

On Windows, read the user's actual machine (not a cloud copy). Record:

- Codex CLI version, available model in `/model`, MCP list, whether the session can receive audio; check `codex --version` and `codex mcp list`.
- FL Studio version/build/edition, scripting API version, actual user-data folder (Options > File settings), license access and active project.
- Existing bridges, virtual MIDI ports, Python/uv/Git, standard VST3 locations and FL's registered plugin list; discover custom paths through FL's settings, not a recursive scan of all drives.
- Serum 1 exact build and actually installed VST2 (.dll) / VST3 (.vst3) format; detect Serum 2 separately only if present, licensed installed plugin versions, available stock synths/effects, FabFilter/Valhalla if present, plugin format and architecture.
- User-approved sample/preset roots, free storage and RAM, whether output is ASIO or another device, whether FL is currently playing/recording.

Return a short missing-component plan. Seek one consolidated, specific approval for proposed installs, downloads, configuration and disposable project tests; separately confirm unexpected or out-of-scope changes such as driver/elevation, GUI control or closing/restarting FL. Honor host prompts and never override permissions. Do not change licensing, system execution policy, antivirus, audio drivers or software versions to make a demo work. Do not replace existing MCP configuration; back up before merging. Respect existing MIDI ports and never connect two write-capable bridges to the same live project.

## 2. Primary FL-MCP path (Windows)

Research baseline: [FL-MCP v0.7.1, pinned commit](https://github.com/Rtur2003/FL-MCP/tree/fc76f5b6bb1c9c0f4cc1833585c585b909c1489a); Python 3.10–3.12. Upstream claims FL Studio 2024+; wider FLP file support does not mean older live API versions work. Verify on this workstation.

Prefer explicit manual setup over broad auto-onboarding, which may install a driver, pair settings, start a daemon and register multiple clients. Read the pinned README and installation code before running it. If uv is missing, offer `winget install --id astral-sh.uv -e` after permission. Use Python 3.12 and separate package environments. Install an audited pinned revision, not a changing main URL.

Illustrative PowerShell (check paths, `uv` and `fl-mcp --help` first, do not run blindly):

```powershell
$FlSource = 'fl-mcp[audio] @ git+https://github.com/Rtur2003/FL-MCP.git@fc76f5b6bb1c9c0f4cc1833585c585b909c1489a'
uv tool install --python 3.12 $FlSource
fl-mcp --help
fl-mcp doctor
fl-mcp config codex --source local --transport stdio
```

Use the last command in print-only mode to inspect its generated entry; merge manually or use its `--write` only after reviewing the exact target and backing up configuration. If `--source local` cannot resolve the installed command, use its documented source option or direct absolute executable path.

With FL closed after permission, `fl-mcp install` copies FL controller and Piano Roll scripts. Inspect the existing files; specify the real FL user-data path with the upstream documented `--fl-dir` option if necessary. Create an approved loopMIDI port named `FL MCP` (install loopMIDI from its official distribution only if missing). In FL Options > MIDI Settings enable that port for both input and output, assign the same numeric port and select the FL MCP controller on the input; reselect/reopen FL as needed. Back up configuration before replacing scripts. No public network listener needed.

Use `fl-mcp doctor`, then `fl-mcp selftest` in a saved disposable project. Reserve `fl-mcp selftest --deep` for an approved test: it changes/loads a plugin and plays the project. Record real results and controller/API version. Reinstall only if a confirmed script mismatch exists.

## 3. Register with local Codex

Official [MCP configuration](https://learn.chatgpt.com/docs/extend/mcp?surface=cli). Prefer project-scoped `.codex/config.toml` in a trusted private music workspace or user-level `~/.codex/config.toml`. Do not put personal paths or secrets in the public repo. Keep stdio and local orchestration where possible.

If FL-MCP's generated config is compatible with the installed CLI, use it. Otherwise a local stdio registration using the actual resolved executable is:

```powershell
$FlMcp = (Get-Command fl-mcp -ErrorAction Stop).Source
codex mcp add fl-studio -- $FlMcp
codex mcp list
```

Confirm upstream entrypoint starts a stdio server with no subcommand at the installed revision; the README uses `fl-mcp` that way. Check `/mcp` and actual active tools; registration does not guarantee the already-open session can use them. If required, save a private checkpoint and continue in a resumed or fresh session, using the installed CLI's documented mechanism. Never overwrite an existing `fl-studio` entry without comparing it.

Example TOML (replace placeholder paths; consult config schema/version for policy options):

```toml
[mcp_servers.fl-studio]
command = 'C:\path\to\fl-mcp.exe'
startup_timeout_sec = 60
tool_timeout_sec = 180
default_tools_approval_mode = "writes"
```

A render may need a larger measured timeout; do not apply a large timeout globally without reason. Consider `FL_MCP_READONLY=1` or upstream read-only profile for the first connection. Do not use auto-approval to bypass Codex restrictions. Desktop control remains opt-in. If an approved hidden-render job times out, check filesystem, PID and server state before retrying.

## 4. Optional expansions (install only on demand)

- **Serum 1 sound design (baseline)**: use the existing FL wrapper and FL-MCP `fl_param` for exposed parameters. Verify version and format in Plugin Manager; do not switch VST2 and VST3 in an existing project. Initialize a fresh Serum instance, enumerate relevant parameters, then test change/readback, an internal modulation edit, audible render, .fxp save/load in Serum and FLP reopen in a scratch project. Prefer FL-MCP focused desktop or approved WindowsMCP for unexposed matrix, LFO/wavetable and preset-browser controls. Do not install serum-mcp: it writes Serum 2's incompatible .SerumPreset files.
- **Offline VST hosting**: start with FL-MCP's saved-copy FL render (works with the installed wrapper when validated). Only if a faster isolated audition is needed, consider [DawDreamer](https://github.com/DBraun/DawDreamer) for Serum 1 VST2 or VST3; its [PluginProcessor guide](https://github.com/DBraun/DawDreamer/blob/main/docs/user_guide/plugin_processor.rst) documents load, MIDI, automation and state. Check wheel availability for a separate Python environment, actual plugin format and legitimate license, then test the installed plugin. The [Serum FXP issue](https://github.com/DBraun/DawDreamer/issues/199) contains user reports of VST2 FXP loading on Windows 11 and VST3 FXP loading problems; never infer equal compatibility. [Pedalboard](https://github.com/spotify/pedalboard) is a VST3/AU option only (FL-MCP's audio extra includes it); do not try to load a VST2 DLL via Pedalboard. Some plugins expect UI/event loops; do not bypass licensing dialogs. State files from external hosts are not automatically FLP/FXP-compatible. Verify audible equivalence and state transfer, or apply the checked parameters and UI edits in FL instead.
- **DSP**: existing FL-MCP audio tools first, optionally librosa, soundfile, NumPy/SciPy and FFmpeg for timestamped diagnostics. Basic Pitch for an isolated tonal part only; no generic transcription mandate. Install optional stem models only after a demonstrated need and approval for their download.
- **Native audio return**: run the audio probe in [acceptance](acceptance.md). If MCP audio content is not forwarded by the installed Codex client, use supported attachment workflow (manual if needed), measure-only mode with disclosure or an explicitly approved, separately billed API route. No duplicate API call by default.
- **GUI**: built-in FL-MCP desktop tier, authorized only when necessary; existing WindowsMCP as last resort. Keep user control and avoid focus-stealing. Do not guess click coordinates or plugin parameter mappings.

## 5. Record capability profile (local, private)

Write a compact per-machine record, e.g. `capabilities.local.json`, containing versions, bridge revision and protocol, actual MCP schemas, validated operations, plugin ID/version/format, approved roots, model modality and result transport, render limits, failed tests and next steps. Use statuses `verified_local`, `reported_upstream`, `unsupported`, or `untested`. Invalidate affected entries after plugin/DAW/CLI upgrades or configuration changes. Do not expose paths, secrets or private project names in public reports.

After setup, run the staged acceptance tests. A successful package install or tool listing is not acceptance. Source-repository bootstrap additionally provides scripts/preflight.py (read-only candidate inventory), templates/run-report.json and scripts/check_run_report.py (consistency checks). These are repository resources, not mandatory dependencies of an installed standalone skill.
