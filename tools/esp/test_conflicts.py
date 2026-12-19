"""Tests for conflicts.py against the live Ancestries load order, pinned to findings checked by hand
(Rervun starter home, 2026-12-07). If a test fails after a load-order change, re-check the finding
before changing the test.

    python tools/esp/test_conflicts.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import conflicts  # noqa: E402
import config  # noqa: E402
from index import Index  # noqa: E402

RERVUN = "Rervun - Build Your Starter House.esp"
ix = Index()
failed = 0


def ok(cond, msg):
    global failed
    print(("PASS " if cond else "FAIL ") + msg)
    failed += not cond


def row(r, label):
    return next((x for x in r["records"] if label in x["record"]), None)


r = conflicts.analyse(ix, RERVUN)
x = row(r, "Skyrim.esm:10F0C8")
ok(x and x["kinds"][0] == "lost" and "AlternatePerspective.esp" in x["fields"]["DATA"],
   "COC marker moved by Rervun is lost to AlternatePerspective")
x = row(r, "Skyrim.esm:036384")
ok(x and x["kinds"][0] == "replaces" and "unofficial skyrim special edition patch.esp" in x["fields"]["DATA"],
   "thicket ref: Rervun replaces USSEP's position fix")
x = row(r, "Skyrim.esm:00A9E6")
ok(x and "VHGT" not in x["fields"], "LAND height padding is not reported as a change")
ok(sum(1 for x in r["records"] if x["kinds"] == ["itm"] and x["type"] == "NAVM") == 4, "4 ITM navmeshes")
ok(all(x["type"] != "CELL" or x["kinds"] != ["itm"] for x in r["records"]), "cells that only carry refs are not ITM")
ok(r["new"].get("REFR") == 202, "new REFR count")
ok(any(p == "AlternatePerspective.esp" and a for p, n, a in r["sharing"]), "AP listed among plugins loading after")

# A plugin file that is not active, placed after a given plugin.
patch = os.path.join(config.INDEX_DIR, "test_patch", "Test A.esp")
if os.path.exists(patch):
    r = conflicts.analyse(ix, patch, after=RERVUN)
    ok(r["where"].startswith("not active") and r["counts"]["own"] == 3 and not r["errors"],
       "inactive file: 3 own-change refs (run test_patch.py first)")
else:
    print("SKIP inactive file (run test_patch.py first)")
# A new version of an active plugin, in another folder: it takes the active copy's place.
copy_dir = os.path.join(config.INDEX_DIR, "test_conflicts")
os.makedirs(copy_dir, exist_ok=True)
copy = os.path.join(copy_dir, RERVUN)
with open(ix.plugin(RERVUN).path, "rb") as src, open(copy, "wb") as dst:
    dst.write(src.read())
a, b = conflicts.analyse(ix, RERVUN), conflicts.analyse(ix, copy)
ok(b["where"].startswith("replaces the active copy") and a["counts"] == b["counts"] and a["sharing"] == b["sharing"],
   "copy of an active plugin in another folder: same result as the active copy")

try:
    conflicts.analyse(ix, RERVUN, after="Skyrim.esm")
    ok(False, "after= refused for an active plugin")
except ValueError:
    ok(True, "after= refused for an active plugin")

print(f"\n{'all passed' if not failed else f'{failed} FAILED'}")
sys.exit(1 if failed else 0)
