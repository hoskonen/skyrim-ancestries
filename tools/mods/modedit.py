"""Safe edits in the live MO2 mods folder: back up a mod before changing it, set its MO2 metadata.

  python tools/mods/modedit.py backup "<mod>"              full copy; opens the mod for edits for 12 hours
  python tools/mods/modedit.py list ["<mod>"]              backups that exist
  python tools/mods/modedit.py diff "<mod>"                what changed since the newest backup
  python tools/mods/modedit.py restore "<mod>" [--stamp S] put the backup back (backs up the current state first)
  python tools/mods/modedit.py meta "<mod>" --comment TEXT | --url URL [--replace]
  python tools/mods/modedit.py meta-batch file.json        [{"mod": ..., "url": ..., "comment": ...}, ...]

Metadata goes to meta.ini only and needs no backup. An existing value is kept unless --replace is given.
It refuses while MO2 runs, because MO2 can write its own copy back over the change (--mo2-open overrides).
Backups are in F:\\ClaudeTemp\\mod-backups\\<mod>\\<timestamp>. The guard hook (tools/hooks) reads them.
"""
import argparse
import filecmp
import json
import os
import re
import shutil
import subprocess
import sys
import time

MODS = os.environ.get("MODEDIT_MODS", r"F:\Modding\Skyrim\Ancestries\mods")
BACKUPS = os.environ.get("MODEDIT_BACKUPS", r"F:\ClaudeTemp\mod-backups")
VALID_HOURS = 12
MAX_GB = 2


def running(exe):
    out = subprocess.run(["tasklist", "/FI", f"IMAGENAME eq {exe}", "/NH"], capture_output=True, text=True, errors="replace")
    return exe.lower() in out.stdout.lower()


def mod_dir(name):
    if not name or re.search(r'[\\/:]', name) or name in (".", ".."):
        sys.exit(f"not a mod name: {name!r}")
    for d in os.listdir(MODS):
        if d.lower() == name.lower() and os.path.isdir(os.path.join(MODS, d)):
            return d, os.path.join(MODS, d)
    sys.exit(f"no such mod: {name}")


def files(root):
    return {os.path.relpath(os.path.join(d, f), root) for d, _, fs in os.walk(root) for f in fs}


def stamps(name):
    """Complete backups of a mod, oldest first (an interrupted copy keeps its .partial suffix)."""
    d = os.path.join(BACKUPS, name)
    return sorted(s for s in os.listdir(d) if re.fullmatch(r"\d{8}-\d{6}", s)) if os.path.isdir(d) else []


def changes(a, b):
    fa, fb = files(a), files(b)
    out = [("removed", f) for f in fa - fb] + [("added", f) for f in fb - fa]
    out += [("changed", f) for f in fa & fb if not filecmp.cmp(os.path.join(a, f), os.path.join(b, f), shallow=False)]
    return sorted(out, key=lambda x: x[1].lower())


def backup(name, big=False):
    name, src = mod_dir(name)
    size = sum(os.path.getsize(os.path.join(src, f)) for f in files(src))
    if size > MAX_GB * 2**30 and not big:
        sys.exit(f"{name} is {size / 2**30:.1f} GB; pass --big to back it up anyway")
    stamp = time.strftime("%Y%m%d-%H%M%S")
    dst = os.path.join(BACKUPS, name, stamp)
    if os.path.exists(dst):
        time.sleep(1)
        return backup(name, big)
    shutil.copytree(src, dst + ".partial")
    bad = changes(src, dst + ".partial")
    if bad:
        sys.exit(f"backup differs from the mod, not used: {bad[:5]}")
    os.rename(dst + ".partial", dst)
    print(f"backed up {name} ({len(files(dst))} files, {size / 2**20:.1f} MB) -> {dst}")
    return dst


def newest(name, stamp=None):
    have = stamps(name)
    if not have or (stamp and stamp not in have):
        sys.exit(f"no such backup of {name}; have: {', '.join(have) or 'none'}")
    return os.path.join(BACKUPS, name, stamp or have[-1])


def restore(name, stamp=None):
    name, dst = mod_dir(name)
    src = newest(name, stamp)
    if running("SkyrimSE.exe"):
        sys.exit("SkyrimSE.exe is running")
    todo = changes(dst, src)
    if not todo:
        return print("already identical to the backup")
    backup(name, big=True)
    for kind, f in todo:
        target = os.path.join(dst, f)
        if kind == "removed":       # in the mod, not in the backup
            os.remove(target)
        else:
            os.makedirs(os.path.dirname(target), exist_ok=True)
            shutil.copy2(os.path.join(src, f), target)
    left = changes(dst, src)
    if left:
        sys.exit(f"restore incomplete: {left[:5]}")
    print(f"restored {name} from {src} ({len(todo)} files)")


def set_meta(name, values, replace=False, mo2_open=False):
    """Set keys in the [General] section of meta.ini; all other bytes stay as they are."""
    name, d = mod_dir(name)
    if running("ModOrganizer.exe") and not mo2_open:
        sys.exit("MO2 is running; close it first (it can write its own copy of meta.ini back)")
    path = os.path.join(d, "meta.ini")
    data = open(path, "rb").read().decode("utf-8") if os.path.exists(path) else "[General]\r\n"
    eol = "\r\n" if "\r\n" in data else "\n"
    m = re.search(r"^\[General\][^\n]*\n", data, re.M)
    if not m:
        sys.exit(f"{name}: no [General] section in meta.ini")
    nxt = re.search(r"^\[", data[m.end():], re.M)
    end = m.end() + nxt.start() if nxt else len(data)
    head, gen, tail = data[:m.end()], data[m.end():end], data[end:]
    old = {k: (re.search(rf"^{k}=([^\r\n]*)", gen, re.M) or [0, ""])[1].strip().strip('"') for k in values}
    for k in ("comments", "url"):
        if values.get(k) and old[k] and old[k] != values[k] and not replace:
            print(f"kept   {name}: {k} is already {old[k]!r}")
            return False
    for k, v in values.items():
        if re.search(r"[\r\n]", v):
            sys.exit("one line only")
        # QSettings: quote text with separators, escape quotes and backslashes
        if re.search(r'[;,="\\]', v) or v != v.strip():
            v = '"' + v.replace("\\", "\\\\").replace('"', '\\"') + '"'
        line = f"{k}={v}"
        gen, n = re.subn(rf"^{k}=[^\r\n]*", lambda _: line, gen, count=1, flags=re.M)
        if not n:
            gen = line + eol + gen
    new = head + gen + tail
    if new == data:
        print(f"same   {name}")
        return False
    tmp = path + ".claude-tmp"
    with open(tmp, "wb") as f:
        f.write(new.encode("utf-8"))
    os.replace(tmp, path)
    print(f"set    {name}: " + ", ".join(f"{k}={v}" for k, v in values.items()))
    return True


def meta_values(comment, url):
    v = {}
    if comment is not None:
        v["comments"] = comment
    if url is not None:
        if not re.fullmatch(r"https?://[^\s\"]+", url):
            sys.exit(f"not a URL: {url}")
        v["url"], v["hasCustomURL"] = url, "true"
    if not v:
        sys.exit("nothing to set")
    return v


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("backup"); p.add_argument("mod"); p.add_argument("--big", action="store_true")
    p = sub.add_parser("list"); p.add_argument("mod", nargs="?")
    p = sub.add_parser("diff"); p.add_argument("mod"); p.add_argument("--stamp")
    p = sub.add_parser("restore"); p.add_argument("mod"); p.add_argument("--stamp")
    p = sub.add_parser("meta"); p.add_argument("mod"); p.add_argument("--comment"); p.add_argument("--url")
    q = sub.add_parser("meta-batch"); q.add_argument("file")
    for x in (p, q):
        x.add_argument("--replace", action="store_true"); x.add_argument("--mo2-open", action="store_true")
    a = ap.parse_args()
    if a.cmd == "backup":
        backup(a.mod, a.big)
    elif a.cmd == "list":
        for m in ([a.mod] if a.mod else sorted(os.listdir(BACKUPS)) if os.path.isdir(BACKUPS) else []):
            print(m, *stamps(m), sep="\n  ")
    elif a.cmd == "diff":
        name, d = mod_dir(a.mod)
        for kind, f in changes(newest(name, a.stamp), d):
            print(f"{kind:<8} {f}")
    elif a.cmd == "restore":
        restore(a.mod, a.stamp)
    elif a.cmd == "meta":
        set_meta(a.mod, meta_values(a.comment, a.url), a.replace, a.mo2_open)
    else:
        items = json.load(open(a.file, encoding="utf-8"))
        n = sum(set_meta(i["mod"], meta_values(i.get("comment"), i.get("url")), a.replace, a.mo2_open) for i in items)
        print(f"{n} of {len(items)} changed")


if __name__ == "__main__":
    main()
