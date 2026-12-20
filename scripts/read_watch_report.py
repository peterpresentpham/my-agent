#!/usr/bin/env python3
"""Summarize read-watch records: findings per session, worst first.

Usage:
  python3 scripts/read_watch_report.py                 # last 7 days, every account
  python3 scripts/read_watch_report.py --days 30
  python3 scripts/read_watch_report.py --dir ~/.claude-personal/read-watch
  python3 scripts/read_watch_report.py --session <session_id>

Reads --dir if given, else $READ_WATCH_DIR, else the read-watch folder of
$CLAUDE_CONFIG_DIR and of every ~/.claude* folder.
Shows every finding, including ones already shown in the session.
Python 3.9+, standard library only.
"""

import argparse
import glob
import importlib.util
import os
import sys
import time

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".claude", "hooks", "read-watch.py")


def load_hook():
    sys.dont_write_bytecode = True  # no __pycache__ in .claude/hooks
    spec = importlib.util.spec_from_file_location("read_watch", HOOK)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


hook = load_hook()


def default_dirs():
    dirs = [hook.base_dir()]
    if not os.environ.get("READ_WATCH_DIR"):
        dirs += sorted(glob.glob(os.path.expanduser("~/.claude*/read-watch")))
    return list({os.path.realpath(d): d for d in reversed(dirs)}.values())[::-1]


def repeated_chars(findings):
    """Chars read more than once. A fanout already counts the re-reads of its file."""
    fanned = {f["key"].split("|", 1)[1] for f in findings if f["rule"] == "fanout"}
    return sum(f["waste"] for f in findings
               if not (f["rule"] == "reread" and f["key"].split("|", 2)[2] in fanned))


def load_session(store, path):
    """One row of the report, or None when the session has no whole-file reads."""
    events = hook.load_events(path)
    reads = [e for e in events if e.get("ev") == "read"]
    if not reads:
        return None
    findings = hook.analyze(events)
    return {
        "sid": os.path.basename(path)[:-len(".jsonl")],
        "account": os.path.basename(os.path.dirname(store.rstrip("/"))) or store,
        "project": reads[0].get("project", "?"), "first": reads[0]["ts"], "last": reads[-1]["ts"],
        "reads": len(reads), "agents": len({e["agent"] for e in reads}),
        "chars": sum(e["chars"] for e in reads),
        "findings": findings, "repeated": repeated_chars(findings)}


def load_rows(dirs, days, session=None):
    since = time.time() - days * 86400
    rows = []
    for store in dirs:
        for path in glob.glob(os.path.join(glob.escape(store), "sessions", "*.jsonl")):
            if session:
                wanted = os.path.basename(path) == session + ".jsonl"
            else:
                wanted = os.path.getmtime(path) >= since
            row = load_session(store, path) if wanted else None
            if row:
                rows.append(row)
    return sorted(rows, key=lambda r: (-r["repeated"], -r["chars"]))


def print_report(rows, show_quiet):
    print("read-watch report: %d sessions, %d whole-file reads, %s chars read whole, "
          "%d findings, ~%s chars of repeated reads"
          % (len(rows), sum(r["reads"] for r in rows), hook.kchars(sum(r["chars"] for r in rows)),
             sum(len(r["findings"]) for r in rows), hook.kchars(sum(r["repeated"] for r in rows))))
    quiet = 0
    for r in rows:
        if not r["findings"] and not show_quiet:
            quiet += 1
            continue
        same_day = r["first"][:10] == r["last"][:10]
        print("\n%s  [%s] project=%s  %s .. %s  reads=%d agents=%d chars=%s"
              % (r["sid"], r["account"], r["project"], r["first"], r["last"][11:] if same_day else r["last"],
                 r["reads"], r["agents"], hook.kchars(r["chars"])))
        for f in r["findings"]:
            print("  - [%s] %s" % (f["rule"], f["text"]))
    if quiet:
        print("\n%d session(s) with no findings not listed." % quiet)


def main():
    ap = argparse.ArgumentParser(description="Summarize read-watch findings.")
    ap.add_argument("--days", type=int, default=7, help="only sessions active in the last N days (default 7)")
    ap.add_argument("--dir", action="append", help="read-watch dir; repeatable (default: every account)")
    ap.add_argument("--session", help="only this session id, whatever its age")
    args = ap.parse_args()

    dirs = [os.path.expanduser(d) for d in args.dir] if args.dir else default_dirs()
    rows = load_rows(dirs, args.days, args.session)
    if rows:
        print_report(rows, show_quiet=bool(args.session))
    else:
        print("No read-watch records found in: " + ", ".join(dirs))
    return 0


if __name__ == "__main__":
    sys.exit(main())
