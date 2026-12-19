"""Build small patch plugins (usually ESL) from the live load order.

    import sys; sys.path.insert(0, r"F:\\Modding\\Skyrim\\Ancestries-Codex\\tools\\esp")
    from patch import Patch

    p = Patch("My Patch.esp", description="What it does.")
    safe = p.copy("3DNPC.esp:29DCB4")                       # override; source = current winner
    safe.set_placement(pos=(-4516.3, -7795.6, -5770.6), rot_deg=(-60, 19.5, -79.1))
    fire = p.copy("3DNPC.esp:29DCB6")
    fire.insert("XESP", fids={0: "Rervun - Build Your Starter House.esp:000D62"},
                data=struct.pack("<II", 0, 1), before="DATA")
    p.save(r"F:\\ClaudeTemp\\rervun\\patch")                # writes the .esp and a .zip, then runs the check

FormIDs are held as (plugin, object) keys and only turned into this plugin's FormIDs at save, once the
master list is known. Masters are every plugin referenced plus their own masters, in load order.

Copied subrecords are remapped where the FormID positions are known (FID_SLOTS). Any other subrecord is
copied as raw bytes, which is only correct when the source plugin's master indices match ours; save()
refuses otherwise and names the subrecords. Teach FID_SLOTS the field, or copy from another source.

Placed and child records (REFR, ACHR, NAVM, LAND, INFO...) keep the group path they have in the source.
Their parents (CELL, WRLD, DIAL) are added at save from the latest plugin before the patch whose copy fits
the master list, unless copied explicitly (p.copy(cell) or copy(..., parent_source=...)).
"""
import math
import os
import struct
import zipfile

import config
import espfile
from index import Index

AUTHOR = "hoskope"
FORM_VERSION = 44
HEDR_VERSION = 1.71

def _nvnm_fids(d):
    """NAVM NVNM: parent worldspace (or 0 and the cell), each edge link's navmesh (10-byte entries: u32 type,
    u32 navmesh, u16 triangle) and each door link's door (10 bytes: u16 triangle, u32 type CRC, u32 door).
    The cover, waypoint and grid data after them hold no FormIDs."""
    offs = [8] + ([12] if struct.unpack_from("<I", d, 8)[0] == 0 else [])
    nv, = struct.unpack_from("<I", d, 16)
    o = 20 + nv * 12
    nt, = struct.unpack_from("<I", d, o)
    o += 4 + nt * 16
    ne, = struct.unpack_from("<I", d, o)
    o += 4
    offs += [o + i * 10 + 4 for i in range(ne)]
    o += ne * 10
    nd, = struct.unpack_from("<I", d, o)
    o += 4
    offs += [o + i * 10 + 6 for i in range(nd)]
    return offs


def _vmad_fids(d):
    """VMAD of a record without script fragments or aliases (FLOR, ACTI, DOOR, CONT, MISC, ...): the FormIDs in
    object properties. Fails when the data doesn't end with the scripts, so a fragment or alias section is never
    copied with unmapped FormIDs."""
    ver, fmt, nscripts = struct.unpack_from("<hhH", d, 0)
    o, offs = 6, []
    sizes = {3: 4, 4: 4, 5: 1}
    def obj(o):
        offs.append(o + 4 if fmt == 2 else o)
        return o + 8
    def string(o):
        n, = struct.unpack_from("<H", d, o)
        return o + 2 + n
    for _ in range(nscripts):
        o = string(o)
        if ver >= 4:
            o += 1
        nprops, = struct.unpack_from("<H", d, o)
        o += 2
        for _ in range(nprops):
            o = string(o)
            ptype = d[o]
            o += 2 if ver >= 4 else 1
            if ptype == 1:
                o = obj(o)
            elif ptype == 2:
                o = string(o)
            elif ptype in sizes:
                o += sizes[ptype]
            elif ptype in (11, 12, 13, 14, 15):
                n, = struct.unpack_from("<I", d, o)
                o += 4
                for _ in range(n):
                    o = obj(o) if ptype == 11 else string(o) if ptype == 12 else o + sizes[ptype - 10]
            else:
                raise PatchError(f"VMAD property type {ptype} not known")
    if o != len(d):
        raise PatchError(f"VMAD has {len(d) - o} bytes after its scripts (fragments or aliases): not handled")
    return offs


# Subrecords whose 4-byte FormIDs sit at known offsets. "all" = every 4-byte word.
# Keyed by record type; "*" applies to every type unless the type lists the signature itself.
FID_SLOTS = {
    "*": {"XESP": [0], "XOWN": [0], "XEZN": [0], "XLCN": [0], "XLRT": "all", "XLKR": "all", "XLRL": [0],
          "XLIB": [0], "XNDP": [0], "XTEL": [0], "XPOD": "all", "XLTW": [0], "XAPR": [0], "KWDA": "all",
          "XRNK": [], "XMBR": [0], "XLCM": [], "XEMI": [0], "XMRC": [0], "XLOC": [4], "XATR": [0]},
    "REFR": {"NAME": [0]}, "ACHR": {"NAME": [0]}, "PGRE": {"NAME": [0]}, "PHZD": {"NAME": [0]},
    "PMIS": {"NAME": [0]}, "PARW": {"NAME": [0]}, "PBAR": {"NAME": [0]}, "PBEA": {"NAME": [0]},
    "PCON": {"NAME": [0]}, "PFLA": {"NAME": [0]},
    "CELL": {"XCLR": "all", "XCWT": [0], "XCAS": [0], "XCIM": [0], "XCMO": [0], "LTMP": [0], "XILL": [0],
             "XCCM": [0]},
    "NPC_": {"TPLT": [0], "RNAM": [0], "CNAM": [0], "VTCK": [0], "INAM": [0], "PKID": [0], "SNAM": [0],
             "CNTO": [0], "ZNAM": [0], "WNAM": [0], "ANAM": [0], "ATKR": [0], "SPLO": [0], "PRKR": [0],
             "DOFT": [0], "SOFT": [0], "CRIF": [0], "FTST": [0], "HCLF": [0], "PNAM": [0], "ECOR": [0],
             "GNAM": [0], "DPLT": [0], "SPOR": [0], "OCOR": [0], "GWOR": [0]},
    # RNAM: large references of one grid cell: int16 y, int16 x, u32 count, then count x (FormID, y, x)
    "WRLD": {"RNAM": lambda d: range(8, len(d) - 3, 8), "WNAM": [0], "CNAM": [0], "NAM2": [0], "NAM3": [0],
             "ZNAM": [0], "LTMP": [0], "INAM": [0]},
    "LVLI": {"LVLO": [4], "LVLG": [0]}, "LVLN": {"LVLO": [4], "LVLG": [0]}, "LVSP": {"LVLO": [4], "LVLG": [0]},
    "CONT": {"CNTO": [0], "SNAM": [0], "QNAM": [0]},
    "FLST": {"LNAM": [0]},
    # MODL is a FormID here, not a model path: ARMA = extra races it fits, ARMO = its armor addons
    "ARMA": {"MODL": [0], "RNAM": [0], "NAM0": [0], "NAM1": [0], "NAM2": [0], "NAM3": [0], "SNDD": [0], "ONAM": [0]},
    "ARMO": {"MODL": [0], "RNAM": [0], "EITM": [0], "ETYP": [0], "BIDS": [0], "BAMT": [0], "YNAM": [0],
             "ZNAM": [0], "TNAM": [0]},
    # ATKD attack data: spell at 8, attack type keyword at 28; ATKR attack race
    "RACE": {"ATKD": [8, 28], "ATKR": [0], "SPLO": [0], "WNAM": [0], "VTCK": [0, 4], "GNAM": [0],
             "NAM4": [0], "NAM5": [0], "ONAM": [0], "LNAM": [0], "QNAM": [0], "UNES": [0], "NAM7": [0],
             "NAM8": [0], "RNAM": [0], "WKMV": [0], "RNMV": [0], "SWMV": [0], "FLMV": [0], "SNMV": [0],
             "SPMV": [0]},  # voices, body part data, impacts, loot sounds, equip slots, movement types
    "SPEL": {"EFID": [0], "ETYP": [0], "MDOB": [0]}, "ENCH": {"EFID": [0], "ETYP": [0], "WNAM": [0]},
    "ALCH": {"EFID": [0], "ETYP": [0], "YNAM": [0], "ZNAM": [0]},
    "PERK": {},
    "QUST": {"ALPC": [0]},  # alias package list: one PACK FormID each
    "NAVM": {"NVNM": _nvnm_fids},
    "FLOR": {"PFIG": [0], "SNAM": [0], "VMAD": _vmad_fids},   # harvested item, harvest sound, scripts
    "INGR": {"EFID": [0], "ETYP": [0], "YNAM": [0], "ZNAM": [0]},   # effect, equip type, pick-up/put-down sounds
    # Location ref data, LC* = master's, AC* = added by a plugin, RC* = removed (FormID lists).
    #   *PR persistent ref: ref, world/cell, grid      *UN unique NPC: npc, ref, location
    #   *SR special ref: loc ref type, ref, world/cell, grid      *EP enable point: actor, ref, grid
    #   *EC encounter cells: world, then grids          *ID initially disabled: refs
    "LCTN": {**{p + "PR": lambda d: [o for i in range(0, len(d) - 11, 12) for o in (i, i + 4)] for p in ("AC", "LC")},
             **{p + "UN": lambda d: range(0, len(d) - 3, 4) for p in ("AC", "LC")},
             **{p + "SR": lambda d: [o for i in range(0, len(d) - 15, 16) for o in (i, i + 4, i + 8)]
                for p in ("AC", "LC")},
             **{p + "EP": lambda d: [o for i in range(0, len(d) - 11, 12) for o in (i, i + 4)] for p in ("AC", "LC")},
             "ACEC": [0], "LCEC": [0], "ACID": "all", "LCID": "all",
             "RCUN": "all", "RCSR": "all", "RCPR": "all", "RCID": "all", "RCEC": "all", "RCEP": "all",
             "PNAM": [0], "NAM1": [0], "FNAM": [0], "MNAM": [0], "NAM0": [0]},
}
# Subrecords that never hold FormIDs, so raw copies are safe under any master list.
NO_FIDS = {
    "*": {"EDID", "OBND", "MODL", "MODT", "MOD2", "MO2T", "MOD3", "MO3T", "MOD4", "MO4T", "ICON", "MICO",
          "KSIZ", "COCT", "LLCT", "XSCL", "XRDS", "XPRM", "XRGD", "XRGB", "XLIG", "XHTW", "XFVC", "XACT",
          "XCNT", "XCVL", "XCZA", "XCZC", "XCZR", "XWCN", "XWCU", "XCLC", "XCLL", "XCLW", "XNAM",
          "TVDT", "MHDT", "XLRM", "XIS2", "XMBO", "XCHG", "XHLT", "XSPC", "XSIZ"},
    "REFR": {"DATA"}, "ACHR": {"DATA"}, "PGRE": {"DATA"}, "PHZD": {"DATA"}, "CELL": {"DATA"},
    "WRLD": {"WCTR", "PNAM", "NAM4", "DNAM", "MNAM", "ONAM", "NAMA", "DATA", "NAM0", "NAM9", "MHDT", "TNAM",
             "UNAM", "XWEM"},
    "NPC_": {"ACBS", "AIDT", "DATA", "DNAM", "NAM5", "NAM9", "NAMA", "QNAM", "NAM6", "NAM7", "NAM8", "TINI",
             "TINC", "TINV", "TIAS", "SHRT"},
    "ARMA": {"BOD2", "DNAM"}, "ARMO": {"BOD2", "DNAM", "DATA", "EAMT"},  # body slots, weights, ratings, value
    "LCTN": {"RNAM", "CNAM"},  # radius (float), map colour
    "INGR": {"DATA", "ENIT", "EFIT"},  # value + weight, value + flags, magnitude/area/duration
    "FLOR": {"PFPC", "PNAM", "FNAM"},  # seasonal harvest chances, marker colour, flags
    # race: description, counts, biped data, stats, markers, movement names, facegen clamps, indexes,
    # phoneme names, equipment flags
    "CONT": {"DATA"},  # flags + weight
    "RACE": {"DESC", "SPCT", "BOD2", "DATA", "MNAM", "FNAM", "MTNM", "PNAM", "UNAM", "NAM1", "INDX",
             "NAM3", "NAME", "VNAM"},
}
STRING_SIGS = {"FULL", "DESC", "SHRT", "ITXT", "RNAM", "NNAM", "CNAM", "DNAM"}
DROP_ON_COPY = {"WRLD": {"OFST"}, "CELL": {"OFST"}}  # offset tables: regenerated by the engine, never copied
# Groups that hold the children of the record just before them, and that record's type.
CHILD_GROUP_PARENT = {1: "WRLD", 6: "CELL", 7: "DIAL"}
FID_LABEL_GROUPS = {1, 6, 7, 8, 9, 10}
TOP_ORDER = ("GMST KYWD LCRT AACT TXST GLOB CLAS FACT HDPT HAIR EYES RACE SOUN ASPC MGEF SCPT LTEX ENCH SPEL "
             "SCRL ACTI TACT ARMO BOOK CONT DOOR INGR LIGH MISC APPA STAT SCOL MSTT PWAT GRAS TREE CLDC FLOR "
             "FURN WEAP AMMO NPC_ LVLN KEYM ALCH IDLM COBJ PROJ HAZD SLGM LVLI WTHR CLMT SPGD RFCT REGN NAVI "
             "CELL WRLD DIAL QUST IDLE PACK CSTY LSCR LVSP ANIO WATR EFSH EXPL DEBR IMGS IMAD FLST PERK BPTD "
             "ADDN AVIF CAMS CPTH VTYP MATT IPCT IPDS ARMA ECZN LCTN MESG RGDL DOBJ LGTM MUSC FSTP FSTS SMBN "
             "SMQN SMEN DLBR MUST DLVW WOOP SHOU EQUP RELA SCEN ASTP OTFT ARTO MATO MOVT SNDR DUAL SNCT SOPM "
             "COLL CLFM REVB").split()


class PatchError(Exception):
    pass


def slots_for(rtype, sig):
    s = FID_SLOTS.get(rtype, {})
    return s[sig] if sig in s else FID_SLOTS["*"].get(sig)


def slot_offsets(slots, data):
    """Byte offsets of the FormIDs in one subrecord, given its FID_SLOTS entry."""
    if slots == "all":
        return range(0, len(data) - len(data) % 4, 4)
    if callable(slots):
        return slots(data)
    return [o for o in slots if o + 4 <= len(data)]


class Sub:
    def __init__(self, sig, data, fids=None, raw_from=None):
        self.sig, self.data = sig, bytearray(data)
        self.fids = dict(fids or {})   # byte offset -> (plugin, obj) key, written at save
        self.raw_from = raw_from       # source plugin when copied as raw bytes that may hold FormIDs


class Record:
    def __init__(self, patch, rtype, key, flags, subs, source=None, groups=()):
        self.patch, self.type, self.key, self.flags = patch, rtype, key, flags & ~espfile.FLAG_COMPRESSED
        self.subs, self.source, self.groups = subs, source, groups  # groups: ((gtype, label or key), ...)

    # ---- reading --------------------------------------------------------
    def _idx(self, sig, n=0):
        hits = [i for i, s in enumerate(self.subs) if s.sig == sig]
        if n >= len(hits):
            raise PatchError(f"{self.type} {self.patch.ix.label(self.key)} has no {sig} #{n}")
        return hits[n]

    def has(self, sig):
        return any(s.sig == sig for s in self.subs)

    def get(self, sig, n=0):
        return bytes(self.subs[self._idx(sig, n)].data)

    def fid(self, sig, offset=0, n=0):
        """The (plugin, object) key a FormID field points at."""
        return self.subs[self._idx(sig, n)].fids.get(offset)

    # ---- editing --------------------------------------------------------
    def _make(self, sig, data, fids):
        return Sub(sig, data, {o: self.patch.key(k) for o, k in (fids or {}).items()})

    def set(self, sig, data, fids=None, n=0):
        """Replace a subrecord's bytes; fids = {offset: record} for FormIDs in it."""
        i = self._idx(sig, n)
        old = self.subs[i]
        new = self._make(sig, data, fids)
        if fids is None and len(data) == len(old.data):
            new.fids = {o: k for o, k in old.fids.items()}  # same layout: keep known FormIDs
            new.raw_from = old.raw_from
        self.subs[i] = new
        return self

    def set_fid(self, sig, record, offset=0, n=0):
        self.subs[self._idx(sig, n)].fids[offset] = self.patch.key(record)
        return self

    def insert(self, sig, data, fids=None, before=None, after=None):
        sub = self._make(sig, data, fids)
        if before:
            self.subs.insert(self._idx(before), sub)
        elif after:
            self.subs.insert(self._idx(after) + 1, sub)
        else:
            self.subs.append(sub)
        return self

    def remove(self, sig, n=None):
        """Remove the n-th sig subrecord, or all of them."""
        if n is None:
            self.subs = [s for s in self.subs if s.sig != sig]
        else:
            del self.subs[self._idx(sig, n)]
        return self

    def set_placement(self, pos=None, rot_deg=None):
        """REFR/ACHR DATA: position (x, y, z) and rotation in degrees as the CK shows them."""
        d = list(struct.unpack("<6f", self.get("DATA")))
        if pos is not None:
            d[0:3] = pos
        if rot_deg is not None:
            d[3:6] = [math.radians(a) for a in rot_deg]
        return self.set("DATA", struct.pack("<6f", *d))

    def placement(self):
        d = struct.unpack("<6f", self.get("DATA"))
        return d[:3], tuple(math.degrees(a) for a in d[3:])


class Patch:
    def __init__(self, name, description="", author=AUTHOR, light=True, esm=False, profile=None, ix=None,
                 masters=()):
        """masters: plugins to list as masters even when no record needs them, so the patch sorts after
        every mod it patches (LOOT puts a plugin after its masters)."""
        self.name, self.description, self.author = name, description, author
        self.light, self.esm = light, esm
        self.ix = ix or Index(profile)
        self.extra_masters = [m.lower() for m in masters]
        for m in self.extra_masters:
            self.ix.plugin(m)   # unknown or inactive plugin: fail now, not at save
        self.self_key = name.lower()
        self.records = {}      # key -> Record, in insertion order
        self.next_obj = 0x800
        self._locations = {}   # plugin path -> {fid: groups}

    # ---- FormIDs --------------------------------------------------------
    def key(self, record):
        """(plugin, object) key from 'Plugin.esp:01ABCD', an EditorID, a key, or a Record."""
        if isinstance(record, Record):
            return record.key
        if isinstance(record, tuple):
            return record
        keys = self.ix.keys_for(record)
        if len(keys) != 1:
            raise PatchError(f"{record!r} matches {len(keys)} records; use Plugin.esp:FORMID")
        return keys[0]

    def _source(self, key, source):
        vers = [v for v in self.ix.versions(key) if v["plugin"].name != self.self_key]
        if source:
            vers = [v for v in vers if v["plugin"].name == source.lower()]
        if not vers:
            raise PatchError(f"{self.ix.label(key)} not found" + (f" in {source}" if source else ""))
        return vers[-1]

    def _groups(self, version):
        """Group path of a record in its plugin, with FormID labels as keys."""
        p = version["plugin"]
        locs = self._locations.get(p.path)
        if locs is None:
            locs = self._locations[p.path] = {fid: g for _, fid, _, _, g in espfile.walk(p.path)}
        out = []
        for gtype, label in locs[version["fid"]][1:]:   # [0] is the top group, rebuilt from the type
            if gtype in FID_LABEL_GROUPS:
                out.append((gtype, self.ix.resolve_local(p, struct.unpack("<I", label)[0])))
            else:
                out.append((gtype, label))
        return tuple(out)

    # ---- records --------------------------------------------------------
    def _load(self, v, drop=()):
        """A Record from one plugin's copy, FormIDs in known fields turned into keys."""
        plugin, key = v["plugin"], self.ix.resolve_local(v["plugin"], v["fid"])
        subs = []
        for sig, data in espfile.subrecords(self.ix.body(v)):
            if sig in drop or sig in DROP_ON_COPY.get(v["type"], ()):
                continue
            if plugin.localized and sig in STRING_SIGS and len(data) == 4:
                raise PatchError(f"{self.ix.label(key)} {sig} is a localized string id in {plugin.display}; "
                                 f"pass drop=({sig!r},) or copy from a non-localized plugin")
            slots = slots_for(v["type"], sig)
            sub = Sub(sig, data)
            if slots is not None:
                for o in slot_offsets(slots, data):
                    w = struct.unpack_from("<I", data, o)[0]
                    if w:
                        sub.fids[o] = self.ix.resolve_local(plugin, w)
            elif sig not in NO_FIDS["*"] and sig not in NO_FIDS.get(v["type"], ()) and not _is_text(data):
                sub.raw_from = plugin
            subs.append(sub)
        return Record(self, v["type"], key, v["flags"], subs, plugin, self._groups(v))

    def copy(self, record, source=None, parent_source=None, drop=()):
        """Copy a record into the patch as an override. source: the plugin to copy from (default: the
        winner outside this patch). Parent CELL/WRLD/DIAL records of placed and child records are picked
        at save (see build); parent_source copies them from that plugin now instead."""
        key = self.key(record)
        if key in self.records:
            return self.records[key]
        rec = self._load(self._source(key, source), drop)
        if parent_source:
            for gtype, label in rec.groups:
                if gtype in CHILD_GROUP_PARENT and label not in self.records:
                    self.copy(label, source=parent_source, parent_source=parent_source)
        self.records[key] = rec
        return rec

    def new(self, rtype, edid=None, subs=(), flags=0, like=None):
        """A new record (not placed in a cell). subs: [(sig, data) or (sig, data, {offset: record})]."""
        if like is not None:
            raise PatchError("placed new records are not supported yet")
        key = (self.self_key, self.next_obj)
        self.next_obj += 1
        rec = Record(self, rtype, key, flags, [], None, ())
        if edid:
            rec.insert("EDID", edid.encode("cp1252") + b"\0")
        for s in subs:
            rec.insert(s[0], s[1], s[2] if len(s) > 2 else None)
        self.records[key] = rec
        return rec

    # ---- writing --------------------------------------------------------
    def _masters(self):
        need = set(self.extra_masters)
        for r in self.records.values():
            need.add(r.key[0])
            for g, lab in r.groups:
                if g in FID_LABEL_GROUPS:
                    need.add(lab[0])
            for s in r.subs:
                need.update(k[0] for k in s.fids.values())
                if s.raw_from:
                    need.update(m.lower() for m in s.raw_from.masters)
                    need.add(s.raw_from.name)
        need.discard(self.self_key)
        todo = list(need)
        while todo:   # masters of masters, as xEdit adds them
            p = self.ix.plugin(todo.pop())
            for m in p.masters:
                if m.lower() not in need:
                    need.add(m.lower())
                    todo.append(m.lower())
        return sorted((self.ix.plugin(m) for m in need), key=lambda p: p.pos)

    def _position(self):
        """Load-order position the patch has, or will get right after its last master."""
        me = self.ix.plugins.get(self.self_key)
        return me.pos if me else None

    def _raw_ok(self, rec, index):
        for s in rec.subs:
            if s.raw_from:
                src = [m.lower() for m in s.raw_from.masters] + [s.raw_from.name]
                if any(index.get(m) != i for i, m in enumerate(src)):
                    return False
        return True

    def _parents(self, index, last_master_pos):
        """Copies of the CELL/WRLD/DIAL parents nobody copied explicitly: from the latest plugin loading
        before the patch whose copy fits this patch's master list, so the parent carries current values."""
        need = []
        for r in self.records.values():
            for gtype, label in r.groups:
                if gtype in CHILD_GROUP_PARENT and label not in self.records and label not in need:
                    need.append(label)
        pos = self._position()
        limit = pos if pos is not None else last_master_pos + 0.5
        out = {}
        for key in need:
            tried = []
            for v in reversed([v for v in self.ix.versions(key) if v["plugin"].pos < limit]):
                try:
                    rec = self._load(v)
                except PatchError:
                    tried.append(f"{v['plugin'].display} (localized strings)")
                    continue
                if self._raw_ok(rec, index):
                    out[key] = rec
                    break
                tried.append(v["plugin"].display)
            else:
                raise PatchError(f"no copy of parent {self.ix.label(key)} fits this patch's master list "
                                 f"(tried {', '.join(tried[:5])}{'...' if len(tried) > 5 else ''}); "
                                 f"copy it explicitly with p.copy(..., source=..., drop=(...))")
        return out

    def _check_raw(self, index):
        bad = {}
        for r in self.records.values():
            for s in r.subs:
                if not s.raw_from:
                    continue
                src = [m.lower() for m in s.raw_from.masters] + [s.raw_from.name]
                if any(index.get(m) != i for i, m in enumerate(src)):
                    bad.setdefault(f"{r.type} {self.ix.label(r.key)} from {s.raw_from.display}", []).append(s.sig)
        if bad:
            raise PatchError("these subrecords are copied as raw bytes, but their source's master indices "
                             "differ from this patch's, so FormIDs in them would point at the wrong plugin:\n  "
                             + "\n  ".join(f"{k}: {' '.join(v)}" for k, v in bad.items())
                             + "\nAdd the fields to FID_SLOTS, drop them, or copy from another source.")

    def build(self):
        """(plugin bytes, master names)."""
        masters = self._masters()
        index = {p.name: i for i, p in enumerate(masters)}
        index[self.self_key] = len(masters)
        self._check_raw(index)
        records = dict(self.records)
        records.update(self._parents(index, masters[-1].pos if masters else -1))

        def fid(key):
            if key[0] not in index:
                raise PatchError(f"no master for {key}")
            if key[0] == self.self_key and self.light and not 0 < key[1] <= 0xFFF:
                raise PatchError(f"new record object id {key[1]:X} is outside the light-plugin range")
            return (index[key[0]] << 24) | key[1]

        def rec_bytes(r):
            body = b""
            for s in r.subs:
                d = bytearray(s.data)
                for o, k in s.fids.items():
                    struct.pack_into("<I", d, o, fid(k))
                if len(d) > 0xFFFF:
                    body += b"XXXX" + struct.pack("<HI", 4, len(d)) + s.sig.encode() + struct.pack("<H", 0) + d
                else:
                    body += s.sig.encode() + struct.pack("<H", len(d)) + d
            return r.type.encode() + struct.pack("<IIIIHH", len(body), r.flags, fid(r.key), 0, FORM_VERSION, 0) + body

        # tree: node = {"recs": [records], "groups": {(gtype, label): node}}
        tops = {}
        for r in records.values():
            if r.groups and r.groups[0][0] == 1:
                top = "WRLD"
            elif r.groups and r.groups[0][0] == 7:
                top = "DIAL"
            elif r.groups:
                top = "CELL"
            else:
                top = r.type
            node = tops.setdefault(top, {"recs": [], "groups": {}})
            for g in r.groups:
                node = node["groups"].setdefault(g, {"recs": [], "groups": {}})
            node["recs"].append(r)
        count = [0]

        def label_bytes(gtype, label):
            return struct.pack("<I", fid(label)) if gtype in FID_LABEL_GROUPS else label

        def group(gtype, label, content):
            count[0] += 1
            return b"GRUP" + struct.pack("<I", 24 + len(content)) + label + struct.pack("<iHHI", gtype, 0, 0, 0) + content

        def node_bytes(node):
            out = b""
            kids = dict(node["groups"])
            for r in node["recs"]:
                count[0] += 1
                out += rec_bytes(r)
                for gtype in (1, 6, 7):   # the record's own children follow it directly
                    sub = kids.pop((gtype, r.key), None)
                    if sub is not None:
                        out += group(gtype, label_bytes(gtype, r.key), node_bytes(sub))
            orphans = [g for g in kids if g[0] in CHILD_GROUP_PARENT]
            if orphans:
                raise PatchError(f"child groups without their parent record: {orphans}")
            for (gtype, label), sub in sorted(kids.items(), key=lambda kv: kv[0][0]):
                out += group(gtype, label_bytes(gtype, label), node_bytes(sub))
            return out

        body = b""
        for t in sorted(tops, key=lambda t: TOP_ORDER.index(t) if t in TOP_ORDER else len(TOP_ORDER)):
            body += group(0, t.encode(), node_bytes(tops[t]))

        def sub(sig, d):
            return sig.encode() + struct.pack("<H", len(d)) + d
        next_id = max([k[1] + 1 for k in self.records if k[0] == self.self_key] + [0x800])
        hdr = sub("HEDR", struct.pack("<fII", HEDR_VERSION, count[0], next_id)) + sub("CNAM", self.author.encode() + b"\0")
        if self.description:
            hdr += sub("SNAM", self.description.encode("cp1252") + b"\0")
        for m in masters:
            hdr += sub("MAST", m.display.encode() + b"\0") + sub("DATA", b"\0" * 8)
        flags = (espfile.FLAG_LIGHT if self.light else 0) | (espfile.FLAG_MASTER if self.esm else 0)
        tes4 = b"TES4" + struct.pack("<IIIIHH", len(hdr), flags, 0, 0, FORM_VERSION, 0) + hdr
        return tes4 + body, [m.display for m in masters]

    def save(self, out_dir, zip_name=None, check=True):
        """Write <out_dir>/<name> and a zip next to it (the mod as the user installs it); then run the check."""
        out_dir = os.path.abspath(out_dir)
        for guarded in (config.MODS_DIR, config.profile_dir(), config.OVERWRITE_DIR):
            if os.path.normcase(out_dir).startswith(os.path.normcase(os.path.abspath(guarded))):
                raise PatchError(f"refusing to write into the MO2 setup ({out_dir}); build in F:\\ClaudeTemp")
        data, masters = self.build()
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, self.name)
        with open(path, "wb") as f:
            f.write(data)
        z = os.path.join(out_dir, zip_name or os.path.splitext(self.name)[0] + ".zip")
        with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.write(path, self.name)
        print(f"wrote {path} ({len(data)} bytes; masters: {', '.join(masters)})")
        print(f"zip   {z}")
        if check:
            import patchcheck
            result = patchcheck.check(self.ix, path)
            print(patchcheck.format_text(result))
            if result["errors"]:
                raise PatchError(f"check failed: {len(result['errors'])} error(s)")
        return path


def _is_text(d):
    """A zero-terminated string. 4-byte values are never taken as text: a FormID like b4 dc 29 00 looks like one."""
    return len(d) >= 2 and len(d) != 4 and d[-1] == 0 and all(0x20 <= c < 0x7F or c in (9, 10, 13) for c in d[:-1])
