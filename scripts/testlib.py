"""Shared by the tests in this folder: a temporary workspace with two git repos."""

import os
import shutil
import subprocess
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CODE = "".join("line %d\n" % i for i in range(1, 41))


def skill_script(skill, name):
    return os.path.join(REPO, ".claude", "skills", skill, "scripts", name)


class WorkspaceTest(unittest.TestCase):
    """self.ws holds two repos, api and web; traces are written at the workspace level."""

    def setUp(self):
        top = os.path.realpath(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, top, True)
        self.ws = os.path.join(top, "ws")  # nested, so tests running in parallel are not its neighbours
        for repo in ("api", "web"):
            self.write(repo + "/src/a.py", CODE)
            self.write(repo + "/src/b.py", CODE)
            self.write(repo + "/name.txt", repo)  # else both repos can get the same commit id
            self.git(repo, "init", "-q")
            self.commit(repo)

    def write(self, rel, text):
        p = os.path.join(self.ws, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(text)
        return p

    def read(self, rel):
        with open(os.path.join(self.ws, rel), encoding="utf-8") as fh:
            return fh.read()

    def remove(self, rel):
        os.remove(os.path.join(self.ws, rel))

    def replace(self, rel, old, new):
        text = self.read(rel)
        self.assertIn(old, text)
        self.write(rel, text.replace(old, new, 1))

    def set_line(self, rel, number, text):
        lines = self.read(rel).split("\n")
        lines[number - 1] = text
        self.write(rel, "\n".join(lines))

    def git(self, repo, *args):
        return subprocess.run(["git", "-C", os.path.join(self.ws, repo), "-c", "user.name=t",
                               "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false"] + list(args),
                              check=True, capture_output=True, text=True).stdout.strip()

    def head(self, repo):
        return self.git(repo, "rev-parse", "--short", "HEAD")

    def commit(self, repo):
        self.git(repo, "add", "-A")
        self.git(repo, "commit", "-qm", "x")
        return self.head(repo)

    def trace(self, slug="orders", head="keys: orders_tbl\n", body="| 1 | `api/src/a.py:10-12` | x |\n",
              flow="Tạo đơn hàng", base=".analysis/traces/"):
        return self.write(base + slug + ".md", "---\nflow: %s\n%sstatus: reviewed\n---\n\n# Luồng: %s\n\n"
                          "## 4. Luồng kỹ thuật\n\n%s" % (flow, head, flow, body))
