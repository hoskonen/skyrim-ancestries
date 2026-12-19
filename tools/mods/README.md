# mods — safe edits in the live MO2 mods folder

`modedit.py` backs up a mod before it is changed and sets its MO2 metadata.

```powershell
python tools/mods/modedit.py backup "<mod>"       # full copy; opens the mod for edits for 12 hours
python tools/mods/modedit.py diff "<mod>"         # what changed since the newest backup
python tools/mods/modedit.py restore "<mod>"      # put the newest backup back (--stamp for an older one)
python tools/mods/modedit.py list
python tools/mods/modedit.py meta "<mod>" --url https://github.com/author/repo
python tools/mods/modedit.py meta-batch file.json # [{"mod": ..., "url": ..., "comment": ...}, ...]
```

- Backups go to `F:\ClaudeTemp\mod-backups\<mod>\<timestamp>` and are never
  deleted automatically. Mods over 2 GB need `--big`.
- The guard hook (`tools/hooks`) blocks writes to a mod without a fresh backup.
- `meta` changes only the comment or URL in `meta.ini`, without a backup. It
  keeps an existing value unless `--replace` is given, and refuses while MO2
  runs, because MO2 can write its own copy back.

Test: `python tools/mods/test_modedit.py`
