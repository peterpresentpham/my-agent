# Lite mode (`mode: lite`)

Goal: spend far fewer tokens by **asking the user where to look, then reading little**. The trade-off the user accepts: less coverage, more questions, no independent review. These rules override `SKILL.md` and skill `clarify-questions` where they differ; everything else still applies.

**Never traded away:**
- No claim about code you have not read. Less reading means **more `giả định` and "Chưa dò" entries**, not more guessing.
- The evidence ledger, P4a (citation script), and the grep for users of shared code you propose to change.
- Waiting for group-A answers, and never altering what the user wrote.

Never choose lite yourself, and never leave it yourself: if the budget is not enough, say what is missing and let the user decide.

## P0 Intake, then ask for context first

1. Write `01-intake.md` with `mode: lite` and 1–3 research questions. Do not explore code. You may read `REPO_MAP.md` and run up to 2 searches that return file names only, to make your questions concrete.
2. Fill "Ngữ cảnh cần bạn cung cấp" in `01-intake.md` with **at most 5** short questions whose answers cut down reading. Skip whatever the user already said. Pick from:
   - why the task is needed (this replaces A0);
   - where it lives: screen, route, API, table, file or directory, or a similar feature to copy;
   - the main flow, and anything indirect: events, jobs, webhooks, other services;
   - what is out of scope, and what must not break;
   - known constraints, or decisions already made.

   Say that "không biết" is a fine answer. These questions only locate code and intent, so they need no code, options or recommendation, but must be understandable on their own. No reader test.
3. If the task touches payments, permissions, deleting or migrating data, or a public API, warn in one line that lite may miss serious risks and suggest full mode. The user decides.
4. Print the questions and the file path. **⏸ Stop and wait** for answers in chat or in the slots (same slot rules as `clarify-questions`; copy chat answers verbatim into empty slots). "không biết" and "bỏ qua" count as answers; an empty slot does not. Ask nothing and do not stop if the user already gave enough context.

What the user says about the code is a **pointer, not evidence**: open the place to confirm it, or label it `giả định (người dùng cho biết)`. If the code contradicts it, tell the user.

Still no anchor? Let recon search for one within its budget.

## P1 Recon

- **Who:** if the user named at most 3 files, do it yourself. Otherwise use **one** `code-recon` subagent with the Agent tool's `model: sonnet` override (if unavailable, use the default model and say so). Never run several in parallel.
- **Prompt:** as in `SKILL.md`, plus the literal line `MODE: lite`, and the user's pointers (marked as unverified). Do not include their preferred solution.
- **Budget:** section "Lite budget" of skill `code-recon`. It applies to you too when you do recon yourself.
- **At most one targeted pass** after that for the whole task (including after P2 answers): one specific question, at most 3 more files and 8 tool calls, written to `02-evidence-2.md` with E# continuing. Use it only when the answer changes the solution and the user cannot answer. Anything else goes to a question, a `giả định` or "Chưa dò". Tell the user when this pass has been used.
- Outside recon, open a file only to fix a citation or check one claim the solution depends on (at most 3 files).

## P2 Clarify

- Rule 1 becomes: ask when the answer changes the solution **and** you cannot find it within the budget. You may ask about how the system works if the user probably knows; say what you did not read. **At most 8** group-A questions. Do not repeat P0 questions.
- Keep the question format, with "Vì sao quan trọng", a recommendation and 2–3 options. Include a code block only for code that was read. If there is not enough evidence to recommend, write "**Đề xuất: chưa đủ căn cứ.**"; "ok" and "ok hết" then do not answer that question.
- If the user answers "không biết", use the targeted pass if it is still available. Otherwise set `**Đã chốt:**` to the safest assumption, labelled "giả định, chưa xác nhận", and carry it into the report's risks. If no assumption is safe, stop and suggest full mode.
- Scan table: only the `Một phần` and `Thiếu` rows. Skip group C unless it is critical.
- **No `question-reader`.** Check each question yourself once against rule 2 of `clarify-questions`.
- In chat, print "Cách hiểu task", one line per A question (with its recommendation), a one-line summary of B, and the file path. Do not repeat the full file.

## P3 Design

- One approach (the smallest safe change). Add one line on an alternative only if it is genuinely better in some situation. Skip the comparison table.
- Keep the report short: current state only for the parts the solution touches. Use a diagram only where text is unclear. For "Test hiện có", write "chưa kiểm tra" if tests were not searched; never write "Không có test" without searching.
- For each shared function, API, table or component you change, search for its users and list the files. Opening them is optional; mark unopened ones "chưa đọc".
- Set `mode: lite` in the frontmatter and fill section 9 "Giới hạn của lần phân tích" (also for `status` tasks): what was read, what was not (from "Chưa dò" and the skipped steps), and what that could hide. Never state or imply that there are no other risks.

## P4 Verify

- **P4a** is mandatory and unchanged.
- **Skip P4b.** Instead, check once without opening new files: every claim about code has a source; the solution matches every `**Đã chốt:**`; unconfirmed assumptions and unread areas appear in the risks or section 9.
- Set `status: checked` (script passed, **no independent review**), never `reviewed`. If the user asks for the reviewer, run P4b on this report; set `reviewed` only when P4a passes and no `blocker` remains. `mode` stays `lite`.
- Learnings: log at the end, at most one per Pattern-Key, with "mode: lite" in `--detail`.

## Finish

In at most about 15 lines: current state, solution, main risks, **what was not checked**, and the report path. Say that this report was not independently reviewed (unless it was). Offer: use it as is; ask for the reviewer only; or upgrade with `/code-analyst full <slug>`.

## Upgrade: `full <slug>`

Reuse what exists; do not start over.
1. Read `.analysis/<slug>/`. Set `mode: full` in `01-intake.md`. If `04-report.md` exists, set its `mode: full` and `status: draft`. If `05-plan*.md` exists, set it to `status: draft` and say it must be redone with `/code-planner <slug>` after the upgrade.
2. If code changed since the ledger's `repo_commit` (`git diff --stat <commit>..HEAD -- <cited files>`, plus uncommitted changes), run the citation script on the ledger and have recon recheck the changed files.
3. Run full recon **without** `MODE: lite`, only for "Chưa dò", skipped steps, changed files and unconfirmed assumptions. Pass the existing ledger paths so it does not reread verified areas. Write to `02-evidence-full.md`, with E# continuing.
4. Continue with full-mode P2–P4. Keep every user answer. Add new questions with the next free numbers, and reopen a decision only if new evidence contradicts it. Run the reader test only on new or rewritten questions. Expand the report to full mode, including 2–3 approaches, and remove section 9 once its gaps are covered; otherwise keep what remains.
