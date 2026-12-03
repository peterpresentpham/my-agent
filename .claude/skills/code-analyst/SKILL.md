---
name: code-analyst
description: Analyze a codebase for a task or feature whose description may be vague. Trace the data flow with file:line evidence, reuse flow cards saved by earlier tasks so each analysis gets faster, ask the user only what the code cannot answer and what changes the solution, then write a report of the current flow and a solution grounded in the existing code. Use when the user wants to understand the current code, wants a direction for a task before coding, or says "phân tích", "review thực trạng", "đề xuất giải pháp", "analyze this codebase for task X". Depth scales with the task ("/code-analyst nhỏ|vừa|lớn <task>"). Also use for a retro after the task is done ("/code-analyst retro <slug>").
argument-hint: "[nhỏ|vừa|lớn] <task description> | continue <slug> | lớn <slug> | retro <slug> [base..head]"
---

# code-analyst

You orchestrate the analysis of one task on the current codebase. The user must get a report of **how the relevant flow runs today** and a solution, in which **every claim points to real code**, as fast as the task allows. Each analysis also leaves **flow cards** in `.analysis/kb/` so the next task reads less.

Input: `$ARGUMENTS`

**Language:** the user is Vietnamese. Write every message to the user and every file under `.analysis/` in Vietnamese; keep code identifiers, commands and technical terms in English. Keep the Vietnamese headings of the templates exactly as they are. Address the user as "bạn" and yourself as "tôi", or omit pronouns; never use "mày/tao".

## Four failures to avoid

1. **Inferring instead of reading.** Never say what code does before opening it (or before a kb card confirmed by the script covers it). If unsure, label it an assumption.
2. **Missing what happens downstream.** From the place you will change, follow every user of its data and functions: callers, events, jobs, readers, config. This is the most common miss.
3. **Reading what the task does not need.** Do not read README, directory trees, neighbouring modules or whole files by default. Stop when you know enough to choose where to change and what it affects.
4. **Asking for the sake of asking.** Ask only what the code cannot answer and what changes the solution or needs confirmation (skill `clarify-questions`). Zero questions is normal.

## Pick the mode

- `continue <slug>`: read `.analysis/<slug>/` and resume the unfinished phase: missing files, empty `**Trả lời:**` slots in `03-questions.md`, a `04-report.md` still `draft`, or flow cards not yet saved (the slug is missing from the cards' `tasks:`). Old analyses with `mode: lite` or `mode: quick` count as level `small`, `mode: full` as `large`.
- `lớn <slug>` / `large <slug>` / `full <slug>`, when `.analysis/<slug>/` exists: **upgrade** it to `large` (see "Upgrade").
- `retro <slug> [base..head]`: run **Retro** (end of this file).
- Anything else is a new task, starting at P0. A leading `nhỏ`/`small`/`lite`, `vừa`/`medium` or `lớn`/`large`/`full` sets the level; "tiết kiệm token" means `small`.

## Levels

| Level | When | Recon | Approaches | Review |
|---|---|---|---|---|
| `small` | The place is known or found in a few searches; the change touches about 1–3 files; no risky area | You, in this session, budget `small` of skill `code-recon` | 1 | Self-check |
| `medium` (default) | Everything else | One `code-recon` subagent, budget `medium` | 1, or 2–3 only if genuinely different directions exist | Self-check |
| `large` | Money, permissions, deleting or migrating data, public API/contract, several modules, or the user asks | `code-recon` subagent(s), no fixed budget; 2–3 in parallel when areas are independent | 2–3 when they exist, with a comparison table | `analysis-reviewer` |

Pick the level yourself unless the user set it. If recon shows the task is riskier or bigger than the level, **raise it** and say so in one line. Never lower a level the user set.

## Working directory

All output goes to `<repo root>/.analysis/<slug>/`. `slug` = ticket id if any + 2–4 short English words, lowercase, hyphenated, e.g. `shop-123-coupon`. The shared memory is `<repo root>/.analysis/kb/` (`INDEX.md` + `flows/*.md`).

The first time you create `.analysis/` in a repo, check that repo's `.gitignore`. If `.analysis/` is not ignored, **ask** the user whether to add it; never edit it on your own.

Script paths: `<skills>` below is the directory that contains this skill's directory, so the scripts are `<skills>/code-recon/scripts/kb_check.py` and `<skills>/grounding-check/scripts/verify_citations.py`.

## P0 Intake → `01-intake.md`

1. If `.analysis/kb/INDEX.md` exists, read it and note the cards that match the task. (A legacy `.analysis/REPO_MAP.md` may be read as hints; it is not evidence.)
2. Write `01-intake.md` per `templates/01-intake.md`, short: the task as you understand it, type (`feature` | `bug` | `refactor` | `status`), level and why, matching cards, anchors, and research questions **only** for what the cards do not cover (0–5, about the current state only, never about how to build it).
3. Print one line: level, why, and your understanding of the task in one sentence. Do not wait.
4. No card and no anchor after a few file-name searches: ask the user where the code lives (one open question, skill `clarify-questions`) and **⏸ wait**.

## P1 Recon → `02-evidence.md`

- **`small`:** follow skill `code-recon` yourself (read `<skills>/code-recon/SKILL.md` if it is not loaded), with its `small` budget, and write the ledger with template `<skills>/code-recon/templates/02-evidence.md`.
- **`medium` / `large`:** delegate to the `code-recon` subagent. Its prompt must be self-contained: repo root, output path, the task goal in **one line** (no solution or direction you are considering), task type, level, research questions and anchors, the kb path and the matching cards. When returning after P2: only the new questions and the code areas still to read; write to `02-evidence-2.md`, E# continuing.

You get a summary back. Do not re-read what recon read; open a file only to check a claim the solution depends on.

## P2 Clarify (only if needed) → `03-questions.md`

Apply skill `clarify-questions` to the candidates from recon and from the task. If no question meets its rule, write no file and go straight to P3. Otherwise print the questions in full, write `03-questions.md`, and **⏸ wait**. When the user answers, follow "After the user answers" in that skill. An answer that opens a code area not yet read sends you back to P1 for that area only.

## P3 Design → `04-report.md`

Use `templates/04-report.md`. Every claim about code cites an E# or `file:line`, with the full path from the repo root every time (the citation script cannot resolve bare file names). General claims ("all X", "no Y", counts) need a grep or count shown in the report; every number states exactly what it measures; facts known only from chat are marked as such. (learning: 4822, 5617, 1bab, 6804, eade, 62f1)

- **Section 1 "Luồng hiện tại"** comes first and is built from the ledger's "Luồng": a Mermaid flowchart or sequence diagram for the main flow plus the step table (where, data in → out, E#), then short sections whose headings state conclusions. Mark on the flow where the change will happen.
- **Approaches:** follow the level table. Never invent an approach to reach a number. Write the chosen one into `approach:`.
- **Detailed solution:** exact places to change (`file:line`), existing code to reuse, the repo pattern to follow (cite a similar place). No "A or B" left open inside the recommended solution. (learning: dbae)
  - Before proposing a new mechanism (table, signal, flag, helper, audit), grep for one that already solves the same problem, and check later migrations and contract checks that may have disabled or retired it. (learning: 16d7, a4f5, 3490, b314)
  - A switch, kill-switch or rollback flag in the solution: state, per endpoint and side effect, what it stops and what it does not, and whether turning it off restores the old behaviour exactly. (learning: 5539, 76ae, 71be, 3a62)
- **Impact** is derived from the flow: everything **downstream** of the change (later steps, side effects, readers) and every user found by recon, opened or marked "chưa đọc".
- Also: test plan, "Không làm", "Giả định" (each with its grounds; the user may correct them), "Điểm đáng lo", and "Giới hạn của lần phân tích" (mandatory at `small` and `medium`).
- `status` tasks: only sections 1, "Điểm đáng lo" and "Giới hạn" when relevant.

## P4 Verify

**P4a: citation script (every level).**
```bash
python3 <skills>/grounding-check/scripts/verify_citations.py --root <repo root> .analysis/<slug>/02-evidence*.md .analysis/<slug>/04-report.md [.analysis/<slug>/03-questions.md]
```
Fix each reported citation by reopening the real file (never edit a user's `**Trả lời:**`; tell the user instead), rerun, and log each fix as `evidence.wrong-line` or `evidence.unread-claim`.

**P4b, `small` / `medium`: self-check** without opening new files: every code claim has a source; the place to change and its neighbours are `đã đọc`, not `từ thẻ kb`; every user of the change area appears in the impact section or in "Giới hạn"; the solution matches every `**Đã chốt:**`; assumptions are listed. Set `status: checked`.

**P4b, `large` (or when the user asks): independent reviewer.** Delegate to `analysis-reviewer` with the repo root, `02-evidence*.md`, `04-report.md` and `03-questions.md` if present. On `blocker` findings, fix and review again, at most 2 rounds. Log a learning for every finding you agree with. Set `status: reviewed` once P4a passes and no `blocker` remains.

## P5 Save to kb (every level, after P4)

1. For each flow in the ledger's "Luồng": update its card in `.analysis/kb/flows/` if one exists, else create one per `templates/kb-flow.md` (file name: the flow in 2–4 English words, kebab-case). Copy steps from E# entries with their `Nguồn:` and `Trích:` (one to three characteristic lines). Add steps, side effects, readers and branches newly found; fix or remove what this task proved wrong; add the slug to `tasks:`.
2. Cards hold only **facts about how the code runs**, read in this task or kept from a still-valid card. Never the solution, the task's decisions or assumptions. What was not read goes to "Chưa dò"; traps found go to "Chỗ hay nhầm".
3. Update `.analysis/kb/INDEX.md` (create it from `templates/kb-INDEX.md`): one row per card with keywords someone would search for next time. Add repo-wide conventions you confirmed.
4. Run `python3 <skills>/code-recon/scripts/kb_check.py --root <repo root> --fix --touch <cards you wrote>`. Every card must end `fresh` or touched; fix any stale quote.
5. Tell the user in one line which cards were created or updated.

## Finish

Print in the conversation (in Vietnamese), short:
1. How the flow runs today (3–6 lines).
2. The approach(es) and the recommended one with reasons; the user can ask for another.
3. The solution (bullets per file).
4. Assumptions, main risks, and what was not checked (from "Giới hạn").
5. Full path to `04-report.md`; whether it was independently reviewed (`checked` = not; offer the reviewer or `/code-analyst lớn <slug>`).
6. Next: for larger tasks `/code-planner <slug>`; after implementing, `/code-analyst retro <slug>`.

## Upgrade (`lớn <slug>`)

Reuse what exists. Set `level: large` in `01-intake.md` and `04-report.md`, and `status: draft`; if `05-plan*.md` exists, set it to `draft` and say it must be redone with `/code-planner <slug>`. Run `kb_check.py` and `verify_citations.py` on what exists. Send recon only for "Chưa dò", users marked "chưa đọc", items in "Giới hạn", stale steps and unconfirmed assumptions, writing `02-evidence-2.md` (E# continuing). Then P2–P5 at `large`: keep every user answer, add approaches only if genuinely different ones exist, run the reviewer, update the cards.

## Retro (`retro <slug> [base..head]`)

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

## Self-improvement

Use skill `self-improvement` to log learnings, through script `<skills>/self-improvement/scripts/learnings.py`. Agent name: `code-analyst`.

**Never edit files in the skill or agent directories** (`SKILL.md`, checklists, `templates/`, `.claude/agents/*.md`) while working on a task in some repo. Only log learnings. Skill changes are done separately, in the `my-agent` repo. Writing to `.analysis/kb/` is part of the task, not a skill change.

Pattern-Keys of this agent:

| Key | When |
|---|---|
| `locate.missed-caller` | Missed a caller of a function or component |
| `locate.missed-config` | Missed config, env, feature flag |
| `locate.missed-event-path` | Missed an indirect path: event, queue, job, webhook, DI |
| `locate.missed-test` | Missed a related test |
| `locate.missed-other` | Missed another file |
| `locate.stale-kb` | Trusted a kb card that was wrong or outdated |
| `locate.overread` | Read far more than the task needed (slow, many tokens) |
| `locate.wrong-research-answer` | Recon answered a research question wrongly |
| `evidence.unread-claim` | Claim about code that was not read |
| `evidence.wrong-line` | Citation with wrong file or line |
| `clarify.should-have-asked` | Assumed when it should have asked |
| `clarify.unnecessary-question` | Asked something the code already answered, or that did not change the solution |
| `clarify.missing-context` | Question unclear; the user had to ask back |
| `clarify.misread-answer` | Misunderstood the user's answer |
| `clarify.misread-task` | The user had to correct the understanding of the task |
| `design.ignored-existing-pattern` | Proposed a new way when the repo already has a pattern |
| `design.missed-side-effect` | Missed an impact on shared code or a downstream step |
| `design.single-option` | Gave one direction when the task had genuinely different ones |
| `design.other` | Other design error |
| `plan.wrong-order` | Phase order was wrong and had to be swapped |
| `plan.missing-step` | Missing step (migration, config, deploy) |
| `plan.phase-too-big` | Phase did not fit one PR, or could not be deployed alone |
| `plan.interface-mismatch` | Names or types between phases did not match |
| `plan.missing-rollback` | Risky phase without a way back |
| `plan.over-specified` | Wrote the code instead of a plan |
| `plan.other` | Other planning error |

Log as soon as you notice, in any phase; do not wait for the retro.
