# Retro mode (`/code-analyst retro <slug> [base..head]`)

Read together with `SKILL.md` (paths, language, Self-improvement).

Purpose: compare what the agent said with what actually happened, to produce learnings and correct the kb.

1. Read `.analysis/<slug>/` (especially `02-evidence*.md`, `03-questions.md`, `04-report.md`, `05-plan*.md` if present).
2. Get the real diff: `base..head` if given; otherwise ask the user (branch, PR or commit). `gh pr diff <number>` works if available.
3. Compare and classify. A miss already listed under "Chưa dò", "chưa đọc" or "Giới hạn" is a known trade-off: report it, but log no learning.
   - file changed in the diff but absent from the ledger → `locate.missed-*` (caller / config / event-path / test / other);
   - a kb card that was trusted and turned out wrong → `locate.stale-kb`;
   - an assumption that was wrong, or something that should have been asked → `clarify.should-have-asked`;
   - a question the user found unnecessary → `clarify.unnecessary-question`;
   - a solution step dropped or done very differently → `design.*`; an unpredicted side effect → `design.missed-side-effect`;
   - with `05-plan*.md`: plan vs diff and its "Thay đổi so với kế hoạch" section → `plan.*`.
4. Log learnings (see Self-improvement): repo knowledge → scope `repo`; ways of working → scope `agent`.
5. **Update the kb** from the real code after the change: fix wrong cards, add missed steps, side effects and readers, then run `kb_check.py --fix --touch` on them. Tell the user which cards changed.
6. Report: what was right, what was wrong, which learnings were logged.
