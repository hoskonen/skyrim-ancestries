"""Check a built patch plugin against the live load order (read-only). Used by `esp check` and Patch.save().

Errors (the patch is broken):
  - bad group/record sizes
  - masters not active in the profile, or not in load order
  - an override of a record its master does not have
  - a FormID (in a known field) pointing past the master list or at a record that does not exist
  - a new record outside the light-plugin object range
Warnings (look at them):
  - overrides identical to the record they override (ITM), except CELL/WRLD/DIAL that hold children
  - a parent record (CELL/WRLD/DIAL) the patch would win while differing from the copy before it
  - masters of masters that are missing; a HEDR record count that does not match
Per record it lists what the patch changes against the copy it overrides, and for each changed field
whose value it carries (an older plugin's value means it reverts the later change).
If the patch is not active, it is assumed to load right after its last master.
"""
import os
import struct

import espfile
import esp
from patch import slots_for, slot_offsets, CHILD_GROUP_PARENT


class _Fake:
    """Enough of index.Plugin for compare()/resolve_local() on a plugin that is not (or not yet) indexed."""
    def __init__(self, path, hdr, pos):
        self.path, self.display = path, os.path.basename(path)
        self.name = self.display.lower()
        self.masters, self.light, self.localized = hdr.masters, hdr.light, hdr.localized
        self.flags, self.mod, self.pos, self.loid = hdr.flags, None, pos, "??"


def check(ix, path):
    errors, warnings, info, records = [], [], [], []
    hdr = espfile.Header(path)
    name = os.path.basename(path).lower()
    active = ix.plugins.get(name)

    # ---- structure and header ----
    try:
        items = list(espfile.walk(path))
    except ValueError as e:
        return dict(plugin=os.path.basename(path), errors=[str(e)], warnings=[], info=[], records=[])
    raw = open(path, "rb").read()
    tes4 = espfile.subrecords(raw[24:hdr.header_size])
    hedr = next((d for s, d in tes4 if s == "HEDR"), None)
    ngroups = _count_groups(raw, hdr.header_size)
    if hedr is None:
        errors.append("TES4 has no HEDR")
    else:
        ver, nrec, next_id = struct.unpack("<fII", hedr[:12])
        if nrec != len(items) + ngroups:
            warnings.append(f"HEDR record count {nrec}, but the file has {len(items)} records + {ngroups} groups "
                            "(the game ignores it; xEdit complains)")
    author = next((espfile.zstr(d) for s, d in tes4 if s == "CNAM"), "")
    if not author:
        warnings.append("no author (CNAM)")

    # ---- masters ----
    mplugins = []
    for m in hdr.masters:
        p = ix.plugins.get(m.lower())
        if not p:
            errors.append(f"master not active in profile {ix.profile}: {m}")
        mplugins.append(p)
    pos = [p.pos for p in mplugins if p]
    if pos != sorted(pos):
        errors.append("masters are not in load order: " + ", ".join(hdr.masters))
    if active and pos and active.pos < max(pos):
        errors.append("the patch loads before one of its masters")
    names = {m.lower() for m in hdr.masters}
    for p in mplugins:
        for mm in (p.masters if p else []):
            if mm.lower() not in names:
                warnings.append(f"{p.display} needs {mm}, which is not a master of the patch")
    if active:
        me, after = active, active.pos
        info.append(f"active in the load order at position {active.pos}")
    else:
        after = max(pos) if pos else -1
        me = _Fake(path, hdr, after + 0.5)
        info.append(f"not active; assumed to load right after {hdr.masters[-1] if hdr.masters else '(none)'}")
    me_name = me.name

    # ---- records ----
    new_objs = set()
    for t, fid, flags, off, groups in items:
        if fid >> 24 >= len(hdr.masters):
            new_objs.add(fid & 0xFFFFFF)
    parents = {}  # file FormIDs that own a child group in the patch
    for t, fid, flags, off, groups in items:
        for gtype, label in groups:
            if gtype in CHILD_GROUP_PARENT:
                parents[struct.unpack("<I", label)[0]] = gtype

    def exists(key):
        if key[0] == me_name:
            return key[1] in new_objs
        return bool([v for v in ix.versions(key) if v["plugin"].name != me_name])

    for t, fid, flags, off, groups in items:
        _, _, _, body = espfile.read_record(path, off)
        subs = espfile.subrecords(body)
        key = ix.resolve_local(me, fid)
        label = f"{t} {_edid(subs) or ''} [{_label(ix, key, me)}]".replace("  ", " ")
        row = dict(record=label, changes=[], notes=[])
        records.append(row)
        if fid >> 24 > len(hdr.masters):
            errors.append(f"{label}: FormID {fid:08X} has no master at index {fid >> 24:02X}")
            continue
        # FormIDs in known fields
        for sig, d in subs:
            slots = slots_for(t, sig)
            if slots is None:
                continue
            for o in slot_offsets(slots, d):
                w = struct.unpack_from("<I", d, o)[0]
                if not w:
                    continue
                if w >> 24 > len(hdr.masters):
                    errors.append(f"{label}: {sig} FormID {w:08X} has no master at index {w >> 24:02X}")
                elif not exists(ix.resolve_local(me, w)):
                    errors.append(f"{label}: {sig} points at {_label(ix, ix.resolve_local(me, w), me)}, which does not exist")
        if key[0] == me_name:
            row["kind"] = "new"
            if hdr.light and key[1] > 0xFFF:
                errors.append(f"{label}: new object id {key[1]:X} is outside the light-plugin range")
            continue
        vers = [v for v in ix.versions(key) if v["plugin"].name != me_name]
        if not vers:
            errors.append(f"{label}: overrides a record that no master has")
            continue
        before = [v for v in vers if v["plugin"].pos < me.pos]
        later = [v for v in vers if v["plugin"].pos > me.pos]
        is_parent = fid in parents
        row["kind"] = "parent" if is_parent else "override"
        if not before:
            errors.append(f"{label}: its master loads after the patch")
            continue
        prev = before[-1]
        psubs = espfile.subrecords(ix.body(prev))
        mine = dict(plugin=me, flags=flags)
        c, a, r, f = esp.compare(ix, prev, psubs, mine, subs)
        row["overrides"] = prev["plugin"].display
        if later:
            row["notes"].append(f"overridden later by {later[-1]['plugin'].display}"
                                + (f" (+{len(later) - 1} more)" if len(later) > 1 else ""))
        if not (c or a or r or f):
            if is_parent:
                row["notes"].append("identical to the copy before it (normal for a parent record)")
            else:
                warnings.append(f"{label}: identical to {prev['plugin'].display}'s copy (ITM)")
            continue
        if f:
            row["changes"].append(f"flags {esp.flag_text(f[0])} -> {esp.flag_text(f[1])}")
        gm = esp._grouped(subs)
        older = [(v, esp._grouped(espfile.subrecords(ix.body(v)))) for v in before[:-1]]
        for kind, sigs in (("changed", c), ("added", a), ("removed", r)):
            for sig in sigs:
                src = None
                for v, g in reversed(older):
                    if _same_list(ix, sig, gm.get(sig, []), me, g.get(sig, []), v["plugin"]):
                        src = v["plugin"].display
                        break
                row["changes"].append(f"{kind} {sig}" + (f" (= {src}'s value, reverts {prev['plugin'].display})" if src else ""))
        if is_parent and not later:
            warnings.append(f"{label}: the patch wins this parent record and differs from "
                            f"{prev['plugin'].display}'s copy: {', '.join(row['changes'])}")
    return dict(plugin=os.path.basename(path), masters=hdr.masters, light=hdr.light, author=author,
                errors=errors, warnings=warnings, info=info, records=records)


def _same_list(ix, sig, a, pa, b, pb):
    return len(a) == len(b) and all(esp._same(ix, sig, x, pa, y, pb) for x, y in zip(a, b))


def _edid(subs):
    return next((espfile.zstr(d) for s, d in subs if s == "EDID"), None)


def _label(ix, key, me):
    if key[0] == me.name:
        return f"{me.display}:{key[1]:03X}"
    return ix.label(key)


def _count_groups(raw, start):
    n, i = 0, start
    while i < len(raw):
        if raw[i:i + 4] == b"GRUP":
            n += 1
            i += 24
        else:
            i += 24 + struct.unpack_from("<I", raw, i + 4)[0]
    return n


def format_text(r):
    lines = [f"check {r['plugin']}"]
    if r.get("masters") is not None:
        lines.append(f"  {'light' if r['light'] else 'full'} plugin, author {r['author'] or '-'}, "
                     f"masters: {', '.join(r['masters']) or '-'}")
    lines += [f"  {x}" for x in r["info"]]
    for row in r["records"]:
        head = f"  {row.get('kind', '?'):<8} {row['record']}"
        if row.get("overrides"):
            head += f"  over {row['overrides']}"
        lines.append(head)
        for c in row["changes"]:
            lines.append(f"             {c}")
        for n in row["notes"]:
            lines.append(f"             - {n}")
    lines += [f"  WARNING {w}" for w in r["warnings"]]
    lines += [f"  ERROR {e}" for e in r["errors"]]
    lines.append(f"  {len(r['errors'])} error(s), {len(r['warnings'])} warning(s)")
    return "\n".join(lines)
