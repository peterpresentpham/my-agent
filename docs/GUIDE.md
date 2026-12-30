# my-agent: installation and usage guide

> **Purpose:** how to install, how to invoke, where results go, what to do when something goes wrong. · **Updated:** 2026-12-30 · **Related:** [code-analyst design](agents/code-analyst.md), [code-planner design](agents/code-planner.md), [translate-vi design](agents/translate-vi.md), [flow-analyst design](agents/flow-analyst.md), [impact-analyst design](agents/impact-analyst.md)

## 1. What this repo is

`my-agent` holds personal **skills** and **subagents** for Claude Code. Everything is Markdown, plus a few small scripts (Python, and one in Node).

- **Skill:** a folder with a `SKILL.md` that describes *how to do* a task. Claude loads a skill into the conversation when you type `/skill-name`, or when the current task matches the skill's description.
- **Subagent:** a `.md` file describing an agent that works on its own: separate context, a limited set of tools, and it returns a summary when done.

Skill and subagent instructions are written in English, which costs fewer tokens and is followed more reliably. Everything you read from them (questions, reports, plans, messages) is still in Vietnamese.

| Name | Kind | What it does |
|---|---|---|
| `code-analyst` | skill, **main command** | Analyzes code for a task along its data flow, with evidence, asks only when needed, writes a report of the current flow and a solution |
| `code-planner` | skill, **main command** | Turns a `code-analyst` report into a phased implementation plan |
| `code-recon` | skill + subagent + script | Traces code along the data flow, reuses flow cards, writes an evidence ledger with `file:line` |
| `clarify-questions` | skill | Rules for whether to ask at all, and for writing short, plain questions |
| `analysis-reviewer` | subagent | Independent review of the report before you get it |
| `plan-reviewer` | subagent | Independent review of the implementation plan |
| `grounding-check` | skill + script | Checks that every `file:line` citation is real |
| `self-improvement` | skill + script | Records learnings and groups them to improve the agents |
| `translate-vi` | skill + script, **main command** | Translates stories and books from English to Vietnamese |
| `translation-reviewer` | subagent | Independent editing of `translate-vi` translations |
| `flow-analyst` | skill + script, **main command** | Explains how one flow runs, from an entry point, with the mechanism of every interaction |
| `flow-reviewer` | subagent | Independent review of a `flow-analyst` document |
| `impact-analyst` | skill + script, **main command** | Finds what a written change affects beyond its diff, and whether it breaks anything |
| `impact-reviewer` | subagent | Independent review of an `impact-analyst` document, for risky changes |
| `draw-mermaid` | skill + script, **main command** | Draws or tidies Mermaid diagrams |
| `interview-coach` | skill, **main command** | Practises technical interviews and tracks weak spots. Usage: [agents/interview-coach.md](agents/interview-coach.md) |

Normally you only call **`/code-analyst`**, **`/code-planner`**, **`/flow-analyst`**, **`/impact-analyst`**, **`/translate-vi`**, **`/draw-mermaid`** and **`/interview-coach`**. The rest are invoked automatically.

## 2. Installation

### Requirements

- Claude Code (CLI), installed and logged in.
- Python 3.9 or later (`python3 --version`).
- Git.
- Only for `draw-mermaid`: Node and Chrome (section 7).

### Install

```bash
git clone https://github.com/peterpresentpham/my-agent.git ~/Documents/personal/my-agent
cd ~/Documents/personal/my-agent
scripts/install.sh --help                  # commands and valid names
scripts/install.sh --list                  # what is installed, what needs what
scripts/install.sh --dry-run code-analyst  # preview
scripts/install.sh code-analyst            # install the whole set, including code-planner
scripts/install.sh --pick                  # or choose from a numbered menu
scripts/install.sh                         # or install everything
```

| Option | Effect |
|---|---|
| `--main`, `--skills`, `--agents` | Select the main agents, every skill, or every subagent. Can be mixed with names |
| `--pick` | Choose from a numbered menu |
| `--except <name>` | Leave one out, even if something needs it; repeat for more |
| `--no-deps` | Only what you selected, without what it needs |
| `--config <dir>` | Config folder to work on; repeat to do several accounts at once |
| `--dry-run` | Preview, change nothing |

All of them also work with `--uninstall`. If `--except` or `--no-deps` leaves out something an installed item needs, the script prints a warning.

- You can name one or more skills or subagents. The script **also installs everything they need**, as declared in `scripts/deps.txt`. For example, `code-analyst` pulls in 5 skills (including `code-planner`) and 3 subagents. `code-analyst` and `code-planner` are always installed together; either name works.
- When a skill and a subagent share a name (like `code-recon`), both are selected. To pick one, write `skills/code-recon` or `agents/code-recon`; dependencies are still installed.
- A misspelled name makes the script report an error and change nothing.
- Installing selected items does not remove anything installed earlier.

The script **copies nothing**. It only creates **symlinks** (links pointing to the real folder in the repo) in Claude Code's config folder:

```
<config>/skills/code-analyst  →  ~/Documents/personal/my-agent/.claude/skills/code-analyst
<config>/agents/code-recon.md →  ~/Documents/personal/my-agent/.claude/agents/code-recon.md
```

Consequences:
- Edit a skill in the repo and every **new** session gets the new version; no reinstall needed.
- The script never overwrites a file or folder it did not create; on a name clash it reports `SKIP`.
- **Moving** the repo breaks the links. Run `scripts/install.sh` again from the new location.

### Which config it installs into

`<config>` is the folder in the `CLAUDE_CONFIG_DIR` variable, or `~/.claude` when that variable is not set. This machine uses `~/.claude-personal`.

With several configs (for example one personal and one for work) and you want the skills in both:

```bash
scripts/install.sh --config ~/.claude --config ~/.claude-personal code-analyst
```

To see which config a session uses, type `! echo $CLAUDE_CONFIG_DIR` in Claude Code.

### Check after installing

Open a **new session** (an old session does not load new skills) in any repo:

- Type `/`: you should see `code-analyst` and `code-planner`.
- In a terminal, run `scripts/install.sh --list` (with the same `--config` or `CLAUDE_CONFIG_DIR` as when installing): installed items are marked `[x]`.

### Uninstall

```bash
cd ~/Documents/personal/my-agent
scripts/install.sh --uninstall code-analyst  # remove the whole set
scripts/install.sh --uninstall               # remove everything
```

Removing one item also removes what it needs, **except** parts still needed by another installed item (the script reports `KEEP`) and the main agents (`@main` in `scripts/deps.txt`). Removing `code-analyst` also removes `code-planner`. `code-planner` cannot be removed on its own: the script reports `KEEP` because `code-analyst` needs it. The script does not remember what you installed separately, so a helper skill you installed on its own may be removed along with something else. Run with `--dry-run` first.

Uninstalling only deletes symlinks that point into this repo. Repo files, learnings and analysis results in other repos are **not deleted**.

Note: if you open Claude Code *inside the `my-agent` folder*, you still see the skills after uninstalling, because Claude Code loads the `.claude/` folder of the open project.

## 3. Using code-analyst

### When to use it

- You are about to work on a task and want to know **how the code works now**, **where to change it**, and **what to ask whom** before starting.
- You want a **description of the current state** of an area of code (a `status` task).
- You want to hand a task to AI but worry it will read carelessly and propose something wrong.

### Commands

```
/code-analyst <task description>        # new task, the agent picks the depth
/code-analyst nhỏ <task description>    # force small depth ("lite" or "tiết kiệm token" also mean small)
/code-analyst lớn <task description>    # force large depth, with an independent reviewer
/code-analyst --no-arch <task>          # do not read or update the architecture card this time
/code-analyst lớn <slug>                # upgrade an existing analysis to large depth
/code-analyst continue <slug>           # resume an unfinished task (even from another conversation)
/code-analyst retro <slug> [base..head] # after the task is coded, so the agent learns
```

The depth keywords are Vietnamese: `nhỏ` = small, `vừa` = medium, `lớn` = large.

The task description **may be vague**. Paste a ticket link or the PM's description if you have one. Asking in plain words ("phân tích code cho task …") also works.

### Steps

```
P0 Intake    read the flow map (.analysis/kb/) and the repo rules (AGENTS.md/CLAUDE.md),
             understand the task, pick the depth, tell you in one line
P1 Recon     trace along the data flow: trigger → processing → storage → side effects → readers
             flows with a fresh card are not read again
P2 Clarify   only when something the code cannot answer changes the solution  ← ⏸ STOPS FOR YOU
P3 Design    report: current flow, options, solution, impact
P4 Verify    citation script + self-check (large: independent reviewer)
P5 Save kb   write or update flow cards for later tasks
Result       summary in the conversation + path to the report
```

### Three depths

| | Small (`nhỏ`) | Medium (`vừa`, default) | Large (`lớn`) |
|---|---|---|---|
| When | You know where to change, about 1–3 files, no risky area | Everything else | Money, permissions, deleting/migrating data, public API, many modules, or you ask for it |
| Who traces the code | The main agent, about 8 files | One `code-recon` subagent, about 15 files | One or several subagents, no hard limit |
| Options | 1 | 1, or 2–3 if there really are several directions | 2–3 if there are, with a comparison table |
| Checks | Citation script + self-check | Citation script + self-check | Script + independent reviewer |
| Status when done | `checked` | `checked` | `reviewed` |

The agent picks the depth and tells you. If tracing shows the task is riskier than expected, it raises the depth itself. It never lowers a depth you set. File limits are rules in the instructions, not enforced in code.

At every depth, two things are **never skipped**: every claim about code has a `file:line` that was actually read, and every place that uses the part being changed (callers, events, jobs, data readers, config) must be found. Places found but not opened are listed as "chưa đọc" (not read) in the report's **"Giới hạn của lần phân tích"** (limits of this analysis) section.

Tasks that **change stored data** (writes, schema changes, changed meaning of data) get a deeper trace: the agent greps the real table/column names to find every writer and reader (including raw SQL, seeds, scripts, jobs), marks writes that bypass the main path, and looks for triggers, views, functions, RLS and cascades in migrations. Anything not proven to be dead is marked "chưa xác minh" (unverified), never "không dùng" (unused). At large depth the report has an **impact matrix**: which tables, who writes, who reads, migration, tests, rollback.

If the repo has `AGENTS.md`/`CLAUDE.md`, the agent reads them the first time, summarizes the rules relevant to analysis in the "Luật của repo" (repo rules) section of `kb/INDEX.md`, and only re-reads them when those files change. The report must follow these rules, or say why it does not.

For more confidence in a `checked` report, say "chạy reviewer cho báo cáo này" (run the reviewer on this report), or run `/code-analyst lớn <slug>` to read what was missing and then review.

### The flow map: analyses get faster over time

When a task finishes, the agent records the flows it read in `.analysis/kb/flows/`, one **card** per flow: trigger, steps, where data is stored, side effects, readers, branches and config, common pitfalls. Each entry has a `file:line` and a code quote. `kb/INDEX.md` is the index, one line per flow with keywords.

Besides flow cards there is an **architecture card**, `kb/architecture.md`: layers and modules, main data, patterns the repo uses (outbox, repository, cache…) and where they live, conventions. Only things a task actually read are added, with citations, and it stays short, about 60 lines. On every analysis the agent reads this card first (on by default) to know which layer to follow and which patterns trigger side effects elsewhere. To skip it, add `--no-arch`: about 1–2k fewer tokens, but you lose those hints.

The next task reads the index, picks the relevant cards, and runs `kb_check.py` to see whether they are still accurate:

| Script reports | What the agent does |
|---|---|
| `fresh`: file unchanged | Uses the card, does not re-read |
| `changed`: file changed, quote still present (lines may have moved) | Script fixes the line numbers; the agent only reads the `git diff` of changed files |
| `stale`: quote no longer present | Re-reads that step and the steps after it |
| `broken`: file deleted or renamed | Traces the flow again, using the card as a starting point |

However fresh the cards are, **the place to be changed** is always re-read from the real code. Cards hold no solution or decision from any task; they only describe how the code runs. Manual check: `python3 ~/Documents/personal/my-agent/.claude/skills/code-recon/scripts/kb_check.py --root .`

### Answering questions

The agent asks only when the code cannot answer **and** the answer would change the solution, change a running flow, reverse behavior the code marks as intentional, touch money/permissions/data/public API, or the scope is unclear. If none of that applies it **asks nothing** and goes straight to the report. There is no limit on the number of questions.

Questions are printed in full in the chat, short, in business terms and in Vietnamese, for example:

```
1. Khi huỷ đơn đã thanh toán, có hoàn tiền tự động không?
Hiện huỷ đơn chỉ đổi trạng thái; tiền phải hoàn tay ở trang quản trị.
- A. Hoàn tự động: khách nhận tiền ngay, phải gọi cổng thanh toán khi huỷ
- B. Giữ hoàn tay: chỉ thêm nhắc việc cho kế toán
Đề xuất: B, vì chưa có xử lý lỗi khi cổng thanh toán từ chối hoàn.
```

Answer in the chat: `ok` (accept every recommendation), `1: A`, or free text. Questions are also written to `03-questions.md` with a **Trả lời:** (answer) field, so you can continue in another conversation; filling in the field and saying "xong" (done) also works. The agent writes its understanding under **Đã chốt:** (decided) and prints it back for you to check. If a question is hard to understand, just ask: the agent rewrites it shorter and records a learning.

What the agent decided on its own is in the report's **"Giả định"** (assumptions) section. If one is wrong, tell it to fix it.

### Where results go

In the **repo being analyzed**, not in `my-agent`:

```
<repo>/.analysis/
├── kb/                      # flow map, reused across tasks
│   ├── INDEX.md             # index: flows, cards, keywords, main files
│   ├── architecture.md      # architecture card: layers, main data, patterns, conventions (≤ ~60 lines)
│   └── flows/<flow>.md      # flow card, with file:line + quote, tied to the checked commit
├── .learnings/              # learnings about this repo only
└── <slug>/                  # one folder per task, e.g. shop-123-coupon
    ├── 01-intake.md         # task understanding, depth, related cards, anchors
    ├── 02-evidence.md       # evidence ledger: flow, users of the changed area, E1, E2… with file:line
    ├── 03-questions.md      # questions and answers (only when the agent needs to ask)
    ├── 04-report.md         # current flow, options, solution, impact, assumptions, tests
    └── 05-plan.md           # implementation plan (if code-planner ran)
```

The first time in a repo, the agent asks whether to add `.analysis/` to `.gitignore`. **In company repos, say yes**, because these files contain code excerpts. `kb/` then stays on your machine only.

### Working across conversations

Each task has its own `<slug>` folder, so several conversations in parallel do not overwrite each other. Because results are files:
- **A new conversation can continue:** `/code-analyst continue <slug>`.
- **Change the option:** say "chọn phương án khác" (pick another option) and the agent rewrites the solution.
- **Hand off to another conversation:** for a small task, "đọc `.analysis/<slug>/04-report.md` rồi làm theo phương án đề xuất" (read the report and follow the recommended option); for a large task, plan first (section 4).
- **Stop midway:** answering the questions the next day is fine.

If two conversations update the same flow card at once, the later write wins. This is rare, and `kb_check.py` still checks the card the next time it is used.

### Retro after the task is coded

```
/code-analyst retro shop-123-coupon main..feature/coupon
```

Or give a PR number. The agent compares the report (and the plan, if any) with the **code actually changed**: files changed that it did not find, wrong assumptions, questions it should have asked, wrong flow cards, phases done differently. It then records learnings and **updates the flow cards** to match the new code. **This is the most important source of improvement**, so run it after every significant task.

## 4. Using code-planner

### When to use it

After `code-analyst` is done (the report is reviewed or you accept a `checked` one, questions answered), for **fairly large tasks or bigger**: many files, several PRs, DB or API changes. For small tasks, hand the report straight to Claude.

### Commands

```
/code-planner <slug>            # plan from .analysis/<slug>/04-report.md
/code-planner continue <slug>   # continue (after approving the outline)
/code-planner next <slug>       # print the brief of the next phase to hand to another conversation
```

### Steps

```
P0 Input check   is the report reviewed, has the code changed since the analysis
P1 Outline       3–7 phases, each ~1 PR, mergeable and deployable alone   ← ⏸ STOPS FOR YOUR APPROVAL
P2 Detail        per phase: files, interfaces, steps, tests, check commands, rollback, "done when"
P3 Check         citation script + self-check + plan-reviewer subagent
Result           .analysis/<slug>/05-plan.md
```

DB or API changes follow **expand → migrate → contract**: add the new thing, write to both, backfill and reconcile, move the readers, and only then remove the old one. Every step can be rolled back.

**Approving the outline** is the cheapest moment to change things: reorder phases, merge or split them, cut scope.

### Following the plan

1. Do each phase in its own conversation (or branch, or PR).
2. Run `/code-planner next <slug>`, copy the printed brief and paste it into the working conversation. Or just say "làm pha 2 trong `.analysis/<slug>/05-plan.md`" (do phase 2 of the plan).
3. Tick the checkbox in `05-plan.md` when a step is done. If you deviate from the plan, write it under **"Thay đổi so với kế hoạch"** (changes from the plan) with the reason; the retro uses this section to learn.
4. When everything is done, run `/code-analyst retro <slug>`.

## 5. Using translate-vi

Translates short stories and novels from English to Vietnamese. Design: [agents/translate-vi.md](agents/translate-vi.md).

### Install and invoke

```bash
scripts/install.sh translate-vi   # with translation-reviewer, self-improvement
```

```
/translate-vi <file.md|.txt|.docx>   # start
/translate-vi continue <slug>        # continue, even in a new conversation
/translate-vi check <slug>           # check only, no edits
```

For speed, skip the independent editing step: add "dịch nhanh" (quick translation) or "không cần review" (no review needed) to the request.

### Steps

1. **Prepare:** convert `.docx` to text, split the story into segments of about 2,500 words (never splitting a chapter), read the whole story.
2. **Translation bible and questions ⏸:** the agent writes `01-bible.md` (characters, **a pronoun table per speaker → listener pair**, what the narrator calls each character, terms, how to handle idioms and wordplay) and `00-brief.md` (at most 5 questions: who the translation is for, keep or Vietnamize names…). **It stops for your answers and your approval of the pronoun table**: this is the hardest choice to change later.
3. **Translate** segment by segment. Each block (paragraph, line of dialogue) in the source maps to exactly one block in the translation. Uncertain spots are marked `[[? question]]` and translation continues. Each finished segment is checked by a script.
4. **Edit:** the `translation-reviewer` subagent first reads the Vietnamese alone (does it read naturally), then compares it with the source block by block (wrong meaning, omissions, pronouns, names, terms). The agent fixes, at most 2 rounds.
5. **Assemble** into `translation.vi.md` and report the `[[? ]]` questions still open.

### Where results go

```
translations/<slug>/            # in the folder where you opened Claude
├── 00-brief.md                 # questions; answer right under each one
├── 01-bible.md                 # translation bible
├── segments/001.en.md          # source segment (never edited)
├── segments/001.vi.md          # translated segment
├── reviews/001.md              # editor's notes
└── translation.vi.md           # full translation
```

### Fixing the translation

- Point to the error as `003#12: …` (segment 003, block 12). View the source–translation pair with `python3 <config>/skills/translate-vi/scripts/tv.py show --dir translations/<slug> 003#12`.
- To change a rule (a form of address, a term), the agent updates the bible first, then fixes every affected place in the whole translation.
- Each correction you make is a learning (`pronoun.*`, `term.*`, `style.*`…), used to improve the skill via `/self-improvement review translate-vi`.

### Long books

- Translate in order. The bible has a "Tóm tắt đã dịch" (summary so far) section so later segments do not need to re-read earlier ones.
- About every 5 segments, open a new conversation and run `/translate-vi continue <slug>`: everything needed is in files, and short conversations use fewer tokens.
- Parallel translation with several subagents only when you ask for it and the bible is approved; faster but more prone to drifting voice.

## 6. Using flow-analyst

Explains how **one flow** runs today, starting from an entry point and following the data. Use it to understand a part of a system, independently of any task. Design and how to adjust it: [agents/flow-analyst.md](agents/flow-analyst.md).

### Install and invoke

```bash
scripts/install.sh flow-analyst   # with flow-reviewer, clarify-questions, grounding-check, self-improvement
```

```
/flow-analyst <entry point or question>   # e.g. "luồng tạo đơn hàng từ API", "job đồng bộ hằng đêm"
/flow-analyst                             # lists the entry points it finds and asks you to pick
/flow-analyst <slug>                      # continue a specific trace (optional: it finds related ones itself)
/flow-analyst review <slug>               # run the independent review again
```

### What you get

One document, `.analysis/traces/<slug>.md`, usable on the first read:
- the business flow in plain words, then a Mermaid `sequenceDiagram` and a step table (Bước | Ở đâu | Làm gì | Giao tiếp | Pattern);
- for every interaction, **the mechanism** instead of "A gọi B": sync API (method, auth, timeout, retry), webhook (who provides the endpoint), queue, a table used as a queue, cron, DB connection (pool, pooler, mode), file, subprocess, unofficial endpoint;
- a "Khái niệm then chốt" (key concepts) section naming the problems and guarantees of the flow, such as race condition, eventual consistency, dual write or at-least-once, with the code that causes them or what prevents them;
- data stores with who writes and who reads them, failure behaviour per step, external dependencies (official or not), a check of the repo's README/docs against the code, risks, and what was not followed yet;
- verbatim quotes for the key claims and, at the end, what the checks and the reviewer found.

### Steps

1. Find the entry point, then search earlier traces for anything related. It asks only if several candidates would lead to different flows.
2. Trace hop by hop. Each hop answers eight questions: where, what, which mechanism, what is stored, side effects, on failure, concurrency and consistency, patterns and concepts. Before checking, a concept pass goes through a checklist of code signals (race condition, lost update, eventual consistency, dual write, duplicate processing…) so known problems are named, not paraphrased.
3. Check against the README/docs, config and deployment files, and external dependencies.
4. Write the document.
5. Run `verify_citations` and `trace_lint` (mechanism labels on every arrow, a filled "Giao tiếp" column, no vague verbs, concurrency described with its concept name, all sections present), then the `flow-reviewer` subagent on a new document, fix what it finds, and hand over a 5–8 line summary.

### Reusing earlier traces

You do not need to remember what was analyzed before. On every request the agent searches the traces of this folder, its parent folders and the repos directly inside it, then checks each cited place against today's code:

- **same flow:** it updates the existing document instead of writing a second one;
- **a shared part** (a worker, a gateway, a table): it reuses that part and traces only the rest;
- **code changed since:** only the affected steps are traced again. The old trace says where to look; the current code decides what is true.

It says in one line what it reuses and what is outdated. To ignore earlier work, add "làm lại từ đầu" (start over). Traces written before this feature have no recorded baseline for some repos; those parts count as hints only, and get a baseline when the trace is next updated.

Run it by hand:

```bash
python3 <config>/skills/flow-analyst/scripts/trace_reuse.py find --root . "thanh toán" checkout
python3 <config>/skills/flow-analyst/scripts/trace_reuse.py check --root . .analysis/traces/<slug>.md
```

### Steering

Say what you want in chat: "đào sâu bước 3" (go deeper into step 3), "đi nhánh retry" (follow the retry branch), "chỗ này sai, thực ra là …" (this is wrong, it actually …). The agent updates the same document and re-runs the script checks. The reviewer runs again only when you ask.

Serious mistakes the reviewer catches, mistakes you point out, and mistakes the agent itself finds after handing over are recorded as learnings in `my-agent/.learnings/flow-analyst/`. Use them to improve the skill via `/self-improvement review flow-analyst` (section 9). To change it by hand, see the files listed in [agents/flow-analyst.md](agents/flow-analyst.md).

## 7. Using draw-mermaid

Draws a Mermaid diagram, or tidies an existing one: fewer crossing links, linked shapes close together.

```bash
scripts/install.sh draw-mermaid
```

```
/draw-mermaid <what to draw>   # new diagram
/draw-mermaid <file.md>        # tidy the diagrams in a file
```

- **Flowcharts** are tidied by changing only the order of the lines; shapes, labels, links and styles stay the same. Other types are only drawn, to check them.
- If order is not enough, the agent proposes changes such as splitting the diagram.
- The script needs Node, Chrome, and a `node_modules` folder holding `mermaid` and `playwright-core`. The default is `~/Documents/personal/experiment-web/node_modules`; for another one, set `MERMAID_MODULES`.

## 8. Using impact-analyst

Answers one question about a change that is already written: what does it affect, and does anything break? Design and how to adjust it: [agents/impact-analyst.md](agents/impact-analyst.md).

```bash
scripts/install.sh impact-analyst   # with impact-reviewer, flow-analyst, grounding-check
```

```
/impact-analyst                       # current branch plus uncommitted work
/impact-analyst 812                   # a PR
/impact-analyst feat/x vào stg        # a branch, and the branch it will be merged into
/impact-analyst <slug>                # after new commits: checks the new part and the open findings
```

| Question | Use |
|---|---|
| Are there bugs in these lines? | `/code-review` (built into Claude Code) |
| What else does this change affect? | `/impact-analyst` |
| How should I build this? | `/code-analyst` |

- **Start it from the folder holding all the repos** of a system when they depend on each other; otherwise it only sees one repo.
- **Branch matters.** Name the target branch if it is not the default one.
- It reads a branch that is not checked out from a temporary copy; your working tree is never touched.
- The result is `.analysis/impacts/<slug>.md`. Its first line always states problems found, decisions needed, and what was not checked. It holds only for the commits it names.
- `impact-reviewer` runs only for risky changes (money, permissions, personal data, schema, keys, cross-repo contracts), when something blocks the merge, or when you ask.

The scope script can be run by hand:

```bash
python3 <config>/skills/impact-analyst/scripts/impact_scope.py scope --root . --repo api --base origin/main --head my-branch
```

## 9. Self-improvement

### What the agent records

While working, the agent records a **learning** (one small Markdown file each) when:
- you correct it, including corrections to its understanding of the task, an assumption, or a plan outline;
- you ask it to rephrase a question;
- the citation script reports an error;
- a reviewer catches a mistake;
- a retro finds something missed.

The agent only reports it in one line ("đã ghi learning …"), without interrupting the task. To ask for one explicitly, say: "ghi learning: lần này bỏ sót …" (record a learning: this time it missed …).

| Kind of learning | Stored in | Example |
|---|---|---|
| About **how the agent works** | `my-agent/.learnings/<agent>/` | "Often misses calls through events; grep for the event name" |
| About **a specific repo** | `<repo>/.analysis/.learnings/<agent>/` | "This repo checks permissions in middleware" |

Learnings about how the agent works always go to the `my-agent` repo, **whichever repo you are working in**. `code-planner` writes to `.learnings/code-analyst/` as well.

### The agent does not change itself

During a task the agent only records learnings; it **does not edit skills**. Improvement is a separate step that needs your approval.

### Periodic improvement

For example once a week, open Claude Code in the `my-agent` repo and type:

```
/self-improvement review code-analyst
```

The agent will:
1. Group learnings by kind of mistake and flag the recurring ones (≥ 3 times, in ≥ 2 tasks, within 30 days) or severe ones.
2. Propose the **smallest** change to the skill: a checklist line, a rule, an example.
3. Show you the diff to approve. **You decide whether to apply it.** (Per `AGENTS.md`, it does not create branches or commit on its own.)
4. Mark the learnings as handled and move them to `archive/`.

Quick manual look:

```bash
cd ~/Documents/personal/my-agent
python3 .claude/skills/self-improvement/scripts/learnings.py stats --agent code-analyst
python3 .claude/skills/self-improvement/scripts/learnings.py list  --agent code-analyst --status pending
```

Size is tiny: each learning is about 0.5–2 KB, usually a few MB a year at most.

## 10. Watching file reads (read-watch hook)

`read-watch` is a Claude Code hook. It **only observes and tells you**: it never blocks, never rewrites a command and never adds anything to the agent's context. What to fix or optimize is your call.

### What it does

1. **Records:** each time an agent (main conversation or subagent) reads a whole file of 2k characters or more, through `Read` without `offset/limit` or `cat <file>` printed to the terminal, the hook writes one line: which agent (`agent_id`), which file, line count, character count, and a fingerprint (modification time and size). It never records file contents or commands. When the conversation is compacted, it also writes a marker.
2. **Checks:** at the end of each main-conversation turn, it compares the session's reads with 4 rules:

| Rule | Reported when | Hint |
|---|---|---|
| `fanout` | 3 or more agents read the same whole file of 10k characters or more | Does each agent need only a part? Pass that part in the prompt, or split the file |
| `reread` | One agent reads the same unchanged whole file again, with no compaction between | The second read is almost certainly wasted |
| `big` | A single read of 40k characters or more | Should the file be split, or read in parts |
| `heavy` | One agent reads 150k characters or more in total | The agent is wandering or lacks direction |

3. **Reports:** when there are new findings, you see a few `read-watch: ...` lines under the reply. The agent does not see them. Each finding is shown once per session.

For a summary over several days:

```bash
python3 scripts/read_watch_report.py            # last 7 days, every ~/.claude* account
python3 scripts/read_watch_report.py --days 30
python3 scripts/read_watch_report.py --session <session_id>
```

### Where the data lives

```
<config>/read-watch/
  sessions/<session_id>.jsonl   # one conversation's reads
  notified/<session_id>.json    # findings already shown
```

Files older than 30 days are deleted automatically (checked at most once a day). A session stops recording at 512KB.

### Installing

The hook is not part of `scripts/install.sh` yet; install it by hand in each account's `<config>/settings.json`, with that account's data path spelled out:

```json
"hooks": {
  "PreToolUse": [{"matcher": "Read|Bash", "hooks": [{"type": "command",
    "command": "READ_WATCH_DIR=\"$HOME/.claude-personal/read-watch\" python3 \"$HOME/.claude-personal/hooks/read-watch.py\""}]}],
  "PreCompact": [{"hooks": [{"type": "command", "command": "<same as above>"}]}],
  "Stop":       [{"hooks": [{"type": "command", "command": "<same as above>"}]}]
}
```

`<config>/hooks/read-watch.py` is a symlink to `.claude/hooks/read-watch.py` in the repo. Thresholds are set with environment variables placed before `python3` (see the top of the hook file). Add `READ_WATCH_NOTIFY=macos` to also show a macOS notification. Tests: `python3 scripts/test_read_watch.py`.

## 11. Privacy and safety

- **Keep the `my-agent` repo private on GitHub**, because `.learnings/` may describe the repos you work on.
- Skills tell agents **not to copy verbatim code, secrets or internal company system names** into `my-agent` learnings. The script masks strings that look like tokens or keys, but review `.learnings/` now and then before committing.
- Code specific to company repos stays only in that repo's `.analysis/`. Gitignore it.
- `code-recon` may only write files in `.analysis/<slug>/` (for flow cards, only the script may fix line numbers). `analysis-reviewer` and `plan-reviewer` may not edit any file.
- New machine: clone `my-agent` and run `scripts/install.sh` (everything) or `scripts/install.sh <name>` (selected items). Without `.learnings/` the agents still work normally; it is only needed for improvement.

## 12. Troubleshooting

| Symptom | What to do |
|---|---|
| `/code-analyst` does not show up | Open a **new** session. Check that `! echo $CLAUDE_CONFIG_DIR` is the folder you installed into, then `ls -la <config>/skills`. |
| `scripts/install.sh` reports `SKIP` | A file or folder with the same name exists that my-agent did not create. Look at what it is and decide yourself whether to rename or delete it; the script never overwrites. |
| Broken links after moving the repo | Run `scripts/install.sh` again from the new location. |
| The agent goes straight to a solution without asking anything | Normal when the code answers everything. Check the "Giả định" (assumptions) section of the report; for any assumption it should have asked about, tell it to record a `clarify.should-have-asked` learning. |
| A question is hard to understand | Ask right away. The agent rewrites it and records a `clarify.missing-context` learning. |
| The report is wrong about the code | Point out the error. The agent fixes it and records an `evidence.*` learning. If the wrong claim has a valid citation, it is a reasoning error the reviewer should have caught, so say so for a learning. |
| `code-planner` refuses to plan | The report is not `status: reviewed` (a `checked` report needs your approval first), questions are still open, or no option was chosen. Run `/code-analyst continue <slug>`. |
| The agent re-reads a flow analyzed before | Check whether `.analysis/kb/INDEX.md` has that flow and whether its keywords match how you described the task. The card may be `stale` because the code changed; run `kb_check.py` to see. |
| A flow card is wrong about the code | Tell the agent to fix the card and record a `locate.stale-kb` learning. If the card is badly wrong, delete the card file and its line in `INDEX.md`; the agent will trace it again next time. |
| Check citations by hand | `python3 <config>/skills/grounding-check/scripts/verify_citations.py --root <repo> <repo>/.analysis/<slug>/04-report.md`. Add `--fix` to let the script fix shifted line numbers and file names missing a path (do not use `--fix` on `03-questions.md`, which holds your answers). |

## 13. Repo layout

```
my-agent/
├── README.md                 # short introduction
├── AGENTS.md / CLAUDE.md     # conventions for AI working in this repo
├── docs/                     # documentation, index in docs/README.md
├── .claude/
│   ├── skills/               # skills: code-analyst, code-planner, code-recon, clarify-questions,
│   │                         #         grounding-check, self-improvement, translate-vi, flow-analyst,
│   │                         #         draw-mermaid, impact-analyst, interview-coach
│   ├── agents/               # subagents: code-recon, analysis-reviewer, plan-reviewer,
│   │                         #            translation-reviewer, flow-reviewer, impact-reviewer
│   └── hooks/                # hooks: read-watch (watches file reads)
├── .learnings/               # learnings about how the agents work (created with the first learning)
├── external/                 # other people's repos cloned to read or try (git-ignored)
└── scripts/
    ├── install.sh            # install / uninstall, everything or selected items
    ├── deps.txt              # what needs what
    ├── test_*                # tests for the scripts
    └── read_watch_report.py  # read-watch report
```
