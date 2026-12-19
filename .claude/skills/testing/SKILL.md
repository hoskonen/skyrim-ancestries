---
name: testing
description: Maintain the list of in-game tests still to do (docs/testing.md and "To Be Tested" in the README) — add tests for a new patch or mod, record the user's results, and plan a testing trip by place. Use when a patch or fix is handed over or a new mod needs an in-game check, when the user reports a result ("the Ratway door works", "trapdoor is broken", "tested the potion"), or asks what is left to test ("what can I test in Riften?", "what should I test next?").
---

# Testing list

`docs/testing.md` is the source. `tools/sync-mo2.ps1` generates the README's
"To Be Tested" block from it, so never edit that block by hand. The block also
shows the user's own `[TEST]` notes from MO2; only the user changes those.

**Never mark anything as tested unless the user says they tested it.** Reading
files, `esp check` and logs are not in-game tests.

## Format

The sync script reads the `##` and `###` headings and the `Status` and
`Waiting for` lines, so keep them exactly like this:

```
## Place

### Short test name

- Added: YYYY-MM-DD
- Status: Open
- Waiting for: Synthesis rerun
- Mod: MO2 name of the patch or mod

1. [ ] Step, with a console command where it helps.

Expected: what the user should see if it works.
```

- Places are holds or towns (Riften, Dawnstar, Solstheim); tests that work
  anywhere go under `## Anywhere`. Reuse a place before adding one, and remove
  a place when its last test goes.
- Test names are unique and plain. They are the README line.
- `Status` is one of:
  - `Open`
  - `Maybe tested`: the notes don't say; the user has to confirm.
  - `Failed YYYY-MM-DD: what happened`
- `Waiting for` is only there while something must be done first (a generator
  rerun, a reinstall). Remove it once that is done.

## Add

When a patch or fix is handed over (`build-patch`), or a check finds something
only the game can show (`check-new-mod`, `diagnose-crash`):
- Add one entry per thing to look at, today's date, `Status: Open`.
- Only add tests that can fail in a way that matters. A clean mod needs none.
- Use load-order FormIDs from `esp who`, not file-local ones. Doors and
  persistent NPCs work with `player.moveto`; exterior cells with
  `cow Tamriel x y`; interiors with `coc`.
- If a patch was rebuilt, update its entry instead of adding a second one.
- If a listed mod is removed, ask before deleting its tests.

## Record results

- **Passed:** remove the entry and add a line under today's heading in
  `docs/diary.md`: what was tested and that it works. If today has no heading,
  add one in the diary's format. Update the memory note that says "untested".
- **Partly passed:** tick the steps that passed and keep the entry.
- **Failed:** set `Status: Failed YYYY-MM-DD: ...` in the user's words, keep
  the entry, and look into it if the user wants. After a new fix, set it back
  to `Open` and note the new version.
- If it's unclear which entry the user means, ask.

## Plan a trip

For "what can I test in X?":
- List the tests for that place, then those under `Anywhere` that fit the
  same trip. Leave out tests that still wait for something, and say why.
- Check mod-added FormIDs again with `esp who` first; their prefix changes
  with the load order.
- Give the steps in a sensible order, with the console commands and the
  expected results. Put tests that need a separate save last.

## Afterwards

Run `powershell -ExecutionPolicy Bypass -File tools/sync-mo2.ps1` to refresh
the README block. It also refreshes the state files. If those show other
changes in MO2, say so and offer a full sync. Don't commit.
