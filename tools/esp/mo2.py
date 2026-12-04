"""Read the live MO2 profile: active plugins in load order and the file each one resolves to."""
import os

import config

PLUGIN_EXT = (".esm", ".esp", ".esl")


def _lines(path):
    with open(path, encoding="utf-8-sig", errors="replace") as f:
        return [l.rstrip("\r\n") for l in f]


def active_load_order(profile=None):
    """Active plugin names in load order, as MO2 writes them in loadorder.txt."""
    pdir = config.profile_dir(profile)
    order = [l.strip() for l in _lines(os.path.join(pdir, "loadorder.txt")) if l.strip() and not l.startswith("#")]
    starred, listed = set(), set()
    for l in _lines(os.path.join(pdir, "plugins.txt")):
        l = l.strip()
        if not l or l.startswith("#"):
            continue
        name = l[1:] if l.startswith("*") else l
        listed.add(name.lower())
        if l.startswith("*"):
            starred.add(name.lower())
    # Base game, DLC and Creation Club plugins are not in plugins.txt but always load.
    return [p for p in order if p.lower() in starred or p.lower() not in listed]


def plugin_paths(profile=None):
    """lower-case plugin name -> (absolute path, providing mod or None for game Data)."""
    found = {}

    def add_dir(d, mod):
        try:
            names = os.listdir(d)
        except OSError:
            return
        for n in names:
            if n.lower().endswith(PLUGIN_EXT):
                found[n.lower()] = (os.path.join(d, n), mod)

    add_dir(config.GAME_DATA, None)
    mods = [l[1:] for l in _lines(os.path.join(config.profile_dir(profile), "modlist.txt")) if l.startswith("+")]
    for mod in reversed(mods):  # modlist.txt lists the highest priority first
        add_dir(os.path.join(config.MODS_DIR, mod), mod)
    add_dir(config.OVERWRITE_DIR, "Overwrite")
    return found
