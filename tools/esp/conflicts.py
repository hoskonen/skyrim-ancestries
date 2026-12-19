"""How one plugin fits the load order: what it overrides and how its changes meet everyone else's.

For each record the plugin overrides, each field it changes (against the copy loading just before it)
is classified:
  reverts     it puts back the original value over an earlier plugin's change (the classic undone USSEP fix)
  replaces    an earlier plugin changed the field too, and this one sets a different value
  own         nobody before it changed the field
and then whether its value reaches the game, or a later plugin overrides it:
  lost        its own change is overridden later
  superseded  its revert/replace is overridden later, so it has no effect
Copies that change nothing are ITM (parent CELL/WRLD/DIAL that only carry children are not counted).

The plugin can be active or just a file (a mod not enabled yet). A file is placed at the end of the load
order unless after= names the plugin it should load after. A file with the name of an active plugin but
another path (a new version installed in a second mod folder) takes the active copy's place instead.
"""
import collections
import os

import espfile
import esp
from index import FilePlugin
from patch import CHILD_GROUP_PARENT

# per field: how it relates to earlier plugins, and whether its value reaches the game
ORDER = ("reverts", "replaces", "lost", "superseded", "own", "itm")
TITLES = {"reverts": "REVERTS earlier plugins' changes (in game)",
          "replaces": "REPLACES earlier plugins' changes (in game)",
          "lost": "LOST: its own change is overridden by a later plugin",
          "superseded": "reverts/replaces others, but a later plugin overrides it (no effect)",
          "own": "own changes only, in game",
          "itm": "ITM (identical to the copy before it)"}


def _eq(ix, sig, a, pa, b, pb):
    a, b = a.get(sig, []), b.get(sig, [])
    return len(a) == len(b) and all(esp._same(ix, sig, x, pa, y, pb) for x, y in zip(a, b))


def analyse(ix, plugin, after=None):
    """plugin: active plugin name or a path to a plugin file."""
    active = ix.plugins.get(os.path.basename(plugin).lower())
    # a file that isn't the active copy: a mod not enabled yet, or a new version of an active plugin
    # (same file name, other folder), which then takes the active copy's place unless after= is given
    is_file = os.path.isfile(plugin) and (
        active is None or os.path.normcase(os.path.abspath(plugin)) != os.path.normcase(os.path.abspath(active.path)))
    if is_file:
        hdr = espfile.Header(plugin)
        missing = [m for m in hdr.masters if m.lower() not in ix.plugins]
        if missing:
            raise ValueError(f"masters not active: {', '.join(missing)}")
        if after:
            pos, where = ix.plugin(after).pos + 0.5, f"not active; placed after {after}"
        elif active:
            pos, where = active.pos, f"replaces the active copy at position {active.pos} ({active.path})"
        else:
            pos, where = len(ix.order) + 0.5, "not active; placed at the end of the load order"
        me = FilePlugin(plugin, hdr, pos)
        items = [(t, fid, flags, off, groups) for t, fid, flags, off, groups in espfile.walk(plugin)]

        def body(off):
            return espfile.read_record(plugin, off)[3]
    else:
        me = ix.plugin(os.path.basename(plugin))
        if after:
            raise ValueError("after= is only for a plugin that is not active")
        where = f"active at position {me.pos} (load-order ID {me.loid})"
        items = [(t, fid, flags, off, groups) for t, fid, flags, off, groups in espfile.walk(me.path)]

        def body(off):
            return espfile.read_record(me.path, off)[3]

    parents = set()
    for _, _, _, _, groups in items:
        for gtype, label in groups:
            if gtype in CHILD_GROUP_PARENT:
                parents.add(int.from_bytes(label, "little"))

    new, overrides, itm = collections.Counter(), collections.Counter(), collections.Counter()
    sharing = collections.defaultdict(lambda: [0, 0])   # plugin -> [records shared, of which it loads after]
    rows, errors = [], []
    for t, fid, flags, off, groups in items:
        key = ix.resolve_local(me, fid)
        if key[0] == me.name:
            new[t] += 1
            continue
        overrides[t] += 1
        vers = [v for v in ix.versions(key) if v["plugin"].name != me.name]
        before = [v for v in vers if v["plugin"].pos < me.pos]
        later = [v for v in vers if v["plugin"].pos > me.pos]
        if not before:
            errors.append(f"{t} {ix.label(key)}: overrides a record no earlier plugin has")
            continue
        mine_subs = espfile.subrecords(body(off))
        mine = dict(plugin=me, flags=flags)
        chain = [(v, espfile.subrecords(ix.body(v))) for v in before]
        later_subs = [(v, espfile.subrecords(ix.body(v))) for v in later]
        prev, prev_subs = chain[-1]
        c, a, r, f = esp.compare(ix, prev, prev_subs, mine, mine_subs)
        carrier = not (c or a or r or f)
        if not (carrier and fid in parents):
            # who else really edits this record (not just carries an unchanged copy)
            seq = chain + [(mine, mine_subs)] + later_subs
            for (va, sa), (vb, sb) in zip(seq, seq[1:]):
                if vb is mine or not any(esp.compare(ix, va, sa, vb, sb)):
                    continue
                sh = sharing[vb["plugin"].display]
                sh[0] += 1
                sh[1] += vb["plugin"].pos > me.pos
        if carrier:
            if fid not in parents:
                itm[t] += 1
                rows.append(dict(record=_label(ix, t, key, prev), type=t, kinds=["itm"], fields={}))
            continue
        gm = esp._grouped(mine_subs)
        vals = [(v, esp._grouped(sb)) for v, sb in chain]
        origin_v, origin = vals[0]
        later_vals = [(v, esp._grouped(sb)) for v, sb in later_subs]
        fields, kinds = {}, set()
        for sig in c + a + r:
            rel, who = "own", None
            prev_g = vals[-1][1]
            if len(vals) > 1 and not _eq(ix, sig, prev_g, prev["plugin"], origin, origin_v["plugin"]):
                # an earlier plugin changed this field; find who introduced the value it overrides
                k = len(vals) - 1
                while k > 1 and _eq(ix, sig, vals[k - 1][1], vals[k - 1][0]["plugin"], prev_g, prev["plugin"]):
                    k -= 1
                who = vals[k][0]["plugin"].display
                rel = "reverts" if _eq(ix, sig, gm, me, origin, origin_v["plugin"]) else "replaces"
            text = f"{rel} {who}" if who else rel
            lost_to = None
            if later_vals and not _eq(ix, sig, later_vals[-1][1], later_vals[-1][0]["plugin"], gm, me):
                first = next(v for v, g in later_vals if not _eq(ix, sig, g, v["plugin"], gm, me))
                win = later_vals[-1][0]["plugin"].display
                lost_to = first["plugin"].display + ("" if first["plugin"].display == win else f", winner {win}")
                text += f", overridden by {lost_to}"
            kinds.add(("lost" if rel == "own" else "superseded") if lost_to else rel)
            fields[sig] = text
        if f:
            fields["(flags)"] = f"{esp.flag_text(f[0])} -> {esp.flag_text(f[1])}"
            kinds.add("own")
        rows.append(dict(record=_label(ix, t, key, prev), type=t, fields=fields,
                         kinds=sorted(kinds, key=ORDER.index)))

    counts = {k: sum(r["kinds"][0] == k for r in rows) for k in ORDER}
    return dict(plugin=me.display, where=where, mod=getattr(me, "mod", None), masters=me.masters,
                light=me.light, new=dict(new), overrides=dict(overrides), itm=dict(itm), counts=counts,
                sharing=sorted(([p, n, a] for p, (n, a) in sharing.items()), key=lambda x: -x[1]),
                records=rows, errors=errors)


def _label(ix, t, key, v):
    return f"{t} {v['edid'] or ''} [{ix.label(key)}]".replace("  ", " ")


def format_text(r, limit=25, show_all=False, types=None):
    def counter(c):
        return ", ".join(f"{t} {n}" for t, n in sorted(c.items(), key=lambda x: -x[1])) or "-"
    lines = [f"{r['plugin']}  ({r['where']})"]
    if r["mod"]:
        lines.append(f"  mod: {r['mod']}")
    lines.append(f"  {'light' if r['light'] else 'full'} plugin; masters: {', '.join(r['masters']) or '-'}")
    lines.append(f"  new records: {sum(r['new'].values())} ({counter(r['new'])})")
    lines.append(f"  overrides:   {sum(r['overrides'].values())} ({counter(r['overrides'])})")
    lines.append("  records: " + ", ".join(f"{k} {n}" for k, n in r["counts"].items()))
    later = [x for x in r["sharing"] if x[2]]
    earlier = [x for x in r["sharing"] if not x[2]]
    if later:
        lines.append("  plugins loading AFTER it that edit the same records (they win):")
        lines += [f"    {n:6}  {p}" for p, n, a in later[:limit]]
    if earlier:
        lines.append(f"  plugins loading before it that edit the same records ({len(earlier)}; top {min(limit, 10)}):")
        lines += [f"    {n:6}  {p}" for p, n, a in earlier[:min(limit, 10)]]
    rows = [x for x in r["records"] if not types or x["type"] in types]
    shown = ORDER if show_all else ("reverts", "replaces", "lost", "itm")
    for kind in shown:
        sel = [x for x in rows if x["kinds"][0] == kind]   # each record once, under its most important kind
        if not sel:
            continue
        lines.append(f"\n  {TITLES[kind]}: {len(sel)}")
        for x in sel[:limit]:
            detail = "; ".join(f"{s} {n}" for s, n in x["fields"].items())
            lines.append(f"    {x['record']}" + (f"  {detail}" if detail else ""))
        if len(sel) > limit:
            lines.append(f"    ... {len(sel) - limit} more (--limit, -t TYPE, --json)")
    if not show_all:
        hidden = sum(r["counts"][k] for k in ("superseded", "own"))
        if hidden:
            lines.append(f"\n  ({r['counts']['superseded']} superseded and {r['counts']['own']} own-only records not listed; --all)")
    lines += [f"  ERROR {e}" for e in r["errors"]]
    return "\n".join(lines)
