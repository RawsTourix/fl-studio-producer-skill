# Repository instructions

This is a public, reusable FL Studio producer skill repository, not a production music workspace.

- Use `.agents/skills/fl-studio-producer/SKILL.md` for producer behavior. For Windows deployment and validation, start with `docs/local-bootstrap.md` and the skill's setup/acceptance references. For a requested one-pass local setup, use `prompts/bootstrap-windows.md`.
- Keep implementation and research claims distinct from local evidence. Record actual versions, commands, results, limitations and evidence for each test; never mark an untested operation as working.
- Keep machine-specific reports, config, backup files, proprietary state, renders and user audio under ignored `runs/` or outside the clone. Never commit credentials, absolute user paths, private recordings, presets, screenshots, installed software or sample libraries. Scrub logs before any public contribution.
- Prefer the current pinned FL-MCP baseline; use the installed Serum 1 wrapper (VST2/VST3 as discovered). No Serum 2 conversion or mandatory upgrade. Choose optional dependencies only after measured need.
- Follow the user's approval scope and permissions; no unattended system-wide changes, driver or registry edits, closing existing sessions or overwriting configurations without explicit authorization. Always use a disposable project for write tests.
- Verify changes locally where possible; document Windows/DAW tests that cannot run on the current host. Add only reproducible, versioned, sanitized findings and tests to the repository; review diffs and obtain explicit approval before pushing from a user's workstation.
