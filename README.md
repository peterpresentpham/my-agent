# my-agent

[Agent Skills](https://agentskills.io) and subagents for Claude Code: codebase analysis, code flow tracing, implementation planning, change impact analysis, Mermaid diagrams, English-to-Vietnamese translation and interview practice. Install once, use them in every repo and every session.

| Command | Use it when |
|---|---|
| [`/flow-analyst`](#flow-analyst) | You want to understand how a flow in the code works today |
| [`/code-analyst`](#code-analyst) | You have a task and need to know the current code and which approach to take |
| [`/code-planner`](#code-planner) | The analysis is done and a large task needs to be split into phases |
| [`/impact-analyst`](#impact-analyst) | A change is written and you want to know what it affects and whether it breaks anything |
| [`/draw-mermaid`](#draw-mermaid) | You need a Mermaid diagram, or want to tidy a tangled one |
| [`/translate-vi`](#translate-vi) | You want to translate a story or book from English to Vietnamese |
| [`/interview-coach`](#interview-coach) | You want to practise a technical interview |

For a large task, the usual order is `/code-analyst` → `/code-planner` → code each phase (`/impact-analyst` before merging) → `/code-analyst retro`.

The skills talk to you and write their results in Vietnamese.

## Install

```bash
git clone https://github.com/peterpresentpham/my-agent.git
cd my-agent
scripts/install.sh               # everything
scripts/install.sh flow-analyst  # or only the skills you need
```

Then open a new Claude Code session. The script also installs whatever a skill depends on. It only creates symlinks, so edits in this repo reach every new session. To uninstall or see other options, run `scripts/install.sh --help`.

**Other tools:** the skills use the open `SKILL.md` format, so tools that support Agent Skills may be able to load the folders in `.claude/skills/`. This is untested. The subagents, hooks and installer are made for Claude Code.

## Main skills

### flow-analyst

Explains how **one flow** runs today, from its entry point (route, job, webhook, CLI command…) and step by step along the data. The document has diagrams, `file:line` evidence, how the parts communicate, and what happens on failure. It only reads code and never proposes changes.

```
/flow-analyst luồng tạo đơn hàng từ API
```

Output: `.analysis/traces/<slug>.md`

### code-analyst

Analyzes the code **for a task**, even a vaguely described one. It traces the relevant data flow, asks only what the code cannot answer, then writes a report with the current flow, the possible approaches and a recommended solution. Flows it has read are saved, so later analyses go faster.

```
/code-analyst <task>             # picks the depth itself
/code-analyst lớn <task>         # set the depth: nhỏ (small), vừa (medium) or lớn (large)
/code-analyst continue <slug>    # resume an unfinished analysis
/code-analyst retro <slug>       # after coding, compare the report with the real diff and log lessons
```

Output: `.analysis/<slug>/04-report.md`

### code-planner

Turns a `code-analyst` report into a plan of 3–7 phases. Each phase is about one PR, can be merged and deployed on its own, and comes with tests, verification commands and a rollback.

```
/code-planner <slug>             # draft the outline, then wait for approval
/code-planner continue <slug>    # once approved, write the detailed phases
/code-planner next <slug>        # brief of the next phase, to hand to another session
```

Output: `.analysis/<slug>/05-plan.md`

### impact-analyst

Finds what a change **affects beyond its diff**: other flows, other repos, existing data, queued jobs, installed apps, deploy order. It reuses `flow-analyst` documents, proves each problem with a path through the code, and lists what it did not check. It never edits code. For a line-by-line review, use Claude Code's built-in `/code-review`.

```
/impact-analyst                  # current branch and uncommitted work
/impact-analyst <PR|branch|commit>
/impact-analyst <slug>           # after new commits, check only what changed
```

Output: `.analysis/impacts/<slug>.md`

### draw-mermaid

Draws a Mermaid diagram, or tidies an existing one, so it reads well on GitHub and in Markdown files. For flowcharts, a script reorders the lines to reduce crossing links without changing the content. Needs Node, Chrome, and the `mermaid` and `playwright-core` libraries ([details](docs/GUIDE.md#7-using-draw-mermaid)).

```
/draw-mermaid vẽ luồng đăng nhập bằng Google
/draw-mermaid docs/abc.md
```

### translate-vi

Translates a short story or a whole book into natural Vietnamese. It first writes a translation bible (characters, pronouns, terms) and waits for your approval, then translates segment by segment, runs script checks and has a separate agent edit the result.

```
/translate-vi <file>
/translate-vi continue <slug>    # keep translating, even in a new session
```

Output: `translations/<slug>/translation.vi.md`

### interview-coach

Plays the interviewer: asks one question at a time, probes the answer, grades it against a fixed rubric and remembers weak spots for the next session. It works from your own notes and never gives the answer first.

```
/interview-coach                 # continue, weak spots first
/interview-coach <topic>
/interview-coach thử 45          # 45-minute mock interview, feedback at the end
```

Output: `~/.interview-coach/progress.md` (personal, outside this repo)

## Supporting agents

These run in their own context and are called by the skills when needed; you do not call them yourself.

| Agent | Job |
|---|---|
| `code-recon` | Traces code and records evidence for `code-analyst` |
| `analysis-reviewer` | Reviews `code-analyst` reports |
| `plan-reviewer` | Reviews `code-planner` plans |
| `flow-reviewer` | Reviews `flow-analyst` documents |
| `impact-reviewer` | Reviews `impact-analyst` documents for risky changes |
| `translation-reviewer` | Edits `translate-vi` translations |

## More

- [docs/GUIDE.md](docs/GUIDE.md): full user guide, including troubleshooting and how to improve the agents.
- [docs/README.md](docs/README.md): documentation index, including the design of each agent (in Vietnamese).
- [AGENTS.md](AGENTS.md): conventions for working on this repo.

## License

[MIT](LICENSE)
