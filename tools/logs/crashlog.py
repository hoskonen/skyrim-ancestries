"""Parse a Crash Logger SSE log (crash-YYYY-MM-DD-HH-MM-SS.log) into its useful parts.

Only Crash Logger SSE / AE (the abr/alandtse plugin) is supported. NetScriptFramework and Trainwreck
logs use other layouts.
"""
import re

SECTION_RE = re.compile(r"^([A-Z][A-Z0-9 _-]*[A-Z0-9])(?:\s*\(.*\))?:\s*$")
FRAME_RE = re.compile(
    r"^\t\[\s*(\d+)\](?:\[([PS])\])?\s+0x([0-9A-Fa-f]+)\s+(\S+?)\+([0-9A-Fa-f]+)"
    r"(?:\s+->\s+(\d+)\+0x([0-9A-Fa-f]+))?(.*)$")
EXC_RE = re.compile(r'^Unhandled exception "([^"]+)" at 0x([0-9A-F]+)\s+(\S+?)\+([0-9A-F]+)(?:\s+->\s+(\d+)\+0x([0-9A-F]+))?\s*(.*)$')
PLUGIN_RE = re.compile(r"^\t\[([0-9A-Fa-f]{2})(?::([0-9A-Fa-f]{3}))?\]\s+(.+?)\s*$")
FIELD_RE = re.compile(r"^(\t+)([A-Za-z][A-Za-z ]*?):\s?(.*)$")
PATH_RE = re.compile(r'((?:meshes|textures|scripts|interface|sound|actors)\\[^"|\r\n\t]+?\.(?:nif|dds|hkx|tri|pex|swf|wav|xwm|fuz))',
                     re.IGNORECASE)

GAME_MODULES = {"skyrimse.exe"}
# Windows, runtime and driver modules: they show up in every stack and are never the mod at fault.
SYSTEM_MODULES = {
    "kernel32.dll", "kernelbase.dll", "ntdll.dll", "user32.dll", "win32u.dll", "gdi32.dll", "combase.dll",
    "ucrtbase.dll", "msvcrt.dll", "msvcp140.dll", "vcruntime140.dll", "vcruntime140_1.dll", "concrt140.dll",
    "dinput8.dll", "xinput1_3.dll", "xinput1_4.dll", "x3daudio1_7.dll", "xaudio2_7.dll", "dsound.dll",
    "d3dcompiler_46e.dll", "d3dcompiler_47.dll", "dxgi.dll", "d3d11.dll", "d3d12.dll", "dbghelp.dll",
    "steam_api64.dll", "gameoverlayrenderer64.dll", "steamclient64.dll", "tier0_s64.dll", "vstdlib_s64.dll",
    "bink2w64.dll", "amdxx64.dll", "amdxc64.dll", "atidxx64.dll", "nvwgf2umx.dll", "nvldumdx.dll",
    "ws2_32.dll", "rpcrt4.dll", "sechost.dll", "advapi32.dll", "shell32.dll", "ole32.dll", "oleaut32.dll",
}
# Graphics proxies (ENB, ReShade, Community Shaders' d3d11 hooks) sit in every render call.
GRAPHICS_HINTS = ("enb", "reshade", "d3d11.dll", "dxgi.dll")


def module_kind(name):
    n = name.lower()
    if n in GAME_MODULES:
        return "game"
    if n.startswith("skse64_"):
        return "skse"
    if n in SYSTEM_MODULES or n.startswith(("api-ms-", "msvcp", "vcruntime", "nvwgf", "amdx", "atidx")):
        return "system"
    return "mod"


def _symbol(rest):
    """'\tmov esi, [rcx] |  path\\file.cpp:128 static void X::Y(...) [?mangled] | params: ...' -> 'file.cpp:128 X::Y'."""
    if "|" not in rest:
        return None
    part = rest.split("|")[1].strip()
    if part.startswith(("`string'", "params:")):
        return None
    m = re.match(r"(\S+?):(\d+)\s+(.*)", part)
    if not m:
        return part[:120]
    src = re.split(r"[\\/]", m.group(1))[-1]
    sig = re.sub(r"\s*\[\?[^\]]*\]", "", m.group(3))  # drop the mangled name
    sig = re.sub(r"^(static |virtual )?\S+ (__\w+ )?", "", sig)  # drop leading return type
    func = sig.split("(")[0].strip()
    return f"{src}:{m.group(2)} {func}"


def _sections(lines):
    """name -> list of lines; lines before the first section go under 'HEADER'."""
    out, cur = {"HEADER": []}, "HEADER"
    for line in lines:
        m = SECTION_RE.match(line)
        if m and not line.startswith("\t"):
            cur = m.group(1)  # 'CALL STACK ([P]robable / [S]tack scan):' -> 'CALL STACK'
            out.setdefault(cur, [])
            continue
        out[cur].append(line)
    return out


def _indent(line):
    return len(line) - len(line.lstrip("\t"))


def _forms(lines, where):
    """Form descriptions Crash Logger prints under registers, stack slots and 'possible relevant objects'."""
    forms = []
    for i, line in enumerate(lines):
        m = FIELD_RE.match(line)
        if not m or m.group(2) != "FormID":
            continue
        depth = len(m.group(1))
        # The block is the run of lines around this one at the same or deeper indent.
        lo = i
        while lo > 0 and _indent(lines[lo - 1]) >= depth:
            lo -= 1
        hi = i
        while hi + 1 < len(lines) and _indent(lines[hi + 1]) >= depth:
            hi += 1
        fields = {}
        for l in lines[lo:hi + 1]:
            f = FIELD_RE.match(l)
            if f and len(f.group(1)) == depth and f.group(2) not in fields:
                fields[f.group(2)] = f.group(3).strip()
        # The register or stack slot the form hangs off: the nearest line above at one tab.
        top = next((lines[j] for j in range(i, -1, -1) if _indent(lines[j]) == 1), "")
        owner = top.strip()
        fid = re.match(r"0x([0-9A-Fa-f]{1,8})", fields.get("FormID", ""))
        if not fid:
            continue
        forms.append(dict(
            formid=fid.group(1).upper().zfill(8),
            name=fields.get("Name", "").strip('"') or None,
            editorid=(fields.get("EditorID") or fields.get("Editor ID") or "").strip('"') or None,
            type=fields.get("FormType") or fields.get("Form Type"),
            file=fields.get("File", "").strip('"') or None,
            modified_by=re.findall(r'"([^"]+)"', fields.get("Modified by", "")),
            where=f"{where} {owner.split()[0] if owner else ''}".strip(),
            nested=depth > 2,
        ))
    return forms


def parse(text):
    lines = text.splitlines()
    sec = _sections(lines)
    head = sec["HEADER"]
    info = dict(time=None, game=None, logger=None, exception=None, address=None, crash_module=None,
                crash_offset=None, crash_id=None, instruction=None, access=None, uptime=None)
    for line in head:
        if line.startswith("CRASH TIME:"):
            info["time"] = line.split(":", 1)[1].strip()
        elif line.startswith("Skyrim "):
            info["game"] = line.strip()
        elif line.lower().startswith("crashlogger"):
            info["logger"] = line.strip()
        elif line.startswith("Access Violation:"):
            info["access"] = line.split(":", 1)[1].strip()
        m = EXC_RE.match(line)
        if m:
            info.update(exception=m.group(1), address=m.group(2), crash_module=m.group(3), crash_offset=m.group(4),
                        crash_id=f"{m.group(5)}+0x{m.group(6)}" if m.group(5) else None,
                        instruction=m.group(7).strip() or None)
    for line in sec.get("PROCESS INFO", []):
        if "Process Uptime:" in line:
            info["uptime"] = line.split(":", 1)[1].strip().split(" ")[0]

    # Bad pointer: Crash Logger prints the faulting address; anything in the first 64 KiB is a null-ish pointer.
    m = re.search(r"memory at 0x([0-9A-Fa-f]+)", info["access"] or "")
    info["null_pointer"] = bool(m and int(m.group(1), 16) < 0x10000)

    frames = []
    for line in sec.get("CALL STACK", []) or sec.get("PROBABLE CALL STACK", []):
        m = FRAME_RE.match(line)
        if m:
            frames.append(dict(n=int(m.group(1)), kind=m.group(2) or "P", module=m.group(4), offset=m.group(5),
                               id=f"{m.group(6)}+0x{m.group(7)}" if m.group(6) else None,
                               symbol=_symbol(m.group(8)), mtype=module_kind(m.group(4))))

    if frames and not info["crash_id"] and frames[0]["module"] == info["crash_module"]:
        info["crash_id"] = frames[0]["id"]

    plugins = []
    for line in sec.get("PLUGINS", []):
        m = PLUGIN_RE.match(line)
        if m:
            loid = f"FE{m.group(2).upper()}" if m.group(2) else m.group(1).upper()
            plugins.append(dict(loid=loid, name=m.group(3)))

    skse_versions = {}
    for line in sec.get("SKSE PLUGINS", []):
        parts = line.strip().split(" v", 1)
        if parts[0]:
            skse_versions[parts[0].lower()] = parts[1] if len(parts) > 1 else None

    forms = []
    for name, label in (("POSSIBLE RELEVANT OBJECTS", "object"), ("REGISTERS", "register"), ("STACK", "stack")):
        forms += _forms(sec.get(name, []), label)
    seen, uniq = set(), []
    for f in forms:
        if f["formid"] not in seen:
            seen.add(f["formid"])
            uniq.append(f)

    paths = list(dict.fromkeys(p.replace("/", "\\") for p in PATH_RE.findall(text)))

    return dict(info=info, frames=frames, suspects=suspects(frames), reading=reading(frames), forms=uniq,
                paths=paths, plugins=plugins, skse_versions=skse_versions)


def hook_chains(frames):
    """Runs of 3+ probable frames in different mod DLLs: hooks that each forward the same call to the next one."""
    runs, cur = [], []
    for f in [f for f in frames if f["kind"] == "P"]:
        if f["mtype"] == "mod":
            cur.append(f)
        else:
            runs.append(cur)
            cur = []
    runs.append(cur)
    out = []
    for r in runs:
        mods = list(dict.fromkeys(f["module"] for f in r))
        if len(mods) >= 3:
            hooked = [f["symbol"] for f in r if f["symbol"] and re.search(r"thunk|hook", f["symbol"], re.I)]
            out.append(dict(first=r[0]["n"], last=r[-1]["n"], modules=mods, hook_symbols=len(hooked)))
    return out


def reading(frames):
    """Plain-language hints about where in the stack the crash sits. Hints, not a verdict."""
    notes = []
    probable = [f for f in frames if f["kind"] == "P"]
    if not probable:
        return ["no probable call stack: only stack-scan frames, which are weak evidence"]
    top = probable[0]
    if top["mtype"] == "mod":
        notes.append(f"the crash is inside {top['module']} itself (frame 0)")
    elif top["mtype"] in ("game", "system", "skse"):
        caller = next((f for f in probable if f["mtype"] == "mod"), None)
        where = {"game": "game code", "system": "a Windows/runtime module", "skse": "SKSE"}[top["mtype"]]
        if caller:
            notes.append(f"the crash is in {where} ({top['module']}); the nearest mod frame is "
                         f"{caller['module']} at #{caller['n']}, which called into it")
        else:
            notes.append(f"the crash is in {where} ({top['module']}) with no mod DLL on the probable stack: "
                         f"look at the forms, file paths and plugins instead (bad record or asset)")
    for ch in hook_chains(frames):
        notes.append(f"frames #{ch['first']}-#{ch['last']} are a hook chain of {len(ch['modules'])} DLLs passing "
                     f"the same call along; only the one nearest frame 0 ({ch['modules'][0]}) is a strong lead")
    return notes


def suspects(frames):
    """Mod DLLs on the call stack, in stack order. Probable frames first; stack-scan frames are weak evidence."""
    out = {}
    for f in frames:
        if f["mtype"] != "mod":
            continue
        key = f["module"].lower()
        s = out.get(key)
        if not s:
            s = out[key] = dict(module=f["module"], first=f["n"], probable=0, scan=0, symbols=[],
                                graphics=any(h in key for h in GRAPHICS_HINTS))
        s["probable" if f["kind"] == "P" else "scan"] += 1
        if f["symbol"] and f["symbol"] not in s["symbols"]:
            s["symbols"].append(f["symbol"])
    return sorted(out.values(), key=lambda s: (s["probable"] == 0, s["first"]))
