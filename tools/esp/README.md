# esp — plugin queries against the live load order

Read-only. Reads the live MO2 profile (`loadorder.txt`, `plugins.txt`,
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
```

A record can be given as `Plugin.esp:01ABCD`, a load-order FormID (`000D907C`,
`FE084801`), or an exact EditorID. Add `--json` for machine-readable output.

## Commands

- `who` lists every plugin with a copy of the record in load order, marks the
  winner, and says which subrecords each one changed compared with the copy
  before it. `LOST in winner` lists a plugin's own changes that the winning
  copy does not carry. Copies identical to the original are marked ITM. For CELL and
  WRLD records that is normal: a plugin carries them so it can hold its refs.
- `dump` prints the subrecords of the winning copy (or `-p` a given plugin's).
  4-byte values and arrays that point at existing records are shown with their
  type and EditorID. Float-looking arrays are shown as floats.
- `find` searches EditorIDs (substring, case-insensitive), optionally by type.
- `info` shows a plugin's path, providing mod, flags, masters and record counts.

## Limits

- There are no record definitions as in xEdit. Comparison is by bytes per subrecord.
  FormIDs that only differ because master lists differ count as equal, and
  known noise is ignored (`XCLC` unused flag bits, `XCLR` region order).
- Localized strings (Skyrim.esm `FULL`, `DESC`) show as string ids, not text.
- The FormID and float hints in `dump` are guesses based on value shape.

## Files

- `esp.py` — command line
- `index.py` — SQLite index and lookups
- `mo2.py` — live MO2 profile: active load order, plugin file resolution
- `espfile.py` — low-level plugin parsing
- `config.py` — paths; override with `ESP_MO2_BASE`, `ESP_MO2_PROFILE`,
  `ESP_GAME_DATA`, `ESP_INDEX_DIR`
