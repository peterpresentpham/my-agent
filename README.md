# my-agent

Personal agents and skills for Claude Code, shared across every repo and conversation.

Full user guide: [docs/GUIDE.md](docs/GUIDE.md).

## Install

```bash
git clone git@github-personal:peterpresentpham/my-agent.git
cd my-agent
scripts/install.sh --help        # options, valid names
scripts/install.sh --list        # what is installed
scripts/install.sh code-analyst  # includes code-planner
scripts/install.sh               # everything
```

Pass any skill or subagent names; what they need is installed too (see [scripts/deps.txt](scripts/deps.txt)). `code-analyst` and `code-planner` always install together. Add `--dry-run` to preview. If a skill and a subagent share a name, use `skills/<name>` or `agents/<name>` to pick one.

The script only creates symlinks in `$CLAUDE_CONFIG_DIR` (default `~/.claude`), so edits in this repo reach every new session.

Uninstall:

```bash
scripts/install.sh --uninstall code-analyst  # one
scripts/install.sh --uninstall               # all
```

Uninstalling one item also removes its dependencies, except main agents and anything other installed items still need. Uninstalling `code-analyst` also removes `code-planner`; `code-planner` cannot be removed on its own.

## Agents

### code-analyst

Analyzes a codebase for a task by tracing its data flow (trigger, processing, storage, side effects, readers) with `file:line` evidence. It asks only what the code cannot answer and what changes the solution, then writes a report: the current flow, the approach(es), and a recommended solution. Each analysis saves **flow cards** in `.analysis/kb/`, checked against the code by a script, so later tasks re-read less. Design: [docs/agents/code-analyst.md](docs/agents/code-analyst.md).

```
/code-analyst [nhỏ|vừa|lớn] <task>
/code-analyst lớn <slug>
/code-analyst continue <slug>
/code-analyst retro <slug> [base..head]
```

- `<task>`: a new task; the description may be vague. The agent picks a level (small, medium, large) and says why; you can force one. `lite` means small.
- `lớn <slug>`: upgrade an existing analysis to the large level (more reading plus an independent review).
- `continue`: resume after answering questions, or from a new conversation.
- `retro`: after the task is coded, compare the report with the real diff, log learnings and fix the flow cards.

Output goes to `<repo>/.analysis/`:

| File | Content |
|---|---|
| `kb/INDEX.md`, `kb/flows/*.md` | Flow cards reused across tasks |
| `<slug>/01-intake.md` | Task understanding, level, matching cards |
| `<slug>/02-evidence.md` | Evidence ledger: the flow, users of the change area, `file:line` quotes |
| `<slug>/03-questions.md` | Questions and answers (only if something had to be asked) |
| `<slug>/04-report.md` | Current flow, approaches, solution, impact, assumptions |

### code-planner

Turns a reviewed `code-analyst` report into an implementation plan for fairly large tasks. The plan has 3–7 phases of about one PR each, every phase with interfaces, tests, verify commands and rollback. Output: `.analysis/<slug>/05-plan.md`. Design: [docs/agents/code-planner.md](docs/agents/code-planner.md).

```
/code-planner <slug>
/code-planner continue <slug>
/code-planner next <slug>
```

- `<slug>`: draft the outline, then stop for your approval.
- `continue`: write the detailed phases after approval.
- `next`: print a brief of the next phase to hand to another conversation.

### translate-vi

Translates English fiction (a short story or a whole book) into natural Vietnamese. It first writes a translation bible (characters, a speaker-to-listener pronoun matrix, how the narrator refers to each character, terms) and waits for your approval, then translates segment by segment with paragraph alignment, script checks and an independent editor. Design: [docs/agents/translate-vi.md](docs/agents/translate-vi.md).

```
/translate-vi <file>
/translate-vi continue <slug>
/translate-vi check <slug>
```

Output goes to `translations/<slug>/` in the current folder; the final text is `translation.vi.md`.

### flow-analyst

Explains how one flow runs today, from an entry point (route, CLI command, job, consumer, webhook), following the data hop by hop. Every interaction names its mechanism (sync API, webhook, queue, table used as a queue, cron, DB connection through pool or pooler…) instead of "A calls B", with `file:line` evidence, Mermaid diagrams, failure behaviour, external dependencies and a check of the repo's docs. An independent reviewer checks each new document. Output: `.analysis/traces/<slug>.md`. Design: [docs/agents/flow-analyst.md](docs/agents/flow-analyst.md).

```
/flow-analyst <entry point or question>
/flow-analyst <slug>
/flow-analyst review <slug>
```

### self-improvement

Groups logged learnings and proposes small skill changes for you to approve. Run it inside this repo:

```
/self-improvement review code-analyst
```

Quick stats:

```bash
python3 .claude/skills/self-improvement/scripts/\
learnings.py stats --agent code-analyst
```

## Docs

Index: [docs/README.md](docs/README.md). Conventions for AI agents working on this repo: [AGENTS.md](AGENTS.md).
