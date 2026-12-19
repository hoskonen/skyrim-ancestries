"""Tests for patch.py and patchcheck.py against the live Ancestries load order (read-only on it).

    python tools/esp/test_patch.py

Needs the active profile to contain 3DNPC.esp, mihailwolvesofcyrodiil.esp, Rervun - Build Your Starter House.esp and
LHBH - Equestrian patch.esp. Builds go to F:\\ClaudeTemp\\esp-index\\test_patch.
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import config  # noqa: E402
import espfile  # noqa: E402
import patch as patchmod  # noqa: E402
import patchcheck  # noqa: E402
from index import Index, FilePlugin  # noqa: E402
from patch import Patch, PatchError  # noqa: E402

OUT = os.path.join(config.INDEX_DIR, "test_patch")
RERVUN = "Rervun - Build Your Starter House.esp"
ix = Index()
failed = 0


def ok(cond, msg):
    global failed
    print(("PASS " if cond else "FAIL ") + msg)
    failed += not cond


def records(path):
    """{key: (type, flags, subs)} with keys resolved through the file's own masters."""
    me = FilePlugin(path, espfile.Header(path), 10 ** 6)
    out = {}
    for t, fid, flags, off, groups in espfile.walk(path):
        out[ix.resolve_local(me, fid)] = (t, flags, espfile.subrecords(espfile.read_record(path, off)[3]), me)
    return out


def key_at(rec, sig, offset=0):
    t, flags, subs, me = rec
    d = next(d for s, d in subs if s == sig)
    return ix.resolve_local(me, struct.unpack_from("<I", d, offset)[0])


def build(p, name):
    path = os.path.join(OUT, name)
    data, masters = p.build()
    os.makedirs(OUT, exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)
    return path, masters


# 1. Placed records with parents; a new FormID reference into a plugin that is not the source.
p = Patch("Test A.esp", description="test", ix=ix)
for fire in ("3DNPC.esp:29DCB6", "3DNPC.esp:29DCB7"):
    p.copy(fire).insert("XESP", struct.pack("<II", 0, 1), fids={0: f"{RERVUN}:000D62"}, before="DATA")
p.copy("3DNPC.esp:29DCB4").set_placement(pos=(1.0, 2.0, 3.0), rot_deg=(0, 0, 90))
path, masters = build(p, "Test A.esp")
r = patchcheck.check(ix, path)
ok(not r["errors"] and not r["warnings"], f"A: check clean ({len(r['errors'])} errors, {len(r['warnings'])} warnings)")
ok(masters == ["Skyrim.esm", "Update.esm", "Dawnguard.esm", "HearthFires.esm", "Dragonborn.esm", "3DNPC.esp", RERVUN],
   "A: masters = referenced plugins + their masters, in load order")
recs = records(path)
ok(key_at(recs[("3dnpc.esp", 0x29DCB6)], "XESP") == (RERVUN.lower(), 0xD62), "A: XESP points at Rervun's marker")
ok(key_at(recs[("3dnpc.esp", 0x29DCB4)], "NAME") == ("3dnpc.esp", 0x29DCB0), "A: safe base object kept")
pos = struct.unpack("<6f", next(d for s, d in recs[("3dnpc.esp", 0x29DCB4)][2] if s == "DATA"))
ok(pos[:3] == (1.0, 2.0, 3.0) and abs(pos[5] - 1.5707964) < 1e-6, "A: set_placement writes position and radians")
ok({k for k in recs if recs[k][0] in ("WRLD", "CELL")} == {("skyrim.esm", 0x3C), ("skyrim.esm", 0xD74), ("skyrim.esm", 0x99E6)},
   "A: WRLD, persistent CELL and exterior CELL parents added")
parents = [row for row in r["records"] if row["kind"] == "parent"]
ok(len(parents) == 3 and all(not row["changes"] for row in parents), "A: parents identical to the copy before the patch")

# 2. Copy from a plugin whose master indices differ from ours (Rervun lacks Dawnguard): FormIDs remapped.
p = Patch("Test B.esp", ix=ix)
house = p.copy(f"{RERVUN}:000D61", source=RERVUN)   # Rervun's own copy: later DynDOLOD runs override this ref
glob = p.new("GLOB", "TestB_Global", [("FNAM", b"s"), ("FLTV", struct.pack("<f", 1.0))])
p.new("FLST", "TestB_List", [("LNAM", b"\0" * 4, {0: "DLC1ReflexesCount"}), ("LNAM", b"\0" * 4, {0: glob})])
path, masters = build(p, "Test B.esp")
recs = records(path)
src = next(v for v in ix.versions((RERVUN.lower(), 0xD61)) if v["plugin"].name.lower() == RERVUN.lower())
src_subs = dict(espfile.subrecords(ix.body(src)))
ok(masters.index("HearthFires.esm") != ix.plugin(RERVUN).masters.index("HearthFires.esm"), "B: master indices really differ")
ok(key_at(recs[(RERVUN.lower(), 0xD61)], "NAME") == ix.resolve_local(src["plugin"], struct.unpack("<I", src_subs["NAME"])[0]),
   "B: REFR base object remapped to the same record")
ok(key_at(recs[(RERVUN.lower(), 0xD61)], "XESP") == (RERVUN.lower(), 0xD62), "B: enable parent remapped")
flst = next(v for v in recs.values() if v[0] == "FLST")
ok(key_at(flst, "LNAM") == ("dawnguard.esm", ix.keys_for("DLC1ReflexesCount")[0][1]), "B: new record points into Dawnguard")
ok(ix.resolve_local(flst[3], struct.unpack("<I", [d for s, d in flst[2] if s == "LNAM"][1])[0]) == ("test b.esp", 0x800),
   "B: new record points at the patch's own new record")
r = patchcheck.check(ix, path)
ok(not r["errors"], f"B: check clean ({r['errors']})")
ok(any("ITM" in w for w in r["warnings"]), "B: unchanged copy of the house reported as ITM")

# 3. The check catches broken FormIDs.
data = bytearray(open(path, "rb").read())
i = data.index(b"NAME\x04\x00") + 6
data[i + 3] = 0x30   # master index far past the list
bad = os.path.join(OUT, "Test C.esp")
open(bad, "wb").write(data)
r = patchcheck.check(ix, bad)
ok(any("no master" in e for e in r["errors"]), "C: FormID past the master list is an error")
data[i + 3] = 0
struct.pack_into("<I", data, i, 0x00FFFFF0)
open(bad, "wb").write(data)
r = patchcheck.check(ix, bad)
ok(any("does not exist" in e for e in r["errors"]), "C: FormID to a missing record is an error")

# 4. Raw subrecords with a mismatched master list are refused; writing into the MO2 setup is refused.
saved = set(patchmod.NO_FIDS["NPC_"])
patchmod.NO_FIDS["NPC_"].discard("NAM5")
try:
    p = Patch("Test D.esp", ix=ix)
    p.copy("Skyrim.esm:102D71", source="LHBH - Equestrian patch.esp")
    p.new("FLST", "TestD", [("LNAM", b"\0" * 4, {0: "DLC1ReflexesCount"})])  # Dawnguard shifts the indices
    try:
        p.build()
        ok(False, "D: raw subrecord under a different master list refused")
    except PatchError as e:
        ok("NAM5" in str(e), "D: raw subrecord under a different master list refused")
finally:
    patchmod.NO_FIDS["NPC_"] = saved
try:
    Patch("Test E.esp", ix=ix).save(os.path.join(config.MODS_DIR, "x"), check=False)
    ok(False, "E: saving into the mods folder refused")
except PatchError:
    ok(True, "E: saving into the mods folder refused")

# 5. MODL is a FormID on ARMA/ARMO (extra races, armor addons), not a model path: it follows the master list.
p = Patch("Test F.esp", ix=ix)
p.new("FLST", "TestF", [("LNAM", b"\0" * 4, {0: "DLC1ReflexesCount"})])
r = p.copy("mihailwolvesofcyrodiil.esp:000802")
ok(r.fid("MODL") is not None and ix.winner(r.fid("MODL"))["type"] == "ARMA", "F: ARMO MODL is read as a FormID")

print(f"\n{'all passed' if not failed else f'{failed} FAILED'}")
sys.exit(1 if failed else 0)
