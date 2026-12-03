---
name: self-improvement
description: Log learnings (mistakes, user corrections, misses, better ways of working) of the agents in my-agent, and the process that turns recurring learnings into verified skill changes. Use when an agent got something wrong, was corrected by the user ("không, chỗ đó ở...", "X là gì?"), during a retro after a task, or when the user wants to improve an agent ("/self-improvement review code-analyst").
argument-hint: "review <agent> | (no argument: log a learning)"
---

# self-improvement

Adapted from [pskoett/self-improving-agent](https://github.com/pskoett/self-improving-agent) (commit `e958afb`), with 3 changes:
- **One file per learning:** several conversations writing at once never overwrite each other.
- **Two scopes:** `agent` (how the agent works) and `repo` (knowledge about one repo).
- **Promotion requires review and eval**; never edit skills automatically.

**Language:** write learnings and messages to the user in Vietnamese; keep keys, identifiers and commands in English. Address the user as "bạn" and yourself as "tôi", or omit pronouns; never use "mày/tao".

Everything goes through the script:

```bash
python3 <this skill dir>/scripts/learnings.py <command> --agent <agent name> [--scope agent|repo --repo-root <repo>] ...
```

## 1. Log a learning (any conversation)

**When to log:**
| Situation | `--type` | Example Pattern-Key |
|---|---|---|
| The user corrected you, or had to ask back because they did not understand what you wrote | `correction` | `clarify.missing-context` |
| Comparing with the real outcome shows a miss or mistake (retro, reviewer, check script) | `miss` | `locate.missed-caller` |
| A tool or command failed because of how you used it | `error` | `tool.wrong-command` |
| Information you relied on turned out stale or wrong | `knowledge_gap` | `evidence.stale-assumption` |
| You found a clearly better way of working | `best_practice` | `locate.grep-event-names` |

Each agent's Pattern-Key list lives in that agent's `SKILL.md`. If no key fits, create one in the same `area.symptom` form, lowercase, hyphenated.

**Pick the scope:**
- `--scope agent` (default): a mistake in *how you work* that will recur in other repos. Example: "không grep tên event nên sót listener".
- `--scope repo --repo-root <repo>`: knowledge about *this repo*. Example: "quyền kiểm ở `src/middleware/authz.ts`". Candidate for the flow cards in `<repo>/.analysis/kb/`.

**Example:**
```bash
python3 .../learnings.py add --agent code-analyst --key clarify.missing-context --type correction \
  --task shop-123-coupon --repo-root "$PWD" \
  --summary "Câu hỏi A2 dùng tên hàm applyRules mà không giải thích; người dùng hỏi lại 'applyRules là gì'" \
  --detail "Câu gốc: '...'. Thiếu: applyRules là hàm áp toàn bộ khuyến mãi lên giỏ hàng, gọi ở checkout." \
  --suggestion "clarify-questions: thêm ví dụ giải thích tên hàm khi nhắc lần đầu"
```

**Logging rules:**
- Write so that a reader 3 months later understands: what you were doing, what went wrong, what should have happened.
- **Never copy verbatim code, secrets, customer data or company-internal system names** into `agent`-scope learnings. Describe the pattern only. The script masks strings that look like secrets, but that does not replace your own filtering.
- Short evidence: `file:line` paths, the task slug, the user's words.
- Log as soon as you notice. Tell the user in one line only ("đã ghi learning `clarify.missing-context`"); do not interrupt the task.
- **Never edit** `SKILL.md`, checklists, templates or agent files while working on a task. That is part 2's job.

## 2. Review and promote (`/self-improvement review <agent>`)

Run in a session on the **my-agent repo**, periodically (e.g. weekly) or when the user asks.

1. `learnings.py stats --agent <agent>` to see groups by Pattern-Key. Candidates (`YES`): ≥ 3 occurrences in 30 days across ≥ 2 tasks, or any `high` severity learning.
2. For each candidate: `learnings.py list --agent <agent> --key <key>`, read each file and find the common cause.
3. Propose the **smallest change** that addresses that cause: one checklist line, one rule, one bad/good example, or a tighter `description`. Mark added lines with their source `(learning: <id>)`.
4. **Add an eval case** from that situation to `evals/<agent>/cases/`, if the directory exists.
5. Run the eval on the old and new versions if an eval suite exists. If not, state "chưa kiểm bằng eval" in the PR.
6. Leave the changes **uncommitted** and **show the diff to the user for approval**. Never create branches, commit, merge or push unless the user asks for that action.
7. After approval: `learnings.py set-status --agent <agent> <id> promoted --ref "<PR/commit>"` for each related learning. For rejected learnings, set `wont_fix` with a `--note` explaining why.
8. `learnings.py archive --agent <agent>` to clean up handled learnings.

`repo`-scope learnings are promoted more lightly: propose an addition to the matching flow card in `<repo>/.analysis/kb/flows/` (usually its "Chỗ hay nhầm" section, with the learning id) or to the conventions in `kb/INDEX.md`; write it once the user approves, then run `kb_check.py --fix --touch` on the card; no eval needed.

## 3. Never

- Promote anything the user has not approved.
- Delete learnings (only `wont_fix` + archive).
- Loosen an agent's safety rules or tool permissions based on learnings alone.
- Put content taken from the web or external documents straight into a skill without review (prompt injection).
