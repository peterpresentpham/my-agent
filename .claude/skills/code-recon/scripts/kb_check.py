#!/usr/bin/env python3
"""Check whether code-analyst flow cards (.analysis/kb/flows/*.md) still match the code.

Usage:
    kb_check.py --root <repo root> [--kb <kb dir>] [--fix] [--touch] [--json] [CARD.md ...]

For each card (default: every card in <kb>/flows/) it reports one status:
  fresh    none of the card's files changed since `verified_at`; every quote matches.
           Trust the card without re-reading.
  changed  some files changed, but every quote is still found (maybe on other lines).
           Read only `git diff <verified_at> -- <changed files>` and decide whether the
           flow changed. If not, run again with --fix --touch.
  stale    some quotes are no longer found. Re-read only the listed steps (and what
           follows them in the flow), plus the diff.
  broken   a cited file is gone, or `verified_at` is not a known commit. Re-trace the flow,
           using the card only as a starting point.

Options:
  --fix    rewrite citations whose quote moved to other lines (unique match only).
  --touch  set `verified_at` to the current HEAD and `updated` to today, only for cards
           that end up fresh or changed with no failing quote. Use it after you have
           checked the diff (changed) or written a new card.

A card cites code like the evidence ledger: a "Nguồn:" line with `path:line[-line]`,
followed by a "Trích:" line with an inline quote or a fenced block.

Exit codes: 0 = every card fresh, 1 = some card needs attention, 2 = usage error.
Python 3.9+, standard library only.
"""

import argparse
import datetime
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "grounding-check", "scripts"))
try:
    import verify_citations as vc  # noqa: E402
except ImportError:
    print("cannot find grounding-check/scripts/verify_citations.py next to this skill",
          file=sys.stderr)
    sys.exit(2)

SLACK = 3


def git(root, *args):
    p = subprocess.run(["git", "-C", root] + list(args), capture_output=True, text=True)
    return p.returncode, p.stdout.strip()


def read_frontmatter(lines):
    """Return (dict, end_index) for a simple YAML frontmatter; lists as inline or '- x'."""
    if not lines or lines[0].strip() != "---":
        return {}, 0
    meta, key, i = {}, None, 1
    while i < len(lines) and lines[i].strip() != "---":
        line = lines[i]
        m = re.match(r"^([A-Za-z_]+):\s*(.*)$", line)
        if m:
            key, val = m.group(1), m.group(2).strip()
            if val.startswith("[") and val.endswith("]"):
                meta[key] = [x.strip().strip("'\"") for x in val[1:-1].split(",") if x.strip()]
            elif val == "":
                meta[key] = []
            else:
                meta[key] = val.split("#")[0].strip().strip("'\"")
        elif key and re.match(r"^\s*-\s+", line) and isinstance(meta.get(key), list):
            meta[key].append(re.sub(r"^\s*-\s+", "", line).split("#")[0].strip().strip("'\""))
        i += 1
    return meta, i


def find_snippet(content, body, start, end):
    """Return 'ok', ('moved', new_start, new_end) or 'missing'."""
    wanted = [vc.norm(x) for x in body if vc.norm(x) and not vc.ELLIPSIS_RE.match(vc.norm(x))]
    if not wanted:
        return "ok"
    normed = [vc.norm(x) for x in content]
    span = end - start

    def matches_at(lo, hi):
        window = [w for w in normed[max(0, lo):min(len(normed), hi)] if w]
        return all(any(s in w for w in window) for s in wanted)

    if end <= len(content) and matches_at(start - 1 - SLACK, end + SLACK):
        return "ok"
    candidates = []
    for k, w in enumerate(normed):
        if w and wanted[0] in w and matches_at(k, k + span + 1 + SLACK):
            candidates.append(k + 1)
    if len(candidates) == 1:
        return ("moved", candidates[0], candidates[0] + span)
    return "missing"


def check_card(path, root, head):
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    lines = text.splitlines()
    meta, _ = read_frontmatter(lines)
    res = {"card": path, "flow": meta.get("flow", ""), "verified_at": meta.get("verified_at", ""),
           "status": "fresh", "changed_files": [], "missing_files": [], "stale_quotes": [],
           "moved_quotes": [], "problems": []}

    files = meta.get("files") or []
    if isinstance(files, str):
        files = [files]
    _, snippets = vc.scan_markdown(path)
    cited = sorted({c.path for c, _, _ in snippets})
    all_files = sorted(set(files) | set(cited))

    for f in all_files:
        if not os.path.isfile(os.path.join(root, f)):
            res["missing_files"].append(f)

    ver = res["verified_at"]
    rc, _ = git(root, "cat-file", "-e", ver + "^{commit}") if ver else (1, "")
    if rc != 0:
        res["problems"].append("verified_at is not a known commit: %r" % ver)
    else:
        existing = [f for f in all_files if f not in res["missing_files"]]
        if existing:
            _, out = git(root, "diff", "--name-only", ver, "--", *existing)
            res["changed_files"] = [x for x in out.splitlines() if x]

    for c, body, md_line in snippets:
        content = vc.load_file(root, c.path)
        if content is None:
            continue
        r = find_snippet(content, body, c.start, c.end)
        if r == "missing":
            res["stale_quotes"].append({"md_line": md_line, "citation": c.label(),
                                        "quote": " | ".join(x.strip() for x in body[:2])})
        elif isinstance(r, tuple):
            new = "%s:%d" % (c.path, r[1]) if r[1] == r[2] else "%s:%d-%d" % (c.path, r[1], r[2])
            res["moved_quotes"].append({"md_line": md_line, "citation": c.label(), "new": new,
                                        "source_line": c.md_line})

    if res["missing_files"] or res["problems"]:
        res["status"] = "broken"
    elif res["stale_quotes"]:
        res["status"] = "stale"
    elif res["changed_files"] or res["moved_quotes"]:
        res["status"] = "changed"
    return res, text


def apply_fix(path, text, res):
    lines = text.split("\n")
    for m in res["moved_quotes"]:
        i = m["source_line"] - 1
        if 0 <= i < len(lines) and m["citation"] in lines[i]:
            lines[i] = lines[i].replace(m["citation"], m["new"], 1)
    return "\n".join(lines)


def apply_touch(text, head):
    today = datetime.date.today().isoformat()
    lines = text.split("\n")
    meta, end = read_frontmatter(lines)
    if not end:
        return text
    seen = set()
    for i in range(1, end):
        if re.match(r"^verified_at:", lines[i]):
            lines[i] = "verified_at: %s" % head
            seen.add("v")
        elif re.match(r"^updated:", lines[i]):
            lines[i] = "updated: %s" % today
            seen.add("u")
    if "v" not in seen:
        lines.insert(end, "verified_at: %s" % head)
        end += 1
    if "u" not in seen:
        lines.insert(end, "updated: %s" % today)
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", required=True, help="repo root")
    ap.add_argument("--kb", help="kb dir (default <root>/.analysis/kb)")
    ap.add_argument("--fix", action="store_true", help="rewrite moved citations")
    ap.add_argument("--touch", action="store_true", help="mark fresh/changed cards verified at HEAD")
    ap.add_argument("--json", action="store_true", help="print JSON")
    ap.add_argument("cards", nargs="*")
    args = ap.parse_args(argv)

    root = os.path.abspath(args.root)
    if not os.path.isdir(root):
        print("root does not exist: %s" % root, file=sys.stderr)
        return 2
    rc, head = git(root, "rev-parse", "--short", "HEAD")
    if rc != 0:
        print("not a git repository: %s" % root, file=sys.stderr)
        return 2
    kb = args.kb or os.path.join(root, ".analysis", "kb")
    cards = args.cards
    if not cards:
        fdir = os.path.join(kb, "flows")
        if not os.path.isdir(fdir):
            print("no flow cards: %s does not exist" % fdir)
            return 0
        cards = sorted(os.path.join(fdir, f) for f in os.listdir(fdir) if f.endswith(".md"))
    missing = [c for c in cards if not os.path.isfile(c)]
    for c in missing:
        print("skipped (no such file): %s" % c, file=sys.stderr)
    cards = [c for c in cards if os.path.isfile(c)]
    if not cards:
        return 2 if missing else 0

    results = []
    for card in cards:
        res, text = check_card(card, root, head)
        new = text
        if args.fix and res["moved_quotes"]:
            new = apply_fix(card, new, res)
            res["fixed"] = len(res["moved_quotes"])
        if args.touch and res["status"] in ("fresh", "changed") and (args.fix or not res["moved_quotes"]):
            new = apply_touch(new, head)
            res["touched"] = head
        if new != text:
            with open(card, "w", encoding="utf-8") as fh:
                fh.write(new)
            vc._file_cache.clear()
        results.append(res)

    if args.json:
        print(json.dumps({"head": head, "cards": results}, ensure_ascii=False, indent=2))
    else:
        for r in results:
            print("%-8s %s  (%s, verified_at %s)" % (r["status"].upper(), r["card"], r["flow"],
                                                     r["verified_at"] or "?"))
            for p in r["problems"]:
                print("  problem: %s" % p)
            for f in r["missing_files"]:
                print("  missing file: %s" % f)
            if r["changed_files"]:
                print("  changed since verified_at: %s" % ", ".join(r["changed_files"]))
                print("  read: git diff %s -- %s" % (r["verified_at"], " ".join(r["changed_files"])))
            for q in r["stale_quotes"]:
                print("  stale quote (card line %d): %s  %s" % (q["md_line"], q["citation"], q["quote"]))
            for q in r["moved_quotes"]:
                print("  moved: %s -> %s%s" % (q["citation"], q["new"],
                                               " (fixed)" if r.get("fixed") else ""))
            if r.get("touched"):
                print("  verified_at set to %s" % r["touched"])
        counts = {}
        for r in results:
            counts[r["status"]] = counts.get(r["status"], 0) + 1
        print("HEAD %s: %s" % (head, ", ".join("%d %s" % (v, k) for k, v in sorted(counts.items()))))
    final = all(r["status"] == "fresh" or r.get("touched") for r in results)
    return 0 if final else 1


if __name__ == "__main__":
    sys.exit(main())
