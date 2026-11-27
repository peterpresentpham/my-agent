# my-agent

Personal repo of agents and skills shared across all projects. Overall design: `PROTOTYPE.md`. Per-agent design: `docs/agents/`. User guide: `docs/HUONG-DAN.md`.

## Layout

- `.claude/skills/<name>/SKILL.md`: skills (Agent Skills format). This is where the *how* lives.
- `.claude/agents/<name>.md`: Claude Code subagents. Keep them thin: tools + model + skills.
- `.learnings/<agent>/`: raw learnings written by conversations, one file per learning.
- `evals/<agent>/`: eval cases.
- `scripts/install.sh`: symlinks skills and agents into the user's Claude Code config dir.
- `vendor/`: third-party source, for reference only; never installed.

## Rules

- **Language:** the user writes in Vietnamese. Reply and write user-facing docs in Vietnamese; keep code identifiers, commands and technical terms in English.
- **Skills are live everywhere:** they are symlinked into the user config, so editing a skill changes behavior in every conversation. Only edit skills in a session working *on this repo*, with a stated reason (a learning id or a user request), and describe the change in the commit message.
- **Scripts:** Python 3.9+, standard library only.
- **Privacy:** never commit secrets or verbatim code from company repos into `.learnings/`.
- **Commits:** when the user asks to commit without further instructions, stage **all** changes (`git add -A`) and create **one single commit** covering everything. Write the message so it summarizes all the changes.
