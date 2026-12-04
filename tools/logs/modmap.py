"""Link log findings to the MO2 setup: which mod provides a DLL, and what the esp index knows about a FormID.

Uses tools/esp (its config, MO2 reader and index), so paths and profile come from there.
"""
import os
import sys

ESP_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "esp")
if ESP_DIR not in sys.path:
    sys.path.append(ESP_DIR)

import config as esp_config  # noqa: E402  (tools/esp/config.py)


def _enabled_mods(profile=None):
    path = os.path.join(esp_config.profile_dir(profile), "modlist.txt")
    with open(path, encoding="utf-8-sig", errors="replace") as f:
        return [l.rstrip("\r\n")[1:] for l in f if l.startswith("+")]


def dll_providers(profile=None):
    """lower-case DLL name -> MO2 mod that wins it (or 'game Data' / 'Overwrite')."""
    found = {}

    def add(d, who):
        try:
            for n in os.listdir(d):
                if n.lower().endswith(".dll"):
                    found[n.lower()] = who
        except OSError:
            pass

    add(os.path.join(esp_config.GAME_DATA, "SKSE", "Plugins"), "game Data")
    for mod in reversed(_enabled_mods(profile)):  # modlist.txt lists the highest priority first
        add(os.path.join(esp_config.MODS_DIR, mod, "SKSE", "Plugins"), mod)
    add(os.path.join(esp_config.OVERWRITE_DIR, "SKSE", "Plugins"), "Overwrite")
    return found


def open_index():
    from index import Index  # tools/esp/index.py; refreshes changed plugins on open
    return Index()


def describe_form(ix, formid):
    """What the current load order has at a load-order FormID: winner, EditorID, every plugin touching it."""
    if formid.upper().startswith("FF"):
        return dict(formid=formid, error="created at runtime (FF), not in any plugin: look at its base object")
    try:
        key = ix.parse_key(formid)
    except KeyError as e:
        return dict(formid=formid, error=str(e))
    vers = ix.versions(key) if key else []
    if not vers:
        return dict(formid=formid, error="no record with this FormID in the current load order")
    w = vers[-1]
    return dict(formid=formid, record=ix.label(key), type=w["type"], editorid=w["edid"],
                winner=w["plugin"].display, winner_mod=w["plugin"].mod,
                plugins=[v["plugin"].display for v in vers])


def owner_plugin(ix, formid):
    """Plugin that a load-order FormID's index byte(s) point at in the current load order, or None."""
    v = int(formid, 16)
    loid = f"FE{(v >> 12) & 0xFFF:03X}" if v >> 24 == 0xFE else f"{v >> 24:02X}"
    p = ix.by_loid.get(loid)
    return p.display if p else None


def load_order_drift(ix, crash_plugins):
    """Plugins whose load-order index in the crash log differs from the current profile (FormIDs would shift)."""
    now = {p.name: p.loid for p in ix.plugins.values()}
    diffs = []
    for p in crash_plugins:
        cur = now.get(p["name"].lower())
        if cur != p["loid"]:
            diffs.append(dict(plugin=p["name"], crash=p["loid"], now=cur))
    return diffs
