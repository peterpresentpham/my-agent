#!/usr/bin/env python3
"""Tests for .claude/hooks/read-watch.py. Run: python3 scripts/test_read_watch.py"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".claude", "hooks", "read-watch.py")
SID = "sess-1"


class ReadWatchTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.store = os.path.join(self.tmp, "store")
        self.proj = os.path.join(self.tmp, "proj")
        os.makedirs(os.path.join(self.proj, "docs"))
        self.big = self.write("docs/outline.md", "line of outline text\n" * 2600)   # ~52k
        self.mid = self.write("docs/terms.md", "term: meaning here\n" * 700)        # ~13k
        self.small = self.write("small.txt", "a\nb\n")
        self.png = self.write("img.png", "z" * 5000)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def write(self, rel, text):
        p = os.path.join(self.proj, rel)
        with open(p, "w") as fh:
            fh.write(text)
        return p

    def hook(self, payload, env=None):
        data = dict({"session_id": SID, "cwd": self.proj}, **payload)
        e = dict(os.environ, READ_WATCH_DIR=self.store, **(env or {}))
        e.pop("READ_WATCH_NOTIFY", None)
        r = subprocess.run([sys.executable, HOOK], input=json.dumps(data), capture_output=True,
                           text=True, env=e, timeout=20)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(r.stderr, "")
        return r.stdout.strip()

    def read(self, path, agent=None, atype=None, **extra):
        p = {"hook_event_name": "PreToolUse", "tool_name": "Read", "tool_input": dict({"file_path": path}, **extra)}
        if agent:
            p.update(agent_id=agent, agent_type=atype or "general-purpose")
        self.assertEqual(self.hook(p), "", "PreToolUse must never print anything")

    def bash(self, cmd, agent=None):
        p = {"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": cmd}}
        if agent:
            p.update(agent_id=agent, agent_type="Explore")
        self.assertEqual(self.hook(p), "")

    def stop(self, env=None):
        out = self.hook({"hook_event_name": "Stop", "stop_hook_active": False}, env)
        return json.loads(out) if out else None

    def events(self):
        p = os.path.join(self.store, "sessions", SID + ".jsonl")
        if not os.path.exists(p):
            return []
        with open(p) as fh:
            return [json.loads(l) for l in fh]

    # ---- recording ----

    def test_records_whole_read_only(self):
        self.read(self.big)
        self.read(self.big, offset=1, limit=50)
        self.read(self.small)
        self.read(self.png)
        ev = self.events()
        self.assertEqual(len(ev), 1)
        e = ev[0]
        self.assertEqual((e["path"], e["agent"], e["type"], e["project"]), (self.big, "main", "main", "proj"))
        self.assertGreater(e["chars"], 50000)
        self.assertNotIn("cmd", e)

    def test_records_relative_path_and_subagent(self):
        self.read("docs/terms.md", agent="a1")
        e = self.events()[0]
        self.assertEqual((e["path"], e["agent"], e["type"]), (self.mid, "a1", "general-purpose"))

    def test_bash_cat_terminal_only(self):
        self.bash("cat docs/outline.md")
        self.bash("cd docs && cat terms.md")
        self.bash("cat docs/outline.md | grep x")
        self.bash("cat docs/outline.md > out.txt")
        self.bash("cat <<'EOF'\ncat docs/outline.md\nEOF")
        self.bash("head -n 50 docs/outline.md")
        self.bash("cat 'unterminated")
        self.assertEqual([e["path"] for e in self.events()], [self.big, self.mid])

    def test_bad_input_is_silent(self):
        e = dict(os.environ, READ_WATCH_DIR=self.store)
        for raw in ("not json", "[]", ""):
            r = subprocess.run([sys.executable, HOOK], input=raw, capture_output=True, text=True, env=e)
            self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "", ""))

    def test_session_file_size_cap(self):
        for _ in range(5):
            self.hook({"hook_event_name": "PreToolUse", "tool_name": "Read",
                       "tool_input": {"file_path": self.big}}, env={"READ_WATCH_MAX_BYTES": "300"})
        self.assertLessEqual(len(self.events()), 2)

    # ---- rules ----

    def test_no_findings_no_output(self):
        self.read(self.mid)
        self.read(self.mid, agent="a1")  # main + a1 = 2 contexts < FANOUT_AGENTS
        self.assertIsNone(self.stop())

    def test_fanout(self):
        for a in ("a1", "a2", "a3"):
            self.read(self.big, agent=a)
        msg = self.stop()["systemMessage"]
        self.assertIn("[fanout] 3 agents", msg)
        self.assertIn("docs/outline.md", msg)
        self.assertNotIn("[big]", msg, "big is not repeated for a fanout file")

    def test_fanout_needs_large_file(self):
        self.write("docs/note.md", "n\n" * 2500)  # 5k chars, under FANOUT_CHARS
        for a in ("a1", "a2", "a3"):
            self.read(os.path.join(self.proj, "docs/note.md"), agent=a)
        self.assertIsNone(self.stop())

    def test_reread_unchanged(self):
        self.read(self.mid)
        self.read(self.mid)
        msg = self.stop()["systemMessage"]
        self.assertIn("[reread] main conversation re-read docs/terms.md 1 more time", msg)

    def test_reread_after_change_is_fine(self):
        self.read(self.mid)
        time.sleep(0.01)
        self.write("docs/terms.md", "term: meaning here\n" * 701)
        self.read(self.mid)
        self.assertIsNone(self.stop())

    def test_reread_after_compact_is_fine(self):
        self.read(self.mid)
        self.hook({"hook_event_name": "PreCompact", "trigger": "auto"})
        self.read(self.mid)
        self.assertIsNone(self.stop())

    def test_reread_by_other_agent_is_not_reread(self):
        self.read(self.mid)
        self.read(self.mid, agent="a1")
        self.assertIsNone(self.stop())

    def test_big(self):
        self.read(self.big)
        self.assertIn("[big] docs/outline.md was read whole", self.stop()["systemMessage"])

    def test_heavy(self):
        self.read(self.mid, agent="a1")
        out = self.stop(env={"READ_WATCH_HEAVY_CHARS": "10000"})
        self.assertIn("[heavy] subagent general-purpose (a1)", out["systemMessage"])

    # ---- notification ----

    def test_each_finding_shown_once(self):
        self.read(self.mid)
        self.read(self.mid)
        self.assertIsNotNone(self.stop())
        self.assertIsNone(self.stop())
        self.read(self.big)
        msg = self.stop()["systemMessage"]
        self.assertIn("1 new finding", msg)
        self.assertIn("[big]", msg)
        self.assertNotIn("[reread]", msg)

    def test_stop_output_is_only_system_message(self):
        self.read(self.big)
        out = self.stop()
        self.assertEqual(set(out), {"systemMessage"}, "must not block or add context")

    def test_cleanup_old_sessions(self):
        old = os.path.join(self.store, "sessions", "old.jsonl")
        os.makedirs(os.path.dirname(old))
        with open(old, "w") as fh:
            fh.write("{}\n")
        t = time.time() - 40 * 86400
        os.utime(old, (t, t))
        self.stop()
        self.assertFalse(os.path.exists(old))
        self.assertTrue(os.path.exists(os.path.join(self.store, ".last-cleanup")))


if __name__ == "__main__":
    unittest.main(verbosity=1)
