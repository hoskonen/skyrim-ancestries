"""SQLite index of every record in the active load order, refreshed incrementally from file size/mtime."""
import os
import sqlite3
import sys
import time

import config
import espfile
import mo2

SCHEMA = """
CREATE TABLE IF NOT EXISTS plugins(
    name TEXT PRIMARY KEY, display TEXT, path TEXT, mod TEXT, size INT, mtime REAL,
    flags INT, light INT, masters TEXT);
CREATE TABLE IF NOT EXISTS records(
    plugin TEXT, owner TEXT, obj INT, fid INT, type TEXT, off INT, flags INT, edid TEXT);
CREATE INDEX IF NOT EXISTS r_key ON records(owner, obj);
CREATE INDEX IF NOT EXISTS r_edid ON records(edid COLLATE NOCASE);
CREATE INDEX IF NOT EXISTS r_plugin ON records(plugin);
"""


class NotFound(KeyError):
    """A plugin or load-order index the user named does not exist; shown as a plain message."""


def log(msg):
    print(msg, file=sys.stderr, flush=True)


class Plugin:
    def __init__(self, row, pos, loid):
        self.name, self.path, self.mod = row[0], row[2], row[3]
        self.display = os.path.basename(self.path)  # real file-name case; loadorder.txt may be lower-case
        self.flags, self.light = row[6], bool(row[7])
        self.masters = [m for m in row[8].split("|") if m]
        self.localized = bool(self.flags & espfile.FLAG_LOCALIZED)
        self.pos, self.loid = pos, loid


class FilePlugin:
    """A plugin file that is not (or not yet) in the index, at an assumed load-order position."""
    def __init__(self, path, hdr, pos):
        self.path, self.display = path, os.path.basename(path)
        self.name = self.display.lower()
        self.masters, self.light, self.localized = hdr.masters, hdr.light, hdr.localized
        self.flags, self.mod, self.pos, self.loid = hdr.flags, None, pos, "??"


class Index:
    def __init__(self, profile=None, refresh=True, force=False):
        self.profile = profile or config.MO2_PROFILE
        os.makedirs(config.INDEX_DIR, exist_ok=True)
        self.db = sqlite3.connect(os.path.join(config.INDEX_DIR, f"index_{self.profile}.sqlite"))
        self.db.executescript(SCHEMA)
        self.order = mo2.active_load_order(self.profile)
        if refresh:
            self.refresh(force)
        self._load_plugins()

    # ---- building -------------------------------------------------------
    def refresh(self, force=False):
        paths = mo2.plugin_paths(self.profile)
        active = {}
        for name in self.order:
            hit = paths.get(name.lower())
            if hit:
                active[name.lower()] = (name, *hit)
            else:
                log(f"warning: active plugin not found on disk: {name}")
        headers = {k: espfile.Header(v[1]) for k, v in active.items()}
        self._light = {k: h.light for k, h in headers.items()}
        known = {r[0]: r[1:] for r in self.db.execute("SELECT name, path, size, mtime FROM plugins")}
        for gone in set(known) - set(active):
            self._drop(gone)
        todo = []
        for key, (name, path, mod) in active.items():
            st = os.stat(path)
            if force or known.get(key) != (path, st.st_size, st.st_mtime):
                todo.append((key, name, path, mod, st))
        if todo:
            log(f"indexing {len(todo)} plugin(s)...")
        t0 = time.time()
        for n, (key, name, path, mod, st) in enumerate(todo, 1):
            self._index_one(key, name, path, mod, st, headers[key])
            if len(todo) > 5 and (n % 50 == 0 or n == len(todo)):
                log(f"  {n}/{len(todo)} ({time.time() - t0:.0f}s)")
        self.db.commit()

    def _drop(self, key):
        self.db.execute("DELETE FROM records WHERE plugin=?", (key,))
        self.db.execute("DELETE FROM plugins WHERE name=?", (key,))

    def _index_one(self, key, name, path, mod, st, hdr):
        self._drop(key)
        masters = [m.lower() for m in hdr.masters]
        rows = []
        for t, fid, flags, off, edid in espfile.scan(path):
            owner, obj = self._owner(fid, masters, key)
            rows.append((key, owner, obj, fid, t, off, flags, edid))
        self.db.executemany("INSERT INTO records VALUES (?,?,?,?,?,?,?,?)", rows)
        self.db.execute("INSERT INTO plugins VALUES (?,?,?,?,?,?,?,?,?)",
                        (key, name, path, mod, st.st_size, st.st_mtime, hdr.flags, int(hdr.light), "|".join(hdr.masters)))

    def _is_light(self, key):
        return self._light.get(key, key.endswith(".esl"))

    def _owner(self, fid, masters, self_key):
        idx = fid >> 24
        owner = masters[idx] if idx < len(masters) else self_key
        obj = fid & 0xFFFFFF
        if self._is_light(owner):
            obj &= 0xFFF
        return owner, obj

    # ---- lookups --------------------------------------------------------
    def _load_plugins(self):
        rows = {r[0]: r for r in self.db.execute("SELECT * FROM plugins")}
        self.plugins, self.by_loid = {}, {}
        full = light = 0
        for pos, name in enumerate(self.order):
            row = rows.get(name.lower())
            if not row:
                continue
            if row[7]:
                loid = f"FE{light:03X}"
                light += 1
            else:
                loid = f"{full:02X}"
                full += 1
            p = Plugin(row, pos, loid)
            self.plugins[p.name] = p
            self.by_loid[loid] = p
        self._light = {k: p.light for k, p in self.plugins.items()}

    def plugin(self, name):
        p = self.plugins.get(name.lower())
        if not p:
            raise NotFound(f"plugin is not active in profile {self.profile}: {name}")
        return p

    def add_file(self, path):
        """Add a plugin file that isn't enabled, at the end of the load order. For this run only: never committed."""
        hdr = espfile.Header(path)
        p = FilePlugin(path, hdr, len(self.order))
        if p.name in self.plugins:
            raise NotFound(f"{p.display} is already active; use its name")
        p.loid = "(not active) "
        self._light[p.name] = p.light
        self._index_one(p.name, p.display, path, None, os.stat(path), hdr)
        self.plugins[p.name] = p
        return p

    def resolve_local(self, plugin, fid):
        """Plugin-local FormID -> (owner, obj) key."""
        return self._owner(fid, [m.lower() for m in plugin.masters], plugin.name)

    def parse_key(self, text):
        """'Skyrim.esm:0D907C', a load-order FormID like '000D907C' / 'FE012800', or None if neither."""
        text = text.strip()
        if ":" in text or "|" in text:
            plug, _, hexid = text.replace("|", ":").rpartition(":")
            p = self.plugin(plug)
            obj = int(hexid, 16) & 0xFFFFFF
            return p.name, obj & 0xFFF if p.light else obj
        if len(text) == 8 and all(c in "0123456789abcdefABCDEF" for c in text):
            v = int(text, 16)
            if v >> 24 == 0xFE:
                p = self.by_loid.get(f"FE{(v >> 12) & 0xFFF:03X}")
                obj = v & 0xFFF
            else:
                p = self.by_loid.get(f"{v >> 24:02X}")
                obj = v & 0xFFFFFF
            if not p:
                raise NotFound(f"no active plugin at load-order index of {text}")
            return p.name, obj
        return None

    def find_edid(self, edid):
        rows = self.db.execute("SELECT DISTINCT owner, obj FROM records WHERE edid = ? COLLATE NOCASE", (edid,))
        return [(o, b) for o, b in rows]

    def keys_for(self, text):
        """Keys matching a FormID or exact EditorID."""
        key = self.parse_key(text)
        return [key] if key else self.find_edid(text)

    def versions(self, key):
        """Every active plugin's copy of a record, in load order (last one wins)."""
        rows = self.db.execute("SELECT plugin, type, off, flags, edid, fid FROM records WHERE owner=? AND obj=?", key).fetchall()
        out = [dict(plugin=self.plugins[r[0]], type=r[1], off=r[2], flags=r[3], edid=r[4], fid=r[5])
               for r in rows if r[0] in self.plugins]
        return sorted(out, key=lambda v: v["plugin"].pos)

    def body(self, version):
        return espfile.read_record(version["plugin"].path, version["off"])[3]

    def winner(self, key):
        v = self.versions(key)
        return v[-1] if v else None

    def label(self, key):
        owner = self.plugins.get(key[0])
        width = 3 if owner and owner.light else 6
        return f"{owner.display if owner else key[0]}:{key[1]:0{width}X}"

    def loid(self, key):
        p = self.plugins.get(key[0])
        if not p:
            return None
        return f"{p.loid}{key[1]:03X}" if p.light else f"{p.loid}{key[1]:06X}"
