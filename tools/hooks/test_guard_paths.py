"""Run: python tools/hooks/test_guard_paths.py  (feeds sample tool calls to the hook, as Claude Code does)."""
import json
import os
import shutil
import subprocess
import sys
import time

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "guard_paths.py")
MODS = r"F:\Modding\Skyrim\Ancestries\mods"
BACKUPS = r"F:\ClaudeTemp\guard-test-backups"
HOME_CLAUDE = os.path.join(os.path.expanduser("~"), ".claude", "projects", "x", "memory", "a.md")

CASES = [
    # (expected, tool, input, cwd)
    ("deny", "Write", {"file_path": MODS + r"\Foo\x.esp"}, ""),
    ("deny", "Edit", {"file_path": "F:/Modding/Skyrim/Ancestries/mods/Foo/meta.ini"}, ""),
    ("allow", "Edit", {"file_path": MODS + r"\Bash Proof Power Attacks [SKSE]\a.esp"}, ""),
    ("deny", "Write", {"file_path": r"F:\Modding\Skyrim\Ancestries\profiles\Ancestries\plugins.txt"}, ""),
    ("allow", "Write", {"file_path": r"F:\Modding\Skyrim\Ancestries\profiles\Claude Test 1\x.txt"}, ""),
    ("allow", "Write", {"file_path": r"F:\Modding\Skyrim\Ancestries-Codex\x.md"}, ""),
    ("deny", "Write", {"file_path": r"Foo\x.esp"}, MODS),
    ("ask", "Write", {"file_path": r"C:\Temp\x.txt"}, ""),
    ("allow", "Write", {"file_path": HOME_CLAUDE}, ""),
    ("deny", "NotebookEdit", {"notebook_path": MODS + r"\Foo\n.ipynb"}, ""),
    ("ask", "Bash", {"command": 'cp a.esp "/f/Modding/Skyrim/Ancestries/mods/Foo/"'}, ""),
    ("allow", "Bash", {"command": "ls /f/Modding/Skyrim/Ancestries/mods | grep x 2>/dev/null"}, ""),
    ("allow", "Bash", {"command": 'cp a.dll "/f/Modding/Skyrim/Ancestries/mods/Bash Proof Power Attacks [SKSE]/SKSE/"'}, ""),
    ("ask", "PowerShell", {"command": f"Remove-Item '{MODS}\\Foo' -Recurse"}, ""),
    ("ask", "PowerShell", {"command": f"Set-Content -Path '{MODS}\\Foo\\a.txt' -Value 1"}, ""),
    ("allow", "PowerShell", {"command": f"Get-ChildItem '{MODS}'"}, ""),
    ("ask", "Bash", {"command": "echo hi > notes.txt"}, MODS),
    ("allow", "Bash", {"command": "cd /f/ClaudeTemp && echo hi > notes.txt"}, MODS),
    ("allow", "Bash", {"command": "python /f/Modding/Skyrim/Ancestries-Codex/tools/esp/esp.py who X 2>&1 | head"}, MODS),
    ("ask", "Bash", {"command": "python x.py > /tmp/out.txt"}, ""),
    ("ask", "PowerShell", {"command": "Out-File -FilePath $env:TEMP\\x.txt"}, ""),
    ("allow", "Write", {"file_path": MODS + r"\Fresh\x.esp"}, ""),
    ("deny", "Write", {"file_path": MODS + r"\Fresh - Patch\x.esp"}, ""),
    ("deny", "Write", {"file_path": MODS + r"\Fresh\..\Foo\x.esp"}, ""),
    ("deny", "Write", {"file_path": MODS + r"\Stale\x.esp"}, ""),
    ("deny", "Write", {"file_path": MODS + r"\Partial\x.esp"}, ""),
    ("allow", "Bash", {"command": 'cp a.esp "/f/Modding/Skyrim/Ancestries/mods/Fresh/"'}, ""),
    ("ask", "Bash", {"command": 'cp a.esp "/f/Modding/Skyrim/Ancestries/mods/Fresh - Patch/"'}, ""),
    ("ask", "Bash", {"command": 'cp a.esp "/f/Modding/Skyrim/Ancestries/mods/Stale/"'}, ""),
    ("allow", "Read", {"file_path": MODS + r"\Foo\x.esp"}, ""),
]


def run(tool, inp, cwd):
    payload = json.dumps({"tool_name": tool, "tool_input": inp, "cwd": cwd})
    out = subprocess.run([sys.executable, HOOK], input=payload, capture_output=True, text=True, check=True,
                         env={**os.environ, "MODEDIT_BACKUPS": BACKUPS}).stdout.strip()
    return json.loads(out)["hookSpecificOutput"]["permissionDecision"] if out else "allow"


def main():
    failed = 0
    now, old = (time.strftime("%Y%m%d-%H%M%S", time.localtime(time.time() - h * 3600)) for h in (1, 13))
    for d in (f"Fresh/{now}", f"Stale/{old}", f"Partial/{now}.partial"):
        os.makedirs(os.path.join(BACKUPS, d), exist_ok=True)
    for expected, tool, inp, cwd in CASES:
        got = run(tool, inp, cwd)
        ok = got == expected
        failed += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {expected:<5} got {got:<5} {tool:<12} {next(iter(inp.values()))[:70]}"
              + (f"  (cwd {cwd})" if cwd else ""))
    shutil.rmtree(BACKUPS)
    print(f"\n{len(CASES) - failed}/{len(CASES)} passed")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
