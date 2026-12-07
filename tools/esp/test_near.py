"""Tests for placed.py / near.py against the live Ancestries load order, pinned to findings checked by hand
(Rervun / Azzarian camp and Khajiit caravan mules, 2026-12-06/07). Re-check a finding before changing a test.

    python tools/esp/test_near.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import near  # noqa: E402
from index import Index  # noqa: E402

RERVUN = "Rervun - Build Your Starter House.esp"
ix = Index()
failed = 0


def ok(cond, msg):
    global failed
    print(("PASS " if cond else "FAIL ") + msg)
    failed += not cond


r = near.around(ix, "3DNPC.esp:29DCB4", radius=300)
refs = {i["ref"]: i for i in r["refs"]}
ok("Tamriel" in r["space"], "safe is in Tamriel")
ok(f"{RERVUN}:000D61" in refs and refs[f"{RERVUN}:000D61"]["base"] == "STAT Farmhouse05", "Rervun house within 300 of the safe")
ok(refs.get("Skyrim.esm:0E43B7", {}).get("enable_parent") == f"{RERVUN}:000D62 (opposite)", "ruin parented opposite to the build marker")
ok(refs.get("3DNPC.esp:29DCB9", {}).get("distance") == 0, "empty safe at the same spot")
ok(r["refs"] == sorted(r["refs"], key=lambda i: i["distance"]), "nearest first")

r = near.around(ix, "-4600,-8100", radius=150, types={"STAT"})
ok(all(i["base"].startswith("STAT") for i in r["refs"]) and any("Farmhouse05" in i["base"] for i in r["refs"]),
   "point query with a base-type filter")

r = near.by_plugin(ix, RERVUN)
groups = {g["plugin"]: g for g in r["groups"]}
ok("3DNPC.esp" in groups and {i["ref"] for i in groups["3DNPC.esp"]["refs"]} >=
   {"3DNPC.esp:29DCB4", "3DNPC.esp:29DCB6", "3DNPC.esp:29DCB7", "3DNPC.esp:29DCB9"}, "plugin mode: Azzarian camp near Rervun")
ok(all("Skyrim.esm:036384" != i["ref"] for g in r["groups"] for i in g["refs"]), "plugin mode: refs Rervun edits itself left out")
ok(all(g["plugin"] not in ("Synthesis.esp", "Occlusion.esp", "DynDOLOD.esp") for g in r["groups"]), "generated plugins not grouped")

r = near.by_plugin(ix, "Khajiit Caravan Mules.esp")
ok(any(g["plugin"] == "Khajiit Has Tents.esp" and g["refs"][0]["distance"] < 200 for g in r["groups"]),
   "mule camps within 200 of Khajiit Has Tents' camp objects")

r = near.around(ix, "3DNPC.esp:1BC13B", radius=200)
ok(r["space"].startswith("CELL") and r["total"] > 0, "interior reference: cell space")

print(f"\n{'all passed' if not failed else f'{failed} FAILED'}")
sys.exit(1 if failed else 0)
