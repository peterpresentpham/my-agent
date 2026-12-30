#!/usr/bin/env python3
"""Tests for scripts/install.sh. Run: python3 scripts/test_install.py

Every run uses temporary config dirs and a temporary HOME, never the real ones.
"""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SCRIPT = REPO / "scripts" / "install.sh"
SKILLS = {"skills/" + p.parent.name for p in (REPO / ".claude/skills").glob("*/SKILL.md")}
AGENTS = {"agents/" + p.stem for p in (REPO / ".claude/agents").glob("*.md")}
FLOW = {"skills/flow-analyst", "agents/flow-reviewer", "skills/clarify-questions", "skills/grounding-check",
        "skills/self-improvement"}


class InstallTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve()
        self.cfg = self.home / "default config"  # a space, on purpose
        self.cfg.mkdir()

    def run_it(self, *args, code=0, stdin=""):
        env = dict(os.environ, HOME=str(self.home), CLAUDE_CONFIG_DIR=str(self.cfg))
        done = subprocess.run(["bash", str(SCRIPT), *args], input=stdin, env=env,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
        self.assertEqual(done.returncode, code, done.stdout)
        return done.stdout

    def have(self, cfg=None):
        cfg = cfg or self.cfg
        found = {"skills/" + p.name for p in cfg.glob("skills/*")}
        return found | {"agents/" + p.stem for p in cfg.glob("agents/*.md")}

    def test_default_installs_and_uninstalls_everything(self):
        self.run_it()
        self.assertEqual(self.have(), SKILLS | AGENTS)
        self.assertIn("ok ", self.run_it())
        self.run_it("--uninstall")
        self.assertEqual(self.have(), set())

    def test_name_brings_dependencies(self):
        self.run_it("flow-analyst")
        self.assertEqual(self.have(), FLOW)

    def test_no_deps_warns(self):
        out = self.run_it("--no-deps", "flow-analyst")
        self.assertEqual(self.have(), {"skills/flow-analyst"})
        self.assertIn("warning: skills/flow-analyst needs", out)

    def test_name_in_both_kinds_and_one_kind(self):
        self.run_it("--no-deps", "code-recon")
        self.assertEqual(self.have(), {"skills/code-recon", "agents/code-recon"})
        self.run_it("--uninstall", "--no-deps", "agents/code-recon")
        self.assertEqual(self.have(), {"skills/code-recon"})

    def test_groups(self):
        self.run_it("--agents", "--no-deps")
        self.assertEqual(self.have(), AGENTS)
        self.run_it("--uninstall")
        self.run_it("--skills", "--no-deps")
        self.assertEqual(self.have(), SKILLS)
        self.run_it("--uninstall")
        self.run_it("--main")
        self.assertLessEqual({"skills/translate-vi", "skills/code-planner"}, self.have())

    def test_except(self):
        self.run_it("--except", "translate-vi", "--except=draw-mermaid")
        self.assertEqual(self.have(), (SKILLS | AGENTS) - {"skills/translate-vi", "skills/draw-mermaid"})
        self.run_it("--uninstall", "--except", "flow-analyst")
        self.assertEqual(self.have(), FLOW)

    def test_uninstall_keeps_what_others_need(self):
        self.run_it("flow-analyst", "impact-analyst", "translate-vi")
        out = self.run_it("--uninstall", "impact-analyst")
        self.assertIn("KEEP", out)
        self.assertEqual(self.have(), FLOW | {"skills/translate-vi", "agents/translation-reviewer",
                                              "skills/self-improvement"})

    def test_several_configs(self):
        one, two = self.home / "one", self.home / "two"
        one.mkdir(), two.mkdir()
        self.run_it("--config", str(one), "--config=~/two", "draw-mermaid")
        for cfg in (one, two):
            self.assertEqual(self.have(cfg), {"skills/draw-mermaid"})
        self.assertEqual(self.have(), set())

    def test_pick(self):
        out = self.run_it("--pick", stdin="1, flow-analyst\n")
        self.assertIn(" 1  [ ] skills/code-analyst", out)
        self.assertLessEqual(FLOW | {"skills/code-analyst"}, self.have())
        self.run_it("--uninstall", "--pick", stdin="all\n")
        self.assertEqual(self.have(), set())
        self.assertIn("Cancelled", self.run_it("--pick", stdin="\n"))
        self.assertIn("Cancelled", self.run_it("--pick"))
        for bad in ("99", "0", "nope", "1 *"):
            self.run_it("--pick", stdin=bad + "\n", code=2)
        self.assertEqual(self.have(), set())

    def test_dry_run_list_and_help_change_nothing(self):
        self.run_it("--dry-run")
        self.run_it("--help", "--uninstall")
        out = self.run_it("--list", "flow-analyst")
        self.assertIn("[ ] skills/flow-analyst", out)
        self.assertNotIn("translate-vi", out)
        self.assertEqual(self.have(), set())

    def test_wrong_usage_changes_nothing(self):
        for args in (["flow-analyst", "typo"], ["--except", "typo"], ["--except"], ["--config"],
                     ["--config", str(self.home / "missing")], ["--bogus"], ["--list", "--uninstall"],
                     ["--pick", "flow-analyst"], ["--except", "--dry-run"]):
            with self.subTest(args=args):
                self.run_it(*args, code=2)
                self.assertEqual(self.have(), set())
        self.assertFalse((self.home / "missing").exists())

    def test_never_replaces_what_it_did_not_create(self):
        mine = self.cfg / "skills" / "draw-mermaid"
        mine.mkdir(parents=True)
        self.assertIn("SKIP", self.run_it("draw-mermaid"))
        self.run_it("--uninstall")
        self.assertTrue(mine.is_dir() and not mine.is_symlink())


if __name__ == "__main__":
    unittest.main()
