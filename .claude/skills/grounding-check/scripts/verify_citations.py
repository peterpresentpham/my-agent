#!/usr/bin/env python3
"""Verify file:line citations and quoted snippets in Markdown analysis files.

Usage:
    verify_citations.py --root <repo root> [--slack N] [--fix] [--json] FILE.md [FILE.md ...]

Checks:
  * every `path:line` / `path:start-end` citation (outside code-block bodies)
    points to an existing file and an in-range line;
  * every snippet tied to a citation matches the real file content:
      - a fenced code block whose first line contains a citation
        (e.g. "// src/a.ts:10-14"), or
      - a fenced block / inline code after a "Trích:" (or "Quote:") line whose
        preceding line is "Nguồn:" (or "Source:") with a citation.

With --fix, two mechanical errors are corrected in place, then everything is checked again:
  * a quote found at exactly one other place in the file: the line numbers are rewritten;
  * a bare or shortened path matching exactly one file in the repo: the full path is written.
Every other error is left for a human or agent to fix. Do not use --fix on files whose
text belongs to the user (answer slots).

Exit codes: 0 = all good, 1 = problems found, 2 = usage error.
Python 3.9+, standard library only.
"""

import argparse
import json
import os
import re
import sys

CITE_RE = re.compile(
    r"(?<![\w/:.\-])"
    r"((?:\./)?(?:[\w.@+\-]+/)*[\w@+\-][\w.@+\-]*\.[A-Za-z0-9]+)"
    r":(\d+)(?:-(\d+))?"
)
FENCE_RE = re.compile(r"^\s*(```|~~~)")
SOURCE_RE = re.compile(r"\b(Nguồn|Source)\s*:", re.IGNORECASE)
QUOTE_LINE_RE = re.compile(r"\b(Trích|Quote)\s*:\s*$", re.IGNORECASE)
QUOTE_INLINE_RE = re.compile(r"\b(?:Trích|Quote)\s*:\s*`([^`]+)`", re.IGNORECASE)
ELLIPSIS_RE = re.compile(r"^(?:(?://|#|--|/\*|\*)\s*)?(?:\.\.\.|…)\s*(?:\*/)?$")


def norm(line):
    return " ".join(line.split())


class Citation:
    def __init__(self, path, start, end, md_file, md_line):
        self.path = path
        self.start = start
        self.end = end if end is not None else start
        self.md_file = md_file
        self.md_line = md_line

    def label(self):
        if self.end != self.start:
            return "%s:%d-%d" % (self.path, self.start, self.end)
        return "%s:%d" % (self.path, self.start)


def parse_citation(m, md_file, md_line):
    path = m.group(1)
    if path.startswith("./"):
        path = path[2:]
    start = int(m.group(2))
    end = int(m.group(3)) if m.group(3) else None
    return Citation(path, start, end, md_file, md_line)


def first_citation(text, md_file, md_line):
    m = CITE_RE.search(text)
    return parse_citation(m, md_file, md_line) if m else None


def scan_markdown(md_path):
    """Return (citations, snippets). snippets: list of (Citation, [lines], md_line)."""
    with open(md_path, encoding="utf-8") as fh:
        lines = fh.read().splitlines()

    citations = []
    snippets = []
    i = 0
    n = len(lines)

    def prev_nonempty(idx, k):
        """Return the k-th previous non-empty line index before idx (k=1 is nearest)."""
        j = idx - 1
        seen = 0
        while j >= 0:
            if lines[j].strip():
                seen += 1
                if seen == k:
                    return j
            j -= 1
        return None

    def source_citation_before(idx):
        """If line idx is a 'Trích:' line, return the citation on the 'Nguồn:' line before it."""
        p = prev_nonempty(idx, 1)
        if p is not None and SOURCE_RE.search(lines[p]):
            return first_citation(lines[p], md_path, p + 1)
        return None

    while i < n:
        line = lines[i]
        if FENCE_RE.match(line):
            fence = FENCE_RE.match(line).group(1)
            body_start = i + 1
            j = body_start
            while j < n and not lines[j].strip().startswith(fence):
                j += 1
            body = lines[body_start:j]
            first = body[0] if body else ""
            cite = first_citation(first, md_path, body_start + 1)
            if cite:
                citations.append(cite)
                snippets.append((cite, body[1:], body_start + 1))
            else:
                p = prev_nonempty(i, 1)
                if p is not None and QUOTE_LINE_RE.search(lines[p]):
                    cite = source_citation_before(p)
                    if cite:
                        snippets.append((cite, body, body_start))
            i = j + 1
            continue

        for m in CITE_RE.finditer(line):
            citations.append(parse_citation(m, md_path, i + 1))

        m = QUOTE_INLINE_RE.search(line)
        if m:
            cite = source_citation_before(i)
            if cite:
                snippets.append((cite, [m.group(1)], i + 1))
        i += 1

    return citations, snippets


_file_cache = {}


def load_file(root, rel):
    full = os.path.normpath(os.path.join(root, rel))
    if full not in _file_cache:
        if not os.path.isfile(full):
            _file_cache[full] = None
        else:
            with open(full, encoding="utf-8", errors="replace") as fh:
                _file_cache[full] = fh.read().splitlines()
    return _file_cache[full]


SKIP_DIRS = {".git", "node_modules", ".analysis", "dist", "build", ".next", "vendor", "__pycache__", ".venv", "venv"}
_basename_index = {}


def suggest_paths(root, rel, limit=3):
    """Repo-relative paths whose file name equals the cited one (for bare or shortened paths)."""
    if root not in _basename_index:
        index = {}
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
            for f in filenames:
                index.setdefault(f, []).append(os.path.relpath(os.path.join(dirpath, f), root))
        _basename_index[root] = index
    hits = sorted(_basename_index[root].get(os.path.basename(rel), []))
    tail = rel.replace("\\", "/")
    narrowed = [h for h in hits if h.endswith("/" + tail) or h == tail]
    return (narrowed or hits)[:limit]


def locate_snippet(content, body, start, end, slack):
    """Return "ok", ("moved", new_start, new_end) or "missing" for a quote in a file."""
    wanted = [norm(x) for x in body if norm(x) and not ELLIPSIS_RE.match(norm(x))]
    if not wanted:
        return "ok"
    normed = [norm(x) for x in content]
    span = end - start

    def matches_at(lo, hi):
        window = [w for w in normed[max(0, lo):min(len(normed), hi)] if w]
        return all(any(s in w for w in window) for s in wanted)

    if end <= len(content) and matches_at(start - 1 - slack, end + slack):
        return "ok"
    candidates = [k + 1 for k, w in enumerate(normed)
                  if w and wanted[0] in w and matches_at(k, k + span + 1 + slack)]
    if len(candidates) == 1:
        return ("moved", candidates[0], candidates[0] + span)
    return "missing"


def label_of(path, start, end):
    return "%s:%d" % (path, start) if start == end else "%s:%d-%d" % (path, start, end)


def check(md_files, root, slack):
    problems = []
    stats = {"citations": 0, "snippets": 0}

    def add(kind, cite, md_line, detail, fix=None):
        problems.append({
            "kind": kind,
            "citation": cite.label(),
            "md_file": cite.md_file,
            "md_line": md_line,
            "cite_line": cite.md_line,
            "detail": detail,
            "fix": fix,
        })

    seen = set()
    for md in md_files:
        citations, snippets = scan_markdown(md)
        for c in citations:
            key = (c.md_file, c.md_line, c.label())
            if key in seen:
                continue
            seen.add(key)
            stats["citations"] += 1
            content = load_file(root, c.path)
            if content is None:
                hint = suggest_paths(root, c.path)
                detail = "no such file: %s (relative to root)" % c.path
                fix = None
                if hint:
                    detail += "; use the full path from the repo root, e.g. %s" % ", ".join(hint)
                    if len(hint) == 1:
                        fix = label_of(hint[0], c.start, c.end)
                add("FILE_NOT_FOUND", c, c.md_line, detail, fix)
                continue
            if c.start < 1 or c.end < c.start or c.end > len(content):
                add("LINE_OUT_OF_RANGE", c, c.md_line,
                    "file has %d lines" % len(content))

        for c, body, md_line in snippets:
            content = load_file(root, c.path)
            if content is None:
                continue  # already reported above
            stats["snippets"] += 1
            r = locate_snippet(content, body, c.start, c.end, slack)
            if r == "ok":
                continue
            lo = max(0, c.start - 1 - slack)
            hi = min(len(content), c.end + slack)
            where = ("lines %d-%d" % (lo + 1, hi)) if lo < hi else "the cited lines (beyond the file)"
            shown = [x.strip() for x in body if norm(x) and not ELLIPSIS_RE.match(norm(x))][:3]
            if isinstance(r, tuple):
                new = label_of(c.path, r[1], r[2])
                add("SNIPPET_MISMATCH", c, md_line,
                    "not in %s, but found at %s" % (where, new), new)
            else:
                add("SNIPPET_MISMATCH", c, md_line,
                    "not found in %s: %s" % (where, " | ".join(shown)))
    return problems, stats


def apply_fixes(problems):
    """Rewrite citations with a known fix. Return the list of fixes applied."""
    by_file = {}
    for p in problems:
        if p.get("fix"):
            by_file.setdefault(p["md_file"], []).append(p)
    done = []
    for md, items in by_file.items():
        with open(md, encoding="utf-8") as fh:
            lines = fh.read().split("\n")
        changed = False
        for p in items:
            i = p["cite_line"] - 1
            if 0 <= i < len(lines) and p["citation"] in lines[i]:
                lines[i] = lines[i].replace(p["citation"], p["fix"], 1)
                done.append("%s:%d  %s -> %s" % (md, p["cite_line"], p["citation"], p["fix"]))
                changed = True
        if changed:
            with open(md, "w", encoding="utf-8") as fh:
                fh.write("\n".join(lines))
    return done


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", required=True, help="repo root that citation paths are relative to")
    ap.add_argument("--slack", type=int, default=3, help="allowed line drift for snippets (default 3)")
    ap.add_argument("--json", action="store_true", help="print JSON")
    ap.add_argument("--fix", action="store_true",
                    help="rewrite moved line numbers and unique full paths in place, then re-check")
    ap.add_argument("files", nargs="+")
    args = ap.parse_args(argv)

    if not os.path.isdir(args.root):
        print("root does not exist: %s" % args.root, file=sys.stderr)
        return 2
    md_files = [f for f in args.files if os.path.isfile(f)]
    for f in args.files:
        if not os.path.isfile(f):
            print("skipped (no such file): %s" % f, file=sys.stderr)
    if not md_files:
        return 2

    problems, stats = check(md_files, args.root, args.slack)
    fixed = []
    if args.fix:
        for _ in range(2):  # a path fix can reveal a moved snippet
            done = apply_fixes(problems)
            if not done:
                break
            fixed += done
            _file_cache.clear()
            problems, stats = check(md_files, args.root, args.slack)

    if args.json:
        print(json.dumps({"ok": not problems, "stats": stats, "problems": problems,
                          "fixed": fixed}, ensure_ascii=False, indent=2))
    else:
        for f in fixed:
            print("FIXED  %s" % f)
        for p in problems:
            print("%s:%d  %-18s %s  (%s)" % (p["md_file"], p["md_line"], p["kind"],
                                             p["citation"], p["detail"]))
        print("%s: %d citations, %d snippets, %d errors" % (
            "OK" if not problems else "FAIL",
            stats["citations"], stats["snippets"], len(problems)))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
