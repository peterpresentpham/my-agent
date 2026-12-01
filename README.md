# my-agent

Personal agents and skills for Claude Code, shared across every repo and conversation.

Full user guide (Vietnamese): [docs/HUONG-DAN.md](docs/HUONG-DAN.md).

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

Analyzes a codebase for a task. It reads code with `file:line` evidence, asks self-contained clarifying questions, then writes a report: current state, 2–3 approaches, and a recommended solution. Design: [docs/agents/code-analyst.md](docs/agents/code-analyst.md).

```
/code-analyst <task>
/code-analyst lite <task>
/code-analyst full <slug>
/code-analyst continue <slug>
/code-analyst retro <slug> [base..head]
```

- `<task>`: a new task; the description may be vague.
- `lite`: save tokens. It asks for context first, reads within a small budget, proposes one approach and skips the independent review. The report lists what was not checked.
- `full`: upgrade a lite analysis, reusing its evidence and your answers.
- `continue`: resume after answering questions, or from a new conversation.
- `retro`: after the task is coded, compare the report with the real diff and log learnings.

Output goes to `<repo>/.analysis/<slug>/`:

| File | Content |
|---|---|
| `01-intake.md` | Task understanding, research questions |
| `02-evidence.md` | Evidence ledger with `file:line` quotes |
| `03-questions.md` | Clarifying questions and answers |
| `04-report.md` | Current state, approaches, solution |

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
