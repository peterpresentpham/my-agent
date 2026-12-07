#!/usr/bin/env python3
"""PreToolUse hook: stop dumping large files into the context.

Watches Read calls without offset/limit/allow_large, and Bash commands whose
terminal output is `cat <file>...`, `head/tail -n N <file>` or `sed -n 'a,bp' <file>`.
A read is "large" when it would print more than READ_GUARD_MAX_LINES lines or
READ_GUARD_MAX_CHARS characters.

Modes (READ_GUARD_MODE):
  log    (default) never blocks; appends what it would have blocked to the log.
  block  denies large reads with a reason telling the agent how to read in parts.

Never blocks:
  - a command containing "# full-read" (the agent's explicit escape; logged);
  - cat inside a pipe, a heredoc, or output redirected to a file;
  - subagents listed in READ_GUARD_EXEMPT (agent_type);
  - anything it cannot parse or measure (fail open).
Only ever answers "deny" or nothing: it never rewrites a call or answers "allow",
so permission prompts are never skipped.

Env:
  READ_GUARD_MODE       log | block                      (default log)
  READ_GUARD_MAX_LINES  default 300
  READ_GUARD_MAX_CHARS  default 12000
  READ_GUARD_EXEMPT     comma-separated agent_type values
                        (default analysis-reviewer,plan-reviewer,translation-reviewer)
  READ_GUARD_LOG        log file (default $CLAUDE_CONFIG_DIR/read-guard.log,
                        else ~/.claude/read-guard.log)

Python 3.9+, standard library only.
"""

import datetime
import json
import os
import re
import shlex
import sys

BINARY_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".ico", ".pdf",
              ".ipynb", ".zip", ".gz", ".mp3", ".mp4", ".mov", ".wav", ".woff", ".woff2"}
ESCAPE = "# full-read"


def env_int(name, default):
    try:
        return int(os.environ.get(name, default))
    except ValueError:
        return default


MAX_LINES = env_int("READ_GUARD_MAX_LINES", 300)
MAX_CHARS = env_int("READ_GUARD_MAX_CHARS", 12000)
MODE = os.environ.get("READ_GUARD_MODE", "log").strip().lower()
EXEMPT = {x.strip() for x in os.environ.get(
    "READ_GUARD_EXEMPT", "analysis-reviewer,plan-reviewer,translation-reviewer").split(",") if x.strip()}


def log_path():
    if os.environ.get("READ_GUARD_LOG"):
        return os.environ["READ_GUARD_LOG"]
    cfg = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude")
    return os.path.join(cfg, "read-guard.log")


def measure(path):
    """Return (lines, chars) of a text file, or None if it cannot be measured."""
    if not path or not os.path.isfile(path):
        return None
    if os.path.splitext(path)[1].lower() in BINARY_EXT:
        return None
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            text = fh.read()
    except OSError:
        return None
    return text.count("\n") + (1 if text and not text.endswith("\n") else 0), len(text)


def resolve(path, cwd):
    path = os.path.expanduser(path)
    return path if os.path.isabs(path) else os.path.join(cwd, path)


def check_read(inp, cwd):
    if {"offset", "limit"} & set(inp) or inp.get("allow_large"):
        return None
    path = resolve(inp.get("file_path", ""), cwd)
    m = measure(path)
    if not m or (m[0] <= MAX_LINES and m[1] <= MAX_CHARS):
        return None
    return {"files": [path], "lines": m[0], "chars": m[1], "how": "Read"}


def split_segments(cmd):
    """Split on ; && || and newlines (outside quotes, roughly). Returns list of strings."""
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


def stage_output(argv, cwd):
    """For one pipeline stage printing to the terminal, return (files, lines, chars) or None."""
    if not argv:
        return None
    prog, args = os.path.basename(argv[0]), argv[1:]
    if prog == "cat":
        files = [a for a in args if not a.startswith("-")]
        if not files:
            return None
        tl = tc = 0
        paths = []
        for f in files:
            p = resolve(f, cwd)
            m = measure(p)
            if m is None:
                return None
            tl += m[0]; tc += m[1]; paths.append(p)
        return paths, tl, tc
    if prog in ("head", "tail"):
        n, files, i = 10, [], 0
        while i < len(args):
            a = args[i]
            if a == "-n" and i + 1 < len(args):
                n = args[i + 1]; i += 2; continue
            if re.match(r"^-n?\d+$", a):
                n = a.lstrip("-n"); i += 1; continue
            if a.startswith("-n"):
                n = a[2:]; i += 1; continue
            if not a.startswith("-"):
                files.append(a)
            i += 1
        try:
            n = int(str(n).lstrip("+"))
        except ValueError:
            return None
        if len(files) != 1 or n <= MAX_LINES:
            return None
        p = resolve(files[0], cwd)
        m = measure(p)
        if m is None:
            return None
        lines = min(n, m[0])
        chars = int(m[1] * lines / max(m[0], 1))
        return [p], lines, chars
    if prog == "sed" and "-n" in args:
        rng = next((a for a in args if re.match(r"^\d+,\d+p$", a)), None)
        files = [a for a in args if a != "-n" and a != rng and not a.startswith("-")]
        if not rng or len(files) != 1:
            return None
        a, b = (int(x) for x in rng[:-1].split(","))
        p = resolve(files[0], cwd)
        m = measure(p)
        if m is None:
            return None
        lines = max(0, min(b, m[0]) - a + 1)
        chars = int(m[1] * lines / max(m[0], 1))
        return [p], lines, chars
    return None


def check_bash(inp, cwd):
    cmd = inp.get("command", "")
    if "<<" in cmd:
        return None
    found = None
    for seg in split_segments(cmd):
        try:
            argv = shlex.split(seg, comments=True)
        except ValueError:
            return None
        if not argv:
            continue
        if argv[0] == "cd" and len(argv) >= 2:
            cwd = resolve(argv[1], cwd)
            continue
        # only the last stage of a pipeline prints to the terminal
        stages, cur = [], []
        for tok in argv:
            if tok == "|":
                stages.append(cur); cur = []
            else:
                cur.append(tok)
        stages.append(cur)
        if "|" in seg and len(stages) == 1:
            # shlex keeps "a|b" glued; split the raw text instead
            try:
                stages = [shlex.split(s, comments=True) for s in seg.split("|")]
            except ValueError:
                return None
        last = stages[-1]
        if len(stages) > 1 or any(re.match(r"^(1?>>?|&>)", t) for t in last):
            continue
        last = [t for t in last if not re.match(r"^2>", t)]
        r = stage_output(last, cwd)
        if r and (r[1] > MAX_LINES or r[2] > MAX_CHARS):
            if not found or r[2] > found["chars"]:
                found = {"files": r[0], "lines": r[1], "chars": r[2], "how": last[0]}
    return found


def write_log(entry):
    try:
        path = log_path()
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except OSError:
        pass


def reason(hit):
    f = hit["files"][0] if len(hit["files"]) == 1 else "%d files" % len(hit["files"])
    return ("read-guard: this would print %d lines / %d chars of %s into the context "
            "(limit %d lines / %d chars). Read in parts instead: outline first "
            "(`grep -n '^#' <file>` for Markdown, `grep -nE '^(export|function|class|def) ' <file>` "
            "for code), find the place with `grep -n <pattern> <file>`, then read about 100-200 "
            "lines around it with `sed -n 'a,bp' <file>` or Read with offset/limit. "
            "If you truly need the whole file, append `%s: <reason>` to the Bash command, "
            "or use Read with allow_large."
            % (hit["lines"], hit["chars"], f, MAX_LINES, MAX_CHARS, ESCAPE))


def main():
    try:
        data = json.load(sys.stdin)
    except (ValueError, OSError):
        return 0
    tool = data.get("tool_name")
    inp = data.get("tool_input") or {}
    cwd = data.get("cwd") or os.getcwd()
    agent = data.get("agent_type") or ""
    if tool not in ("Read", "Bash") or not isinstance(inp, dict):
        return 0
    base = {"ts": datetime.datetime.now().isoformat(timespec="seconds"), "mode": MODE,
            "tool": tool, "agent_type": agent, "session": data.get("session_id", "")}
    if tool == "Bash" and ESCAPE in inp.get("command", ""):
        write_log(dict(base, action="escape", cmd=inp.get("command", "")[:160]))
        return 0
    try:
        hit = check_read(inp, cwd) if tool == "Read" else check_bash(inp, cwd)
    except Exception:  # fail open on anything unexpected
        return 0
    if not hit:
        return 0
    if agent in EXEMPT:
        write_log(dict(base, action="exempt", files=hit["files"], lines=hit["lines"], chars=hit["chars"]))
        return 0
    entry = dict(base, files=hit["files"], lines=hit["lines"], chars=hit["chars"])
    if tool == "Bash":
        entry["cmd"] = inp.get("command", "")[:160]
    if MODE != "block":
        write_log(dict(entry, action="would_block"))
        return 0
    write_log(dict(entry, action="blocked"))
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": reason(hit)}}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
