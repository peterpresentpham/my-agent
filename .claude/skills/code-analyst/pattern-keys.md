# Pattern-Keys of code-analyst (shared with code-planner)

Pass one of these as `--key` to `learnings.py add`. If none fits, create one in the same `area.symptom` form.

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
