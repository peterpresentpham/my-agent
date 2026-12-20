#!/usr/bin/env python3
"""Show how far a code change reaches: which analysed flows it touches and who still uses what it changed.

Usage:
  impact_scope.py scope    --root DIR --repo REPO [--base REF] [--head REF | --commit SHA] [--at REFS]
  impact_scope.py snapshot --root DIR --to EMPTY_DIR REPO=REF [REPO=REF ...]

scope     compares the merge base of --base and --head with --head, and prints:
            files    what changed, by kind
            flows    steps of earlier traces (.analysis/traces) whose cited lines the change edits
            names    definitions, fields and string keys the change removed or edited, and the files
                     that mention them after the change, in this repo and the other repos under DIR
          Without --head, the working tree (with uncommitted and new files) is the head.
          --commit SHA is the change made by one commit (a merge counts against its first parent).
          --base defaults to origin's default branch.
snapshot  writes the files of each repo at a ref into EMPTY_DIR, laid out as under DIR, so code that is
          not checked out can be read, searched and cited. Never touches the repos or their index.

--root is the repo, or the workspace folder holding several repos. --at says which ref to search in the
other repos (origin/main, or api=origin/stg,web=origin/main); default: what is checked out there.

The name search is textual: it misses names built at run time and reports unrelated namesakes.
An empty result is not proof that nothing is affected.

Exit codes: 0 = done, 2 = usage error. Python 3.9+, standard library only.
"""

import argparse
import os
import re
import subprocess
import sys

_HERE = os.path.dirname(os.path.realpath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(_HERE, "..", "..", "flow-analyst", "scripts"))
try:
    from trace_reuse import (NOT_CODE, Checker, Refused, child_dirs, git, load_all, repo_of)  # noqa: E402
except ImportError:
    print("cannot find flow-analyst/scripts/trace_reuse.py next to this skill", file=sys.stderr)
    sys.exit(2)

HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")
KINDS = [
    ("test", re.compile(r"(^|/)(tests?|__tests__|e2e|spec|fixtures|__mocks__)/|[._-](test|spec)\.[a-z]+$|(^|/)test_[^/]+$")),
    ("migration", re.compile(r"(^|/)(migrations?|alembic|drizzle)/|\.sql$", re.I)),
    ("docs", re.compile(r"\.(md|mdx|txt|rst)$", re.I)),
    ("lock", re.compile(r"lock(\.json|\.yaml|b)?$|\.lock$", re.I)),
    ("config", re.compile(r"(^|/)(\.github|deploy|k8s|helm|infra)/|(^|/)(Dockerfile|Procfile|Makefile)[^/]*$"
                          r"|\.(ya?ml|toml|ini|tf|env[^/]*)$|(^|/)(package|tsconfig[^/]*)\.json$|\.config\.[a-z]+$")),
]
DEF = re.compile(r"(?:^|\s)(?:function\*?|class|interface|type|enum|const|let|var|def|func|fn|struct|trait|module|namespace"
                 r"|model|table|view)\s+([A-Za-z_$][\w$]*)", re.I)
METHOD = re.compile(r"^\s*(?:(?:public|private|protected|static|async|override|export)\s+)*([A-Za-z_$][\w$]*)\s*\([^;]*\)\s*(?::[^;]+)?\{\s*$")
FIELD = re.compile(r"^\s*(?:(?:public|private|protected|readonly|static)\s+)*[\"']?([A-Za-z_$][\w$]*)[\"']?[?!]?\s*:(?!:)")
STRING = re.compile(r"""(["'`])([A-Za-z0-9_$/{}.:@-]{5,80})\1""")
ENV = re.compile(r"\b([A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+)\b")
NOISE = {"if", "for", "while", "switch", "catch", "return", "function", "default", "type", "name", "value", "data", "error",
         "status", "title", "label", "description", "message", "children", "props", "args", "result", "options", "where",
         "select", "include", "orderby", "style", "classname", "string", "number", "boolean", "true", "false", "null",
         "undefined", "constructor", "length", "items", "index", "params", "query", "body", "from", "with",
         # schema and config keywords
         "pattern", "required", "properties", "schema", "format", "example", "examples", "minimum", "maximum", "nullable",
         "responses", "content", "summary", "parameters", "steps", "runs", "version", "image", "environment"}
MAX_NAMES, COMMON = 200, 40


def sha_of(repo, ref):
    code, out = git(repo, "rev-parse", "--verify", "-q", ref + "^{commit}")
    if code:
        raise Refused("%s has no commit %s" % (os.path.basename(repo), ref))
    return out.strip()


def default_base(repo):
    code, out = git(repo, "symbolic-ref", "-q", "--short", "refs/remotes/origin/HEAD")
    if code == 0:
        return out.strip()
    for ref in ("origin/main", "origin/master", "main", "master"):
        if git(repo, "rev-parse", "--verify", "-q", ref)[0] == 0:
            return ref
    raise Refused("no default branch found; pass --base")


def kind_of(path):
    return next((k for k, p in KINDS if p.search(path)), "code")


def parse_diff(text):
    """[{old, new, hunks: [(old start, count, new start, count)], minus: [], plus: []}]"""
    files, cur, left_old, left_new = [], None, 0, 0
    for line in text.split("\n"):
        if left_old or left_new:  # inside a hunk: content may look like a header
            if line.startswith("-"):
                cur["minus"].append(line[1:])
                left_old -= 1
            elif line.startswith("+"):
                cur["plus"].append(line[1:])
                left_new -= 1
            continue
        if line.startswith("diff --git "):
            cur = {"old": None, "new": None, "hunks": [], "minus": [], "plus": []}
            files.append(cur)
        elif line.startswith(("--- ", "+++ ")):
            p = line[4:].rstrip("\t")
            cur["old" if line[0] == "-" else "new"] = None if p == "/dev/null" else p[2:]
        elif line.startswith("rename from "):
            cur["old"] = line[12:]
        elif line.startswith("rename to "):
            cur["new"] = line[10:]
        elif line.startswith("Binary files ") and cur["old"] is None and cur["new"] is None:
            m = re.match(r"Binary files (?:a/)?(.+) and (?:b/)?(.+) differ$", line)
            if m:
                cur["old"], cur["new"] = (None if x == "/dev/null" else x for x in m.groups())
        else:
            m = HUNK.match(line)
            if m:
                a, b, c, d = (int(x) if x else 1 for x in m.groups())
                cur["hunks"].append((a, b, c, d))
                left_old, left_new = b, d
    return [f for f in files if f["old"] or f["new"]]


def diff(repo, *args):
    code, out = git(repo, "-c", "core.quotepath=false", "diff", "-U0", "-M", "--no-ext-diff", "--no-textconv", "--no-color",
                    "--src-prefix=a/", "--dst-prefix=b/", *args)
    if code:
        raise Refused("git diff failed in " + repo)
    return parse_diff(out)


def untracked(repo):
    out = []
    for rel in git(repo, "ls-files", "-z", "--others", "--exclude-standard")[1].split("\0"):
        full = os.path.join(repo, rel)
        if not rel or os.path.islink(full) or not os.path.isfile(full):
            continue
        with open(full, encoding="utf-8", errors="replace") as fh:
            lines = [] if os.path.getsize(full) > 1000000 else fh.read().splitlines()
        out.append({"old": None, "new": rel, "hunks": [(0, 0, 1, len(lines))], "minus": [], "plus": lines})
    return out


def overlaps(hunks, a, b):
    """Do hunks (old side) edit lines a..b? An insertion counts when it lands inside the range."""
    return any((s <= b and s + n - 1 >= a) if n else (a <= s < b) for s, n, _, _ in hunks)


def shift(hunks, a, b):
    """Lines a..b after hunks elsewhere in the file were applied."""
    d = sum(m - n for s, n, _, m in hunks if (s + n - 1 if n else s) < a)
    return a + d, b + d


def touched_flows(root, repo, base, files):
    """[(trace, exact hits, file-level hits)]; exact = the cited lines themselves are edited."""
    checker, changed, out = Checker(root, None), {f["old"]: f for f in files if f["old"]}, []
    for t in load_all(root)[0]:
        exact, loose = [], []
        for rel, cites in sorted(t.citations().items()):
            full = checker.locate(t, rel)
            # A file deleted or not checked out is located by its path inside the repo.
            inside = os.path.relpath(full, repo)
            f = changed.get(inside)
            if not f:
                continue
            sha = checker.baseline(t, repo)
            known = sha and git(repo, "cat-file", "-e", "%s:%s" % (sha, inside))[0] == 0
            since = diff(repo, sha, base, "--", inside) if known else []
            moved = since[0]["hunks"] if since else []
            for a, b, i in cites:
                if not known:
                    loose.append((inside, a, b, "no baseline", t.where(i)))
                elif overlaps(moved, a, b):
                    loose.append((inside, a, b, "trace already outdated here", t.where(i)))
                else:
                    x, y = shift(moved, a, b)
                    if f["new"] is None or overlaps(f["hunks"], x, y):
                        exact.append((inside, x, y, "deleted file" if f["new"] is None else "edited", t.where(i)))
                    else:
                        loose.append((inside, x, y, "same file, other lines", t.where(i)))
        loose = [x for x in loose if kind_of(x[0]) != "docs"]
        if exact or loose:
            out.append((t, exact, loose))
    return sorted(out, key=lambda r: (-len(r[1]), -len(r[2]), r[0].slug))


def names_in(lines):
    """(definitions and fields, contract-like strings)"""
    defs, strings = {}, {}
    for line in lines:
        if re.match(r"\s*(//|#|\*|/\*|import\s|from\s)", line):
            continue
        found = [m.group(1) for m in DEF.finditer(line)]
        for p in (METHOD, FIELD):
            m = p.match(line)
            if m:
                found.append(m.group(1))
        for n in found:
            if len(n) > 3 and n.lower() not in NOISE:
                defs[n] = line.strip()
        for m in STRING.finditer(line):
            s = m.group(2)
            if re.search(r"[A-Za-z]", s) and re.search(r"[a-z0-9][._:/-][a-z0-9{$]|^/|_", s) and not s.startswith((".", "@/")):
                strings[s] = line.strip()
        for m in ENV.finditer(line):
            strings[m.group(1)] = line.strip()
    return defs, strings


def changed_names(files):
    """{name: 'removed' | 'edited'}, removed first."""
    minus, plus = [], []
    for f in files:
        if kind_of(f["old"] or f["new"]) in ("code", "migration", "config"):
            minus += f["minus"]
            plus += f["plus"]
    (d0, s0), (d1, s1) = names_in(minus), names_in(plus)
    out = {n: "removed" for n in list(d0) + list(s0) if n not in d1 and n not in s1}
    out.update({n: "edited" for n in d0 if n in d1 and d0[n] != d1[n]})
    return out


def mentions(repo, names, ref):
    """{name: set of files}. One git grep for all names."""
    out, names = {}, list(names)
    for i in range(0, len(names), 100):
        args = ["-c", "core.quotepath=false", "grep", "-IowFz"] + ([] if ref else ["--untracked"])
        for n in names[i:i + 100]:
            args += ["-e", n]
        for line in git(repo, *(args + ([ref] if ref else []) + ["--", "."] + NOT_CODE))[1].split("\n"):
            path, sep, name = line.partition("\0")
            if sep:
                out.setdefault(name, set()).add(path[len(ref) + 1:] if ref else path)
    return out


def label(repo, root):
    rel = os.path.relpath(repo, root)
    return os.path.basename(repo) if rel == "." else rel


def cmd_scope(args):
    repo = repo_of(os.path.realpath(os.path.join(args.root, args.repo)))
    if not repo:
        raise Refused("not a git repo: " + args.repo)
    note = ""
    if args.commit:
        if args.head or args.base:
            raise Refused("--commit cannot be combined with --base or --head")
        head = sha_of(repo, args.commit)
        base = sha_of(repo, head + "^1")
    else:
        head = sha_of(repo, args.head) if args.head else None
        ref = args.base or default_base(repo)
        code, out = git(repo, "merge-base", sha_of(repo, ref), head or sha_of(repo, "HEAD"))
        if code:
            raise Refused("no common ancestor with " + ref)
        base = out.strip()
        behind = git(repo, "rev-list", "--count", "%s..%s" % (base, ref))[1].strip()
        note = "  (merge base with %s, which is %s commit(s) ahead of it)" % (ref, behind)
    files = diff(repo, base, head) if head else diff(repo, base) + untracked(repo)
    print("repo  %s" % label(repo, args.root))
    print("base  %s%s" % (base[:10], note))
    print("head  %s" % (head[:10] if head else "working tree on " + sha_of(repo, "HEAD")[:10]))
    here = sha_of(repo, "HEAD")
    if head and (head != here or git(repo, "status", "--porcelain")[1].strip()):
        print("      not what is checked out: read it with `git show`, or make a snapshot")

    print("\nFILES (%d)" % len(files))
    for f in sorted(files, key=lambda f: (kind_of(f["new"] or f["old"]) != "code", f["new"] or f["old"])):
        path = f["new"] or f["old"]
        state = "added" if not f["old"] else "deleted" if not f["new"] else "renamed" if f["old"] != f["new"] else ""
        print("  %-9s +%-5d -%-5d %s%s" % (kind_of(path), len(f["plus"]), len(f["minus"]), path, "  [%s%s]" % (
            state, " from " + f["old"] if state == "renamed" else "") if state else ""))

    flows = touched_flows(args.root, repo, base, files)
    print("\nFLOWS (%d trace(s) cite a changed file)" % len(flows))
    for t, exact, loose in flows:
        print("  %s  status: %s" % (os.path.relpath(t.path, args.root), t.meta.get("status", "?")))
        for inside, a, b, why, where in exact:
            print("    EDITED  %s:%s  %s" % (inside, a if a == b else "%d-%d" % (a, b), where))
        seen = sorted({(inside, why) for inside, _, _, why, _ in loose})
        for inside, why in seen[:12]:
            print("    near    %s  (%s)" % (inside, why))
        if len(seen) > 12:
            print("    near    +%d more file(s)" % (len(seen) - 12))

    names = changed_names(files)
    order = sorted(names, key=lambda n: names[n] != "removed")
    if len(order) > MAX_NAMES:
        print("\nwarning: %d names changed, only the first %d searched; search the others by hand: %s" % (
            len(order), MAX_NAMES, ", ".join(order[MAX_NAMES:MAX_NAMES + 60])))
        order = order[:MAX_NAMES]
    others = sorted({repo_of(d) for d in child_dirs(args.root)} - {None, repo})
    if args.at:
        checker = Checker(args.root, args.at)
        missing = [label(r, args.root) for r in others if not checker.has_ref(r)]
        refs = {r: checker.ref(r) if checker.has_ref(r) else None for r in others}
    else:
        missing, refs = [], {r: None for r in others}
    found = {r: mentions(r, order, refs.get(r) if r != repo else head) for r in [repo] + others} if order else {}
    changed = {f["new"] for f in files}
    print("\nNAMES (%d removed, %d edited)" % (sum(v == "removed" for v in names.values()),
                                              sum(v == "edited" for v in names.values())))
    places = {}
    for r in others:
        places.setdefault(refs[r] or "the checkout, branch " + (git(r, "branch", "--show-current")[1].strip() or "detached"),
                          []).append(label(r, args.root))
    for place, repos in sorted(places.items()):
        print("  other repos searched at %s: %s" % (place, ", ".join(repos)))
    if missing:
        print("  warning: --at ref missing in %s; the checkout was searched" % ", ".join(missing))
    quiet, common = [], []
    for n in order:
        total = sum(len(found[r].get(n, ())) for r in found)
        if total > COMMON:
            common.append("%s (%s, %d files)" % (n, names[n], total))
            continue
        hits = []
        for r in [repo] + others:
            paths = found[r].get(n, set())
            if r == repo and names[n] == "edited":
                paths = paths - changed
            if not paths:
                continue
            code = sorted(p for p in paths if kind_of(p) != "test")
            shown = ", ".join(code[:8]) + (" (+%d)" % (len(code) - 8) if len(code) > 8 else "")
            if len(paths) > len(code):
                shown += "%s%d test file(s)" % ("; " if code else "", len(paths) - len(code))
            hits.append("      %s: %s" % (label(r, args.root), shown))
        if hits:
            print("  %-7s %s\n%s" % (names[n], n, "\n".join(hits)))
        else:
            quiet.append(n)
    if common:
        print("  too common to list, search with more context: %s" % ", ".join(common))
    if quiet:
        print("  no other mention: %s" % ", ".join(quiet))
    return 0


def cmd_snapshot(args):
    if not args.to:
        raise Refused("snapshot needs --to")
    dest = os.path.realpath(args.to)
    if os.path.isdir(dest) and os.listdir(dest):
        raise Refused("--to must be empty: " + dest)
    todo = []
    for item in args.items:
        name, sep, ref = item.partition("=")
        repo = os.path.realpath(os.path.join(args.root, name))
        if not sep or not ref or repo_of(repo) != repo:
            raise Refused("expected REPO=REF with a git repo under --root, got " + item)
        if os.path.relpath(repo, args.root).startswith(".."):
            raise Refused("repo is outside --root: " + name)
        if dest == repo or dest.startswith(repo + os.sep):
            raise Refused("--to must be outside the repo")
        todo.append((repo, sha_of(repo, ref)))
    if not todo:
        raise Refused("snapshot needs at least one REPO=REF")
    for repo, sha in todo:
        into = os.path.normpath(os.path.join(dest, os.path.relpath(repo, args.root)))
        os.makedirs(into, exist_ok=True)
        pack = subprocess.Popen(["git", "-C", repo, "archive", "--format=tar", sha], stdout=subprocess.PIPE)
        code = subprocess.call(["tar", "-xf", "-", "-C", into], stdin=pack.stdout)
        pack.stdout.close()
        if pack.wait() or code:
            raise Refused("could not extract %s at %s" % (repo, sha))
        print("%s at %s -> %s" % (label(repo, args.root), sha[:10], into))
    print("use --root %s for verify_citations.py" % dest)
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["scope", "snapshot"])
    ap.add_argument("--root", required=True, help="repo or workspace folder")
    ap.add_argument("--repo", default=".", help="scope: the changed repo, relative to --root (default: --root itself)")
    ap.add_argument("--base", help="scope: branch the change goes into")
    ap.add_argument("--head", help="scope: branch or commit of the change (default: working tree)")
    ap.add_argument("--commit", help="scope: analyse one commit")
    ap.add_argument("--at", help="scope: ref(s) to search in the other repos: REF and/or repo=REF, comma-separated")
    ap.add_argument("--to", help="snapshot: empty folder to write into")
    ap.add_argument("items", nargs="*", metavar="REPO=REF")
    args = ap.parse_intermixed_args(argv)
    args.root = os.path.realpath(args.root)
    if not os.path.isdir(args.root):
        print("error: root does not exist: " + args.root, file=sys.stderr)
        return 2
    try:
        return {"scope": cmd_scope, "snapshot": cmd_snapshot}[args.command](args)
    except (OSError, Refused) as e:
        print("error: %s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
