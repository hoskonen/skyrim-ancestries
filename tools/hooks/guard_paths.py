"""Claude Code PreToolUse hook: keep Claude out of the live MO2 setup and off the C: drive.

File tools (Write, Edit, MultiEdit, NotebookEdit):
  - deny writes under the main MO2 profile, and under the MO2 mods folder unless the mod is in
    ALLOWED_MODS or has a backup from the last 12 hours (tools/mods/modedit.py backup "<mod>")
  - ask before writing anywhere on C: except Claude's own folder (~/.claude)
Shell tools (Bash, PowerShell), best-effort text matching:
  - ask when a command that looks like it writes (cp, mv, rm, >, Set-Content, ...) mentions a
    protected path, or runs with its working directory inside one
  - ask when a command writes to a temp location on C: (/tmp, $TEMP, %TEMP%)

It cannot see writes made inside scripts (python deploy.py ...). Those rely on the scripts'
own guards. Reads it on stdin, prints a decision on stdout, never fails the tool call itself.
"""
import json
import os
import re
import sys
import time

MO2 = "f:/modding/skyrim/ancestries"
PROTECTED = [f"{MO2}/mods/", f"{MO2}/profiles/ancestries/"]
# Mod folders Claude may deploy to (only through the project's deploy scripts).
ALLOWED_MODS = ["bash proof power attacks [skse]"]
# A mod may be edited while it has a complete backup newer than this (made by tools/mods/modedit.py).
BACKUPS = os.environ.get("MODEDIT_BACKUPS", r"F:\ClaudeTemp\mod-backups")
BACKUP_HOURS = 12
CLAUDE_HOME = os.path.expanduser("~/.claude").replace("\\", "/").lower().rstrip("/") + "/"

WRITE_VERBS = re.compile(
    r"\b(cp|mv|rm|rmdir|mkdir|touch|tee|truncate|ln|install|rsync|xcopy|robocopy|copy|move|del|erase|ren|rename"
    r"|copy-item|move-item|remove-item|new-item|set-content|add-content|out-file|rename-item|clear-content)\b"
    r"|\bsed\s+-i|(?<![0-9&>])>{1,2}(?!&|\s*/dev/null|\s*\$null)",
    re.IGNORECASE)
C_TEMP = re.compile(r">\s*['\"]?/tmp/|\bmktemp\b|\$TEMP\b|\$TMP\b|\$env:TEMP|\$env:TMP|%TEMP%|%TMP%|c:/windows/temp|appdata/local/temp",
                    re.IGNORECASE)


def norm(p):
    p = p.replace("\\", "/").lower()
    p = re.sub(r"(?<![a-z0-9_.])/([a-z])/", r"\1:/", p)  # Git Bash /f/... -> f:/...
    return re.sub(r"/+", "/", p)


def allowed_mods():
    """ALLOWED_MODS plus the mods with a fresh backup, as lowercase folder names."""
    mods = list(ALLOWED_MODS)
    oldest = time.strftime("%Y%m%d-%H%M%S", time.localtime(time.time() - BACKUP_HOURS * 3600))
    try:
        for mod in os.listdir(BACKUPS):
            if any(re.fullmatch(r"\d{8}-\d{6}", s) and s >= oldest for s in os.listdir(os.path.join(BACKUPS, mod))):
                mods.append(mod.lower())
    except OSError:
        pass
    return mods


def protected_hit(path):
    """The protected root a normalized path is in, unless it is an allowed mod folder."""
    for root in PROTECTED:
        if path.startswith(root) or path + "/" == root:
            rest = path[len(root):]
            if root.endswith("/mods/") and any(rest.startswith(m + "/") for m in allowed_mods()):
                return None
            return root
    return None


def decide(decision, reason):
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse", "permissionDecision": decision, "permissionDecisionReason": reason}}))
    sys.exit(0)


def check_file(path, cwd):
    if not os.path.isabs(path) and cwd:
        path = os.path.join(cwd, path)
    p = norm(os.path.normpath(path))
    root = protected_hit(p)
    if root:
        if root.endswith("/mods/"):
            decide("deny", f"{path} is in the live MO2 mods folder and this mod has no backup from the last "
                           f"{BACKUP_HOURS} hours. Run: python tools/mods/modedit.py backup \"<mod>\" first. "
                           "For meta.ini comments and URLs use: modedit.py meta (no backup needed).")
        decide("deny", f"{path} is in the main MO2 profile ({root}), which is read-only for Claude.")
    if p.startswith("c:/") and not p.startswith(CLAUDE_HOME):
        decide("ask", f"{path} is on the C: drive. The user keeps C: clean; scratch and build files go in F:\\ClaudeTemp.")


def check_shell(cmd, cwd):
    n = norm(cmd)
    writes = WRITE_VERBS.search(cmd)
    if writes:
        hits, allowed = set(), allowed_mods()
        for root in PROTECTED:
            bare = root.rstrip("/")
            for m in re.finditer(re.escape(bare), n):
                # paths may contain spaces, so look at the text right after the root
                rest = n[m.end():m.end() + 80]
                inner = rest[1:] if rest.startswith("/") else ""
                if not (root.endswith("/mods/") and any(re.match(re.escape(a) + r"(?=[/'\"]|\s*$)", inner) for a in allowed)):
                    hits.add(root)
        cwd_n = norm(cwd or "") + "/"
        if not re.match(r"\s*(cd|set-location|pushd)\b", cmd, re.IGNORECASE) and protected_hit(cwd_n):
            hits.add(protected_hit(cwd_n) + " (working directory)")
        if hits:
            decide("ask", f"This command looks like it writes ('{writes.group(0).strip()}') and touches the live MO2 "
                          f"setup: {', '.join(sorted(hits))}. Mods need a backup first (tools/mods/modedit.py backup).")
    t = C_TEMP.search(cmd)
    if t:
        decide("ask", f"This command uses a temp location on C: ('{t.group(0).strip()}'). Use F:\\ClaudeTemp instead.")


def main():
    try:
        data = json.load(sys.stdin)
    except ValueError:
        return
    tool, inp, cwd = data.get("tool_name", ""), data.get("tool_input") or {}, data.get("cwd", "")
    if tool in ("Write", "Edit", "MultiEdit", "NotebookEdit"):
        path = inp.get("file_path") or inp.get("notebook_path")
        if path:
            check_file(path, cwd)
    elif tool in ("Bash", "PowerShell"):
        check_shell(inp.get("command", ""), cwd)


if __name__ == "__main__":
    main()
