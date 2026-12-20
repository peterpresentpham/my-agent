#!/usr/bin/env python3
"""Find earlier analyses that can be reused, and check what is still true in them.

Usage:
  trace_reuse.py find  --root DIR [--at REFS] [--top N] TERM [TERM ...]
  trace_reuse.py check --root DIR [--at REFS] TRACE.md [TRACE.md ...]
  trace_reuse.py stamp --root DIR [--at REFS] TRACE.md

find   ranks traces (.analysis/traces/*.md) by the given terms: words of the task, file
       paths, routes, tables, events, function names. Prints the matching sections and the
       freshness of each. Looks in DIR, its parent folders (below the home folder) and the
       repos directly inside it. Other Markdown files in .analysis/ are listed as leads.
check  compares every cited place with the current code, per repository, and searches for
       files that mention the trace's `keys:` now but did not at its baseline.
stamp  writes `baseline:` (repo@commit, ...) and `hashes:` (cited files with uncommitted
       changes or outside git) into the front matter. Run it last, when every claim holds.

Freshness of a cited file:
  same     unchanged since the baseline
  touched  the file changed, the cited lines did not (they may have moved)
  changed  cited lines were edited or removed
  gone     the file no longer exists (a rename is reported when git sees one)
  unknown  no usable baseline: nothing can be said

--at compares with / stamps a git ref instead of the working tree. One ref for every repo
(origin/main), one per repo (api=origin/stg,web=origin/main), or both, the named repos
winning (origin/stg,web=origin/main). A repository that lacks its ref is an error.

Exit codes: 0 = done (check: everything same), 1 = check found differences, 2 = usage error.
Python 3.9+, standard library only.
"""

import argparse
import hashlib
import math
import os
import re
import subprocess
import sys
import unicodedata

HERE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "grounding-check", "scripts"))
try:
    from verify_citations import CITE_RE  # noqa: E402
except ImportError:
    print("cannot find grounding-check/scripts/verify_citations.py next to this skill", file=sys.stderr)
    sys.exit(2)

SHA_RE = re.compile(r"(?<![0-9A-Za-z])[0-9a-f]{7,40}(?![0-9A-Za-z])")
HUNK_RE = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", re.M)
ORDER = ["same", "touched", "unknown", "changed", "gone"]
SKIP = {"node_modules", "dist", "build", "vendor", "venv", "__pycache__"}
NOT_CODE = [":(exclude)*.md", ":(exclude,glob)**/.analysis/**", ":(exclude)*.lock", ":(exclude)*lock.json",
            ":(exclude)*lock.yaml"]


class Refused(Exception):
    pass


def git(repo, *args):
    p = subprocess.run(["git", "-C", repo] + list(args), capture_output=True)
    return p.returncode, p.stdout.decode("utf-8", "replace")


def fold(text):
    """Lowercase without accents, so Vietnamese terms match however they are typed."""
    text = unicodedata.normalize("NFD", text.lower().replace("đ", "d"))
    return "".join(c for c in text if not unicodedata.combining(c))


def child_dirs(path):
    try:
        names = sorted(os.listdir(path))
    except OSError:
        return []
    return [os.path.join(path, n) for n in names
            if not n.startswith(".") and n not in SKIP and os.path.isdir(os.path.join(path, n))]


_repos = {}


def repo_of(path):
    """Nearest folder holding .git at or above path, or None."""
    d = path if os.path.isdir(path) else os.path.dirname(path)
    if d not in _repos:
        if os.path.exists(os.path.join(d, ".git")):
            _repos[d] = d
        else:
            up = os.path.dirname(d)
            _repos[d] = None if up == d else repo_of(up)
    return _repos[d]


class Trace:
    def __init__(self, path):
        self.path = os.path.realpath(path)
        with open(self.path, encoding="utf-8", errors="replace") as fh:
            self.text = fh.read()
        self.lines = self.text.splitlines()
        marker = os.sep + ".analysis" + os.sep
        self.owner = self.path.rsplit(marker, 1)[0] if marker in self.path else os.path.dirname(self.path)
        self.meta, self.body_start = {}, 0
        if self.lines and self.lines[0].strip() == "---":
            for i, line in enumerate(self.lines[1:], 1):
                if line.strip() == "---":
                    self.body_start = i + 1
                    break
                m = re.match(r"([\w-]+):\s*(.*)$", line)
                if m:
                    self.meta[m.group(1)] = m.group(2).strip()
        self.title = next((x[2:].strip() for x in self.lines[self.body_start:] if x.startswith("# ")), "")
        self.slug = os.path.splitext(os.path.basename(self.path))[0]
        self.sections, name = [], ""
        for i, line in enumerate(self.lines):
            if i >= self.body_start and line.startswith("## "):
                name = line[3:].strip()
            self.sections.append(name)

    def keys(self):
        raw = self.meta.get("keys", "").strip("[]")
        found = [k.strip().strip("`'\"") for k in raw.split(",")]
        return [k for k in found if k and not k.startswith("<")]

    def where(self, i):
        """Human label of a line: its section, plus the step number inside a table."""
        name = self.sections[i] or "front matter"
        m = re.match(r"\s*\|\s*(\d+[\w.–-]*)\s*\|", self.lines[i])
        return name + (" / row " + m.group(1) if m else "")

    def citations(self):
        """{path: [(start, end, line index)]}"""
        out = {}
        for i, line in enumerate(self.lines):
            for m in CITE_RE.finditer(line):
                p = m.group(1)
                p = p[2:] if p.startswith("./") else p
                a = int(m.group(2))
                out.setdefault(p, []).append((a, int(m.group(3) or a), i))
        return out


class Checker:
    def __init__(self, root, at):
        self.root, self._cache = root, {}
        self.default_ref, self.refs = None, {}
        for part in (at or "").split(","):
            name, sep, ref = part.strip().rpartition("=")
            if sep:
                self.refs[os.path.normpath(os.path.join(root, name))] = ref
            elif ref:
                self.default_ref = ref
        for repo in self.refs:
            if repo_of(repo) != repo:
                raise Refused("--at names %s, which is not a git repo" % repo)

    def ref(self, repo):
        return self.refs.get(repo, self.default_ref)

    def has_ref(self, repo):
        ref = self.ref(repo)
        return not ref or git(repo, "rev-parse", "--verify", "-q", ref + "^{commit}")[0] == 0

    def locate(self, trace, rel):
        """Absolute path of a cited file. It may no longer exist."""
        bases = [trace.owner, self.root]
        for b in bases:
            if os.path.isfile(os.path.join(b, rel)):
                return os.path.join(b, rel)
        # Deleted since the baseline: do not mistake a namesake in a neighbouring folder for it.
        for b in bases:
            full = os.path.join(b, rel)
            repo = repo_of(full)
            sha = self.baseline(trace, repo) if repo else None
            if sha and git(repo, "cat-file", "-e", "%s:%s" % (sha, os.path.relpath(full, repo)))[0] == 0:
                return full
        # Path written relative to a repo inside (or beside) the trace's folder.
        hits = {os.path.join(d, rel) for b in bases + [os.path.dirname(trace.owner)]
                for d in child_dirs(b) if os.path.isfile(os.path.join(d, rel))}
        if len(hits) == 1:
            return hits.pop()
        # Path that starts with the name of the repo the trace lives in.
        up = os.path.join(os.path.dirname(trace.owner), rel)
        if os.path.isfile(up):
            return up
        return os.path.join(trace.owner, rel)

    def baseline(self, trace, repo):
        """Commit recorded in the trace that exists in this repo, or None."""
        key = ("base", trace.path, repo)
        if key not in self._cache:
            found = None
            for field in ("baseline", "commit", "verified_at"):
                for sha in SHA_RE.findall(trace.meta.get(field, "")):
                    if git(repo, "cat-file", "-e", sha + "^{commit}")[0] == 0:
                        found = sha
                        break
                if found:
                    break
            self._cache[key] = found
        return self._cache[key]

    def need_ref(self, repo):
        if not self.has_ref(repo):
            raise Refused("%s has no ref %s" % (repo, self.ref(repo)))

    def exists(self, repo, full):
        if repo and self.ref(repo):
            return git(repo, "cat-file", "-e", "%s:%s" % (self.ref(repo), os.path.relpath(full, repo)))[0] == 0
        return os.path.isfile(full)

    def compare(self, trace, full, cites):
        """Return (status, detail, [(status, citation)]) for one cited file."""
        repo = repo_of(full)
        if repo:
            self.need_ref(repo)
        hashes = dict(h.rsplit("=", 1) for h in trace.meta.get("hashes", "").split(", ") if "=" in h)
        stored = hashes.get(os.path.relpath(full, trace.owner))
        if stored:
            if not self.exists(repo, full):
                return "gone", "", [("gone", c) for c in cites]
            if digest(self.content(repo, full)) == stored:
                return "same", "", [("same", c) for c in cites]
            return "changed", "no diff: it had uncommitted changes at the baseline", [("changed", c) for c in cites]
        sha = self.baseline(trace, repo) if repo else None
        if not sha:
            return "unknown", "no baseline commit found for it", [("unknown", c) for c in cites]
        rel = os.path.relpath(full, repo)
        if git(repo, "cat-file", "-e", "%s:%s" % (sha, rel))[0] != 0:
            return "unknown", "not in baseline %s" % sha, [("unknown", c) for c in cites]
        target = [sha] + ([self.ref(repo)] if self.ref(repo) else [])
        if not self.exists(repo, full):
            moved = ""
            for line in git(repo, "diff", "-M", "--name-status", "--diff-filter=R", *target)[1].splitlines():
                parts = line.split("\t")
                if len(parts) == 3 and parts[1] == rel:
                    moved = "renamed to " + parts[2]
            return "gone", moved, [("gone", c) for c in cites]
        diff = git(repo, "diff", "--no-ext-diff", "--no-color", "-U0", *target, "--", rel)[1]
        if not diff:
            return "same", "", [("same", c) for c in cites]
        hunks = [(int(a), int(b) if b else 1) for a, b, _, _ in HUNK_RE.findall(diff)]
        out = []
        for c in cites:
            hit = False
            for start, count in hunks:
                if count:
                    hit = hit or (start <= c[1] and start + count - 1 >= c[0])
                else:  # pure insertion after line `start`
                    hit = hit or (c[0] <= start < c[1])
            out.append(("changed" if hit else "touched", c))
        cmd = "git -C %s diff %s -- %s" % (os.path.relpath(repo, self.root), " ".join(target), rel)
        return max((s for s, _ in out), key=ORDER.index), cmd, out

    def content(self, repo, full):
        if repo and self.ref(repo):
            return git(repo, "show", "%s:%s" % (self.ref(repo), os.path.relpath(full, repo)))[1]
        with open(full, encoding="utf-8", errors="replace", newline="") as fh:
            return fh.read()

    def files(self, trace):
        """[(absolute path, cited path, status, detail, marks)]"""
        return [(full, rel) + self.compare(trace, full, cites)
                for rel, cites in sorted(trace.citations().items())
                for full in [self.locate(trace, rel)]]

    def mentions(self, repo, key, ref):
        args = ["grep", "-lIF"] + ([] if ref else ["--untracked"]) + ["-e", key] + ([ref] if ref else [])
        out = git(repo, *(args + ["--", "."] + NOT_CODE))[1].splitlines()
        return {x[len(ref) + 1:] if ref else x for x in out}

    def new_mentions(self, trace, repos):
        """Files that mention a key now but not at the baseline; and repos without a baseline."""
        new, uncovered = [], []
        for key in trace.keys():
            for repo in sorted(repos):
                sha = self.baseline(trace, repo)
                if not self.has_ref(repo):
                    continue
                now = self.mentions(repo, key, self.ref(repo))
                if not now:
                    continue
                name = os.path.relpath(repo, self.root)
                if sha:
                    added = sorted(now - self.mentions(repo, key, sha))
                    if added:
                        new.append((key, name, added))
                else:
                    uncovered.append((key, name, len(now)))
        return new, uncovered

    def repos_around(self, trace, files):
        repos = {repo_of(f[0]) for f in files} | {repo_of(self.root)}
        repos |= {repo_of(d) for d in child_dirs(trace.owner) if repo_of(d) == d}
        return {r for r in repos if r}


def digest(text):
    return hashlib.sha1(text.encode("utf-8", "replace")).hexdigest()[:12]


def summary(files):
    counts = {}
    for f in files:
        counts[f[2]] = counts.get(f[2], 0) + 1
    if not counts:
        return "no citations"
    return ", ".join("%d %s" % (counts[s], s) for s in ORDER if s in counts) + " (cited files)"


def analysis_dirs(root):
    home = os.path.realpath(os.path.expanduser("~"))
    dirs, d = [root], os.path.dirname(root)
    while d not in (home, os.path.dirname(d)):
        dirs.append(d)
        d = os.path.dirname(d)
    dirs += child_dirs(root)
    return [os.path.join(x, ".analysis") for x in dirs if os.path.isdir(os.path.join(x, ".analysis"))]


def load_all(root):
    """(traces, leads) around root; identical copies are kept once."""
    traces, leads, seen = [], [], set()
    for base in analysis_dirs(root):
        for dirpath, dirnames, names in os.walk(base):
            dirnames[:] = sorted(x for x in dirnames if not x.startswith("."))
            for n in sorted(names):
                if not n.endswith(".md"):
                    continue
                t = Trace(os.path.join(dirpath, n))
                h = digest(t.text)
                if h in seen:
                    continue
                seen.add(h)
                (traces if dirpath == os.path.join(base, "traces") else leads).append(t)
    return traces, leads


def rank(docs, terms):
    """[(score, doc, matched terms, sections)] best first. Rare terms weigh more."""
    pats = [(t, re.compile(r"(?<![a-z0-9])" + re.escape(fold(t)))) for t in terms]
    rows, df = [], {}
    for d in docs:
        head = fold(" ".join([d.slug, d.title] + [d.meta.get(k, "") for k in ("flow", "entry", "keys")]))
        folded = [fold(x) for x in d.lines]
        hits = {}
        for t, p in pats:
            at = [i for i, x in enumerate(folded) if i >= d.body_start and p.search(x)]
            in_head = bool(p.search(head))
            if at or in_head:
                hits[t] = (in_head, at)
                df[t] = df.get(t, 0) + 1
        rows.append((d, hits))
    out = []
    for d, hits in rows:
        if not hits:
            continue
        score, sections = 0.0, {}
        for t, (in_head, at) in hits.items():
            idf = math.log(1 + len(docs) / df[t])
            score += idf * ((5 if in_head else 0) + 1 + math.log(1 + len(at)))
            for i in at:
                if d.sections[i]:
                    sections.setdefault(d.sections[i], set()).add(t)
        # A document matching more of the terms beats one repeating a single term.
        out.append((score * len(hits) / len(terms), d, list(hits), sections))
    return sorted(out, key=lambda r: (-r[0], r[1].path))


def cmd_find(args):
    traces, leads = load_all(args.root)
    checker = Checker(args.root, args.at)
    ranked = rank(traces, args.items)
    print("%d trace(s), %d match" % (len(traces), len(ranked)))
    for score, t, hits, sections in ranked[:args.top]:
        print("\n%.1f  %s" % (score, os.path.relpath(t.path, args.root)))
        print("  flow:      %s" % (t.meta.get("flow") or t.title))
        print("  entry:     %s" % t.meta.get("entry", "-"))
        print("  status:    %s, updated %s" % (t.meta.get("status", "?"), t.meta.get("updated", "?")))
        try:
            print("  freshness: %s" % summary(checker.files(t)))
        except Refused as e:
            print("  freshness: unknown (%s)" % e)
        print("  matched:   %s" % ", ".join(hits))
        for name, terms in sorted(sections.items(), key=lambda kv: -len(kv[1]))[:4]:
            print("    ## %s: %s" % (name, ", ".join(sorted(terms))))
    if len(ranked) > args.top:
        print("\n%d more: %s" % (len(ranked) - args.top, ", ".join(r[1].slug for r in ranked[args.top:])))
    more = rank(leads, args.items)[:5]
    if more:
        print("\nLeads (other analysis files, freshness not checked):")
        for _, t, hits, _ in more:
            print("  %s: %s" % (os.path.relpath(t.path, args.root), ", ".join(hits)))
    return 0


def cmd_check(args):
    checker, differs = Checker(args.root, args.at), False
    for path in args.items:
        t = Trace(path)
        files = checker.files(t)
        repos = checker.repos_around(t, files)
        print("%s: %s" % (os.path.relpath(t.path, args.root), summary(files)))
        for repo in sorted({repo_of(f[0]) for f in files} - {None}):
            sha = checker.baseline(t, repo)
            target = checker.ref(repo) or "HEAD"
            note = ""
            if sha and git(repo, "merge-base", "--is-ancestor", sha, target)[0] != 0:
                note = "  (not an ancestor of %s: the trace describes another branch?)" % target
            print("  repo %s: baseline %s, compared with %s%s" % (
                os.path.relpath(repo, args.root), sha or "none", checker.ref(repo) or "working tree", note))
        for full, rel, status, detail, marks in files:
            if status == "same":
                continue
            differs = True
            print("  %-8s %s%s" % (status, rel, "  [" + detail + "]" if detail else ""))
            if status in ("changed", "gone"):
                for s, (a, b, i) in marks:
                    if s in ("changed", "gone"):
                        print("             %s used at line %d: %s" % (
                            ":%d" % a if a == b else ":%d-%d" % (a, b), i + 1, t.where(i)))
        if not files:
            differs = True
        if not t.keys():
            print("  no keys: new readers and writers were not searched; grep for them")
        new, uncovered = checker.new_mentions(t, repos)
        for key, repo, added in new:
            differs = True
            print("  new mention of `%s` in %s: %s%s" % (
                key, repo, ", ".join(added[:8]), " (+%d)" % (len(added) - 8) if len(added) > 8 else ""))
        for key, repo, n in uncovered:
            differs = True
            print("  `%s` also appears in %s (%d file(s)), a repo without a baseline in this trace" % (key, repo, n))
    return 1 if differs else 0


def cmd_stamp(args):
    if len(args.items) != 1:
        raise Refused("stamp takes one trace")
    t, checker = Trace(args.items[0]), Checker(args.root, args.at)
    if not t.body_start:
        raise Refused("the trace has no front matter")
    if not t.keys():
        raise Refused("fill `keys:` first (tables, routes, events, queues, main functions)")
    repos, hashes, missing = {}, [], []
    for rel in sorted(t.citations()):
        full = checker.locate(t, rel)
        repo = repo_of(full)
        if repo:
            checker.need_ref(repo)
        if not checker.exists(repo, full):
            missing.append(rel)
            continue
        sha = ""
        if repo:
            code, out = git(repo, "rev-parse", "--short=10", (checker.ref(repo) or "HEAD") + "^{commit}")
            sha = out.strip() if code == 0 else ""
        if sha:
            repos[repo] = sha
            inside = os.path.relpath(full, repo)
            clean = checker.ref(repo) or (git(repo, "cat-file", "-e", "%s:%s" % (sha, inside))[0] == 0
                                and git(repo, "diff", "--quiet", sha, "--", inside)[0] == 0)
            if clean:
                continue
        hashes.append("%s=%s" % (os.path.relpath(full, t.owner), digest(checker.content(repo, full))))
    if missing:
        raise Refused("cited files not found: " + ", ".join(missing))
    if not repos and not hashes:
        raise Refused("the trace cites no file")
    fields = {"baseline": ", ".join("%s@%s" % (os.path.relpath(r, t.owner), s) for r, s in sorted(repos.items())),
              "hashes": ", ".join(hashes)}
    head = [x for x in t.lines[1:t.body_start - 1] if not re.match(r"(baseline|hashes|commit):", x)]
    head += ["%s: %s" % kv for kv in fields.items() if kv[1]]
    with open(t.path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(["---"] + head + ["---"] + t.lines[t.body_start:]) + "\n")
    print("stamped %s: %s%s" % (t.slug, fields["baseline"] or "no git repo",
                                "; %d file(s) by hash" % len(hashes) if hashes else ""))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["find", "check", "stamp"])
    ap.add_argument("--root", required=True, help="repo or workspace folder")
    ap.add_argument("--at", help="git ref(s) to use instead of the working tree: REF and/or repo=REF, comma-separated")
    ap.add_argument("--top", type=int, default=6, help="find: how many traces to show (default 6)")
    ap.add_argument("items", nargs="+", metavar="TERM|TRACE")
    args = ap.parse_args(argv)
    args.root = os.path.realpath(args.root)
    if not os.path.isdir(args.root):
        print("error: root does not exist: " + args.root, file=sys.stderr)
        return 2
    try:
        return {"find": cmd_find, "check": cmd_check, "stamp": cmd_stamp}[args.command](args)
    except (OSError, Refused) as e:
        print("error: %s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
