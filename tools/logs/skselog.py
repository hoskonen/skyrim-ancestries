"""skse64.log (which DLLs loaded or were refused) and error lines in the per-plugin SKSE logs."""
import glob
import os
import re

import logpaths

LEVEL_RE = re.compile(r"\[(E|C|W|err|error|critical|warn|warning)\]", re.I)
WORD_RE = re.compile(r"\b(error|failed|failure|exception|critical|couldn't|could not|unable to)\b", re.I)
WARN_LEVELS = {"w", "warn", "warning"}
# Error lines that are normal in a working setup: an optional integration whose partner mod is not installed,
# or a plugin that logs its startup at 'critical' level.
BENIGN_RE = re.compile(r"Failed to register messaging listener for|Failed to dispatch message to|"
                       r"couldn't listen for \w+'s API|\[SKSEPlugin_Load\] REL base", re.I)


def loader(path=None):
    """Parse skse64.log: every checked DLL, the ones loaded, and the notes SKSE wrote about the others."""
    path = path or logpaths.SKSE_LOADER_LOG
    with open(path, encoding="utf-8", errors="replace") as f:
        lines = [l.rstrip("\r\n") for l in f]
    checked, loaded, notes, version = [], [], [], None
    current = None
    for line in lines:
        if line.startswith("SKSE64 runtime:"):
            m = re.search(r"version = ([\d.]+)", line)
            version = m.group(1) if m else None
        m = re.match(r"checking plugin (.+)$", line)
        if m:
            current = m.group(1).strip()
            checked.append(current)
            continue
        m = re.match(r'loading plugin "(.+)"', line)
        if m:
            loaded.append(m.group(1))
            current = None
            continue
        if line.startswith(("preloading", "preinit", "config path")):
            current = None  # the scan is over
        # Lines between 'checking plugin X' and the next check are SKSE's verdict on X (refused, no version data...).
        if current and line.strip():
            notes.append((current, line.strip()))
        elif WORD_RE.search(line):
            notes.append((None, line.strip()))
    # 'loading plugin "X"' uses the name the DLL declares, not its file name, so the two lists cannot be
    # matched by name; a DLL SKSE refused shows up as a note instead.
    return dict(path=path, version=version, mtime=os.path.getmtime(path), checked=checked, loaded=loaded,
                notes=notes)


def plugin_logs(since=None):
    """Every SKSE plugin log in both log folders, newest first, optionally only those written after `since`."""
    out = []
    for d in logpaths.SKSE_DIRS:
        for p in glob.glob(os.path.join(d, "*.log")):
            name = os.path.basename(p)
            if name.lower().startswith("crash-"):
                continue
            mt = os.path.getmtime(p)
            if since is None or mt >= since:
                out.append(dict(path=p, name=name, dir=d, mtime=mt, size=os.path.getsize(p)))
    return sorted(out, key=lambda x: -x["mtime"])


def problems(path, warnings=False, benign=False, limit=20):
    """Error (and optionally warning) lines in one plugin log. Known-benign lines are left out unless benign=True."""
    hits = []
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            for n, line in enumerate(f, 1):
                line = line.rstrip("\r\n")
                if not benign and BENIGN_RE.search(line):
                    continue
                m = LEVEL_RE.search(line)
                if m:
                    if m.group(1).lower() in WARN_LEVELS and not warnings:
                        continue
                    hits.append((n, line.strip()))
                elif re.search(r"\[(info|I|debug|D|trace|T)\]", line, re.I):
                    continue  # an info line that merely mentions 'error' in its text
                elif WORD_RE.search(line):
                    hits.append((n, line.strip()))  # logs without level markers
    except OSError:
        pass
    # collapse repeats of the same text
    seen, out = {}, []
    for n, line in hits:
        key = re.sub(r"^\[[^\]]*\]\s*(\[[^\]]*\]\s*)*", "", line)
        if key in seen:
            seen[key]["count"] += 1
            continue
        seen[key] = dict(line=n, text=line, count=1)
        out.append(seen[key])
    return out[:limit]
