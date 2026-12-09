#!/usr/bin/env python3
"""Summarize read-watch records: findings per session, worst first.

Usage:
  python3 scripts/read_watch_report.py                 # last 7 days, both accounts
  python3 scripts/read_watch_report.py --days 30
  python3 scripts/read_watch_report.py --dir ~/.claude-personal/read-watch
  python3 scripts/read_watch_report.py --session <session_id>

Shows every finding, including ones already shown in the session.
Python 3.9+, standard library only.
"""

import argparse
import datetime
import importlib.util
import os
import sys

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".claude", "hooks", "read-watch.py")
DEFAULT_DIRS = ["~/.claude-personal/read-watch", "~/.claude/read-watch"]


def load_hook():
    spec = importlib.util.spec_from_file_location("read_watch", HOOK)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    ap = argparse.ArgumentParser(description="Summarize read-watch findings.")
    ap.add_argument("--days", type=int, default=7, help="only sessions active in the last N days (default 7)")
    ap.add_argument("--dir", action="append", help="read-watch dir; repeatable (default: both accounts)")
    ap.add_argument("--session", help="only this session id")
    args = ap.parse_args()

    hook = load_hook()
    dirs = [os.path.expanduser(d) for d in (args.dir or DEFAULT_DIRS)]
    since = datetime.datetime.now().timestamp() - args.days * 86400
    rows = []
    for d in dirs:
        sdir = os.path.join(d, "sessions")
        if not os.path.isdir(sdir):
            continue
        for name in os.listdir(sdir):
            if not name.endswith(".jsonl"):
                continue
            sid = name[:-len(".jsonl")]
            path = os.path.join(sdir, name)
            if args.session and sid != args.session:
                continue
            if not args.session and os.path.getmtime(path) < since:
                continue
            events = hook.load_events(path)
            reads = [e for e in events if e.get("ev") == "read"]
            if not reads:
                continue
            rows.append({
                "dir": d, "sid": sid, "events": events, "findings": hook.analyze(events),
                "project": reads[0].get("project", "?"), "first": reads[0]["ts"], "last": reads[-1]["ts"],
                "chars": sum(e["chars"] for e in reads), "reads": len(reads),
                "agents": len({e["agent"] for e in reads})})

    if not rows:
        print("No read-watch records found in: " + ", ".join(dirs))
        return 0

    total_chars = sum(r["chars"] for r in rows)
    total_waste = sum(f["waste"] for r in rows for f in r["findings"])
    n_find = sum(len(r["findings"]) for r in rows)
    print("read-watch report: %d sessions, %d whole-file reads, %s chars read whole, "
          "%d findings, ~%s chars of repeated reads"
          % (len(rows), sum(r["reads"] for r in rows), hook.kchars(total_chars), n_find, hook.kchars(total_waste)))

    rows.sort(key=lambda r: (-sum(f["waste"] for f in r["findings"]), -r["chars"]))
    for r in rows:
        if not r["findings"] and not args.session:
            continue
        account = os.path.basename(os.path.dirname(r["dir"].rstrip("/"))) or r["dir"]
        print("\n%s  [%s] project=%s  %s .. %s  reads=%d agents=%d chars=%s"
              % (r["sid"], account, r["project"], r["first"], r["last"][11:], r["reads"],
                 r["agents"], hook.kchars(r["chars"])))
        for f in r["findings"]:
            print("  - [%s] %s" % (f["rule"], f["text"]))
    quiet = sum(1 for r in rows if not r["findings"])
    if quiet and not args.session:
        print("\n%d session(s) with no findings not listed." % quiet)
    return 0


if __name__ == "__main__":
    sys.exit(main())
