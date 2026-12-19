---
name: build-patch
description: Build a small Skyrim patch plugin (usually ESL) for the Ancestries load order — override records from other plugins with targeted changes, move or re-parent placed references, add simple new records — then validate it and hand it over as a zip. Use when a conflict or bug needs a compatibility patch, the user asks to "make a patch/fix ESL", or asks to change an existing patch the project built.
---

# Build a patch plugin

Patches are built by a short script on top of `tools/esp/patch.py` and
validated by `esp check` (see `tools/esp/README.md`). Never write plugin bytes
by hand, and never build into the MO2 mods folder, profile or Overwrite; the
builder refuses those folders. If the user asks to update an installed patch in
place, run `python tools/mods/modedit.py backup "<mod>"` first, then copy the
built file over.

## 1. Pin down the change

- Know the exact records (`esp who` / `esp dump`; the `investigate-record`
  skill if the cause isn't clear yet) and the smallest change that fixes it.
  Prefer changing one field over copying a whole record from somewhere else.
  A patch that "reverts everything to vanilla" usually fixes one field and
  breaks others.
- Decide which copy to start from: the current winner (the default) or a
  specific plugin (`source=`). Starting from the winner keeps every other
  mod's changes.
- Values from the CK (position, rotation in degrees) can be used as they are.
  Ask the user for them rather than estimating placement from bounds or
  distances.

## 2. Write the build script

In `F:\ClaudeTemp\<topic>\build.py` (one folder per topic, kept so the patch
can be rebuilt):

```python
import struct, sys
sys.path.insert(0, r"F:\Modding\Skyrim\Ancestries-Codex\tools\esp")
from patch import Patch

p = Patch("<Mod A> - <Mod B> - Patch.esp", description="One sentence: what it fixes and how.")
r = p.copy("Plugin.esp:01ABCD")              # override
assert r.fid("TPLT") == p.key("LvlHorse")    # assert the value you expect to replace
r.set_fid("TPLT", "EncHorseBrown")
p.save(r"F:\ClaudeTemp\<topic>")             # .esp + .zip, then runs the check
```

Useful calls:
- `copy(record, source=None, drop=())` makes an override.
- `new(type, edid, subs)` adds a new record that isn't placed in a cell.
- On a record:
  - `set(sig, data, fids=)` replaces a field; `insert(..., before=/after=)` adds one; `remove(sig)` deletes it.
  - `set_fid(sig, record, offset)` points a FormID field at another record.
  - `set_placement(pos, rot_deg)` moves a placed reference; `fid(sig)` and `get(sig)` read a field.
- FormIDs are given as records (`"Plugin.esp:FORMID"`, an EditorID, or a
  `Record`), never as raw numbers. Raw `struct.pack` is for non-FormID data
  only, with the FormID set through `fids={offset: record}`.

Add asserts for what the script assumes, such as the old value or the
record's flags, so that a rebuild after a mod update fails instead of
silently patching something else.

If `save` refuses a raw field ("master indices differ"), find out what the
field holds. If it has FormIDs, add its offsets to `FID_SLOTS` in `patch.py`;
if not, add it to `NO_FIDS`. Then re-run `test_patch.py`. Never work around
the refusal.

## 3. Read the check

`save` prints the `esp check` report; it can also be run alone with
`python tools/esp/esp.py check <file>`. Before handing the patch over:

- **0 errors.** `save` raises on errors.
- **Each override changes only the fields you meant to change.** An
  unexpected `changed`/`added`/`removed` means a wrong source or a wrong edit.
- **`(= X's value, reverts Y)`** must be intended. For example, the mules fix
  deliberately puts Skyrim.esm's TPLT back.
- **Parent CELL/WRLD records** should be "identical to the copy before it",
  or overridden later by the generated patches (Synthesis, DynDOLOD,
  Occlusion). Explain any warning to the user.
- **Masters:** the list is expected, and nothing surprising was pulled in.

## 4. Hand it over

- Give the user the zip path and tell them where the plugin should load
  (after which plugins). Tell them whether anything needs re-running
  afterwards: Synthesis, the Bashed Patch, or DynDOLOD for placed
  references with LOD.
- Say what is not tested in game, and how to test it. When console commands
  help, give load-order FormIDs (`esp who` prints them). Add these tests to
  `docs/testing.md` (see the `testing` skill).
- Offer a one-line `[PATCH]` comment for the README, but don't edit the
  README or diary unless asked.
- Save a memory note: what the patch does, its build script path, and
  whether it has been tested.
