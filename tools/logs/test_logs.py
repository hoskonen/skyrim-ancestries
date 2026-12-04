"""Run: python tools/logs/test_logs.py  (parses small made-up logs in the real formats; needs no game files)."""
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import crashlog  # noqa: E402
import papyrus  # noqa: E402
import skselog  # noqa: E402

CRASH = """CRASH TIME: 2026-11-29 14:08:05
Skyrim SSE v1.6.1170
CrashLoggerSSE v1-26-0-0 Oct 24 2026 09:39:17

Unhandled exception "EXCEPTION_ACCESS_VIOLATION" at 0x7FF6E76E9722 SkyrimSE.exe+0179722\tmov esi, [rcx]
Exception Flags: 0x00000000 (Continuable)
Access Violation: Tried to read memory at 0x0000000008D0
ACCESS VIOLATION ANALYSIS:
\tInstruction: mov esi, [rcx]

POSSIBLE RELEVANT OBJECTS:
\tRSP+6E0: (BSWin32GamepadDevice*)

PROCESS INFO:
\tProcess Uptime: 00:03:25 (205000ms)

CALL STACK ([P]robable / [S]tack scan):
\t[ 0][P] 0x7FF6E76E9722                   SkyrimSE.exe+0179722 -> 12332+0x12\tmov esi, [rcx]
\t[ 1][P] 0x7FFCBED4EC19             BetterGrabbing.dll+004EC19
\t[ 2][P] 0x7FFCB3A9CB13      OpenAnimationReplacer.dll+014CB13\tmov rcx, [rsp+0x28] |  D:\\a\\OAR\\src\\Hooks.cpp:633 static void Hooks::UIHooks::InputFunc(RE::X *) [?InputFunc@UIHooks@@Z] | params: a: X*
\t[ 3][P] 0x7FFD87302095         SprintCancelsSneak.dll+0002095
\t[ 4][P] 0x7FFE0F4CDDA7                   KERNEL32.DLL+002DDA7
\t[ 5][S] 0x7FFCB871AE3A                 HoldOnASec.dll+001AE3A

REGISTERS:
\tRAX 0x1E3F1C8A9C0      (Character*)
\t\tName: "Bandit Marauder"
\t\tFormID: 0xFF0012AB
\t\tFormType: ActorCharacter (62)
\t\tFile: "Skyrim.esm"
\t\tModified by: "Update.esm" -> "BladeAndBlunt.esp"
\t\tBase:
\t\t\tEditorID: "LvlBanditMelee1H"
\t\t\tFormID: 0x0003DF08
\t\t\tFormType: NPC (43)
\t\t\tFile: "Skyrim.esm"
\tRCX 0x8D0              (size_t) [2256]

STACK:
\t[RSP+0   ] 0x2FAC             (size_t) [12204]
\t[RSP+50  ] 0x26F09319E60      (NiNode*)
\t\tName: "meshes\\actors\\character\\foo.nif"

MODULES:
\tSkyrimSE.exe                                     0x7FF6E7570000

SKSE PLUGINS:
\tBetterGrabbing.dll v0.1.12
\tSprintCancelsSneak.dll

PLUGINS:
\tLight: 1\tRegular: 2\tTotal: 3
\t[00]     Skyrim.esm
\t[01]     Update.esm
\t[FE:000] tiny.esl
"""

PAPYRUS = """[12/03/2026 - 07:42:28PM] Papyrus log opened (PC)
[12/03/2026 - 07:42:31PM] Cannot open store for class "DefaultDebugMagicEffect", missing file?
[12/03/2026 - 07:43:06PM] VM is freezing...
[12/03/2026 - 07:43:06PM] warning: Property Spawns on script qf_kaw attached to AP_Kaw (66164217) cannot be initialized because the script no longer contains that property
[12/03/2026 - 07:43:09PM] Error: Cannot call OnGameReload() on a None object, aborting function call
stack:
\t[alias PlayerRef on quest madSaberThrowQuest (FE190807)].SKI_PlayerLoadGameAlias.OnPlayerLoadGame() - "SKI_PlayerLoadGameAlias.psc" Line 6
[12/03/2026 - 07:48:50PM] Error: Cannot call OnGameReload() on a None object, aborting function call
stack:
\t[alias PlayerRef on quest madSaberThrowQuest (FE190807)].SKI_PlayerLoadGameAlias.OnPlayerLoadGame() - "SKI_PlayerLoadGameAlias.psc" Line 6
[12/03/2026 - 07:49:02PM] [EarnedMastery] OneHanded use mult=0.050000
"""

SKSE = """SKSE64 runtime: initialize (version = 2.2.8 01064920 01DD834D8D5E84B8, os = 6.2 (9200))
scanning plugin directory F:\\Data\\SKSE\\Plugins\\
checking plugin A.dll
checking plugin msdia140.dll
plugin msdia140.dll (00000000  00000000) no version data 0 (handle 0)
checking plugin B.dll
preloading plugin "B"
preinit complete
loading plugin "A"
loading plugin "B Display Name"
plugin 2 allocated 28 bytes from branch pool
"""

PLUGIN_LOG = """[2026-12-03 19:41:43.062] [log] [info] loaded fine, no error here
[2026-12-03 19:41:43.062] [log] [error] ash.json was rejected
[2026-12-03 19:41:43.063] [log] [error] ash.json was rejected
[19:41:44.228] [error] Failed to register messaging listener for SmoothCam
[19:48:34.810] [36672] [W] something odd
FileParser.h(117): could not find thing
"""

failures = 0


def check(name, cond):
    global failures
    if not cond:
        failures += 1
    print(("ok   " if cond else "FAIL ") + name)


c = crashlog.parse(CRASH)
i = c["info"]
check("exception", i["exception"] == "EXCEPTION_ACCESS_VIOLATION" and i["crash_module"] == "SkyrimSE.exe")
check("crash id from frame 0", i["crash_id"] == "12332+0x12")
check("null pointer", i["null_pointer"])
check("uptime", i["uptime"] == "00:03:25")
check("frames", len(c["frames"]) == 6 and c["frames"][5]["kind"] == "S")
check("symbol", c["frames"][2]["symbol"] == "Hooks.cpp:633 Hooks::UIHooks::InputFunc")
check("kernel32 is system", c["frames"][4]["mtype"] == "system")
s = [x["module"] for x in c["suspects"]]
check("suspects order", s == ["BetterGrabbing.dll", "OpenAnimationReplacer.dll", "SprintCancelsSneak.dll",
                              "HoldOnASec.dll"])
check("reading: nearest mod", "nearest mod frame is BetterGrabbing.dll" in c["reading"][0])
check("reading: hook chain", any("hook chain of 3" in r for r in c["reading"]))
fids = {f["formid"]: f for f in c["forms"]}
check("forms", set(fids) == {"FF0012AB", "0003DF08"})
check("form fields", fids["FF0012AB"]["modified_by"] == ["Update.esm", "BladeAndBlunt.esp"]
      and fids["FF0012AB"]["name"] == "Bandit Marauder")
check("nested form", fids["0003DF08"]["nested"] and fids["0003DF08"]["editorid"] == "LvlBanditMelee1H"
      and fids["0003DF08"]["where"] == "register RAX")
check("paths", c["paths"] == ["meshes\\actors\\character\\foo.nif"])
check("plugins", [p["loid"] for p in c["plugins"]] == ["00", "01", "FE000"])
check("skse versions", c["skse_versions"] == {"bettergrabbing.dll": "0.1.12", "sprintcancelssneak.dll": None})

ev, sess = papyrus.parse(PAPYRUS)
g = papyrus.group(ev)
check("papyrus sessions", sess == [dict(opened="12/03/2026 - 07:42:28PM", loads=1)])
check("papyrus kinds", [x["kind"] for x in g] == ["none", "missing-script", "stale-property"])
check("papyrus grouping", g[0]["count"] == 2 and g[0]["script"] == "SKI_PlayerLoadGameAlias"
      and g[0]["formids"] == ["FE190807"] and g[0]["last"].endswith("07:48:50PM"))

with tempfile.TemporaryDirectory() as d:
    p = os.path.join(d, "skse64.log")
    with open(p, "w") as f:
        f.write(SKSE)
    ld = skselog.loader(p)
    check("skse version", ld["version"] == "2.2.8")
    check("skse counts", len(ld["checked"]) == 3 and len(ld["loaded"]) == 2)
    check("skse notes", ld["notes"] == [("msdia140.dll", "plugin msdia140.dll (00000000  00000000) no version "
                                                         "data 0 (handle 0)")])
    p = os.path.join(d, "X.log")
    with open(p, "w") as f:
        f.write(PLUGIN_LOG)
    pr = skselog.problems(p)
    check("plugin errors", [x["count"] for x in pr] == [2, 1] and pr[1]["text"].startswith("FileParser"))
    check("benign shown on request", len(skselog.problems(p, benign=True)) == 3)
    check("warnings on request", len(skselog.problems(p, warnings=True)) == 3)

print(f"\n{failures} failed" if failures else "\nall passed")
sys.exit(1 if failures else 0)
