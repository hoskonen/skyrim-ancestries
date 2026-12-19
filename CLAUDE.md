# Claude instructions

Follow `AGENTS.md`; it is the full project guide.

## Editing the MO2 setup

- Never change the load order, enabled mods or plugins, separators, the
  Ancestries profile or MO2 settings. The one exception is the profile sync
  tool (`tools/sync-profile.ps1`), which the user runs deliberately; never run
  its Apply unless the user asks.
- A mod's files may be edited when the user asks for that change, but back the
  mod up first: `python tools/mods/modedit.py backup "<mod>"`. This covers
  every file: plugins, scripts, configs and assets. New patches are still
  handed over as a zip.
- Small MO2 metadata edits (the comment or source URL in `meta.ini`) need no
  backup. Use `modedit.py meta`, with MO2 closed. When a search turns up a
  mod's source repository, save it as the mod's URL.
- Analysis tools under `tools/` (`tools/esp`, `tools/logs` and `tools/fps`, see
  their READMEs) are read-only and may be run freely to answer questions about
  the load order and the game's logs.
  Prefer them over writing new one-off parsers; extend them instead. Their
  caches and any scratch output go in `F:\ClaudeTemp`, never on C: or in the
  MO2 mods folder. A hook (`tools/hooks`) enforces this; if it blocks
  something, do not work around it, ask the user.
- For record conflicts ("who changes X", odd in-game behaviour from an
  override), follow the `investigate-record` skill.
- For crashes, freezes and errors from the last game session, follow the
  `diagnose-crash` skill.
- For in-game tests (a patch handed over, the user's test results, "what can I
  test in X?"), follow the `testing` skill; the list is `docs/testing.md`.
- MO2 is always right. When the README differs from MO2 (missing or changed
  comments, renamed or moved sections, added or removed mods), update the
  README to match.
- "Update" means the same as "sync": run `tools/sync-mo2.ps1`, reconcile the
  README, confirm with `tools/check-readme.ps1`, and add a dated diary entry
  (see the Conventions section of `AGENTS.md`).
- Do not commit or push unless asked.
