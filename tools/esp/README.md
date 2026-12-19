# esp — plugin queries against the live load order

Read-only on the MO2 setup: patches are built into `F:\ClaudeTemp` only, and
the builder refuses the mods, profile and Overwrite folders. Reads the live MO2 profile (`loadorder.txt`, `plugins.txt`,
`modlist.txt`), finds each active plugin in the mod folders, Overwrite or game
Data, and keeps an SQLite index of every record in `F:\ClaudeTemp\esp-index`.
Every command refreshes the index first, re-reading only plugins whose file
changed. A full build takes about 20 seconds.

```powershell
python tools/esp/esp.py who csHumanTankLvl1 --mods
python tools/esp/esp.py who 000D907C
python tools/esp/esp.py who "Skyrim.esm:009A26"
python tools/esp/esp.py dump csHumanTankLvl1 -p BladeAndBlunt.esp
python tools/esp/esp.py find WhiterunWatchtower -t CELL
python tools/esp/esp.py info BladeAndBlunt.esp
python tools/esp/esp.py index --rebuild
python tools/esp/esp.py conflicts "Rervun - Build Your Starter House.esp"
python tools/esp/esp.py conflicts "F:\path\to\New Mod.esp" --after 3DNPC.esp
python tools/esp/esp.py check "F:\ClaudeTemp\rervun\patch\Rervun - Interesting NPCs - Patch.esp"
python tools/esp/esp.py near 3DNPC.esp:29DCB4 --radius 300
python tools/esp/esp.py near --at=-4600,-8100 --radius 150 -t STAT
python tools/esp/esp.py near --plugin "Khajiit Caravan Mules.esp"
```

A record can be given as `Plugin.esp:01ABCD`, a load-order FormID (`000D907C`,
`FE084801`), or an exact EditorID. Add `--json` for machine-readable output.

## Commands

- `who` lists every plugin with a copy of the record in load order, marks the
  winner, and says which subrecords each one changed compared with the copy
  before it. `LOST in winner` lists a plugin's own changes that the winning
  copy does not carry. Copies identical to the original are marked ITM. For CELL and
  WRLD records that is normal: a plugin carries them so it can hold its refs.
- `dump` prints the subrecords of the winning copy (or `-p` a given plugin's; a path
  works for a plugin that isn't enabled).
  4-byte values and arrays that point at existing records are shown with their
  type and EditorID. Float-looking arrays are shown as floats.
- `find` searches EditorIDs (substring, case-insensitive), optionally by type.
- `info` shows a plugin's path, providing mod, flags, masters and record counts.
- `check` validates a built patch plugin; it need not be installed.
  - **Errors:**
    - broken group sizes;
    - inactive or out-of-order masters;
    - overrides of records the masters don't have;
    - FormIDs in known fields that point past the master list or at missing records;
    - new records outside the light range.
  - **Warnings:**
    - ITMs;
    - a parent CELL/WRLD/DIAL that the patch would win with different data;
    - a wrong HEDR record count;
    - missing masters of masters.
  - **Per record:** what the patch changes against the copy it overrides,
    and whether a changed value is an older plugin's
    (`= Skyrim.esm's value, reverts X`).
  - A patch that isn't installed is assumed to load right after its last
    master.
- `conflicts` shows how one plugin's changes meet the rest of the load order.
  It takes an active plugin, or a file that isn't enabled yet; `--after X`
  places that file after X, and the default is the end of the load order.
  A file with an active plugin's name but in another folder (a new version
  installed next to the old one) takes the active copy's place, so its
  result can be compared with the active version's.
  - **Per changed field**, compared with the copy loading just before the plugin:
    - `reverts X`: puts back the original value over X's change;
    - `replaces X`: X changed the field too, and this plugin sets another value;
    - `own`: nobody before it changed the field.
  - **Then the outcome:** `lost` (its own change is overridden later),
    `superseded` (its revert or replace is overridden later, so it has no
    effect), or in game.
  - **Records:** each one is listed once, under its most important kind. ITMs
    are listed too, except CELL/WRLD/DIAL records that only carry children.
  - **Plugins:** which ones edit the same records (not merely carry them),
    split into loading after and loading before.
  - `-t TYPE`, `--all` (also superseded and own-only records), `--limit`,
    `--json`.
  - `test_conflicts.py` pins it to findings checked by hand.
- `near` lists placed references (REFR, ACHR and the other placed types)
  around a spot, using each one's winning copy, so a ref moved by a later
  plugin shows where it ends up. Each row has:
  - the distance and base object;
  - who placed the ref and who edited it;
  - persistent, disabled or deleted flags, and the enable parent.
  - **Around a spot:** `near <ref>`, or `near --at=x,y[,z]` with `--world`
    (default Tamriel) or `--cell` for interiors. Use the `--at=` form for
    negative coordinates.
  - **Around a plugin:** `near --plugin A`. For each ref A adds or moves, it
    lists other plugins' new or edited refs within the radius, grouped by
    plugin. Left out are vanilla refs nobody edits, edits only by generated
    plugins (`config.GENERATED_PLUGINS`), and refs A edits itself (those
    belong to `conflicts`).
  - Options: `--radius` (default 500, 400 with `--plugin`), `-t BASETYPE`,
    `--z` for 3D distance (default horizontal), `--limit`, `--json`.
  - The positions come from a cache in the index database, refreshed per
    changed plugin. The first build reads every plugin (about 20 seconds).
  - `test_near.py` pins it to findings checked by hand.

## Building patches (`patch.py`)

Patches are built by a short script in `F:\ClaudeTemp\<topic>\` on top of
`patch.py`, never with hand-written bytes:

```python
import struct, sys
sys.path.insert(0, r"F:\Modding\Skyrim\Ancestries-Codex\tools\esp")
from patch import Patch

p = Patch("Rervun - Interesting NPCs - Patch.esp", description="One sentence for the plugin header.")
p.copy("3DNPC.esp:29DCB4").set_placement(pos=(-4516.3, -7795.6, -5770.6), rot_deg=(-60, 19.5, -79.1))
p.copy("3DNPC.esp:29DCB6").insert("XESP", struct.pack("<II", 0, 1),
                                  fids={0: "Rervun - Build Your Starter House.esp:000D62"}, before="DATA")
r = p.copy("Skyrim.esm:102D71", source="LHBH - Equestrian patch.esp")
r.set_fid("TPLT", "EncHorseBrown")
p.new("FLST", "MyList", [("LNAM", b"\0" * 4, {0: "DLC1ReflexesCount"})])
p.save(r"F:\ClaudeTemp\rervun\patch")   # .esp + .zip, then runs the check; raises on errors
```

- **Naming records:** the same forms as elsewhere (`Plugin.esp:FORMID`, a
  load-order FormID, or an EditorID). `copy` takes the winning copy outside
  the patch unless `source=` names a plugin.
- **FormIDs and masters:** FormIDs are kept as (plugin, object) pairs and
  written at save. The masters are the referenced plugins plus their own
  masters, in load order. The author is `hoskope`, and the ESL flag is set by
  default. `Patch(..., masters=["Mod A.esp", "Mod B.esp"])` adds masters no
  record needs, so a patch that copies from one mod still sorts after every
  mod it patches.
- **Remapping:** copied fields are remapped where the FormID positions are
  known (`FID_SLOTS`). Other fields are copied as raw bytes, which is only
  safe when the source plugin's master indices match the patch's. Otherwise
  `save` refuses and names the fields: add them to `FID_SLOTS`, or to
  `NO_FIDS` if they hold no FormIDs. Script data (`VMAD`) is remapped for
  records without fragments or aliases (`_vmad_fids`, registered per type,
  currently FLOR); navmesh data (`NVNM`) and location lists (LCTN `AC*`/`LC*`)
  are remapped too.
- **Placed and child records** keep their group in the source (world, block,
  cell, persistent or temporary, topic). Their CELL/WRLD/DIAL parents are
  added at save from the latest plugin before the patch whose copy fits the
  master list, so they carry current values. To choose a parent's copy
  yourself, `copy(cell)` it first.
- **Not supported yet:**
  - new placed records;
  - text from localized strings (`drop=` the field, or copy from a
    non-localized plugin);
  - editing an existing plugin in place.
- `test_patch.py` tests the builder and the check against the live profile.

## Limits

- There are no record definitions as in xEdit. Comparison is by bytes per subrecord.
  FormIDs that only differ because master lists differ count as equal, and
  known noise is ignored (`XCLC` unused flag bits, `XCLR` region order, `VHGT` padding, `DIAL TIFC` info count).
- Localized strings (Skyrim.esm `FULL`, `DESC`) show as string ids, not text.
- The FormID and float hints in `dump` are guesses based on value shape.

## Files

- `esp.py` — command line
- `index.py` — SQLite index and lookups
- `mo2.py` — live MO2 profile: active load order, plugin file resolution
- `patch.py` — patch builder (see above)
- `patchcheck.py` — `esp check`
- `conflicts.py` — `esp conflicts`; `test_conflicts.py` has its tests
- `near.py`, `placed.py` — `esp near` and the placement cache; `test_near.py` has its tests
- `test_patch.py` — tests for both (needs the live profile)
- `espfile.py` — low-level plugin parsing
- `config.py` — paths; override with `ESP_MO2_BASE`, `ESP_MO2_PROFILE`,
  `ESP_GAME_DATA`, `ESP_INDEX_DIR`
