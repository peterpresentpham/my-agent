# my-agent

Personal repo of agents and skills shared across all projects. Per-agent design: `docs/agents/`. User guide (English): `docs/GUIDE.md`.

## Layout

- `.claude/skills/<name>/SKILL.md`: skills (Agent Skills format). This is where the *how* lives.
- `.claude/agents/<name>.md`: Claude Code subagents. Keep them thin: tools + model + skills.
- `.claude/hooks/`: Claude Code hooks, installed by hand (see `docs/GUIDE.md`, section 10). `read-watch.py` only observes file reads and warns the user; it never blocks or adds context.
- `.learnings/<agent>/`: raw learnings written by conversations, one file per learning.
- `evals/<agent>/`: eval cases.
- `scripts/install.sh [<name>...]`: symlinks all or selected skills and agents (plus dependencies) into the user's Claude Code config dir (`--help` lists the options). Test: `python3 scripts/test_install.py`.
- `scripts/test_*.py`: tests, run one directly or all with `python3 -m unittest discover -s scripts`. Shared helpers: `scripts/testlib.py`.
- `scripts/deps.txt`: dependencies between skills and agents, plus the main agents (`@main`). Update it whenever a skill or agent is added, renamed, removed, or starts/stops using another one.
- `docs/external-skills.md`: third-party skills and agents reviewed (links only; do not vendor third-party code).
- `external/`: third-party repos cloned locally to read or try. Git-ignored; never commit or copy their code into `.claude/`.

## Rules

- **Language:** the user writes in Vietnamese. Reply and write user-facing docs in Vietnamese (exceptions: `README.md` and `docs/GUIDE.md` are in English, at the user's request); keep code identifiers, commands and technical terms in English. Address the user as "bạn"/"tôi" or omit pronouns; never "mày/tao".
- **Skill and agent language:** instruction files (`.claude/skills/*/SKILL.md`, checklists, `.claude/agents/*.md`) are written in **English** (fewer tokens, more reliable instruction-following), and each one tells the agent to talk to the user and write output files in Vietnamese. **Templates** (`templates/*.md`) are the skeletons of files the user reads, so they stay in **Vietnamese**. Template headings quoted by skills or scripts (e.g. "Đã chốt", "Luồng", "Giới hạn của lần phân tích", "Thay đổi so với kế hoạch", `Nguồn:`/`Trích:`) must stay identical in both places.
- **Skills are live everywhere:** they are symlinked into the user config, so editing a skill changes behavior in every conversation. Only edit skills in a session working *on this repo*, with a stated reason (a learning id or a user request), and describe the change in the commit message.
- **Scripts:** Python 3.9+, standard library only (`install.sh`: bash 3.2). Exception: `draw-mermaid/scripts/tidy_mermaid.mjs` and its test are Node, because Mermaid only runs in JavaScript. All console output (messages, errors, `--help`) is in **English**; content that scripts write into learning files stays in Vietnamese.
- **Privacy:** never commit secrets or verbatim code from company repos into `.learnings/`.
- **Git: never on your own.** Do not commit, create or switch branches, merge, push, or rewrite history unless the user asks for that exact action in this conversation. This overrides any skill that says to commit or branch (e.g. `self-improvement` review). Leave changes uncommitted, show the diff or a summary, and wait.
- **Commits:** when the user asks to commit without further instructions, stage **all** changes (`git add -A`) and create **one single commit** covering everything. Write the message so it summarizes all the changes.
- **Commit messages:** at most 2 short sentences in total (subject line included) that summarize the change. Do not list every change or explain details.
