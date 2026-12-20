#!/usr/bin/env python3
"""Tests for .claude/skills/flow-analyst/scripts/trace_reuse.py. Run: python3 scripts/test_trace_reuse.py"""

import os
import subprocess
import sys
import unittest

from testlib import CODE, WorkspaceTest, skill_script

SCRIPT = skill_script("flow-analyst", "trace_reuse.py")


class Base(WorkspaceTest):
    def run_it(self, cmd, *items, root=None, at=None, code=None):
        args = [sys.executable, SCRIPT, cmd, "--root", root or self.ws] + (["--at", at] if at else [])
        r = subprocess.run(args + list(items), capture_output=True, text=True)
        if code is not None:
            self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        return r.stdout + r.stderr


class CheckTest(Base):
    def stamped(self, **kw):
        t = self.trace(**kw)
        self.run_it("stamp", t, code=0)
        return t

    def test_unchanged(self):
        self.assertIn("1 same", self.run_it("check", self.stamped(), code=0))

    def test_change_elsewhere_is_touched(self):
        t = self.stamped()
        self.replace("api/src/a.py", "line 1\n", "new\nnew\nline 1\n")
        out = self.run_it("check", t, code=1)
        self.assertIn("touched  api/src/a.py", out)
        self.assertNotIn("changed  ", out)

    def test_change_in_cited_lines_names_the_row(self):
        t = self.stamped()
        self.replace("api/src/a.py", "line 11\n", "other\n")
        self.commit("api")
        out = self.run_it("check", t, code=1)
        self.assertIn("changed  api/src/a.py", out)
        self.assertIn("4. Luồng kỹ thuật / row 1", out)

    def test_insertion_inside_cited_range(self):
        t = self.stamped()
        self.replace("api/src/a.py", "line 11\n", "line 11\ninserted\n")
        self.assertIn("changed  api/src/a.py", self.run_it("check", t, code=1))

    def test_deleted_file_is_not_confused_with_a_neighbour(self):
        t = self.trace(head="baseline: api@%s\n" % self.head("api"))
        self.write("../other/api/src/a.py", CODE)
        self.remove("api/src/a.py")
        self.assertIn("1 gone", self.run_it("check", t, code=1))

    def test_rename(self):
        t = self.stamped()
        self.git("api", "rm", "-q", "src/b.py")
        self.git("api", "mv", "src/a.py", "src/c.py")
        out = self.run_it("check", t, code=1)
        self.assertIn("gone     api/src/a.py", out)
        self.assertIn("renamed to src/c.py", out)

    def test_uncommitted_at_baseline_uses_hash(self):
        self.replace("api/src/a.py", "line 30\n", "dirty\n")
        t = self.stamped()
        self.run_it("check", t, code=0)
        self.commit("api")
        self.run_it("check", t, code=0)
        self.replace("api/src/a.py", "line 11\n", "other\n")
        self.assertIn("changed  api/src/a.py", self.run_it("check", t, code=1))

    def test_new_mention_of_key(self):
        t = self.stamped()
        self.write("api/src/new_job.py", "select * from orders_tbl\n")  # untracked
        out = self.run_it("check", t, code=1)
        self.assertIn("new mention of `orders_tbl` in api: src/new_job.py", out)

    def test_key_in_repo_outside_the_trace(self):
        t = self.stamped()
        self.write("web/src/page.py", "orders_tbl\n")
        self.assertIn("`orders_tbl` also appears in web", self.run_it("check", t, code=1))

    def test_free_text_commit_per_repo(self):
        self.write("web/src/z.py", "z\n")
        api, web = self.head("api"), self.commit("web")
        t = self.trace(head="commit: web %s (= origin/stg), api %s\n" % (web, api),
                       body="`api/src/a.py:3` `web/src/a.py:3`\n")
        self.assertIn("2 same", self.run_it("check", t, code=0))

    def test_no_baseline_is_unknown(self):
        out = self.run_it("check", self.trace(head="commit: default branch\n"), code=1)
        self.assertIn("1 unknown", out)

    def test_path_relative_to_inner_repo(self):
        sha = self.head("api")
        self.remove("web/src/a.py")
        t = self.trace(head="commit: %s\n" % sha, body="`src/a.py:3`\n")
        self.assertIn("1 same", self.run_it("check", t, code=0))

    def test_at_ref_per_repo(self):
        self.git("api", "branch", "stg")
        self.replace("api/src/a.py", "line 11\n", "other\n")
        self.commit("api")
        t = self.trace(body="`api/src/a.py:11` `web/src/a.py:3`\n")
        self.run_it("stamp", t, at="api=stg", code=0)
        self.run_it("check", t, at="api=stg", code=0)
        self.assertIn("changed  api/src/a.py", self.run_it("check", t, code=1))
        self.assertIn("has no ref", self.run_it("check", t, at="stg", code=2))


class StampTest(Base):
    def test_stamp_replaces_old_fields_and_keeps_the_body(self):
        t = self.trace(head="keys: orders_tbl\ncommit: old\nbaseline: api@0000000\n")
        self.run_it("stamp", t, code=0)
        self.run_it("stamp", t, code=0)
        text = self.read(t)
        self.assertEqual(text.count("baseline: "), 1)
        self.assertNotIn("commit:", text)
        self.assertNotIn("0000000", text)
        self.assertTrue(text.endswith("| 1 | `api/src/a.py:10-12` | x |\n"))

    def test_refuses_without_keys_or_with_missing_files(self):
        self.assertIn("keys", self.run_it("stamp", self.trace(head=""), code=2))
        self.assertIn("not found", self.run_it("stamp", self.trace(body="`api/src/nope.py:1`\n"), code=2))

    def test_folder_without_git(self):
        self.write("plain/x.py", CODE)
        t = self.trace(body="`plain/x.py:3`\n")
        self.run_it("stamp", t, code=0)
        self.run_it("check", t, code=0)
        self.replace("plain/x.py", "line 3\n", "other\n")
        self.run_it("check", t, code=1)


class FindTest(Base):
    def test_accents_ignored_and_header_wins(self):
        self.trace("refund", flow="Hoàn tiền", body="nhắc tới tạo đơn hàng `api/src/b.py:1`\n")
        self.trace("orders")
        out = self.run_it("find", "tao don hang", code=0)
        self.assertLess(out.index("orders.md"), out.index("refund.md"))

    def test_found_from_inside_a_repo_and_by_file(self):
        self.trace("orders")
        out = self.run_it("find", "src/a.py", root=os.path.join(self.ws, "api"), code=0)
        self.assertIn("orders.md", out)
        self.assertIn("## 4. Luồng kỹ thuật: src/a.py", out)

    def test_identical_copies_listed_once(self):
        self.trace("orders")
        self.trace("orders", base="api/.analysis/traces/")
        self.assertIn("1 trace(s), 1 match", self.run_it("find", "orders_tbl", code=0))

    def test_other_analysis_is_a_lead(self):
        self.write(".analysis/kb/flows/x.md", "# Thẻ\norders_tbl\n")
        out = self.run_it("find", "orders_tbl", code=0)
        self.assertIn("0 trace(s), 0 match", out)
        self.assertIn(".analysis/kb/flows/x.md", out)

    def test_nothing(self):
        self.assertIn("0 trace(s), 0 match", self.run_it("find", "abc", code=0))


if __name__ == "__main__":
    unittest.main()
