---
name: diagnose-crash
description: Diagnose a Skyrim crash, freeze, error or odd behavior in the Ancestries setup from the game's logs: the Crash Logger crash log, Papyrus log and SKSE plugin logs. Use when the user says the game crashed (CTD), froze, a mod "stopped working" or shows an error, or asks what the logs say about the last session.
---

# Diagnose a crash from the logs

Read-only, with `tools/logs/logs.py` (see `tools/logs/README.md`). Never edit
mods, plugins, INIs or the MO2 profile. A fix is a recommendation for the user
to apply in MO2, or a patch built in `F:\ClaudeTemp`.

## 1. See what the last session left

```powershell
python tools/logs/logs.py recent
```

Check whether the newest crash log belongs to the session the user is
describing (time, `<- this session`). If the user gave a time or crash file,
use that one. No crash log after a CTD means Crash Logger did not catch it
(freeze, out-of-memory, a crash before SKSE loads): go to step 4.

## 2. Read the crash log

```powershell
python tools/logs/logs.py crash          # newest; or a path, or 1 for the one before
```

Work through the output in this order:

- **reading**: the tool's hints about where the crash sits. A crash inside a
  mod DLL (frame 0) points at that DLL. A crash in `SkyrimSE.exe` makes the
  nearest mod frame the lead, if it is directly above frame 0.
- **Hook chains**: several DLLs in a row that each pass the same event on
  (input, render or update hooks) are not all suspects. Only the one nearest
  frame 0 is a real lead, and even that one may only be passing the call on.
- **Stack-scan frames (S)** are leftovers found on the stack. Mention them
  only to support a lead from the probable frames.
- **Graphics hooks** (ENB, ReShade, Community Shaders, `d3d11.dll`) show up in
  most crashes. Suspect them only when the crash is in rendering code and
  nothing else fits.
- **Forms**: each comes with what the current load order has at that FormID
  (winner plugin, its mod, how many plugins touch it). An NPC, reference or
  cell here is often the real cause, more than the DLLs. For a conflict,
  continue with the `investigate-record` skill (`esp.py who <FormID>`).
  `FF` forms are created at runtime; follow their base object instead.
- **File paths**: a mesh or texture named in the log is a strong lead (broken
  or wrongly converted asset). Find the mod that provides it.
- **"no plugins loaded yet"**: the crash was at startup or in the main menu,
  so ESP records are not involved. Look at DLLs, INIs and assets.
- **load order changed since the crash**: FormIDs may now point at other
  records. Say so and treat the form lookups as unreliable.

Use the Address Library ID (`ID 12332+0x12`) only as a name for the game
function. Do not guess what the function does unless a source confirms it.

## 3. Check the session around the crash

```powershell
python tools/logs/logs.py skse            # DLLs SKSE refused, error lines in plugin logs
python tools/logs/logs.py papyrus         # script errors grouped by script, plugin named by FormID
```

Look for anything that ties in with the lead from step 2: the same mod, a
missing master or plugin ("could not find plugin X"), a DLL refused for the
wrong game version, or a script error flood just before the crash time.
Papyrus errors seldom crash the game on their own, but a flood of them or
suspended stacks can explain freezes and stutter. `stale-property` warnings
are hidden by default (normal after a mod update on an old save).

## 4. Check the history

Before concluding, look for earlier findings on the same mod or crash:
`docs/diary.md`, `state/comments-notes.md` (the mod's notes) and Claude's
memory. A crash the diary already explains is not a new finding.

## 5. Report

Keep it short:

1. The crash: when, the exception, and where (module, frame 0). Say whether
   it was at startup or in game.
2. The lead or leads, strongest first, each with its evidence from the log
   and how strong that evidence is (frame position, P or S, forms, paths).
3. What else in the session supports or contradicts the lead.
4. Next steps, least invasive first: update or reinstall the mod, check its
   requirements and version against SKSE and the game (1.6.1170), test with
   the suspect mod disabled (the user does this in MO2), look at a record
   with `investigate-record`, report to the mod author with the crash log.
5. What is unknown. One crash log is a lead, not proof. Repeat crashes with
   the same frame 0 and lead make it much stronger, so compare with older
   crash logs (`logs.py crash 1`, `crash 2`).

Do not record results in `docs/diary.md` or mark anything fixed or tested
unless the user asks.
