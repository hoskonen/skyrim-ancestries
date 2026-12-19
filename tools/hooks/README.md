# hooks — guard rails for Claude Code

`guard_paths.py` is a Claude Code `PreToolUse` hook. It is registered in the
user settings (`~/.claude/settings.json`), not in this repository, so it also
protects sessions started in other folders, such as the MO2 mods folder.

| Action | Result |
|---|---|
| File-tool write under `mods\`, unless the mod is in `ALLOWED_MODS` or has a backup from the last 12 hours | denied |
| File-tool write under `profiles\Ancestries\` | denied |
| File-tool write anywhere on C: except `~/.claude` | asks the user |
| Shell command that looks like a write and names a protected path, or runs with its working directory inside one | asks the user |
| Shell command that writes to a C: temp location (`/tmp`, `$TEMP`, `%TEMP%`) | asks the user |

Allowed mod folders are in `ALLOWED_MODS`: currently `Bash Proof Power
Attacks [SKSE]`, written only by its deploy script.

Any other mod opens for edits for 12 hours after
`python tools/mods/modedit.py backup "<mod>"` (see `tools/mods/README.md`).

Shell matching is text-based, so it is best effort. It cannot see writes made
inside scripts (`python deploy.py`). Those scripts have their own guards. If the
hook cannot read its input or the script is missing, the tool call goes ahead
and Claude Code reports the hook error.

## Test

```powershell
python tools/hooks/test_guard_paths.py
```

## Registration

```json
"hooks": {
  "PreToolUse": [{
    "matcher": "Write|Edit|MultiEdit|NotebookEdit|Bash|PowerShell",
    "hooks": [{ "type": "command", "timeout": 10,
                "command": "python \"F:/Modding/Skyrim/Ancestries-Codex/tools/hooks/guard_paths.py\"" }]
  }]
}
```
