"""Read-only plugin queries against the live MO2 load order.

  esp who  <record>              every plugin that touches a record, what each changed, and the winner
  esp dump <record> [-p PLUGIN]  subrecords of the winning (or a given plugin's) version
  esp find <text> [-t TYPE]      records whose EditorID contains text
  esp info <plugin>              path, providing mod, flags, masters, record counts
  esp index [--rebuild]          refresh the index (other commands do this automatically)
  esp check <file.esp>           validate a built patch against the load order (see patchcheck.py)
  esp conflicts <plugin|file>    how a plugin's changes meet the rest of the load order (see conflicts.py)
  esp near <ref> | --at=x,y[,z]  placed refs around a reference or point; --plugin A: around A's refs (near.py)

<record> is 'Plugin.esp:01ABCD', a load-order FormID like 000D907C or FE012800, or an exact EditorID.
Add --json to any query for machine-readable output.
"""
import argparse
import json
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # works under python -I too
import espfile  # noqa: E402
from index import Index, NotFound  # noqa: E402

LSTRING_SIGS = {"FULL", "DESC", "SHRT", "ITXT", "RNAM", "NNAM", "CNAM", "DNAM"}
FLAG_NAMES = {0x20: "deleted", 0x400: "persistent", 0x800: "initially disabled", 0x40000: "compressed"}


def out(args, data, text):
    if args.json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
    else:
        print(text)


def need_keys(ix, text):
    keys = ix.keys_for(text)
    if not keys:
        sys.exit(f"no record found for {text!r} (try: esp find {text})")
    return keys


# ---- comparing versions -------------------------------------------------

def _words_equal(ix, a, pa, b, pb):
    """Byte compare, treating 4-byte words that are the same FormID under different master lists as equal."""
    if a == b:
        return True
    if len(a) != len(b):
        return False
    for i in range(0, len(a) - len(a) % 4, 4):
        wa, wb = a[i:i + 4], b[i:i + 4]
        if wa == wb:
            continue
        ka = ix.resolve_local(pa, struct.unpack("<I", wa)[0])
        kb = ix.resolve_local(pb, struct.unpack("<I", wb)[0])
        if ka != kb or ka[1] == 0:
            return False
    return a[len(a) - len(a) % 4:] == b[len(b) - len(b) % 4:]


def _same(ix, sig, a, pa, b, pb):
    """Subrecord equality, ignoring known engine-irrelevant noise."""
    if sig == "XCLC" and len(a) >= 12 and len(b) >= 12:
        # cell grid X, Y, then flags of which only the low bits are used; the rest is uninitialised garbage
        return a[:8] == b[:8] and (a[8] & 0x0F) == (b[8] & 0x0F)
    if sig == "TIFC":
        return True   # DIAL info count: bookkeeping, recomputed by the engine
    if sig == "VHGT" and len(a) == len(b) == 1096:
        # LAND heights: float offset + 33x33 signed deltas; the last 3 bytes are unused padding
        return a[:1093] == b[:1093]
    if sig == "XCLR" and len(a) % 4 == 0 and len(b) % 4 == 0:
        # region list: order does not matter
        ka = sorted(ix.resolve_local(pa, w) for (w,) in struct.iter_unpack("<I", a))
        kb = sorted(ix.resolve_local(pb, w) for (w,) in struct.iter_unpack("<I", b))
        return ka == kb
    return _words_equal(ix, a, pa, b, pb)


def _grouped(subs):
    g = {}
    for sig, d in subs:
        g.setdefault(sig, []).append(d)
    return g


def compare(ix, va, sa, vb, sb):
    """What vb changed relative to va: (changed, added, removed, flag change)."""
    ga, gb = _grouped(sa), _grouped(sb)
    changed, added, removed = [], [], []
    for sig in dict.fromkeys([s for s, _ in sa] + [s for s, _ in sb]):
        if sig not in ga:
            added.append(sig)
        elif sig not in gb:
            removed.append(sig)
        elif len(ga[sig]) != len(gb[sig]) or not all(
                _same(ix, sig, x, va["plugin"], y, vb["plugin"]) for x, y in zip(ga[sig], gb[sig])):
            changed.append(sig)
    flags = None
    mask = 0x20 | 0x400 | 0x800
    if (va["flags"] & mask) != (vb["flags"] & mask):
        flags = (va["flags"] & mask, vb["flags"] & mask)
    return changed, added, removed, flags


def flag_text(f):
    return ", ".join(n for b, n in FLAG_NAMES.items() if f & b and b != 0x40000) or "none"


def cmd_who(ix, args):
    results = []
    for key in need_keys(ix, args.record):
        vers = ix.versions(key)
        subs = [espfile.subrecords(ix.body(v)) for v in vers]
        rows = []
        for i, v in enumerate(vers):
            row = dict(plugin=v["plugin"].display, mod=v["plugin"].mod, flags=flag_text(v["flags"]))
            if i == 0:
                row["note"] = "origin"
            else:
                c, a, r, f = compare(ix, vers[i - 1], subs[i - 1], v, subs[i])
                row.update(changed=c, added=a, removed=r)
                if f:
                    row["flag_change"] = f"{flag_text(f[0])} -> {flag_text(f[1])}"
                if not (c or a or r or f):
                    row["note"] = "identical to previous"
                c0, a0, r0, f0 = compare(ix, vers[0], subs[0], v, subs[i])
                if not (c0 or a0 or r0 or f0):
                    row["note"] = "identical to origin (ITM)"
                if i < len(vers) - 1 and (c or a or r):
                    # which of this plugin's own changes the winner does not carry
                    gw, gi = _grouped(subs[-1]), _grouped(subs[i])
                    lost = [s for s in c + a + r
                            if len(gw.get(s, [])) != len(gi.get(s, [])) or not all(
                                _same(ix, s, x, v["plugin"], y, vers[-1]["plugin"])
                                for x, y in zip(gi.get(s, []), gw.get(s, [])))]
                    if lost:
                        row["lost"] = lost
            rows.append(row)
        w = vers[-1] if vers else None
        results.append(dict(record=ix.label(key), load_order_id=ix.loid(key),
                            type=w["type"] if w else None, edid=w["edid"] if w else None,
                            winner=w["plugin"].display if w else None, versions=rows))

    lines = []
    for r in results:
        lines.append(f"{r['type']} {r['edid'] or '(no EditorID)'}  [{r['record']}]  load-order ID {r['load_order_id']}")
        width = max((len(v["plugin"]) for v in r["versions"]), default=0)
        for i, v in enumerate(r["versions"]):
            mark = "WIN" if i == len(r["versions"]) - 1 else "   "
            detail = []
            if v.get("changed"):
                detail.append("changed " + " ".join(v["changed"]))
            if v.get("added"):
                detail.append("added " + " ".join(v["added"]))
            if v.get("removed"):
                detail.append("removed " + " ".join(v["removed"]))
            if v.get("flag_change"):
                detail.append("flags " + v["flag_change"])
            if v.get("lost"):
                detail.append("LOST in winner: " + " ".join(v["lost"]))
            if v.get("note"):
                detail.append(v["note"])
            lines.append(f"  {mark} {v['plugin']:<{width}}  {'; '.join(detail)}")
            if args.mods and v["mod"]:
                lines.append(f"        mod: {v['mod']}")
        lines.append("")
    out(args, results, "\n".join(lines).rstrip())


# ---- dumping a record ---------------------------------------------------

def _is_text(d):
    if len(d) < 2 or d[-1] != 0:
        return False
    body = d[:-1]
    return all(c >= 0x20 or c in (9, 10, 13) for c in body)


def describe_fid(ix, plugin, word):
    key = ix.resolve_local(plugin, word)
    if key[1] < 0x800 and key[0] == "skyrim.esm" and key[1] not in (0x7, 0x14):
        return None
    w = ix.winner(key)
    if not w:
        return None
    return f"{w['type']} {w['edid'] or ''} [{ix.label(key)}]".replace("  ", " ")


VMAD_TYPES = {1: "Object", 2: "String", 3: "Int", 4: "Float", 5: "Bool",
              11: "Object[]", 12: "String[]", 13: "Int[]", 14: "Float[]", 15: "Bool[]"}


def vmad_scripts(ix, plugin, d):
    """The scripts of a VMAD and their filled properties: [(script, [(name, type, value text)])].
    Reads the script section only; quest fragments and aliases after it are not decoded."""
    ver, fmt, nscripts = struct.unpack_from("<hhH", d, 0)
    o, out = 6, []

    def string(o):
        n, = struct.unpack_from("<H", d, o)
        return d[o + 2:o + 2 + n].decode("cp1252", "replace"), o + 2 + n

    def obj(o):
        fid, = struct.unpack_from("<I", d, o + 4 if fmt == 2 else o)
        if fid == 0:
            return "None", o + 8
        return describe_fid(ix, plugin, fid) or f"{fid:08X} (not found)", o + 8

    scalar = {3: ("<i", 4), 4: ("<f", 4), 5: ("<?", 1)}
    for _ in range(nscripts):
        name, o = string(o)
        if ver >= 4:
            o += 1
        nprops, = struct.unpack_from("<H", d, o)
        o += 2
        props = []
        for _ in range(nprops):
            pname, o = string(o)
            ptype = d[o]
            o += 2 if ver >= 4 else 1
            if ptype == 1:
                val, o = obj(o)
            elif ptype == 2:
                val, o = string(o)
                val = repr(val)
            elif ptype in scalar:
                fmt_, n = scalar[ptype]
                val, = struct.unpack_from(fmt_, d, o)
                o += n
            elif ptype in (11, 12, 13, 14, 15):
                cnt, = struct.unpack_from("<I", d, o)
                o += 4
                items = []
                for _ in range(cnt):
                    if ptype == 11:
                        v, o = obj(o)
                    elif ptype == 12:
                        v, o = string(o)
                    else:
                        f_, n = scalar[ptype - 10]
                        v, = struct.unpack_from(f_, d, o)
                        o += n
                    items.append(str(v))
                val = "[" + ", ".join(items) + "]"
            else:
                props.append((pname, f"type {ptype}", "(not decoded; rest of VMAD skipped)"))
                out.append((name, props))
                return out
            props.append((pname, VMAD_TYPES[ptype], val))
        out.append((name, props))
    return out


def preview(ix, plugin, sig, d):
    if sig == "VMAD" and len(d) >= 6:
        try:
            scripts = vmad_scripts(ix, plugin, d)
        except (struct.error, IndexError):
            scripts = None
        if scripts is not None:
            lines = []
            for name, props in scripts:
                lines.append(f"script {name} ({len(props)} properties filled)")
                lines += [f"    {p} ({t}) = {v}" for p, t, v in props]
            return "\n        ".join(lines)
    if plugin.localized and sig in LSTRING_SIGS and len(d) == 4:
        return f"localized string id {struct.unpack('<I', d)[0]}"
    if _is_text(d):
        return repr(d[:-1].decode("cp1252", "replace"))
    parts = []
    if len(d) == 4:
        u = struct.unpack("<I", d)[0]
        f = struct.unpack("<f", d)[0]
        ref = describe_fid(ix, plugin, u)
        parts.append(f"-> {ref}" if ref else f"u32 {u}  f32 {f:g}")
    elif len(d) % 4 == 0 and len(d) <= 1024:
        refs = [describe_fid(ix, plugin, struct.unpack_from("<I", d, i)[0]) for i in range(0, len(d), 4)]
        refs = [r for r in refs if r]
        if refs:
            parts.append("refs: " + ", ".join(refs))
        else:
            floats = [f for (f,) in struct.iter_unpack("<f", d)]
            if all(f == 0 or 1e-4 <= abs(f) <= 1e6 for f in floats):
                parts.append("as floats: " + " ".join(f"{f:g}" for f in floats))
    hexs = d[:48].hex(" ")
    parts.append(hexs + (" ..." if len(d) > 48 else ""))
    return "  ".join(parts) if len(d) != 4 else parts[0] + f"  ({hexs})"


def cmd_dump(ix, args):
    results = []
    if args.plugin and os.path.isfile(args.plugin):
        args.plugin = ix.add_file(args.plugin).name
    for key in [k for r in args.record for k in need_keys(ix, r)]:
        vers = ix.versions(key)
        if args.plugin:
            vers = [v for v in vers if v["plugin"].name == args.plugin.lower()]
            if not vers:
                sys.exit(f"{args.plugin} does not contain {ix.label(key)}")
        v = vers[-1]
        subs = espfile.subrecords(ix.body(v))
        results.append(dict(record=ix.label(key), load_order_id=ix.loid(key), type=v["type"], edid=v["edid"],
                            plugin=v["plugin"].display, flags=flag_text(v["flags"]),
                            subrecords=[dict(sig=s, size=len(d), hex=d.hex(), value=preview(ix, v["plugin"], s, d))
                                        for s, d in subs]))
    lines = []
    for r in results:
        lines.append(f"{r['type']} {r['edid'] or ''}  [{r['record']}]  {r['load_order_id']}  from {r['plugin']}  flags: {r['flags']}")
        for s in r["subrecords"]:
            lines.append(f"  {s['sig']} {s['size']:>5}  {s['value']}")
        lines.append("")
    out(args, results, "\n".join(lines).rstrip())


# ---- search and plugin info --------------------------------------------

def cmd_find(ix, args):
    sql = "SELECT owner, obj, type, edid, COUNT(*) FROM records WHERE edid LIKE ?"
    params = [f"%{args.text}%"]
    if args.type:
        sql += " AND type = ?"
        params.append(args.type.upper())
    sql += " GROUP BY owner, obj ORDER BY edid LIMIT ?"
    params.append(args.limit)
    results = []
    for owner, obj, t, edid, n in ix.db.execute(sql, params):
        key = (owner, obj)
        if owner not in ix.plugins:
            continue
        w = ix.winner(key)
        results.append(dict(record=ix.label(key), load_order_id=ix.loid(key), type=t, edid=edid,
                            versions=n, winner=w["plugin"].display if w else None))
    text = "\n".join(f"{r['type']:<5} {r['edid']:<50} {r['load_order_id']}  {r['record']:<40} "
                     f"{r['versions']}x  win: {r['winner']}" for r in results)
    if len(results) == args.limit:
        text += f"\n(limit {args.limit} reached; use --limit)"
    out(args, results, text or "no matches")


def cmd_info(ix, args):
    p = ix.plugin(args.plugin)
    counts = ix.db.execute("SELECT type, COUNT(*), SUM(owner = ?) FROM records WHERE plugin = ? GROUP BY type ORDER BY 2 DESC",
                           (p.name, p.name)).fetchall()
    data = dict(plugin=p.display, load_order_id=p.loid, position=p.pos, path=p.path, mod=p.mod,
                esm=bool(p.flags & espfile.FLAG_MASTER), light=p.light, localized=p.localized, masters=p.masters,
                records={t: dict(total=n, new=new, overrides=n - new) for t, n, new in counts})
    lines = [f"{p.display}  [{p.loid}]  position {p.pos}",
             f"  path: {p.path}", f"  mod: {p.mod or '(game Data)'}",
             f"  flags: {'ESM ' if data['esm'] else ''}{'light ' if p.light else ''}{'localized' if p.localized else ''}",
             f"  masters: {', '.join(p.masters) or '-'}", "  records:"]
    lines += [f"    {t:<5} {new:>7} new  {n - new:>7} overrides" for t, n, new in counts]
    out(args, data, "\n".join(lines))


def cmd_check(ix, args):
    import patchcheck
    r = patchcheck.check(ix, args.file)
    out(args, r, patchcheck.format_text(r))
    if r["errors"]:
        sys.exit(1)


def cmd_conflicts(ix, args):
    import conflicts
    try:
        r = conflicts.analyse(ix, args.plugin, after=args.after)
    except ValueError as err:
        sys.exit(str(err))
    if args.json:
        print(json.dumps(r, indent=2, ensure_ascii=False))
    else:
        types = {t.upper() for t in args.type} if args.type else None
        print(conflicts.format_text(r, limit=args.limit, show_all=args.all, types=types))


def cmd_near(ix, args):
    import near
    types = {t.upper() for t in args.type} if args.type else None
    try:
        if args.plugin:
            r = near.by_plugin(ix, args.plugin, radius=args.radius or 400, types=types, use_z=args.z,
                               limit=args.limit or 40)
            text = near.format_by_plugin(r)
        elif args.target or args.at:
            r = near.around(ix, args.at or args.target, radius=args.radius or 500, world=args.world, cell=args.cell,
                            types=types, use_z=args.z, limit=args.limit or 60)
            text = near.format_around(r)
        else:
            sys.exit("give a reference or x,y[,z], or --plugin")
    except ValueError as err:
        sys.exit(str(err))
    out(args, r, text)


def cmd_index(ix, args):
    n = ix.db.execute("SELECT COUNT(*) FROM records").fetchone()[0]
    print(f"{len(ix.plugins)} plugins, {n} records indexed")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(prog="esp", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--profile", help="MO2 profile (default from config.py)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def add(name, fn, **kw):
        sp = sub.add_parser(name, **kw)
        sp.add_argument("--json", action="store_true", help="machine-readable output")
        sp.set_defaults(fn=fn)
        return sp

    sp = add("who", cmd_who, help="which plugins touch a record")
    sp.add_argument("record")
    sp.add_argument("--mods", action="store_true", help="also show the MO2 mod providing each plugin")
    sp = add("dump", cmd_dump, help="show a record's subrecords")
    sp.add_argument("record", nargs="+")
    sp.add_argument("-p", "--plugin", help="show this plugin's version instead of the winner; also a path to a file that isn't enabled")
    sp = add("find", cmd_find, help="search EditorIDs")
    sp.add_argument("text")
    sp.add_argument("-t", "--type", help="record type, e.g. PERK")
    sp.add_argument("--limit", type=int, default=50)
    sp = add("info", cmd_info, help="plugin details")
    sp.add_argument("plugin")
    sp = add("check", cmd_check, help="validate a built patch plugin")
    sp.add_argument("file", help="path to the .esp/.esl (it need not be installed)")
    sp = add("conflicts", cmd_conflicts, help="how a plugin fits the load order")
    sp.add_argument("plugin", help="active plugin name, or a path to a plugin file not enabled yet")
    sp.add_argument("--after", help="for a file: the plugin it would load after (default: last)")
    sp.add_argument("-t", "--type", action="append", help="only these record types (repeatable)")
    sp.add_argument("--all", action="store_true", help="also list superseded and own-only records")
    sp.add_argument("--limit", type=int, default=25, help="rows per section")
    sp = add("near", cmd_near, help="placed refs around a reference, a point, or a plugin's refs")
    sp.add_argument("target", nargs="?", help="a reference, or x,y[,z] (with --world or --cell)")
    sp.add_argument("--at", help="x,y[,z] point (use this for negative coordinates: --at=-4600,-8100)")
    sp.add_argument("--radius", type=float, help="units (default 500; 400 with --plugin)")
    sp.add_argument("--plugin", help="around every ref this plugin adds or moves")
    sp.add_argument("--world", help="worldspace for x,y (default Tamriel)")
    sp.add_argument("--cell", help="interior cell for x,y")
    sp.add_argument("-t", "--type", action="append", help="only refs whose base is this type (repeatable)")
    sp.add_argument("--z", action="store_true", help="3D distance (default: horizontal)")
    sp.add_argument("--limit", type=int)
    sp = add("index", cmd_index, help="refresh the index")
    sp.add_argument("--rebuild", action="store_true", help="re-read every plugin")
    args = ap.parse_args()

    try:
        ix = Index(args.profile, force=getattr(args, "rebuild", False))
        args.fn(ix, args)
    except NotFound as e:
        sys.exit(str(e).strip("'\""))


if __name__ == "__main__":
    main()
