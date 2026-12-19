---
name: check-new-mod
description: Check how a new or updated Skyrim mod fits the Ancestries load order before or after the user enables it — record conflicts (what it reverts, replaces or loses), plugin position, asset overlaps, whether a patch is needed, and what must be regenerated. Use when the user says they are installing, adding or trying a mod and asks about conflicts, compatibility, load order or "how does it fit my stack", including when xEdit shows nothing.
---

# Check a new mod

Read-only. The user installs, enables and orders mods in MO2. Recommend; never
change mods, plugins or the profile. A patch, if needed, goes through the
`build-patch` skill.

## 1. What the mod is

- Find its folder in `F:\Modding\Skyrim\Ancestries\mods\` and list its
  plugins, scripts, meshes, textures and BSAs. For FOMOD installs, only the
  installed result counts.
- For each plugin: `python tools/esp/esp.py info <plugin>` if active,
  otherwise read the masters from the file (`esp conflicts` names any
  missing ones).
- Check `docs/diary.md`, `state/comments-notes.md` and memory for earlier
  findings on the mod or its neighbours, such as a previous version,
  patches already installed or known issues.
- If the user names the Nexus page, its description and posts often say what
  is required, what it's incompatible with and the intended load order. Ask
  for the page or its text rather than guessing.

## 2. Record conflicts

```powershell
python tools/esp/esp.py conflicts <plugin>                       # enabled
python tools/esp/esp.py conflicts "<path to .esp>" --after <X>   # not enabled yet: simulate a position
```

For a plugin that isn't enabled yet, pick `--after` as the plugin LOOT would
likely put it after: its last master, or the mod it patches or extends. Try a
second position when the order is the open question.

Read the sections in this order:
- **REVERTS:** the mod puts back an older value over another mod's change.
  This is the most common real problem (for example, undone USSEP fixes).
  For each one, judge whether it's intended (the mod deliberately replaces
  that feature) or accidental (it was built on vanilla copies).
- **REPLACES:** both mods changed the same field. Decide which change should
  win, or whether both are needed, which means a patch that merges them.
- **LOST:** the mod's own change is overridden by a later plugin. Either the
  later one is meant to win (a patch, or a later overhaul), or the order is
  wrong, or a patch is needed.
- **Plugins loading after it that edit the same records:** the shortlist for
  load-order questions.
- **ITM:** worth a note only for non-CELL records; the user can clean them in
  xEdit.

Expected noise you can name and dismiss:
- the generated patches winning (Synthesis, Bashed Patch, DynDOLOD,
  Occlusion, Late patches): they must be re-run instead;
- WRLD/persistent-CELL fields (TNAM/UNAM/MHDT/XCLR) that are overridden later.

Use `esp who <record>` and `esp dump <record> -p <plugin>` to look at actual
values for anything not obvious (see the `investigate-record` skill). Give
field meanings from UESP/xEdit knowledge and say when unsure.

## 2b. Placement in the world

If the mod adds or moves references (new REFR/ACHR in `conflicts`, or a
house, camp or encounter mod), check what ends up next to its objects. This
kind of clash doesn't show as a record conflict in xEdit. Examples: a camp
inside another mod's building, a quest container under a floor, two camps on
top of each other.

```powershell
python tools/esp/esp.py near --plugin <plugin>           # other mods' new/edited refs near its objects
python tools/esp/esp.py near <ref> --radius 300          # everything around one spot
```

- `--plugin` needs the plugin enabled; for a mod that isn't enabled yet,
  check specific spots with `near --at=x,y`.
- Distances are from origin to origin, so a large mesh (a house) can cover
  objects further away than they look. Judge with the base object: a house
  is about 500–900 units across. When it matters, ask the user to look in
  the CK, or in game with `tcl` and `player.moveto <load-order FormID>`.
- Watch enable parents: a disabled or opposite-parented object (like a ruin
  that disappears when a house is built) only clashes in one state.

## 3. Assets and scripts

`esp` covers records only. For loose files:
- List the mod's meshes, textures and scripts (`.pex`).
- Check whether other enabled mods ship the same relative paths. Search
  targeted folders, not the whole mods tree at once.
- MO2 priority (left pane; `modlist.txt`, top = highest) decides the winner,
  independently of plugin order. Say which mod should win, and why.
- Overridden scripts (`.pex`) matter most. A newer or fixed script losing to
  an older copy breaks quests silently.
- Assets inside BSAs can't be checked this way. Ask the user for MO2's
  Conflicts tab if it matters.

## 4. Conclusions

Decide and explain:
1. **Plugin position:** after which plugins and before which, with the
   records that force it. Check the decision by re-running `conflicts`
   with `--after` at that position.
2. **Patch:**
   - none needed;
   - an existing one: look on Nexus or among installed patches, and check
     the patch's masters and record set;
   - a new one: use the `build-patch` skill.
   Keep the patch to the fields in conflict.
3. **What to regenerate:**
   - Synthesis: records it patches (LAND, NPC, leveled lists...);
   - Bashed Patch: leveled lists, tags;
   - DynDOLOD/xLODGen: placed or moved objects, LOD-relevant statics;
   - Occlusion: new or changed buildings and landscape;
   - PGPatcher: meshes and textures;
   - Nemesis/Pandora: animations;
   - the FormID cache for some SKSE plugins.
4. **Save safety:** whether a new game is needed (new or changed quests,
   scripts already running, removed records) or the mod is safe mid-game.

## 5. Report

Keep it short:
- the verdict (fits / fits with order X / needs a patch / don't);
- the real conflicts, each with its evidence and judgement;
- what the user does in MO2, in order;
- what to regenerate;
- what wasn't verified (in game, inside BSAs, Nexus notes not read). If
  something needs an in-game check, add it to `docs/testing.md` (see the
  `testing` skill).

Save a memory note for a non-trivial mod: the verdict, the order, patches,
and the scripts used. Update the README only when the user asks for a sync.
