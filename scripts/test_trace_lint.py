#!/usr/bin/env python3
"""Tests for .claude/skills/flow-analyst/scripts/trace_lint.py. Run: python3 scripts/test_trace_lint.py"""

import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent / ".claude" / "skills" / "flow-analyst"
SCRIPT = SKILL / "scripts" / "trace_lint.py"

spec = importlib.util.spec_from_file_location("trace_lint", SCRIPT)
tl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tl)

REF = (SKILL / "reference.md").read_text(encoding="utf-8")
MECH = tl.compile_terms(tl.read_block(REF, "lint:mechanisms"))
VAGUE = tl.compile_terms(tl.read_block(REF, "lint:vague"))
CONCEPTS = tl.compile_terms(tl.read_block(REF, "lint:concepts"))
HINTS = tl.compile_terms(tl.read_block(REF, "lint:concept-hints"))
HEADINGS = tl.template_headings((SKILL / "templates" / "trace.md").read_text(encoding="utf-8"))
ALL_HEADINGS = "\n".join(
    "## {}. {}\n{}".format(i + 1, h.split(". ", 1)[-1], "Không có.\n" if "Khái niệm" in h else "")
    for i, h in enumerate(HEADINGS)
)


def run(body, with_headings=True):
    doc = body + ("\n" + ALL_HEADINGS if with_headings else "")
    return tl.lint(doc, MECH, VAGUE, HEADINGS, CONCEPTS, HINTS)


def rules(findings, level=None):
    return [f["rule"] for f in findings if level is None or f["level"] == level]


def mermaid(src):
    return "```mermaid\n" + src.strip() + "\n```\n"


class BlocksTest(unittest.TestCase):
    def test_reference_blocks_load(self):
        self.assertGreater(len(MECH), 20)
        self.assertGreater(len(VAGUE), 5)
        self.assertIn("1. Tóm tắt", HEADINGS)
        self.assertIn("2. Khái niệm then chốt", HEADINGS)
        self.assertGreater(len(CONCEPTS), 20)
        self.assertGreater(len(HINTS), 5)

    def test_example_is_clean(self):
        text = (SKILL / "templates" / "example.md").read_text(encoding="utf-8")
        self.assertEqual(tl.lint(text, MECH, VAGUE, HEADINGS, CONCEPTS, HINTS), [])


class FlowchartTest(unittest.TestCase):
    def test_unlabeled_edge(self):
        f = run(mermaid("flowchart LR\n  A --> B"))
        self.assertEqual(rules(f), ["T1"])

    def test_label_without_mechanism(self):
        f = run(mermaid("flowchart LR\n  A -->|xử lý| B"))
        self.assertEqual(rules(f), ["T1"])

    def test_labels_with_mechanism_pass(self):
        src = """flowchart LR
  subgraph web
    A["POST /x"]
  end
  A -->|HTTPS POST /orders, sync| B
  W -.->|db-queue: poll 5s| DB[(Postgres)]
  B -- publish order.created --> Q[[orders]]
  C == SQL SELECT ==> DB
  %% comment --> ignored
"""
        self.assertEqual(run(mermaid(src)), [])

    def test_chained_edges_each_checked(self):
        f = run(mermaid("flowchart LR\n  A -->|HTTP GET| B --> C"))
        self.assertEqual(rules(f), ["T1"])

    def test_other_diagram_types_ignored(self):
        self.assertEqual(run(mermaid("erDiagram\n  ORDER ||--o{ LINE : has")), [])


class SequenceTest(unittest.TestCase):
    def test_request_without_mechanism(self):
        f = run(mermaid("sequenceDiagram\n  A->>B: tạo đơn"))
        self.assertEqual(rules(f), ["T1"])

    def test_reply_is_not_checked(self):
        f = run(mermaid("sequenceDiagram\n  A->>B: HTTPS POST /orders (sync)\n  B-->>A: 201 created"))
        self.assertEqual(f, [])

    def test_async_message_checked(self):
        f = run(mermaid("sequenceDiagram\n  A-)Q: đơn mới"))
        self.assertEqual(rules(f), ["T1"])
        self.assertEqual(run(mermaid("sequenceDiagram\n  A-)Q: publish order.created")), [])


class TableTest(unittest.TestCase):
    TABLE = "| Bước | Ở đâu | Làm gì | Giao tiếp | Pattern |\n|---|---|---|---|---|\n"

    def test_empty_cell(self):
        f = run(self.TABLE + "| 1 | `a.py:1` | x | — | |\n")
        self.assertEqual(rules(f), ["T2"])

    def test_cell_without_mechanism(self):
        f = run(self.TABLE + "| 1 | `a.py:1` | x | sang service B | |\n")
        self.assertEqual(rules(f), ["T2"])

    def test_cell_with_mechanism(self):
        f = run(self.TABLE + "| 1 | `a.py:1` | x | `sync-api`: POST `/a|b`, timeout 5s | |\n")
        self.assertEqual(f, [])

    def test_other_tables_not_checked_for_t2(self):
        f = run("| Chỗ lưu | Ai ghi |\n|---|---|\n| bảng x | web |\n")
        self.assertEqual(f, [])

    def test_table_ends_at_blank_line(self):
        doc = self.TABLE + "| 1 | a | b | HTTP GET | |\n\n| Khác | Cột |\n|---|---|\n| x | y |\n"
        self.assertEqual(run(doc), [])


class VagueTest(unittest.TestCase):
    def test_vague_verb_warns(self):
        f = run("Service A gọi đến service B để lấy giá.\n")
        self.assertEqual(rules(f, "warning"), ["T3"])
        self.assertEqual(rules(f, "error"), [])

    def test_vague_verb_with_mechanism_ok(self):
        self.assertEqual(run("Service A gọi đến service B qua HTTPS GET /prices (sync).\n"), [])

    def test_sentence_level(self):
        f = run("Worker kết nối với Postgres qua pool. Sau đó nó gửi sang B.\n")
        self.assertEqual(rules(f, "warning"), ["T3"])

    def test_vague_in_table_cell(self):
        f = run("| Bước | Ghi chú |\n|---|---|\n| 1 | tương tác với kho |\n")
        self.assertEqual(rules(f, "warning"), ["T3"])

    def test_comments_and_code_ignored(self):
        doc = "<!-- A gọi đến B -->\n```python\n# gọi đến B\n```\n"
        self.assertEqual(run(doc), [])


class ConceptTest(unittest.TestCase):
    def test_hint_without_concept_warns(self):
        f = run("Hai worker có thể cùng lúc cập nhật số dư, lần sau ghi đè lần trước.\n")
        self.assertEqual(rules(f, "warning"), ["T5"])
        self.assertEqual(rules(f, "error"), [])

    def test_hint_with_concept_ok(self):
        self.assertEqual(run("Hai worker có thể cùng lúc cập nhật số dư: lost update.\n"), [])

    def test_prevented_concept_counts(self):
        self.assertEqual(run("Hai worker không lấy cùng lúc một job nhờ SKIP LOCKED.\n"), [])

    def test_table_row_checked_as_a_whole(self):
        doc = "| Bước | Ghi chú | Khái niệm |\n|---|---|---|\n| 3 | file bị ghi đè cùng key | idempotent |\n"
        self.assertEqual(run(doc), [])
        doc = "| Bước | Ghi chú |\n|---|---|\n| 3 | file bị ghi đè cùng key |\n"
        self.assertEqual(rules(run(doc), "warning"), ["T5"])

    def test_empty_concept_section_is_error(self):
        doc = "\n".join("## " + h + ("\n| Khái niệm | Ở đâu |\n|---|---|\n" if "Khái niệm" in h else "") for h in HEADINGS)
        f = run(doc, with_headings=False)
        self.assertEqual(rules(f), ["T6"])

    def test_concept_section_with_concept_ok(self):
        doc = "\n".join("## " + h + ("\n- Eventual consistency giữa web và worker.\n" if "Khái niệm" in h else "") for h in HEADINGS)
        self.assertEqual(run(doc, with_headings=False), [])


class HeadingTest(unittest.TestCase):
    def test_missing_headings(self):
        f = run("# Luồng: x\n## 1. Tóm tắt\n", with_headings=False)
        self.assertEqual(set(rules(f)), {"T4"})
        self.assertEqual(len(f), len(HEADINGS) - 1)

    def test_numbering_not_required(self):
        doc = "\n".join("## " + h.split(". ", 1)[-1] + ("\nKhông có." if "Khái niệm" in h else "") for h in HEADINGS)
        self.assertEqual(run(doc, with_headings=False), [])


class CliTest(unittest.TestCase):
    def test_exit_codes(self):
        with tempfile.TemporaryDirectory() as d:
            good = os.path.join(d, "good.md")
            bad = os.path.join(d, "bad.md")
            Path(good).write_text(ALL_HEADINGS, encoding="utf-8")
            Path(bad).write_text(mermaid("flowchart LR\n A --> B"), encoding="utf-8")
            r = subprocess.run([sys.executable, str(SCRIPT), good], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            r = subprocess.run([sys.executable, str(SCRIPT), bad], capture_output=True, text=True)
            self.assertEqual(r.returncode, 1)
            self.assertIn("T1", r.stdout)
            r = subprocess.run([sys.executable, str(SCRIPT), os.path.join(d, "none.md")], capture_output=True, text=True)
            self.assertEqual(r.returncode, 2)


if __name__ == "__main__":
    unittest.main()
