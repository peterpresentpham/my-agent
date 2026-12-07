#!/usr/bin/env python3
"""Tests for .claude/hooks/read-guard.py. Run: python3 scripts/test_read_guard.py"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".claude", "hooks", "read-guard.py")


class ReadGuardTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.big = os.path.join(cls.tmp, "big.md")
        with open(cls.big, "w") as fh:
            fh.write("".join("line %d\n" % i for i in range(1, 801)))
        cls.small = os.path.join(cls.tmp, "small.txt")
        with open(cls.small, "w") as fh:
            fh.write("a\nb\nc\n")
        cls.wide = os.path.join(cls.tmp, "wide.css")  # few lines, many chars
        with open(cls.wide, "w") as fh:
            fh.write(("x" * 5000 + "\n") * 5)
        cls.spaced = os.path.join(cls.tmp, "dir with space")
        os.makedirs(cls.spaced)
        with open(os.path.join(cls.spaced, "big.md"), "w") as fh:
            fh.write("y\n" * 900)
        cls.png = os.path.join(cls.tmp, "img.png")
        with open(cls.png, "w") as fh:
            fh.write("z\n" * 2000)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def run_hook(self, tool, inp, mode="block", agent=None, raw=None):
        self.log = os.path.join(self.tmp, "log-%s.jsonl" % self.id().split(".")[-1])
        env = dict(os.environ, READ_GUARD_MODE=mode, READ_GUARD_LOG=self.log)
        for k in ("READ_GUARD_MAX_LINES", "READ_GUARD_MAX_CHARS", "READ_GUARD_EXEMPT"):
            env.pop(k, None)
        data = {"tool_name": tool, "tool_input": inp, "cwd": self.tmp, "session_id": "t"}
        if agent:
            data["agent_type"] = agent
        p = subprocess.run([sys.executable, HOOK], input=raw if raw is not None else json.dumps(data),
                           capture_output=True, text=True, env=env)
        self.assertEqual(p.returncode, 0, p.stderr)
        return json.loads(p.stdout)["hookSpecificOutput"]["permissionDecision"] if p.stdout.strip() else None

    def log_actions(self):
        if not os.path.exists(self.log):
            return []
        with open(self.log) as fh:
            return [json.loads(x)["action"] for x in fh]

    # Read
    def test_read_big_full_denied(self):
        self.assertEqual(self.run_hook("Read", {"file_path": self.big}), "deny")

    def test_read_big_ranged_allowed(self):
        self.assertIsNone(self.run_hook("Read", {"file_path": self.big, "offset": 1, "limit": 100}))

    def test_read_allow_large(self):
        self.assertIsNone(self.run_hook("Read", {"file_path": self.big, "allow_large": True}))

    def test_read_small(self):
        self.assertIsNone(self.run_hook("Read", {"file_path": self.small}))

    def test_read_wide_chars(self):
        self.assertEqual(self.run_hook("Read", {"file_path": self.wide}), "deny")

    def test_read_relative_path(self):
        self.assertEqual(self.run_hook("Read", {"file_path": "big.md"}), "deny")

    def test_read_binary_ext(self):
        self.assertIsNone(self.run_hook("Read", {"file_path": self.png}))

    def test_read_missing_file(self):
        self.assertIsNone(self.run_hook("Read", {"file_path": "/no/such/file"}))

    # Bash cat
    def test_cat_big(self):
        self.assertEqual(self.run_hook("Bash", {"command": "cat %s" % self.big}), "deny")

    def test_cat_small(self):
        self.assertIsNone(self.run_hook("Bash", {"command": "cat %s" % self.small}))

    def test_cat_several_small_sum(self):
        self.assertIsNone(self.run_hook("Bash", {"command": "cat small.txt small.txt"}))

    def test_cat_in_pipe(self):
        self.assertIsNone(self.run_hook("Bash", {"command": "cat %s | grep line" % self.big}))

    def test_cat_pipe_no_spaces(self):
        self.assertIsNone(self.run_hook("Bash", {"command": "cat big.md|wc -l"}))

    def test_cat_redirect(self):
        self.assertIsNone(self.run_hook("Bash", {"command": "cat big.md > out.md"}))

    def test_cat_stderr_redirect_still_big(self):
        self.assertEqual(self.run_hook("Bash", {"command": "cat big.md 2>/dev/null"}), "deny")

    def test_heredoc(self):
        self.assertIsNone(self.run_hook("Bash", {"command": "cat <<'EOF' > x\nhello\nEOF"}))

    def test_cd_then_cat(self):
        self.assertEqual(self.run_hook("Bash", {"command": "cd '%s' && cat big.md" % self.spaced}), "deny")

    def test_quoted_path_with_space(self):
        self.assertEqual(self.run_hook("Bash", {"command": "cat '%s/big.md'" % self.spaced}), "deny")

    def test_escape(self):
        self.assertIsNone(self.run_hook("Bash", {"command": "cat big.md  # full-read: need whole chapter"}))
        self.assertEqual(self.log_actions(), ["escape"])

    # head / tail / sed
    def test_head_small_n(self):
        self.assertIsNone(self.run_hook("Bash", {"command": "head -n 50 big.md"}))

    def test_head_large_n(self):
        self.assertEqual(self.run_hook("Bash", {"command": "head -n 600 big.md"}), "deny")

    def test_tail_dash_number(self):
        self.assertEqual(self.run_hook("Bash", {"command": "tail -500 big.md"}), "deny")

    def test_sed_range_small(self):
        self.assertIsNone(self.run_hook("Bash", {"command": "sed -n '100,250p' big.md"}))

    def test_sed_range_large(self):
        self.assertEqual(self.run_hook("Bash", {"command": "sed -n '1,700p' big.md"}), "deny")

    # agents, modes, robustness
    def test_exempt_agent(self):
        self.assertIsNone(self.run_hook("Read", {"file_path": self.big}, agent="analysis-reviewer"))
        self.assertEqual(self.log_actions(), ["exempt"])

    def test_other_agent_not_exempt(self):
        self.assertEqual(self.run_hook("Read", {"file_path": self.big}, agent="code-recon"), "deny")

    def test_log_mode_never_blocks(self):
        self.assertIsNone(self.run_hook("Bash", {"command": "cat big.md"}, mode="log"))
        self.assertEqual(self.log_actions(), ["would_block"])

    def test_bad_json(self):
        self.assertIsNone(self.run_hook("Read", {}, raw="not json"))

    def test_unbalanced_quotes(self):
        self.assertIsNone(self.run_hook("Bash", {"command": "cat 'big.md"}))

    def test_other_tool(self):
        self.assertIsNone(self.run_hook("Write", {"file_path": self.big, "content": "x"}))

    def test_other_command(self):
        self.assertIsNone(self.run_hook("Bash", {"command": "grep -rn line ."}))


if __name__ == "__main__":
    unittest.main(verbosity=1)
