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
- `--fix`: correct mechanical errors in place, then check again: a quote found at exactly one other place gets its line numbers rewritten; a bare or shortened path matching exactly one file gets its full path. Never use it on a file holding the user's answers.

For each Markdown file the script checks:
1. **Every citation** `path:line` or `path:line-line` (inside backticks, or on the first comment line of a code block): the file exists (relative to `--root`) and the lines are within the file's length.
2. **Every quote** attached to a citation:
   - a code block whose first line contains a citation, like `// src/a.ts:10-14`;
   - a code block or inline code right after a `Trích:` (or `Quote:`) line, when the citation is on the `Nguồn:` (or `Source:`) line just before it.

   Every line of the quote (whitespace normalized, `...` lines skipped) must appear in the real file within `[start − slack, end + slack]`.

Exit code: `0` when everything is correct, `1` on errors, `2` on wrong usage.

The script cannot check the *meaning* of a claim, only that the source is real. Checking meaning is the reviewer's job.

A code block with new code or a diff must not carry `path:line` on its first line (write `// path (diff)` instead), or it will be checked as a quote.

Run with `--fix` first; what remains needs a look. On errors:
- `FILE_NOT_FOUND`: wrong path. The message suggests full paths when the file name exists; pick the right one, or find it with Glob.
- `LINE_OUT_OF_RANGE`: line beyond the file's length. Reopen the file and take line numbers from the Read output.
- `SNIPPET_MISMATCH`: the quote does not match. If the message says "found at", the line numbers were wrong (`--fix` does this when the match is unique). Otherwise reopen that exact area and copy it verbatim. If the code changed since you read it, re-read and update the claim as well.

Log learning `evidence.wrong-line` for every error `--fix` could not correct (fixes it made are not learnings). If the claim turns out to rest on something never read, log `evidence.unread-claim`.
