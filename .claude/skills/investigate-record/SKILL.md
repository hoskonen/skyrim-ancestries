---
name: investigate-record
description: Investigate a Skyrim record conflict in the Ancestries load order — which plugins override a record (by EditorID or FormID), what each changed, which changes are lost in the winner, and what to do about it. Use when the user asks why something behaves oddly in game and the cause may be a record override, asks "who touches X", or wants a conflict checked before or after installing a mod.
---

# Investigate a record conflict

Read-only investigation of the live MO2 load order with `tools/esp/esp.py`
(see `tools/esp/README.md`). Never edit mods, plugins or the MO2 profile; a fix
is a recommendation, or a patch built in `F:\ClaudeTemp` and packaged for the
user to install.

## 1. Find the record

- An EditorID or FormID given → use it directly.
- Only a description ("the guard sandbox on the Whiterun tower") →
  `python tools/esp/esp.py find <text> [-t TYPE]` and pick the candidates.
  If several fit, show them and ask; do not guess.
- A thing seen in game with a console FormID → that is a load-order FormID
  (`000D907C`, `FE084801`); pass it as is.

## 2. Get the override chain

```powershell
python tools/esp/esp.py who <record> --mods
```

Read each line: what that plugin changed against the copy before it, and
`LOST in winner: ...` for its changes the winning plugin does not carry. Those
lost changes are the conflict candidates. `identical to origin (ITM)` copies
change nothing (normal for CELL/WRLD that hold refs).

## 3. Look at the values that matter

For each lost or suspicious subrecord, compare the copies:

```powershell
python tools/esp/esp.py dump <record> -p <plugin A>
python tools/esp/esp.py dump <record> -p <winner>
```

Name the fields from your knowledge of the record format (UESP / xEdit
definitions), and say when a field's meaning is uncertain. `dump` gives
references by EditorID and float-looking arrays as floats; these are shape
guesses.

## 4. Judge it

For each lost change, decide which applies, with the evidence:

- **Intended** — the winner deliberately replaces it (a patch for that mod, a
  later overhaul of the same feature). Check the winner's masters with
  `esp.py info <plugin>`: a patch usually has the overwritten plugin as master.
- **Accidental** — the winner carries an older copy of a field it did not mean
  to touch (classic: USSEP fixes reverted by a mod built on vanilla).
- **Unclear** — say so and say what would settle it (an in-game test, the mod's
  description, xEdit).

Check the project history before concluding: `docs/diary.md`, the
`state/comments-notes.md` notes for the mods involved, and Claude's memory
for earlier findings on the same record.

## 5. Report

Keep it short:

1. The record (type, EditorID, FormID) and the override chain, winner marked.
2. Each lost change: who made it, who overrides it, the values, and the verdict.
3. Options, least invasive first: leave it; move a plugin in the load order
   (the user does this in MO2); a small patch ESP (built in `F:\ClaudeTemp`,
   given as a zip); report to the mod author.
4. What was not verified (nothing here is tested in game unless the user says so).

Do not record results in `docs/diary.md` or mark anything tested unless the
user asks.
