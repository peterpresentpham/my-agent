#!/usr/bin/env python3
"""Mechanical checks for a flow-analyst trace document.

Rules:
  T1  error    every flowchart edge has a label naming a mechanism; every
               sequenceDiagram request message (->>, -), -x, ->, and their
               dashed async forms except replies -->> and -->) names one
  T2  error    every cell of a "Giao tiếp" table column is filled and names
               a mechanism
  T3  warning  a sentence or table cell with a vague verb ("gọi đến",
               "kết nối với", ...) and no mechanism keyword
  T4  error    every "## " heading of the template is present
  T5  warning  a sentence or table row describing concurrency or consistency
               ("cùng lúc", "ghi đè", "chưa cập nhật", ...) names no concept
  T6  error    section "Khái niệm then chốt" names no concept and does not
               say "Không có" / "Không thấy"

Mechanism keywords, vague verbs, concept names and concept hints come from
the ```lint:mechanisms, ```lint:vague, ```lint:concepts and
```lint:concept-hints blocks of reference.md; required headings come from
templates/trace.md. Text inside HTML comments is ignored.

Exit code: 0 clean (warnings allowed), 1 errors, 2 usage error.
"""
import argparse
import json
import re
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
DEFAULT_REFERENCE = SKILL_DIR / "reference.md"
DEFAULT_TEMPLATE = SKILL_DIR / "templates" / "trace.md"

FLOW_SKIP = re.compile(
    r"^\s*(%%|subgraph\b|end\b|classDef\b|class\b|style\b|linkStyle\b|click\b|direction\b)"
)
# "A -- text --> B", "A -. text .-> B", "A == text ==> B", "A -- text --- B"
TEXT_LABEL = re.compile(r"(?<![-.=<])(--|-\.|==)\s+(.+?)\s+(-{2,}>|\.+->|={2,}>|-{3,})")
EDGE = re.compile(r"<?(?:-{2,}>|-\.+->|={2,}>|-{3,}|-\.+-(?!>)|--[ox](?![\w]))")
SEQ_MSG = re.compile(
    r"^\s*[^:%]+?\s*(-->>|->>|--\)|-\)|--x|-x|-->|->)\s*[+-]?\s*[^:]+?:\s*(.*)$"
)
SEQ_REPLY = {"-->>", "-->"}
SENTENCE_SPLIT = re.compile(r"(?<=[.!?;])\s+")
CONCEPT_SECTION = "khái niệm then chốt"
NONE_MARKERS = re.compile(r"không có|không thấy", re.I)


def read_block(text, name):
    m = re.search(r"^```" + re.escape(name) + r"\s*\n(.*?)^```", text, re.S | re.M)
    if not m:
        return []
    items = []
    for line in m.group(1).splitlines():
        line = line.split("#", 1)[0].strip() if line.lstrip().startswith("#") else line.strip()
        if line:
            items.append(line)
    return items


def compile_terms(terms):
    compiled = []
    for t in terms:
        if re.fullmatch(r"[A-Za-z0-9 _\-]+", t):
            compiled.append(re.compile(r"(?<![A-Za-z0-9_])" + re.escape(t) + r"(?![A-Za-z0-9_])", re.I))
        else:
            compiled.append(re.compile(re.escape(t), re.I))
    return compiled


def has_any(text, patterns):
    return any(p.search(text) for p in patterns)


def strip_comments(text):
    """Blank out HTML comments, keeping line numbers."""
    return re.sub(r"<!--.*?-->", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)


def norm_heading(h):
    return re.sub(r"^\d+(\.\d+)*\.?\s*", "", h.strip()).strip().lower()


def template_headings(template_text):
    text = strip_comments(template_text)
    out = []
    in_code = False
    for line in text.splitlines():
        if line.startswith("```"):
            in_code = not in_code
            continue
        if not in_code and line.startswith("## "):
            out.append(line[3:].strip())
    return out


def split_row(line):
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    # split on pipes that are not inside backticks
    cells, buf, tick = [], [], False
    for ch in s:
        if ch == "`":
            tick = not tick
        if ch == "|" and not tick:
            cells.append("".join(buf).strip())
            buf = []
        else:
            buf.append(ch)
    cells.append("".join(buf).strip())
    return cells


def is_separator(line):
    return bool(re.fullmatch(r"\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*", line))


def lint(doc_text, mechanisms, vague, headings, concepts=None, hints=None):
    findings = []

    def add(line, level, rule, msg):
        findings.append({"line": line, "level": level, "rule": rule, "message": msg})

    text = strip_comments(doc_text)
    lines = text.splitlines()

    fence = None          # None, or the info string of the open fence
    diagram = None        # "flow" | "seq" | None inside a mermaid block
    table_col = None      # index of the "Giao tiếp" column in the current table
    prose = []            # (line_no, text) outside code blocks
    section = None        # normalized title of the current "## " section
    concept_text = []     # text of the "Khái niệm then chốt" section
    hint_units = []       # (line_no, text) checked by T5: table rows and sentences

    for i, raw in enumerate(lines, 1):
        stripped = raw.strip()
        if stripped.startswith("```"):
            if fence is None:
                fence = stripped[3:].strip().lower()
                diagram = None
            else:
                fence = None
                diagram = None
            table_col = None
            continue

        if fence is not None:
            if fence != "mermaid" or not stripped:
                continue
            if diagram is None:
                if re.match(r"(flowchart|graph)\b", stripped):
                    diagram = "flow"
                elif stripped.startswith("sequenceDiagram"):
                    diagram = "seq"
                else:
                    diagram = "other"
                continue
            if diagram == "flow":
                if FLOW_SKIP.match(stripped):
                    continue
                line = TEXT_LABEL.sub(lambda m: "-->|" + m.group(2) + "|", stripped)
                for m in EDGE.finditer(line):
                    rest = line[m.end():].lstrip()
                    label = None
                    if rest.startswith("|"):
                        end = rest.find("|", 1)
                        if end > 0:
                            label = rest[1:end].strip().strip('"')
                    if not label:
                        add(i, "error", "T1", "flowchart edge without a label: " + stripped)
                    elif not has_any(label, mechanisms):
                        add(i, "error", "T1", "edge label names no mechanism: |" + label + "|")
            elif diagram == "seq":
                m = SEQ_MSG.match(stripped)
                if m and m.group(1) not in SEQ_REPLY:
                    msg = m.group(2).strip()
                    if not has_any(msg, mechanisms):
                        add(i, "error", "T1", "sequence message names no mechanism: " + stripped)
            continue

        # outside code blocks
        if raw.startswith("## "):
            section = norm_heading(raw[3:])
        elif section == CONCEPT_SECTION and stripped:
            concept_text.append(stripped)
        if stripped.startswith("|"):
            cells = split_row(stripped)
            if is_separator(stripped):
                continue
            if table_col is None and any(c.strip().lower() == "giao tiếp" for c in cells):
                table_col = [c.strip().lower() for c in cells].index("giao tiếp")
                continue
            if table_col is not None:
                cell = cells[table_col] if table_col < len(cells) else ""
                if cell.strip() in ("", "-", "—", "–"):
                    add(i, "error", "T2", "empty \"Giao tiếp\" cell")
                elif not has_any(cell, mechanisms):
                    add(i, "error", "T2", "\"Giao tiếp\" cell names no mechanism: " + cell)
            for c in cells:
                prose.append((i, c))
            hint_units.append((i, " | ".join(cells)))
            continue
        table_col = None
        if stripped:
            for part in SENTENCE_SPLIT.split(stripped):
                prose.append((i, part))
                hint_units.append((i, part))

    for line_no, unit in prose:
        if has_any(unit, vague) and not has_any(unit, mechanisms):
            add(line_no, "warning", "T3", "vague verb without a mechanism: " + unit[:120])
    if hints and concepts:
        for line_no, unit in hint_units:
            if has_any(unit, hints) and not has_any(unit, concepts):
                add(line_no, "warning", "T5", "concurrency/consistency described without a concept name: " + unit[:120])

    present = set()
    for i, raw in enumerate(lines, 1):
        if raw.startswith("## "):
            present.add(norm_heading(raw[3:]))
    for h in headings:
        if norm_heading(h) not in present:
            add(0, "error", "T4", "missing heading: ## " + h)

    if concepts and CONCEPT_SECTION in present:
        body = "\n".join(concept_text)
        if not has_any(body, concepts) and not NONE_MARKERS.search(body):
            add(0, "error", "T6", "section \"Khái niệm then chốt\" names no concept and does not say \"Không có\"")

    findings.sort(key=lambda f: (f["line"], f["rule"]))
    return findings


def main(argv=None):
    ap = argparse.ArgumentParser(description="Lint a flow-analyst trace document.")
    ap.add_argument("docs", nargs="+", help="trace Markdown file(s)")
    ap.add_argument("--reference", default=str(DEFAULT_REFERENCE), help="reference.md with lint blocks")
    ap.add_argument("--template", default=str(DEFAULT_TEMPLATE), help="template whose ## headings are required")
    ap.add_argument("--json", action="store_true", help="print findings as JSON")
    args = ap.parse_args(argv)

    try:
        ref_text = Path(args.reference).read_text(encoding="utf-8")
        tpl_text = Path(args.template).read_text(encoding="utf-8")
    except OSError as e:
        print("error: " + str(e), file=sys.stderr)
        return 2
    mech_terms = read_block(ref_text, "lint:mechanisms")
    vague_terms = read_block(ref_text, "lint:vague")
    concept_terms = read_block(ref_text, "lint:concepts")
    hint_terms = read_block(ref_text, "lint:concept-hints")
    if not (mech_terms and vague_terms and concept_terms and hint_terms):
        print("error: a lint: block (mechanisms, vague, concepts, concept-hints) is missing in "
              + args.reference, file=sys.stderr)
        return 2
    mechanisms = compile_terms(mech_terms)
    vague = compile_terms(vague_terms)
    concepts = compile_terms(concept_terms)
    hints = compile_terms(hint_terms)
    headings = template_headings(tpl_text)

    results = {}
    errors = 0
    for d in args.docs:
        try:
            text = Path(d).read_text(encoding="utf-8")
        except OSError as e:
            print("error: " + str(e), file=sys.stderr)
            return 2
        f = lint(text, mechanisms, vague, headings, concepts, hints)
        results[d] = f
        errors += sum(1 for x in f if x["level"] == "error")

    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        for d, f in results.items():
            for x in f:
                loc = d + (":" + str(x["line"]) if x["line"] else "")
                print("{}: {} {} {}".format(loc, x["level"], x["rule"], x["message"]))
            n_err = sum(1 for x in f if x["level"] == "error")
            n_warn = len(f) - n_err
            print("{}: {} error(s), {} warning(s)".format(d, n_err, n_warn))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
