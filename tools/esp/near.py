"""`esp near`: what is placed around a reference or a point, or around everything one plugin places.

  around a spot   every ref (winning copy) within the radius, nearest first
  --plugin A      for each ref A adds or moves: other plugins' new or edited refs within the radius,
                  grouped by plugin. Refs A itself edits are left out (see `esp conflicts`). Vanilla refs nobody edits, and edits by generated plugins only
                  (Synthesis, DynDOLOD, Occlusion, Bashed Patch), are left out.
"""
import math
import struct

import config
import placed


def _center(ix, target, world=None, cell=None):
    """(space, x, y, z, description) for a record or 'x,y[,z]'."""
    parts = target.replace(" ", "").split(",")
    if len(parts) in (2, 3) and all(_isfloat(p) for p in parts):
        x, y = float(parts[0]), float(parts[1])
        z = float(parts[2]) if len(parts) == 3 else 0.0
        if cell:
            space = ("cell", _one(ix, cell))
        else:
            space = ("world", _one(ix, world or "Tamriel"))
        return space, x, y, z, f"point {x:.0f}, {y:.0f}, {z:.0f}", None
    key = _one(ix, target)
    w = placed.winner(ix, key)
    if not w or w["x"] is None:
        raise ValueError(f"{target} is not a placed reference with a position")
    return placed.space_of(w), w["x"], w["y"], w["z"], None, w


def _one(ix, text):
    keys = ix.keys_for(text)
    if len(keys) != 1:
        raise ValueError(f"{text!r} matches {len(keys)} records; use Plugin.esp:FORMID")
    return keys[0]


def _isfloat(s):
    try:
        float(s)
        return True
    except ValueError:
        return False


def _base_ok(ix, row, types):
    if not types:
        return True
    bw = ix.winner((row["base_owner"], row["base_obj"])) if row["base_owner"] else None
    return bool(bw and bw["type"] in types)


def around(ix, target, radius=500, world=None, cell=None, types=None, use_z=False, limit=60):
    placed.ensure(ix)
    space, x, y, z, desc, row = _center(ix, target, world, cell)
    center = placed.describe(ix, row) if row else dict(point=desc)
    hits = []
    for d, w in placed.around(ix, space, x, y, z, radius, use_z):
        if row and (w["owner"], w["obj"]) == (row["owner"], row["obj"]):
            continue
        if _base_ok(ix, w, types):
            hits.append(placed.describe(ix, w, d))
    sw = ix.winner(space[1])
    name = f"{sw['type']} {sw['edid'] or ''} [{ix.label(space[1])}]".replace("  ", " ") if sw else ix.label(space[1])
    return dict(center=center, space=name, radius=radius, total=len(hits), refs=hits[:limit])


def _generated():
    return {g.lower() for g in config.GENERATED_PLUGINS}


def by_plugin(ix, plugin, radius=400, types=None, use_z=False, limit=40):
    """Other plugins' new or edited refs near the refs a plugin adds or moves."""
    placed.ensure(ix)
    me = ix.plugin(plugin)
    gen = _generated()
    mine = []   # this plugin's new refs and refs it moves
    rows = [placed._rowdict(r) for r in ix.db.execute("SELECT * FROM placed WHERE plugin=?", (me.name,)).fetchall()]
    touched = {(r["owner"], r["obj"]) for r in rows}   # its own edits are `esp conflicts` territory
    for r in rows:
        if r["x"] is None:
            continue
        key = (r["owner"], r["obj"])
        if key[0] != me.name:
            vers = placed.versions(ix, key)
            prev = [v for v in vers if ix.plugins[v["plugin"]].pos < me.pos]
            if prev and prev[-1]["x"] is not None and math.dist((r["x"], r["y"], r["z"]), (prev[-1]["x"], prev[-1]["y"], prev[-1]["z"])) < 0.5:
                continue   # edits the ref without moving it
        mine.append(r)
    near = {}   # other key -> (distance, my ref row, other winner row)
    for r in mine:
        for d, w in placed.around(ix, placed.space_of(r), r["x"], r["y"], r["z"], radius, use_z):
            k = (w["owner"], w["obj"])
            if k in touched or not _base_ok(ix, w, types):
                continue
            if k not in near or d < near[k][0]:
                near[k] = (d, r, w)
    groups = {}
    for k, (d, r, w) in near.items():
        vers = placed.versions(ix, k)
        editors = [v["plugin"] for v in vers if v["plugin"] != me.name and v["plugin"] not in gen]
        # skip vanilla refs nobody but the base game (or this plugin, or generated output) touches
        if all(ix.plugins[p].pos <= 4 for p in editors):
            continue
        who = ix.plugins[editors[-1]].display
        mine_d = placed.describe(ix, r)
        item = placed.describe(ix, w, d)
        item["near"] = f"{mine_d['base']} [{mine_d['ref']}]"
        groups.setdefault(who, []).append(item)
    out = [dict(plugin=p, refs=sorted(v, key=lambda i: i["distance"])[:limit], total=len(v))
           for p, v in sorted(groups.items(), key=lambda kv: min(i["distance"] for i in kv[1]))]
    return dict(plugin=me.display, radius=radius, own_refs=len(mine), edited=len(touched) - len(mine), groups=out)


def _line(i, show_near=False):
    flags = f"  ({', '.join(i['flags'])})" if i["flags"] else ""
    parent = f"  parent {i['enable_parent']}" if i.get("enable_parent") else ""
    edits = f"  edited by {', '.join(i['edited_by'])}" if i["edited_by"] else ""
    s = (f"  {i['distance']:6.0f}  {i['base']:<40} [{i['ref']}] {i['load_order_id']}"
         f"  placed by {i['placed_by']}{edits}{flags}{parent}")
    if show_near:
        s += f"\n          near {i['near']}"
    return s


def format_around(r):
    c = r["center"]
    if "point" in c:
        head = f"within {r['radius']} of {c['point']} in {r['space']}"
    else:
        head = (f"within {r['radius']} of {c['base']} [{c['ref']}] {c['load_order_id']} at "
                f"{', '.join(f'{v:.0f}' for v in c['pos'])} in {r['space']} (winner {c['winner']})")
    lines = [head, f"  {r['total']} refs" + (f", nearest {len(r['refs'])} shown (--limit)" if r["total"] > len(r["refs"]) else "")]
    lines += [_line(i) for i in r["refs"]]
    return "\n".join(lines)


def format_by_plugin(r):
    lines = [f"{r['plugin']}: {r['own_refs']} refs it adds or moves; other plugins' new or edited refs "
             f"within {r['radius']} of them (refs it edits itself are left out; see esp conflicts):"]
    if not r["groups"]:
        lines.append("  none")
    for g in r["groups"]:
        lines.append(f"\n  {g['plugin']}  ({g['total']} refs)")
        lines += [_line(i, show_near=True) for i in g["refs"]]
    return "\n".join(lines)
