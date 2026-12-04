"""Claude Code PreToolUse hook: keep Claude out of the live MO2 setup and off the C: drive.

File tools (Write, Edit, MultiEdit, NotebookEdit):
  - deny writes under the MO2 mods folder (except ALLOWED_MODS) and the main MO2 profile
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

MO2 = "f:/modding/skyrim/ancestries"
PROTECTED = [f"{MO2}/mods/", f"{MO2}/profiles/ancestries/"]
# Mod folders Claude may deploy to (only through the project's deploy scripts).
ALLOWED_MODS = ["bash proof power attacks [skse]"]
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


def protected_hit(path):
    """The protected root a normalized path is in, unless it is an allowed mod folder."""
    for root in PROTECTED:
        if path.startswith(root) or path + "/" == root:
            rest = path[len(root):]
            if root.endswith("/mods/") and any(rest == m or rest.startswith(m + "/") for m in ALLOWED_MODS):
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
        decide("deny", f"{path} is in the live MO2 setup ({root}), which is read-only for Claude. "
                       "Build in F:\\ClaudeTemp and package it for the user to install, or use an approved deploy script.")
    if p.startswith("c:/") and not p.startswith(CLAUDE_HOME):
        decide("ask", f"{path} is on the C: drive. The user keeps C: clean; scratch and build files go in F:\\ClaudeTemp.")


def check_shell(cmd, cwd):
    n = norm(cmd)
    writes = WRITE_VERBS.search(cmd)
    if writes:
        hits = set()
        for root in PROTECTED:
            bare = root.rstrip("/")
            for m in re.finditer(re.escape(bare), n):
                # paths may contain spaces, so look at the text right after the root
                rest = n[m.end():m.end() + 80]
                inner = rest[1:] if rest.startswith("/") else ""
                if not (root.endswith("/mods/") and any(inner.startswith(a) for a in ALLOWED_MODS)):
                    hits.add(root)
        cwd_n = norm(cwd or "") + "/"
        if not re.match(r"\s*(cd|set-location|pushd)\b", cmd, re.IGNORECASE) and protected_hit(cwd_n):
            hits.add(protected_hit(cwd_n) + " (working directory)")
        if hits:
            decide("ask", f"This command looks like it writes ('{writes.group(0).strip()}') and touches the live MO2 "
                          f"setup: {', '.join(sorted(hits))}. That folder is read-only for Claude.")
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
