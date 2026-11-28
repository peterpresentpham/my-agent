---
name: grounding-check
description: Verify with a script that every file:line citation and quoted code snippet in a Markdown file (report, evidence ledger, questions, plan) really exists in the repo. Use after writing any document that makes claims about code, before handing it to the user.
---

# grounding-check

Run:

```bash
python3 <this skill dir>/scripts/verify_citations.py --root <repo root> <file.md> [file.md ...]
```

Options:
- `--slack N`: allow a quote to be off by up to N lines from the cited range (default 3).
- `--json`: print results as JSON.

For each Markdown file the script checks:
1. **Every citation** `path:line` or `path:line-line` (inside backticks, or on the first comment line of a code block): the file exists (relative to `--root`) and the lines are within the file's length.
2. **Every quote** attached to a citation:
   - a code block whose first line contains a citation, like `// src/a.ts:10-14`;
   - a code block or inline code right after a `Trích:` (or `Quote:`) line, when the citation is on the `Nguồn:` (or `Source:`) line just before it.

   Every line of the quote (whitespace normalized, `...` lines skipped) must appear in the real file within `[start − slack, end + slack]`.

Exit code: `0` when everything is correct, `1` on errors, `2` on wrong usage.

The script cannot check the *meaning* of a claim, only that the source is real. Checking meaning is the reviewer's job.

A code block with new code or a diff must not carry `path:line` on its first line (write `// path (diff)` instead), or it will be checked as a quote.

On errors:
- `FILE_NOT_FOUND`: wrong path. Find it again with Glob and fix the path relative to the repo root.
- `LINE_OUT_OF_RANGE`: line beyond the file's length. Reopen the file and take line numbers from the Read output.
- `SNIPPET_MISMATCH`: the quote does not match. Reopen that exact area and copy it verbatim. If the code changed since you read it, re-read and update the claim as well.

Log learning `evidence.wrong-line` for every error. If the claim turns out to rest on something never read, log `evidence.unread-claim`.
