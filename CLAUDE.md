# Claude instructions

Follow `AGENTS.md`; it is the full project guide.

## Documentation only

- Never adjust mods, load order, plugins, separators or MO2 settings. This
  repository only documents the MO2 setup in `README.md` and `docs/diary.md`.
  The one exception is the profile sync tool (`tools/sync-profile.ps1`), which
  the user runs deliberately; never run its Apply unless the user asks.
- Analysis tools under `tools/` (currently `tools/esp` and `tools/logs`, see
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
- MO2 is always right. When the README differs from MO2 (missing or changed
  comments, renamed or moved sections, added or removed mods), update the
  README to match.
- "Update" means the same as "sync": run `tools/sync-mo2.ps1`, reconcile the
  README, confirm with `tools/check-readme.ps1`, and add a dated diary entry
  (see the Conventions section of `AGENTS.md`).
- Do not commit or push unless asked.
