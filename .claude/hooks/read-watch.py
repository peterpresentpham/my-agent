#!/usr/bin/env python3
"""read-watch: watch how agents read files and tell the user about wasteful patterns.

It never blocks, rewrites or comments on a tool call, and never adds anything to
Claude's context. It only records whole-file reads and, at the end of each main
turn, shows the user a short warning (systemMessage) about new findings.

One script, three hook events (see hook_event_name in the input):
  PreToolUse (matcher Read|Bash)  record a whole-file read: Read without
                                  offset/limit, or a terminal `cat <file>`.
  PreCompact                      record a compaction (re-reading after it is fine).
  Stop                            check this session's records against the rules,
                                  warn the user about findings not yet shown,
                                  and clean up old records once a day.

Rules (per session):
  fanout  >= FANOUT_AGENTS different agents read the same file of >= FANOUT_CHARS
  reread  one agent reads the same unchanged file again, with no compaction between
  big     one read of >= BIG_CHARS
  heavy   one agent reads >= HEAVY_CHARS in total

Storage ($READ_WATCH_DIR, default $CLAUDE_CONFIG_DIR/read-watch, else ~/.claude/read-watch):
  sessions/<session_id>.jsonl   one line per read or compaction (paths and sizes only,
                                never file contents or commands)
  notified/<session_id>.json    finding keys already shown
Records older than READ_WATCH_RETAIN_DAYS are deleted; one session file stops
growing at READ_WATCH_MAX_BYTES.

Env (all optional):
  READ_WATCH_DIR            storage dir
  READ_WATCH_MIN_CHARS      ignore files smaller than this        (default 2000)
  READ_WATCH_FANOUT_AGENTS  default 3
  READ_WATCH_FANOUT_CHARS   default 10000
  READ_WATCH_BIG_CHARS      default 40000
  READ_WATCH_HEAVY_CHARS    default 150000
  READ_WATCH_RETAIN_DAYS    default 30
  READ_WATCH_MAX_BYTES      default 524288
  READ_WATCH_NOTIFY         "macos" to also show a macOS notification

Fails open: any error means no output and exit 0.
Python 3.9+, standard library only.
"""

import datetime
import json
import os
import re
import shlex
import subprocess
import sys
import time

BINARY_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".ico", ".pdf",
              ".ipynb", ".zip", ".gz", ".mp3", ".mp4", ".mov", ".wav", ".woff", ".woff2"}


def env_int(name, default):
    try:
        return int(os.environ.get(name, default))
    except ValueError:
        return default


MIN_CHARS = env_int("READ_WATCH_MIN_CHARS", 2000)
FANOUT_AGENTS = env_int("READ_WATCH_FANOUT_AGENTS", 3)
FANOUT_CHARS = env_int("READ_WATCH_FANOUT_CHARS", 10000)
BIG_CHARS = env_int("READ_WATCH_BIG_CHARS", 40000)
HEAVY_CHARS = env_int("READ_WATCH_HEAVY_CHARS", 150000)
RETAIN_DAYS = env_int("READ_WATCH_RETAIN_DAYS", 30)
MAX_BYTES = env_int("READ_WATCH_MAX_BYTES", 524288)
MAX_SHOWN = 5


# ---------- storage ----------

def base_dir():
    if os.environ.get("READ_WATCH_DIR"):
        return os.path.expanduser(os.environ["READ_WATCH_DIR"])
    cfg = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude")
    return os.path.join(cfg, "read-watch")


def safe_id(sid):
    return re.sub(r"[^A-Za-z0-9_-]", "_", sid or "unknown")[:80] or "unknown"


def session_file(root, sid):
    return os.path.join(root, "sessions", safe_id(sid) + ".jsonl")


def notified_file(root, sid):
    return os.path.join(root, "notified", safe_id(sid) + ".json")


def append(root, sid, entry):
    path = session_file(root, sid)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.exists(path) and os.path.getsize(path) >= MAX_BYTES:
        return
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")


def load_events(path):
    out = []
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                try:
                    out.append(json.loads(line))
                except ValueError:
                    pass
    except OSError:
        pass
    return out


# ---------- recording ----------

def measure(path):
    """Return (lines, chars, fingerprint) of a text file, or None."""
    if not path or not os.path.isfile(path):
        return None
    if os.path.splitext(path)[1].lower() in BINARY_EXT:
        return None
    try:
        st = os.stat(path)
        with open(path, encoding="utf-8", errors="replace") as fh:
            text = fh.read()
    except OSError:
        return None
    lines = text.count("\n") + (1 if text and not text.endswith("\n") else 0)
    return lines, len(text), "%d-%d" % (st.st_mtime_ns, st.st_size)


def resolve(path, cwd):
    path = os.path.expanduser(path)
    return os.path.normpath(path if os.path.isabs(path) else os.path.join(cwd, path))


def split_segments(cmd):
    """Split on ; && || and newlines outside quotes."""
    out, cur, q, i = [], [], None, 0
    while i < len(cmd):
        ch = cmd[i]
        if q:
            cur.append(ch)
            if ch == q:
                q = None
        elif ch in "'\"":
            q = ch
            cur.append(ch)
        elif cmd.startswith("&&", i) or cmd.startswith("||", i):
            out.append("".join(cur)); cur = []; i += 2; continue
        elif ch in ";\n":
            out.append("".join(cur)); cur = []
        else:
            cur.append(ch)
        i += 1
    out.append("".join(cur))
    return [s.strip() for s in out if s.strip()]


def reads_from_bash(cmd, cwd):
    """Files a command prints whole to the terminal with `cat` (not piped, not redirected)."""
    if "<<" in cmd:
        return []
    files = []
    for seg in split_segments(cmd):
        if "|" in seg:
            continue
        try:
            argv = shlex.split(seg, comments=True)
        except ValueError:
            return []
        if not argv:
            continue
        if argv[0] == "cd" and len(argv) >= 2:
            cwd = resolve(argv[1], cwd)
            continue
        if os.path.basename(argv[0]) != "cat":
            continue
        if any(re.match(r"^(1?>>?|&>)", t) for t in argv[1:]):
            continue
        files += [resolve(a, cwd) for a in argv[1:] if not a.startswith("-") and not re.match(r"^\d?>", a)]
    return files


def reads_from_tool(tool, inp, cwd):
    if tool == "Read":
        if {"offset", "limit"} & set(inp):
            return []
        return [resolve(inp.get("file_path", ""), cwd)] if inp.get("file_path") else []
    if tool == "Bash":
        return reads_from_bash(inp.get("command", ""), cwd)
    return []


def agent_of(data):
    return data.get("agent_id") or "main"


def on_pre_tool_use(data, root):
    inp = data.get("tool_input") or {}
    if not isinstance(inp, dict):
        return
    cwd = data.get("cwd") or os.getcwd()
    now = datetime.datetime.now().isoformat(timespec="seconds")
    for path in reads_from_tool(data.get("tool_name"), inp, cwd):
        m = measure(path)
        if not m or m[1] < MIN_CHARS:
            continue
        append(root, data.get("session_id"), {
            "ts": now, "ev": "read", "agent": agent_of(data),
            "type": data.get("agent_type") or "main", "path": path,
            "lines": m[0], "chars": m[1], "fp": m[2],
            "project": os.path.basename(cwd.rstrip("/"))})


def on_pre_compact(data, root):
    append(root, data.get("session_id"), {
        "ts": datetime.datetime.now().isoformat(timespec="seconds"), "ev": "compact",
        "agent": agent_of(data), "trigger": data.get("trigger", "")})


# ---------- analysis ----------

def short(path, project=None):
    parts = path.split(os.sep)
    if project and project in parts:
        return os.sep.join(parts[parts.index(project) + 1:]) or path
    return os.sep.join(parts[-3:])


def kchars(n):
    return "%dk" % round(n / 1000) if n >= 1000 else str(n)


def analyze(events):
    """Return a list of findings {key, rule, text, waste} for one session's events."""
    findings = []
    reads = [e for e in events if e.get("ev") == "read"]

    # fanout: many agents read the same file
    by_path = {}
    for e in reads:
        by_path.setdefault(e["path"], []).append(e)
    for path, es in by_path.items():
        agents = {e["agent"] for e in es}
        size = max(e["chars"] for e in es)
        if len(agents) >= FANOUT_AGENTS and size >= FANOUT_CHARS:
            types = sorted({e["type"] for e in es})
            total = sum(e["chars"] for e in es)
            findings.append({
                "key": "fanout|" + path, "rule": "fanout", "waste": total - size,
                "text": "%d agents (%s) each read all of %s (%s chars, %s in total). "
                        "If each needs only its part, pass that part in the prompt or split the file."
                        % (len(agents), ", ".join(types), short(path, es[0].get("project")),
                           kchars(size), kchars(total))})

    # reread: same agent, same unchanged file, no compaction between
    seen, counts = {}, {}
    for e in events:
        if e.get("ev") == "compact":
            seen = {k: v for k, v in seen.items() if k[0] != e.get("agent")}
            continue
        if e.get("ev") != "read":
            continue
        k = (e["agent"], e["path"])
        if seen.get(k) == e["fp"]:
            c = counts.setdefault(k, {"n": 0, "chars": 0, "e": e})
            c["n"] += 1
            c["chars"] += e["chars"]
        seen[k] = e["fp"]
    for (agent, path), c in counts.items():
        e = c["e"]
        who = "main conversation" if agent == "main" else "subagent %s (%s)" % (e["type"], agent[:8])
        findings.append({
            "key": "reread|%s|%s" % (agent, path), "rule": "reread", "waste": c["chars"],
            "text": "%s re-read %s %d more time(s) without it changing (%s chars wasted)."
                    % (who, short(path, e.get("project")), c["n"], kchars(c["chars"]))})

    # big: one very large read (not repeated for files already reported as fanout)
    fanned = {f["key"][len("fanout|"):] for f in findings if f["rule"] == "fanout"}
    for path, es in by_path.items():
        size = max(e["chars"] for e in es)
        if size >= BIG_CHARS and path not in fanned:
            findings.append({
                "key": "big|" + path, "rule": "big", "waste": 0,
                "text": "%s was read whole: %s chars, %d lines in one read."
                        % (short(path, es[0].get("project")), kchars(size), max(e["lines"] for e in es))})

    # heavy: one agent reads a lot in total
    totals = {}
    for e in reads:
        t = totals.setdefault(e["agent"], {"chars": 0, "files": set(), "type": e["type"]})
        t["chars"] += e["chars"]
        t["files"].add(e["path"])
    for agent, t in totals.items():
        if t["chars"] >= HEAVY_CHARS:
            who = "main conversation" if agent == "main" else "subagent %s (%s)" % (t["type"], agent[:8])
            findings.append({
                "key": "heavy|" + agent, "rule": "heavy", "waste": 0,
                "text": "%s read %s chars across %d files in whole-file reads."
                        % (who, kchars(t["chars"]), len(t["files"]))})

    order = {"fanout": 0, "reread": 1, "heavy": 2, "big": 3}
    findings.sort(key=lambda f: (order[f["rule"]], -f["waste"]))
    return findings


# ---------- notification ----------

def cleanup(root):
    stamp = os.path.join(root, ".last-cleanup")
    now = time.time()
    try:
        if os.path.exists(stamp) and now - os.path.getmtime(stamp) < 86400:
            return
        os.makedirs(root, exist_ok=True)
        with open(stamp, "w") as fh:
            fh.write(str(int(now)))
    except OSError:
        return
    limit = now - RETAIN_DAYS * 86400
    for sub in ("sessions", "notified"):
        d = os.path.join(root, sub)
        if not os.path.isdir(d):
            continue
        for name in os.listdir(d):
            p = os.path.join(d, name)
            try:
                if os.path.getmtime(p) < limit:
                    os.remove(p)
            except OSError:
                pass


def macos_notify(text):
    script = 'display notification %s with title "read-watch"' % json.dumps(text[:200])
    try:
        subprocess.run(["osascript", "-e", script], timeout=5,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except (OSError, subprocess.SubprocessError):
        pass


def on_stop(data, root):
    sid = data.get("session_id")
    cleanup(root)
    findings = analyze(load_events(session_file(root, sid)))
    if not findings:
        return None
    npath = notified_file(root, sid)
    try:
        with open(npath, encoding="utf-8") as fh:
            done = set(json.load(fh))
    except (OSError, ValueError):
        done = set()
    new = [f for f in findings if f["key"] not in done]
    if not new:
        return None
    os.makedirs(os.path.dirname(npath), exist_ok=True)
    with open(npath, "w", encoding="utf-8") as fh:
        json.dump(sorted(done | {f["key"] for f in new}), fh)
    lines = ["read-watch: %d new finding(s) in this session" % len(new)]
    lines += ["- [%s] %s" % (f["rule"], f["text"]) for f in new[:MAX_SHOWN]]
    if len(new) > MAX_SHOWN:
        lines.append("- ... and %d more: python3 scripts/read_watch_report.py" % (len(new) - MAX_SHOWN))
    msg = "\n".join(lines)
    if os.environ.get("READ_WATCH_NOTIFY", "").lower() == "macos":
        macos_notify(new[0]["text"])
    return {"systemMessage": msg}


def main():
    try:
        data = json.load(sys.stdin)
        if not isinstance(data, dict):
            return 0
        root = base_dir()
        event = data.get("hook_event_name")
        if event == "PreToolUse":
            on_pre_tool_use(data, root)
        elif event == "PreCompact":
            on_pre_compact(data, root)
        elif event == "Stop":
            out = on_stop(data, root)
            if out:
                print(json.dumps(out, ensure_ascii=False))
    except Exception:  # fail open: never disturb the session
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
