"""CPU time per DLL in a recording made by fps_profile.ps1.

  python tools/fps/fps_report.py <file.etl | dumper.txt> [--top 40] [--callers DLL]

self       samples while the DLL's own code ran
caused     self plus Windows, runtime and driver code called from it, directly or through each other: the
           best estimate of what the plugin costs. For a DLL that sits between the game and Direct3D this
           also includes the game's own draw calls passing through; use `self` for those.
inclusive  samples with the DLL anywhere on the call stack. A hook around a large engine function (for
           example the main loop) is high here without being slow.
Percentages are of the game's main thread, which usually limits FPS.
--callers lists which DLLs a module's self time was called from.
"""
import argparse
import bisect
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict

XPERF = r"C:\Program Files (x86)\Windows Kits\10\Windows Performance Toolkit\xperf.exe"
MO2 = r"F:\Modding\Skyrim\Ancestries"
MODULE = re.compile(r'"?([^",]+?)"?!')
IMAGE = re.compile(r'^\s*I-(?:DC)?Start,\s*\d+,\s*(.+?) *\( *\d+\), (0x\w+), (0x\w+),.*?"([^"]+)"')


def plugin_mods():
    """dll name -> MO2 mod that provides it (also DLLs in subfolders of SKSE\\Plugins)."""
    out = {}
    with open(os.path.join(MO2, "profiles", "Ancestries", "modlist.txt"), encoding="utf-8-sig") as f:
        for mod in (l.rstrip()[1:] for l in f if l.startswith("+")):
            for _, _, fs in os.walk(os.path.join(MO2, "mods", mod, "SKSE", "Plugins")):
                for x in fs:
                    if x.lower().endswith(".dll"):
                        out.setdefault(x.lower(), mod)
    return out


def mod_of(module, mods):
    # Skyrim Runtime Extender loads numbered copies: reversed_z.1.dll
    return mods.get(module) or mods.get(re.sub(r"\.\d+\.dll$", ".dll", module))


def images(lines, exe):
    """Loaded DLLs of the game as (start, end, name, path); passes over the lines once."""
    out = {}
    for line in lines:
        m = IMAGE.match(line) if "Start," in line else None
        if m and m.group(1).lower() == exe:
            out[(int(m.group(2), 16), int(m.group(3), 16))] = m.group(4)
    count = Counter(os.path.basename(p).lower() for p in set(out.values()))
    res = []
    for (lo, hi), path in out.items():
        name = os.path.basename(path).lower()
        if count[name] > 1 and not is_system(path):
            name += " (game folder)"        # ENB's d3d11.dll next to the one in System32
        res.append((lo, hi, name, path))
    return sorted(res)


def is_system(path):
    return path.lower().startswith("c:\\") or path.startswith("\\")


def parse(lines, exe="skyrimse.exe", imgs=()):
    """thread -> [[time us, [modules from the innermost frame outwards]]]."""
    threads, last = defaultdict(list), {}
    starts, names = [i[0] for i in imgs], {}

    def module(text, addr):
        if addr not in names:
            k = bisect.bisect_right(starts, int(addr, 16)) - 1
            if k >= 0 and int(addr, 16) < imgs[k][1]:
                names[addr] = imgs[k][2]
            else:
                m = MODULE.search(text)
                names[addr] = m.group(1).strip().lower() if m else "?"
        return names[addr]

    for line in lines:
        kind = line.split(",", 1)[0].strip()
        if kind == "SampledProfile":
            f = [x.strip() for x in line.split(",")]
            if len(f) < 8 or not f[1].isdigit() or not f[2].lower().lstrip('"').startswith(exe):
                continue
            rec = [int(f[1]), [module(f[7], f[4])]]
            threads[f[3]].append(rec)
            last[f[3]] = rec
        elif kind == "Stack":
            f = [x.strip() for x in line.split(",", 5)]
            rec = last.get(f[2]) if len(f) > 5 else None
            if rec and f[1].isdigit() and int(f[1]) == rec[0] and f[3] != "1":
                rec[1].append(module(f[5], f[4]))
    return threads


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file"); ap.add_argument("--top", type=int, default=40); ap.add_argument("--callers")
    a = ap.parse_args()
    exe, txt = "skyrimse.exe", a.file
    if txt.lower().endswith(".etl"):
        txt = a.file[:-4] + ".txt"
        if not os.path.exists(txt) or os.path.getmtime(txt) < os.path.getmtime(a.file):
            subprocess.run([XPERF, "-quiet", "-tle", "-i", a.file, "-o", txt, "-a", "dumper"], check=True,
                           stderr=subprocess.DEVNULL)
    with open(txt, encoding="utf-8", errors="replace") as f:
        imgs = images(f, exe)
        f.seek(0)
        threads = parse(f, exe, imgs)
    if not threads:
        sys.exit("no SkyrimSE.exe samples in this recording")
    mods = plugin_mods()
    system = {n for _, _, n, p in imgs if is_system(p)} | {"?", "unknown", "ntoskrnl.exe"}
    main_tid = max(threads, key=lambda t: len(threads[t]))
    stamps = [r[0] for rs in threads.values() for r in rs]
    secs = (max(stamps) - min(stamps)) / 1e6 or 1
    recs = threads[main_tid]
    n = len(recs)
    if a.callers:
        want, c = a.callers.lower(), Counter()
        for _, st in recs:
            if st[0] == want:
                c[next((m for m in st if m != want and m not in system), "-")] += 1
        for m, k in c.most_common(20):
            print(f"{m:<42}{k / n:>8.2%}  {mod_of(m, mods) or ''}")
        return
    self_, inc, caused, other = (Counter() for _ in range(4))
    for _, st in recs:
        self_[st[0]] += 1
        inc.update(set(st))
        caused[next((m for m in st if m not in system and not m.endswith(".sys")), st[0])] += 1
    for t, rs in threads.items():
        if t != main_tid:
            other.update(st[0] for _, st in rs)
    print(f"{secs:.0f} s, busiest thread {main_tid} (taken as the main thread): {n} samples, {n / secs / 10:.0f}% of one core")
    print("Below about 90%, something else (graphics card, VSync or an FPS limit) is limiting the FPS.\n")
    head = f"{'self %':>8}{'caused':>8}{'incl %':>8}{'other threads':>15}"
    row = lambda m: f"{m:<42}{self_[m] / n:>8.2%}{caused[m] / n:>8.2%}{inc[m] / n:>8.2%}{other[m] / secs / 1000:>14.1%}"
    print(f"{'DLL':<42}{head}  mod")
    rows = sorted(set(inc) | set(other), key=lambda m: -(caused[m] * 1e6 + inc[m] * 1e3 + other[m]))
    plug = [m for m in rows if mod_of(m, mods)]
    for m in plug[:a.top]:
        print(f"{row(m)}  {mod_of(m, mods)}")
    print(f"{'all SKSE plugins together':<42}{sum(self_[m] for m in plug) / n:>8.2%}{sum(caused[m] for m in plug) / n:>8.2%}")
    print("\nNot SKSE plugins (engine, ENB, drivers, Windows):")
    for m in sorted((m for m in rows if m not in plug), key=lambda m: -self_[m])[:14]:
        print(row(m))


if __name__ == "__main__":
    main()
