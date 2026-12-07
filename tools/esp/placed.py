"""Where placed references are: a cache of every plugin's REFR/ACHR/... positions, and radius queries.

The cache lives in the index database (tables placed / placed_plugins) and is refreshed per plugin
from file size and mtime, like the record index. The first build reads every plugin (about a minute).
Queries use each reference's winning copy, so a ref moved by a later plugin is where that plugin put it.
"""
import math
import struct
import zlib

import espfile

PLACED = {b"REFR", b"ACHR", b"PGRE", b"PHZD", b"PMIS", b"PARW", b"PBAR", b"PBEA", b"PCON", b"PFLA"}
SCHEMA = """
CREATE TABLE IF NOT EXISTS placed_plugins(name TEXT PRIMARY KEY, size INT, mtime REAL);
CREATE TABLE IF NOT EXISTS placed(
    plugin TEXT, owner TEXT, obj INT, type TEXT, flags INT, base_owner TEXT, base_obj INT,
    world_owner TEXT, world_obj INT, cell_owner TEXT, cell_obj INT,
    x REAL, y REAL, z REAL, rx REAL, ry REAL, rz REAL, parent_owner TEXT, parent_obj INT, opposite INT);
CREATE INDEX IF NOT EXISTS p_space ON placed(world_owner, world_obj, x, y);
CREATE INDEX IF NOT EXISTS p_cell ON placed(cell_owner, cell_obj);
CREATE INDEX IF NOT EXISTS p_key ON placed(owner, obj);
CREATE INDEX IF NOT EXISTS p_plugin ON placed(plugin);
"""
FLAGS = {0x20: "deleted", 0x400: "persistent", 0x800: "initially disabled"}


def ensure(ix):
    """Bring the placement cache up to date with the active load order."""
    import os
    ix.db.executescript(SCHEMA)
    known = {r[0]: (r[1], r[2]) for r in ix.db.execute("SELECT name, size, mtime FROM placed_plugins")}
    for gone in set(known) - set(ix.plugins):
        ix.db.execute("DELETE FROM placed WHERE plugin=?", (gone,))
        ix.db.execute("DELETE FROM placed_plugins WHERE name=?", (gone,))
    todo = []
    for p in ix.plugins.values():
        st = os.stat(p.path)
        if known.get(p.name) != (st.st_size, st.st_mtime):
            todo.append((p, st))
    if todo:
        from index import log
        log(f"placing references from {len(todo)} plugin(s)...")
    for p, st in todo:
        ix.db.execute("DELETE FROM placed WHERE plugin=?", (p.name,))
        ix.db.executemany("INSERT INTO placed VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", _rows(ix, p))
        ix.db.execute("INSERT OR REPLACE INTO placed_plugins VALUES (?,?,?)", (p.name, st.st_size, st.st_mtime))
    if todo:
        ix.db.commit()


def _rows(ix, p):
    with open(p.path, "rb") as f:
        b = f.read()
    n = len(b)
    masters = [m.lower() for m in p.masters]

    def key(fid):
        return ix._owner(fid, masters, p.name) if fid else (None, None)

    stack = []   # (end, gtype, label)
    i = 24 + struct.unpack_from("<I", b, 4)[0]
    while i < n:
        while stack and i >= stack[-1][0]:
            stack.pop()
        t = b[i:i + 4]
        size = struct.unpack_from("<I", b, i + 4)[0]
        if t == b"GRUP":
            gtype, label = struct.unpack_from("<iI", b, i + 12)[0], struct.unpack_from("<I", b, i + 8)[0]
            stack.append((i + size, gtype, label))
            i += 24
            continue
        start, i = i + 24, i + 24 + size
        if t not in PLACED:
            continue
        flags, fid = struct.unpack_from("<II", b, start - 16)
        data = b[start:start + size]
        if flags & espfile.FLAG_COMPRESSED:
            try:
                data = zlib.decompress(data[4:])
            except zlib.error:
                continue
        name = pos = parent = None
        opp = 0
        j, m = 0, len(data)
        while j + 6 <= m:
            sig, ln = data[j:j + 4], struct.unpack_from("<H", data, j + 4)[0]
            if sig == b"NAME" and ln == 4:
                name = struct.unpack_from("<I", data, j + 6)[0]
            elif sig == b"DATA" and ln == 24:
                pos = struct.unpack_from("<6f", data, j + 6)
            elif sig == b"XESP" and ln >= 8:
                parent, popt = struct.unpack_from("<II", data, j + 6)
                opp = popt & 1
            j += 6 + ln
        world = next((g[2] for g in stack if g[1] == 1), 0)
        cell = next((g[2] for g in reversed(stack) if g[1] in (6, 8, 9, 10)), 0)
        if pos is None:
            pos = (None,) * 6
        o, ob = key(fid)
        bo, bb = key(name)
        wo, wb = key(world)
        co, cb = key(cell)
        po, pb = key(parent)
        yield (p.name, o, ob, t.decode(), flags, bo, bb, wo, wb, co, cb, *pos, po, pb, opp)


COLS = ("plugin owner obj type flags base_owner base_obj world_owner world_obj cell_owner cell_obj "
        "x y z rx ry rz parent_owner parent_obj opposite").split()


def _rowdict(r):
    return dict(zip(COLS, r))


def versions(ix, key):
    rows = [_rowdict(r) for r in ix.db.execute("SELECT * FROM placed WHERE owner=? AND obj=?", key)]
    rows = [r for r in rows if r["plugin"] in ix.plugins]
    return sorted(rows, key=lambda r: ix.plugins[r["plugin"]].pos)


def winner(ix, key):
    v = versions(ix, key)
    return v[-1] if v else None


def around(ix, space, x, y, z, radius, use_z=False):
    """Winning copies of refs within radius of (x, y[, z]). space: ('world', key) or ('cell', key)."""
    if space[0] == "world":
        sql = ("SELECT DISTINCT owner, obj FROM placed WHERE world_owner=? AND world_obj=? "
               "AND x BETWEEN ? AND ? AND y BETWEEN ? AND ?")
        params = (*space[1], x - radius, x + radius, y - radius, y + radius)
    else:
        sql = ("SELECT DISTINCT owner, obj FROM placed WHERE cell_owner=? AND cell_obj=? "
               "AND x BETWEEN ? AND ? AND y BETWEEN ? AND ?")
        params = (*space[1], x - radius, x + radius, y - radius, y + radius)
    out = []
    for key in ix.db.execute(sql, params).fetchall():
        w = winner(ix, key)
        if not w or w["x"] is None:
            continue
        if space[0] == "world" and (w["world_owner"], w["world_obj"]) != space[1]:
            continue
        if space[0] == "cell" and (w["cell_owner"], w["cell_obj"]) != space[1]:
            continue
        d = math.dist((x, y, z), (w["x"], w["y"], w["z"])) if use_z else math.dist((x, y), (w["x"], w["y"]))
        if d <= radius:
            out.append((d, w))
    return sorted(out, key=lambda t: t[0])


def space_of(row):
    if row["world_owner"]:
        return ("world", (row["world_owner"], row["world_obj"]))
    return ("cell", (row["cell_owner"], row["cell_obj"]))


def describe(ix, row, dist=None):
    """A display dict for one ref's winning copy."""
    key = (row["owner"], row["obj"])
    vers = versions(ix, key)
    base = (row["base_owner"], row["base_obj"])
    bw = ix.winner(base) if base[0] else None
    d = dict(ref=ix.label(key), load_order_id=ix.loid(key), type=row["type"],
             base=f"{bw['type']} {bw['edid'] or ''}".strip() if bw else "?",
             base_record=ix.label(base) if base[0] else None,
             pos=[round(row["x"], 1), round(row["y"], 1), round(row["z"], 1)],
             flags=[n for b, n in FLAGS.items() if row["flags"] & b],
             placed_by=ix.plugins[vers[0]["plugin"]].display if vers else None,
             winner=ix.plugins[row["plugin"]].display,
             edited_by=[ix.plugins[v["plugin"]].display for v in vers[1:]])
    if row["parent_owner"]:
        d["enable_parent"] = ix.label((row["parent_owner"], row["parent_obj"])) + (" (opposite)" if row["opposite"] else "")
    if dist is not None:
        d["distance"] = round(dist, 1)
    return d
