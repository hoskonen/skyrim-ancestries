# logs — the game's logs, summarised

Read-only. Reads the Crash Logger crash logs, `skse64.log`, the per-plugin
SKSE logs (in both `Skyrim Special Edition\SKSE` and the `Skyrim.INI\SKSE`
folder older CommonLibSSE-NG plugins write to) and the Papyrus logs under
`Documents\My Games`. Where a log names a DLL or FormID, it is matched to the
live MO2 setup through `tools/esp`.

```powershell
python tools/logs/logs.py recent
python tools/logs/logs.py crash            # newest crash log
python tools/logs/logs.py crash 1          # the one before; or give a path
python tools/logs/logs.py papyrus          # Papyrus.0.log; -n 1 for the previous session
python tools/logs/logs.py papyrus --script LegendaryMap
python tools/logs/logs.py skse             # --warn adds warnings, --all every plugin log
```

Add `--json` for machine-readable output. The `diagnose-crash` skill
(`.claude/skills/`) is the step-by-step workflow built on it.

## Commands

- `recent` shows when the last game session started, recent crash logs (the
  newest one is marked if it is from that session), the Papyrus log and how
  many SKSE logs the session wrote.
- `crash` summarises a crash log:
  - the exception and the faulting address, flagged when it is a null pointer;
  - hints on where the crash sits: in a mod DLL, or in game code below which
    mod frame, and hook chains (several DLLs passing one call along);
  - mod DLLs on the stack with their version and the MO2 mod that provides
    them. Probable frames (P) count for more than stack-scan frames (S);
  - the probable call stack, with Address Library IDs and the source
    locations Crash Logger found;
  - forms in registers and on the stack, each looked up in the current load
    order (winner, mod, how many plugins touch it). A warning is shown when
    the load order has changed since the crash;
  - mesh, texture and script paths named in the log.
- `papyrus` groups errors and warnings by script and message, counts the
  repeats, shows the first and last time and the top of the stack, and names
  the plugins behind the FormIDs. `stale-property` warnings (normal after a
  mod update on an old save) are hidden unless `--all` is given.
- `skse` shows the SKSE version, how many DLLs were checked and loaded, what
  SKSE noted about refused DLLs, and the error lines of every plugin log the
  last session wrote. Repeats are collapsed. Known-harmless errors (an
  optional partner mod that is not installed) are hidden unless `--benign`
  is given.

## Limits

- Only Crash Logger SSE/AE logs (`crash-*.log`) are parsed. NetScriptFramework
  and Trainwreck logs have other layouts.
- The hints in `crash` are a reading of the stack, not a verdict.
- The session start comes from the first line of `Papyrus.0.log`, or the
  creation time of `skse64.log` when Papyrus logging is off.
- Plugin logs have no common format. Error lines are found by level markers
  (`[error]`, `[E]`, `[critical]`...) or, in logs without them, by words like
  "failed" and "could not".
- FormIDs in a log use the load order of that session, but they are looked up
  in the current one.

## Files

- `logs.py`: command line
- `crashlog.py`: Crash Logger parser and the stack hints
- `papyrus.py`: Papyrus log parser and grouping
- `skselog.py`: `skse64.log` and plugin log scanning
- `modmap.py`: links to the MO2 setup (DLL → mod, FormID → record) via `tools/esp`
- `logpaths.py`: log folders; override with `LOGS_MY_GAMES`, `LOGS_SKSE_DIR`,
  `LOGS_SKSE_INI_DIR`, `LOGS_PAPYRUS_DIR`
- `test_logs.py`: run `python tools/logs/test_logs.py` after changing a parser
