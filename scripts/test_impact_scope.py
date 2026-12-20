#!/usr/bin/env python3
"""Tests for .claude/skills/impact-analyst/scripts/impact_scope.py. Run: python3 scripts/test_impact_scope.py"""

import os
import subprocess
import sys
import unittest

from testlib import CODE, WorkspaceTest, skill_script

SCRIPT = skill_script("impact-analyst", "impact_scope.py")


class ImpactScopeTest(WorkspaceTest):
    def run_it(self, *args, code=0):
        p = subprocess.run([sys.executable, SCRIPT] + list(args), capture_output=True, text=True)
        self.assertEqual(p.returncode, code, p.stdout + p.stderr)
        return p.stdout + p.stderr

    def scope(self, *args, repo="api", code=0):
        if not any(a in ("--base", "--commit") for a in args):
            args = ("--base", "HEAD") + args
        return self.run_it("scope", "--root", self.ws, "--repo", repo, *args, code=code)

    def test_working_tree_includes_uncommitted_and_new_files(self):
        self.set_line("api/src/a.py", 3, "x")
        self.write("api/src/new.py", "def brand_new():\n")
        out = self.scope()
        self.assertIn("working tree", out)
        self.assertRegex(out, r"code +\+1 +-1 +src/a\.py")
        self.assertRegex(out, r"src/new\.py +\[added\]")

    def test_merge_base_ignores_what_only_the_target_has(self):
        self.git("api", "branch", "feature")
        self.set_line("api/src/b.py", 1, "target only")
        self.commit("api")
        target = self.git("api", "branch", "--show-current")
        self.git("api", "checkout", "-q", "feature")
        self.set_line("api/src/a.py", 1, "feature")
        self.commit("api")
        out = self.scope("--base", target, "--head", "feature")
        self.assertIn("src/a.py", out)
        self.assertNotIn("src/b.py", out)
        self.assertIn("1 commit(s) ahead", out)

    def test_one_commit(self):
        self.set_line("api/src/a.py", 1, "one")
        sha = self.commit("api")
        self.set_line("api/src/b.py", 1, "two")
        self.commit("api")
        out = self.scope("--commit", sha)
        self.assertIn("src/a.py", out)
        self.assertNotIn("src/b.py", out)
        self.assertIn("not what is checked out", out)

    def test_flow_step_is_edited(self):
        sha = self.head("api")
        self.trace(head="baseline: api@%s\n" % sha)
        self.set_line("api/src/a.py", 11, "changed")
        self.assertRegex(self.scope(), r"EDITED +src/a\.py:10-12 +4\. Luồng kỹ thuật / row 1")

    def test_flow_lines_follow_changes_made_before_the_base(self):
        sha = self.head("api")
        self.trace(head="baseline: api@%s\n" % sha)
        self.write("api/src/a.py", "new first\nnew second\n" + CODE)  # the step is now at 12-14
        self.commit("api")
        self.set_line("api/src/a.py", 11, "changed")
        self.assertRegex(self.scope(), r"near +src/a\.py +\(same file, other lines\)")
        self.set_line("api/src/a.py", 13, "changed")
        self.assertIn("EDITED  src/a.py:12-14", self.scope())

    def test_flow_without_baseline_or_outdated_is_not_exact(self):
        self.trace(slug="nobase", head="")
        self.trace(slug="old", head="baseline: api@%s\n" % self.head("api"))
        self.set_line("api/src/a.py", 11, "before")
        self.commit("api")
        self.set_line("api/src/a.py", 11, "now")
        out = self.scope()
        self.assertIn("no baseline", out)
        self.assertIn("trace already outdated here", out)
        self.assertNotIn("EDITED", out)

    def test_deleted_cited_file(self):
        self.trace(head="baseline: api@%s\n" % self.head("api"))
        self.remove("api/src/a.py")
        self.assertIn("EDITED  src/a.py:10-12", self.scope())

    def test_removed_names_still_used_in_this_and_other_repos(self):
        self.write("api/src/dto.ts", "export interface Child {\n  childScore: number;\n  level: string;\n}\n"
                                     "emit('habit.week.closed');\n")
        self.write("api/src/use.ts", "print(child.childScore)\n")
        self.write("web/src/card.tsx", "show(data.childScore)\non('habit.week.closed')\n")
        self.commit("api")
        self.commit("web")
        self.write("api/src/dto.ts", "export interface Child {\n  level: string;\n}\n")
        out = self.scope()
        self.assertRegex(out, r"removed childScore\n +api: src/use\.ts\n +web: src/card\.tsx")
        self.assertRegex(out, r"removed habit\.week\.closed\n +web: src/card\.tsx")

    def test_moved_definition_is_not_removed(self):
        self.write("api/src/m.py", "def compute_total(a):\n    return a\n")
        self.commit("api")
        self.remove("api/src/m.py")
        self.write("api/src/n.py", "def compute_total(a):\n    return a\n")
        self.assertNotIn("removed compute_total", self.scope())

    def test_signature_change_lists_callers(self):
        self.write("api/src/m.py", "def compute_total(a):\n    return a\n")
        self.write("web/src/c.py", "compute_total(1)\n")
        self.commit("api")
        self.commit("web")
        self.write("api/src/m.py", "def compute_total(a, b):\n    return a\n")
        self.assertRegex(self.scope(), r"edited +compute_total\n +web: src/c\.py")

    def test_other_repo_searched_at_ref(self):
        self.write("api/src/m.py", "OLD_FLAG_NAME = 1\n")
        self.commit("api")
        self.write("web/src/c.py", "OLD_FLAG_NAME\n")
        self.commit("web")
        self.git("web", "branch", "stg")
        self.remove("web/src/c.py")
        self.commit("web")
        self.write("api/src/m.py", "\n")
        self.assertNotIn("web: src/c.py", self.scope())
        self.assertIn("web: src/c.py", self.scope("--at", "web=stg"))
        self.assertIn("--at ref missing in web", self.scope("--at", "nope"))

    def test_content_that_looks_like_a_diff_header(self):
        self.write("api/src/q.sql", "-- a/old\nselect 1\n")
        self.commit("api")
        self.write("api/src/q.sql", "++ b/x\nselect 1\n")
        out = self.scope()
        self.assertIn("FILES (1)", out)
        self.assertRegex(out, r"migration +\+1 +-1 +src/q\.sql")

    def test_snapshot_leaves_the_repo_alone(self):
        self.git("api", "branch", "pr")
        self.set_line("api/src/a.py", 1, "later")
        before = self.git("api", "status", "--porcelain")
        dest = os.path.join(self.ws, "out")
        self.run_it("snapshot", "--root", self.ws, "--to", dest, "api=pr")
        self.assertEqual(self.read("out/api/src/a.py"), CODE)
        self.assertEqual(self.git("api", "status", "--porcelain"), before)
        self.assertIn("must be empty", self.run_it("snapshot", "--root", self.ws, "--to", dest, "api=pr", code=2))

    def test_bad_input(self):
        self.assertIn("no commit nope", self.scope("--base", "nope", code=2))
        self.assertIn("not a git repo", self.scope(repo="missing", code=2))


if __name__ == "__main__":
    unittest.main()
