"""List the enabled SKSE plugins whose files suggest work on every frame (read-only, static evidence).

  python tools/fps/skse_scan.py [--all] [--json out.json]

Looks for Address Library IDs of functions that run every frame, graphics imports and hook names in
shipped PDBs. It shows where a plugin *can* cost time, not how much: measure that with fps_profile.ps1.
"""
import argparse
import json
import os
import re
import struct

MO2 = r"F:\Modding\Skyrim\Ancestries"
# (Special Edition, Anniversary Edition) Address Library IDs; either one counts.
IDS = {
    "main loop": [(35551, 36544), (35565, 36564)],
    "present": [(75461, 77246)],
    "d3d init": [(75595, 77226)],
}
PLAYER_VT, CHAR_VT = (261916, 207886), (261397, 207511)
GFX = ("d3d11.dll", "dxgi.dll", "d3dcompiler_47.dll", "d2d1.dll", "dwrite.dll")


def imports(b):
    try:
        pe = struct.unpack_from("<I", b, 0x3C)[0]
        nsec, optsz = struct.unpack_from("<H", b, pe + 6)[0], struct.unpack_from("<H", b, pe + 20)[0]
        opt = pe + 24
        secs = [struct.unpack_from("<IIII", b, opt + optsz + 40 * i + 8) for i in range(nsec)]
        def off(rva):
            for vs, va, rs, ro in secs:
                if va <= rva < va + max(vs, rs):
                    return rva - va + ro
        out = []
        for idx, step, at in ((1, 20, 12), (13, 32, 4)):
            rva = struct.unpack_from("<I", b, opt + 112 + 8 * idx)[0]
            p = off(rva) if rva else None
            while p:
                n = struct.unpack_from("<I", b, p + at)[0]
                if not n:
                    break
                o = off(n); out.append(b[o:b.index(0, o)].decode("ascii", "replace").lower()); p += step
        return out
    except (struct.error, ValueError, TypeError):
        return []


def has(b, n):
    return struct.pack("<I", n) in b


def scan(path):
    b = open(path, "rb").read()
    ev = [k for k, pairs in IDS.items() if any(has(b, s) and has(b, a) for s, a in pairs)]
    for label, vt in (("player update", PLAYER_VT), ("actor update", CHAR_VT)):
        if has(b, vt[0]) and has(b, vt[1]) and has(b, 0x568):
            ev.append(label)
    g = [i[:-4] for i in imports(b) if i in GFX]
    names = set()
    pdb = path[:-4] + ".pdb"
    if os.path.exists(pdb):
        for m in re.finditer(rb"\?(?:thunk|Hook\w*|\w*Update\w*|\w*Present\w*|\w*Render\w*|\w*Draw\w*|\w*Tick\w*)@[\w@]{3,90}", open(pdb, "rb").read()):
            s = m.group(0).decode()
            if not re.search(r"@(RE|REL|SKSE|REX|F4SE|std|spdlog|fmt|ImGui|toml|nlohmann|DirectX|stl|xbyak|Xbyak|boost|Scaleform|stdext|details|CLIB_UTIL|clib_util|glz|simdjson|YAML|Json|CSimpleIniTempl|WRL)@@", s):
                q = [x for x in s[1:].split("@@")[0].split("@") if x]
                names.add("::".join(reversed(q)))
    names = sorted(n for n in names if not re.search(r"^(vr|rapidcsv|Skyrim|FUCK|ModConfigUI|[01])|^(?:::)?(?:AU|AV)(?:::|$)|(?:^|::)A[EU]\w*::\w::", n) and re.search(r"update|present|render|draw|tick|frame|mainloop", n, re.I) and len(n) < 90)
    return {"hooks": ev, "gfx": g, "names": names, "threads": b"_beginthreadex" in b}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--all", action="store_true"); ap.add_argument("--json")
    a = ap.parse_args()
    with open(os.path.join(MO2, "profiles", "Ancestries", "modlist.txt"), encoding="utf-8-sig") as f:
        mods = [l.rstrip()[1:] for l in f if l.startswith("+")]
    seen, rows = set(), []
    for mod in mods:
        d = os.path.join(MO2, "mods", mod, "SKSE", "Plugins")
        for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
            if f.lower().endswith(".dll") and f.lower() not in seen:
                seen.add(f.lower())
                rows.append({"mod": mod, "dll": f, **scan(os.path.join(d, f))})
    if a.json:
        json.dump(rows, open(a.json, "w", encoding="utf-8"), indent=1)
    hit = [r for r in rows if a.all or r["hooks"] or r["gfx"] or r["names"]]
    for r in sorted(hit, key=lambda r: (-len(r["hooks"]), -len(r["gfx"]), r["dll"].lower())):
        print(f"{r['dll']:<40} {', '.join(r['hooks']) or '-':<32} {','.join(r['gfx']) or '-':<26} {'; '.join(r['names'][:6])}")
    print(f"\n{len(hit)} of {len(rows)} plugins listed")


if __name__ == "__main__":
    main()
