"""Read-only summaries of the game's logs.

  logs recent                       which logs the last game session wrote, and recent crash logs
  logs crash [FILE|N] [--no-esp]    a Crash Logger log: exception, mod DLLs on the stack, forms, plugins
  logs papyrus [-n N] [--all]       Papyrus.N.log errors and warnings grouped by script
  logs skse [--warn] [--all]        skse64.log load result and errors in plugin logs from the last session

Add --json to any command for machine-readable output.
"""
import argparse
import glob
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # works under python -I too
import crashlog  # noqa: E402
import logpaths  # noqa: E402
import papyrus  # noqa: E402
import skselog  # noqa: E402


def stamp(t):
    return time.strftime("%Y-%m-%d %H:%M", time.localtime(t))


def emit(args, data, lines):
    if args.json:
        print(json.dumps(data, indent=2, ensure_ascii=False, default=str))
    else:
        print("\n".join(lines))


def crash_files():
    files = []
    for d in logpaths.SKSE_DIRS:
        for pat in logpaths.CRASH_GLOBS:
            files += glob.glob(os.path.join(d, pat))
    return sorted(files, key=os.path.getmtime, reverse=True)


def session_start():
    """About when the last game session started, minus a margin for plugins that log before Papyrus starts.

    skse64.log carries no timestamps, so this uses the 'Papyrus log opened' line of Papyrus.0.log when that log
    belongs to the same launch, else the creation time of skse64.log.
    """
    try:
        skse_mtime = os.path.getmtime(logpaths.SKSE_LOADER_LOG)
    except OSError:
        return None
    pap = os.path.join(logpaths.PAPYRUS_DIR, "Papyrus.0.log")
    try:
        with open(pap, encoding="utf-8", errors="replace") as f:
            m = papyrus.LINE_RE.match(f.readline())
        opened = time.mktime(time.strptime(m.group(1), "%m/%d/%Y - %I:%M:%S%p")) if m else None
        if opened and opened <= skse_mtime + 60 and os.path.getmtime(pap) >= skse_mtime - 6 * 3600:
            return opened - 120
    except (OSError, ValueError):
        pass
    st = os.stat(logpaths.SKSE_LOADER_LOG)
    return getattr(st, "st_birthtime", st.st_ctime) - 120


# ---- recent --------------------------------------------------------------

def cmd_recent(args):
    since = session_start()
    logs = skselog.plugin_logs(since)
    pap = sorted(glob.glob(os.path.join(logpaths.PAPYRUS_DIR, "Papyrus.*.log")), key=os.path.getmtime, reverse=True)
    user = [p for p in glob.glob(os.path.join(logpaths.PAPYRUS_USER_DIR, "*.log"))
            if since is None or os.path.getmtime(p) >= since]
    crashes = crash_files()[:args.crashes]
    data = dict(session_start=since and stamp(since), skse_logs=[l["path"] for l in logs],
                papyrus=pap[:1], papyrus_user=user, crashes=crashes)
    out = [f"last game session started about {stamp(since) if since else '?'}"]
    if crashes:
        last = os.path.getmtime(crashes[0])
        tag = "  <- this session" if since and last >= since else ""
        out.append(f"\ncrash logs (newest first):")
        out += [f"  {stamp(os.path.getmtime(c))}  {c}{tag if i == 0 else ''}" for i, c in enumerate(crashes)]
    else:
        out.append("\nno crash logs")
    if pap:
        out.append(f"\npapyrus: {pap[0]} (written {stamp(os.path.getmtime(pap[0]))})")
    if user:
        out.append(f"papyrus user logs this session: {', '.join(os.path.basename(u) for u in user)}")
    for d in logpaths.SKSE_DIRS:
        mine = [l for l in logs if l["dir"] == d]
        out.append(f"\n{len(mine)} SKSE logs written this session in {d}")
    emit(args, data, out)


# ---- crash ---------------------------------------------------------------

def pick_crash(which):
    if which and os.path.isfile(which):
        return which
    files = crash_files()
    if not files:
        sys.exit("no crash logs found in " + " or ".join(logpaths.SKSE_DIRS))
    n = int(which) if which and which.isdigit() else 0
    if n >= len(files):
        sys.exit(f"only {len(files)} crash log(s)")
    return files[n]


def cmd_crash(args):
    path = pick_crash(args.file)
    with open(path, encoding="utf-8", errors="replace") as f:
        c = crashlog.parse(f.read())
    info = c["info"]
    providers, ix, forms, drift = {}, None, [], []
    try:
        import modmap
        providers = modmap.dll_providers()
        if not args.no_esp and (c["forms"] or c["plugins"]):
            ix = modmap.open_index()
            drift = modmap.load_order_drift(ix, c["plugins"]) if c["plugins"] else []
    except Exception as e:  # the log summary is still useful without MO2
        print(f"(MO2 lookup unavailable: {e})", file=sys.stderr)
    for s in c["suspects"]:
        s["mod"] = providers.get(s["module"].lower())
        s["version"] = c["skse_versions"].get(s["module"].lower())
    for fm in c["forms"]:
        fm["esp"] = modmap.describe_form(ix, fm["formid"]) if ix else None
        forms.append(fm)

    data = dict(file=path, **c, load_order_drift=drift)
    if args.json:
        return emit(args, data, [])

    out = [f"{os.path.basename(path)}  ({info['time']}, uptime {info['uptime']}, {info['logger']})",
           f"{info['exception']} in {info['crash_module']}+{info['crash_offset']}"
           + (f"  (Address Library ID {info['crash_id']})" if info["crash_id"] else "")
           + (f"  `{info['instruction']}`" if info["instruction"] else "")]
    if info["access"]:
        out.append(f"  {info['access']}" + ("  -> null/invalid pointer" if info["null_pointer"] else ""))
    if not c["plugins"]:
        out.append("  no plugins loaded yet: crashed at startup or in the main menu")

    out.append("\nreading:")
    out += [f"  - {r}" for r in c["reading"]]
    out.append("\nmod DLLs on the call stack (P = probable frames, S = stack-scan, weaker):")
    if not c["suspects"]:
        out.append("  none: only game, SKSE and system modules")
    for s in c["suspects"][:args.top]:
        where = f"[{s['mod']}]" if s.get("mod") else "[mod not found in MO2]"
        ver = f" v{s['version']}" if s.get("version") else ""
        g = "  (graphics hook, present in most crashes)" if s["graphics"] else ""
        out.append(f"  #{s['first']:<3} {s['module']}{ver}  P{s['probable']} S{s['scan']}  {where}{g}")
        for sym in s["symbols"][:2]:
            out.append(f"         {sym}")
    if len(c["suspects"]) > args.top:
        out.append(f"  ... {len(c['suspects']) - args.top} more (--top)")

    out.append("\nprobable call stack:")
    for f in [f for f in c["frames"] if f["kind"] == "P"][:args.frames]:
        extra = f" ID {f['id']}" if f["id"] else ""
        sym = f"  {f['symbol']}" if f["symbol"] else ""
        out.append(f"  [{f['n']:>2}] {f['module']}+{f['offset']}{extra}  ({f['mtype']}){sym}")

    if forms:
        out.append("\nforms in registers / on the stack:")
        for fm in forms:
            desc = " ".join(x for x in [fm["type"], f'"{fm["name"]}"' if fm["name"] else None,
                                        fm["editorid"]] if x)
            chain = " -> ".join([fm["file"]] + fm["modified_by"]) if fm["file"] else ""
            out.append(f"  {fm['formid']}  {desc}  [{fm['where']}]{'  (nested)' if fm['nested'] else ''}")
            if chain:
                out.append(f"      files: {chain}")
            e = fm.get("esp")
            if e and not e.get("error"):
                out.append(f"      now: {e['record']} {e['type']} {e['editorid'] or ''}  winner {e['winner']}"
                           f" [{e['winner_mod']}]  touched by {len(e['plugins'])}")
            elif e:
                out.append(f"      now: {e['error']}")
    if c["paths"]:
        out.append("\nfile paths mentioned:")
        out += [f"  {p}" for p in c["paths"][:15]]
    if drift:
        out.append(f"\nload order changed since the crash ({len(drift)} plugins moved): FormIDs above may "
                   f"point at different records now, e.g. {drift[0]['plugin']} {drift[0]['crash']} -> {drift[0]['now']}")
    emit(args, data, out)


# ---- papyrus -------------------------------------------------------------

def cmd_papyrus(args):
    path = args.file or os.path.join(logpaths.PAPYRUS_DIR, f"Papyrus.{args.n}.log")
    with open(path, encoding="utf-8", errors="replace") as f:
        events, sessions = papyrus.parse(f.read())
    groups = papyrus.group(events)
    if args.script:
        groups = [g for g in groups if g["script"] and args.script.lower() in g["script"].lower()]
    if not args.all:
        groups = [g for g in groups if g["kind"] not in ("stale-property",)]
    if not args.no_esp:
        try:
            import modmap
            ix = modmap.open_index()
            for g in groups:
                g["plugins"] = list(dict.fromkeys(
                    p for p in (modmap.owner_plugin(ix, fid) for fid in g["formids"] if fid != "00000014") if p))
        except Exception as e:
            print(f"(esp lookup unavailable: {e})", file=sys.stderr)
    data = dict(file=path, sessions=sessions, groups=groups[:args.top] if not args.json else groups)
    by_kind = {}
    for g in groups:
        by_kind[g["kind"]] = by_kind.get(g["kind"], 0) + g["count"]
    out = [f"{path}  (opened {sessions[0]['opened'] if sessions else '?'}, "
           f"{sessions[0]['loads'] if sessions else 0} save loads)",
           "  " + ", ".join(f"{k} {v}" for k, v in sorted(by_kind.items(), key=lambda x: -x[1]))]
    if not args.all:
        out.append("  (stale-property warnings hidden: normal after a mod update on an old save; --all shows them)")
    for g in groups[:args.top]:
        when = g["first"][-10:] if g["first"] == g["last"] else f"{g['first'][-10:]}..{g['last'][-10:]}"
        out.append(f"\n{g['count']:>4}x {g['kind']:<15} {g['script'] or '?'}  ({when})")
        out.append(f"       {g['msg'][:220]}")
        if g.get("plugins"):
            out.append(f"       plugins (by FormID, current load order): {', '.join(g['plugins'])}")
        for owner, script, func, src, line in g["stack"][:3]:
            out.append(f"       at {script}.{func}() {src or ''}{':' + line if line else ''}  on {owner}")
    if len(groups) > args.top:
        out.append(f"\n... {len(groups) - args.top} more groups (--top N)")
    emit(args, data, out)


# ---- skse ----------------------------------------------------------------

def cmd_skse(args):
    ld = skselog.loader()
    since = None if args.all else session_start()
    logs = skselog.plugin_logs(since)
    found = []
    for l in logs:
        probs = skselog.problems(l["path"], warnings=args.warn, benign=args.benign)
        if probs:
            found.append(dict(log=l["path"], name=l["name"], problems=probs))
    data = dict(loader=ld, plugin_logs=len(logs), problems=found)
    out = [f"skse64.log: SKSE {ld['version']}, {len(ld['checked'])} DLLs checked, {len(ld['loaded'])} loaded "
           f"(written {stamp(ld['mtime'])})"]
    for who, note in ld["notes"]:
        out.append(f"  {who + ': ' if who else ''}{note}")
    out.append(f"\n{len(found)} of {len(logs)} plugin logs {'from this session ' if since else ''}"
               f"have {'errors or warnings' if args.warn else 'errors'}:")
    for f in found:
        out.append(f"\n  {f['name']}  ({os.path.basename(os.path.dirname(os.path.dirname(f['log'])))})")
        for p in f["problems"][:args.lines]:
            rep = f"  (x{p['count']})" if p["count"] > 1 else ""
            out.append(f"    {p['line']:>5}: {p['text'][:200]}{rep}")
    emit(args, data, out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def add(name, fn, **kw):
        sp = sub.add_parser(name, **kw)
        sp.add_argument("--json", action="store_true")
        sp.set_defaults(fn=fn)
        return sp

    sp = add("recent", cmd_recent, help="logs written by the last game session")
    sp.add_argument("--crashes", type=int, default=5)
    sp = add("crash", cmd_crash, help="summarise a crash log")
    sp.add_argument("file", nargs="?", help="crash log path, or N for the Nth newest (0 = newest, default)")
    sp.add_argument("--no-esp", action="store_true", help="skip the esp index lookups")
    sp.add_argument("--top", type=int, default=10)
    sp.add_argument("--frames", type=int, default=25)
    sp = add("papyrus", cmd_papyrus, help="group Papyrus errors by script")
    sp.add_argument("-n", type=int, default=0, help="Papyrus.N.log (0 = latest session)")
    sp.add_argument("--file")
    sp.add_argument("--script", help="only scripts whose name contains this")
    sp.add_argument("--all", action="store_true", help="include stale-property warnings")
    sp.add_argument("--no-esp", action="store_true", help="skip naming the plugins behind FormIDs")
    sp.add_argument("--top", type=int, default=25)
    sp = add("skse", cmd_skse, help="SKSE loader result and plugin log errors")
    sp.add_argument("--warn", action="store_true", help="include warnings")
    sp.add_argument("--all", action="store_true", help="all plugin logs, not only the last session's")
    sp.add_argument("--benign", action="store_true", help="also show known-harmless errors (missing optional partners)")
    sp.add_argument("--lines", type=int, default=5)
    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
