"""Summarise a Papyrus log: errors and warnings grouped by script, with counts and first/last time."""
import re

LINE_RE = re.compile(r"^\[(\d\d/\d\d/\d{4} - \d\d:\d\d:\d\d[AP]M)\]\s?(.*)$")
STACK_FRAME_RE = re.compile(r"^\t\[(.*?)\]\.(\w+)\.(\w+)\(\)(?: - \"([^\"]+)\" Line (\d+|\?))?")

# Order matters: the first pattern that matches classifies the line.
KINDS = [
    ("missing-script", re.compile(r'Cannot open store for class "(\w+)"', re.I)),
    ("missing-script", re.compile(r"script (\w+) cannot be bound .* does not exist or is not currently loaded", re.I)),
    ("stale-property", re.compile(r"Property (\w+) on script (\w+) .* no longer contains that property", re.I)),
    ("bad-property", re.compile(r"Property (\w+) on script (\w+) .* cannot be (?:bound|initialized)", re.I)),
    ("bind", re.compile(r"Unable to bind script (\w+)", re.I)),
    ("none", re.compile(r"on a None object", re.I)),
    ("stack-dump", re.compile(r"Suspended stack count is over our warning threshold|Dumping stack", re.I)),
    ("error", re.compile(r"^error:", re.I)),
    ("warning", re.compile(r"^warning:", re.I)),
]
SEVERE = {"none", "error", "stack-dump", "bind"}
FORMID_RE = re.compile(r"\(([0-9A-F]{8})\)")


def _script_of(kind, m, msg, stack):
    if kind in ("missing-script", "bind"):
        return m.group(1)
    if kind in ("stale-property", "bad-property"):
        return m.group(2)
    if stack:
        return stack[0][1]
    s = re.search(r"script (\w+)", msg, re.I)
    return s.group(1) if s else None


def parse(text):
    """Return (events, sessions). Each event: kind, script, msg, time, stack[(owner, script, func, file, line)]."""
    events, sessions = [], []
    cur = None
    for raw in text.splitlines():
        m = LINE_RE.match(raw)
        if not m:
            # Stack lines follow an error: '\t[alias X on quest Y (FE012800)].Script.Func() - "Script.psc" Line 12'
            f = STACK_FRAME_RE.match(raw)
            if f and cur is not None:
                cur["stack"].append(f.groups())
                if cur["script"] is None:
                    cur["script"] = f.group(2)
            continue
        when, msg = m.groups()
        if msg.startswith("Papyrus log opened"):
            sessions.append(dict(opened=when, loads=0))
        elif msg.startswith("VM is freezing") and sessions:
            sessions[-1]["loads"] += 1
        cur = None
        if msg.lower().startswith("stack:"):
            continue
        for kind, rx in KINDS:
            k = rx.search(msg)
            if k:
                cur = dict(kind=kind, time=when, msg=msg, stack=[], script=None, match=k)
                events.append(cur)
                break
    for e in events:
        e["script"] = e["script"] or _script_of(e["kind"], e.pop("match"), e["msg"], e["stack"])
        e.pop("match", None)
    return events, sessions


def _normalise(msg):
    """Message text with FormIDs and numbers blanked, so repeats of one problem group together."""
    msg = FORMID_RE.sub("(#)", msg)
    return re.sub(r"\b\d+(\.\d+)?\b", "#", msg)


def group(events):
    groups = {}
    for e in events:
        key = (e["kind"], e["script"] or "?", _normalise(e["msg"]))
        g = groups.get(key)
        if not g:
            g = groups[key] = dict(kind=e["kind"], script=e["script"], msg=e["msg"], count=0,
                                   first=e["time"], last=e["time"], stack=e["stack"][:4],
                                   formids=[])
        g["count"] += 1
        g["last"] = e["time"]
        for fid in FORMID_RE.findall(e["msg"] + " ".join(fr[0] for fr in e["stack"])):
            if fid not in g["formids"]:
                g["formids"].append(fid)
    return sorted(groups.values(), key=lambda g: (g["kind"] not in SEVERE, -g["count"]))
