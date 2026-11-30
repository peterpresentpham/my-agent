#!/usr/bin/env python3
"""Learning store for my-agent: one Markdown file per learning.

Agent-scope learnings go to <my-agent repo>/.learnings/<agent>/ (the repo is
found from this script's real path, so it works through symlinks).
Repo-scope learnings go to <repo root>/.analysis/.learnings/<agent>/.

Commands:
  add         record a learning
  list        list learnings (filters: --status, --key)
  stats       group by Pattern-Key and flag promotion candidates
  set-status  change status of one learning (pending|in_progress|promoted|wont_fix)
  archive     move promoted / wont_fix learnings to archive/<year>/
  where       print the store directory

Python 3.9+, standard library only.
"""

import argparse
import datetime as dt
import os
import re
import secrets
import shutil
import sys

KEY_RE = re.compile(r"^[a-z][a-z0-9-]*\.[a-z0-9][a-z0-9-]*$")
TYPES = ("correction", "error", "miss", "insight", "best_practice", "knowledge_gap")
SEVERITIES = ("low", "medium", "high")
STATUSES = ("pending", "in_progress", "promoted", "wont_fix")
MAX_TEXT = 1500
MAX_EVIDENCE_LINE = 300

SECRET_PATTERNS = [
    re.compile(r"(?i)\b(bearer)\s+[A-Za-z0-9._\-]{12,}"),
    re.compile(r"\b(sk|pk|rk)-[A-Za-z0-9_\-]{16,}"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}"),
    re.compile(r"\bxox[abpr]-[A-Za-z0-9\-]{10,}"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\beyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}"),
    re.compile(r"(?i)\b(password|passwd|secret|token|api[_-]?key)\s*[:=]\s*\S+"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"\b[A-Za-z0-9+/]{48,}={0,2}\b"),
]


def my_agent_root():
    here = os.path.realpath(__file__)
    # .../<repo>/.claude/skills/self-improvement/scripts/learnings.py
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(here)))))


def store_dir(agent, scope, repo_root):
    if scope == "agent":
        return os.path.join(my_agent_root(), ".learnings", agent)
    if not repo_root:
        sys.exit("scope=repo requires --repo-root")
    return os.path.join(os.path.abspath(repo_root), ".analysis", ".learnings", agent)


def redact(text):
    for pat in SECRET_PATTERNS:
        text = pat.sub("[REDACTED]", text)
    return text


def clip(text, limit):
    text = text.strip()
    return text if len(text) <= limit else text[: limit - 1] + "…"


def one_line(text):
    return " ".join(text.split())


def read_entry(path):
    with open(path, encoding="utf-8") as fh:
        raw = fh.read()
    meta = {}
    body = raw
    if raw.startswith("---\n"):
        end = raw.find("\n---\n", 4)
        if end != -1:
            for line in raw[4:end].splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip()] = v.strip()
            body = raw[end + 5:]
    return meta, body, raw


def write_meta(path, meta, body):
    lines = ["---"] + ["%s: %s" % (k, v) for k, v in meta.items()] + ["---", ""]
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + body.lstrip("\n"))


def iter_entries(base, include_archive=False):
    if not os.path.isdir(base):
        return
    for dirpath, dirnames, filenames in os.walk(base):
        if not include_archive and "archive" in os.path.relpath(dirpath, base).split(os.sep):
            continue
        for f in sorted(filenames):
            if f.endswith(".md"):
                p = os.path.join(dirpath, f)
                meta, body, _ = read_entry(p)
                yield p, meta, body


def cmd_add(a):
    if not KEY_RE.match(a.key):
        sys.exit("Pattern-Key must look like area.symptom, e.g. locate.missed-caller")
    base = store_dir(a.agent, a.scope, a.repo_root)
    os.makedirs(base, exist_ok=True)
    now = dt.datetime.now()
    eid = "%s-%s" % (now.strftime("%Y%m%d-%H%M%S"), secrets.token_hex(2))
    path = os.path.join(base, "%s-%s.md" % (eid, a.key.replace(".", "_")))
    repo_name = os.path.basename(os.path.abspath(a.repo_root)) if a.repo_root else ""
    meta = {
        "id": eid,
        "agent": a.agent,
        "scope": a.scope,
        "pattern_key": a.key,
        "type": a.type,
        "severity": a.severity,
        "status": "pending",
        "created": now.strftime("%Y-%m-%d %H:%M"),
        "task": a.task or "",
        "repo": repo_name,
    }
    parts = ["# " + clip(one_line(redact(a.summary)), 200), ""]
    if a.detail:
        parts += ["## Chi tiết", clip(redact(a.detail), MAX_TEXT), ""]
    if a.evidence:
        parts.append("## Bằng chứng")
        for ev in a.evidence:
            parts.append("- " + clip(one_line(redact(ev)), MAX_EVIDENCE_LINE))
        parts.append("")
    if a.suggestion:
        parts += ["## Đề xuất sửa", clip(redact(a.suggestion), MAX_TEXT), ""]
    write_meta(path, meta, "\n".join(parts))
    print(path)


def cmd_list(a):
    base = store_dir(a.agent, a.scope, a.repo_root)
    rows = []
    for p, m, body in iter_entries(base, a.all):
        if a.status and m.get("status") != a.status:
            continue
        if a.key and m.get("pattern_key") != a.key:
            continue
        title = next((l[2:] for l in body.splitlines() if l.startswith("# ")), "")
        rows.append((m.get("created", ""), m.get("id", ""), m.get("status", ""),
                     m.get("pattern_key", ""), m.get("task", ""), title))
    for r in rows:
        print("%s  %s  %-11s %-32s %-20s %s" % r)
    print("(%d learning)" % len(rows))


def cmd_stats(a):
    base = store_dir(a.agent, a.scope, a.repo_root)
    cutoff = dt.datetime.now() - dt.timedelta(days=a.days)
    groups = {}
    for p, m, _ in iter_entries(base):
        if m.get("status") not in ("pending", "in_progress"):
            continue
        g = groups.setdefault(m.get("pattern_key", "?"),
                              {"n": 0, "recent": 0, "tasks": set(), "repos": set(), "high": 0, "ids": []})
        g["n"] += 1
        g["ids"].append(m.get("id", ""))
        try:
            created = dt.datetime.strptime(m.get("created", ""), "%Y-%m-%d %H:%M")
        except ValueError:
            created = dt.datetime.now()
        if created >= cutoff:
            g["recent"] += 1
            if m.get("task"):
                g["tasks"].add(m["task"])
            if m.get("repo"):
                g["repos"].add(m["repo"])
        if m.get("severity") == "high":
            g["high"] += 1
    if not groups:
        print("No pending learnings.")
        return
    print("%-34s %5s %7s %6s %6s %5s  %s" % ("pattern_key", "total", "%dd" % a.days,
                                               "task", "repo", "high", "promote"))
    for key, g in sorted(groups.items(), key=lambda kv: (-kv[1]["recent"], kv[0])):
        cand = (g["recent"] >= a.min_count and len(g["tasks"]) >= a.min_tasks) or g["high"] > 0
        print("%-34s %5d %7d %6d %6d %5d  %s" % (key, g["n"], g["recent"], len(g["tasks"]),
                                                  len(g["repos"]), g["high"], "YES" if cand else ""))


def find_entry(base, eid):
    for p, m, body in iter_entries(base, True):
        if m.get("id") == eid:
            return p, m, body
    sys.exit("learning id=%s not found in %s" % (eid, base))


def cmd_set_status(a):
    base = store_dir(a.agent, a.scope, a.repo_root)
    p, m, body = find_entry(base, a.id)
    m["status"] = a.status
    if a.ref:
        m["ref"] = a.ref
    if a.note:
        body = body.rstrip("\n") + "\n\n## Ghi chú (%s)\n%s\n" % (
            dt.date.today().isoformat(), clip(redact(a.note), MAX_TEXT))
    write_meta(p, m, body)
    print("%s -> %s" % (a.id, a.status))


def cmd_archive(a):
    base = store_dir(a.agent, a.scope, a.repo_root)
    moved = 0
    for p, m, _ in list(iter_entries(base)):
        if m.get("status") in ("promoted", "wont_fix"):
            year = (m.get("created") or dt.date.today().isoformat())[:4]
            dest = os.path.join(base, "archive", year)
            os.makedirs(dest, exist_ok=True)
            shutil.move(p, os.path.join(dest, os.path.basename(p)))
            moved += 1
    print("moved %d learning(s) to archive/" % moved)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Learning store for my-agent")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p):
        p.add_argument("--agent", required=True, help="agent name, e.g. code-analyst")
        p.add_argument("--scope", choices=("agent", "repo"), default="agent")
        p.add_argument("--repo-root", help="repo being worked on (required when scope=repo)")

    p = sub.add_parser("add")
    common(p)
    p.add_argument("--key", required=True, help="Pattern-Key, e.g. locate.missed-caller")
    p.add_argument("--type", choices=TYPES, default="miss")
    p.add_argument("--severity", choices=SEVERITIES, default="medium")
    p.add_argument("--summary", required=True, help="one sentence: what went wrong / what was learned")
    p.add_argument("--detail", help="context: what was being done, what went wrong, what was expected")
    p.add_argument("--evidence", action="append", help="short evidence (repeatable)")
    p.add_argument("--suggestion", help="suggested skill/checklist change")
    p.add_argument("--task", help="task slug, e.g. shop-123-coupon")
    p.set_defaults(fn=cmd_add)

    p = sub.add_parser("list")
    common(p)
    p.add_argument("--status", choices=STATUSES)
    p.add_argument("--key")
    p.add_argument("--all", action="store_true", help="include archived learnings")
    p.set_defaults(fn=cmd_list)

    p = sub.add_parser("stats")
    common(p)
    p.add_argument("--days", type=int, default=30)
    p.add_argument("--min-count", type=int, default=3)
    p.add_argument("--min-tasks", type=int, default=2)
    p.set_defaults(fn=cmd_stats)

    p = sub.add_parser("set-status")
    common(p)
    p.add_argument("id")
    p.add_argument("status", choices=STATUSES)
    p.add_argument("--ref", help="e.g. PR #12 or a commit")
    p.add_argument("--note")
    p.set_defaults(fn=cmd_set_status)

    p = sub.add_parser("archive")
    common(p)
    p.set_defaults(fn=cmd_archive)

    p = sub.add_parser("where")
    common(p)
    p.set_defaults(fn=lambda a: print(store_dir(a.agent, a.scope, a.repo_root)))

    a = ap.parse_args(argv)
    a.fn(a)
    return 0


if __name__ == "__main__":
    sys.exit(main())
