# Topics

For each topic: what to open with, then where to push. These are starting points: phrase questions yourself, fit them to the target role, and do not repeat a wording listed in `progress.md`. Prefer the user's own project as the setting when their sources cover the topic.

## Core (most backend roles)

| Topic key | Open with | Push on |
|---|---|---|
| `project-overview` | Describe the system in one minute | Why this architecture; what would break first at 10x; which part is really yours |
| `own-story` | The hardest bug or design you handled yourself | What you tried first; how you proved the fix; what it cost; what you would do differently |
| `transaction-isolation` | What a transaction guarantees and what it does not | Two concurrent requests on one row; default isolation level of the database they use; write skew |
| `locking` | Two people take the last seat | Pessimistic vs optimistic vs constraint; lock order and deadlock; lock held during a slow call |
| `idempotency` | The same request arrives twice | Where the key lives; concurrent duplicates; same key, other body; timeout with unknown result |
| `messaging` | Why a queue here instead of a direct call | At-least-once; ordering; poison message; what is lost if the broker dies |
| `outbox-consistency` | Save to the database and publish an event safely | Crash between the two; duplicate publish; how long readers see old data |
| `external-calls` | Calling a partner API that is slow or fails | Timeout per layer; which errors to retry; retry storm; circuit breaker |
| `indexing-performance` | A query became slow | Reading the plan; composite index order; cost of indexes; N+1 |
| `caching` | When to add a cache | Invalidation; stale reads; stampede; what if the cache is down |
| `api-security` | How a request is authenticated and authorised | Token expiry and revocation; webhook signatures; secrets; object-level permission |
| `testing-operations` | How you know a release is safe | What to test at which level; migration without downtime; rollback; what you watch after deploy |
| `system-design` | A small design exercise for the role | Requirements first; data model; the failure path; numbers; what to leave out |
| `language-framework` | Core of the language and framework in the job ad | Memory and concurrency model; how the framework handles transactions; a common trap |

## Finance and banking

| Topic key | Open with | Push on |
|---|---|---|
| `ledger` | Store a balance, or compute it from entries | Append-only; reversal instead of edit; double entry; locking a balance that is a sum |
| `money-representation` | How to store and round money | Why not floating point; when to round; currencies; splitting an amount |
| `payment-lifecycle` | From authorisation to settlement | Hold, capture, release; partial refund; refund arriving before its payment |
| `reconciliation` | How do you know your books match the bank's | Three-way match; classes of difference; suspense account; who fixes it and how |
| `unknown-result` | The transfer timed out. Did the money move? | Query before retry; pending state; what the customer sees |
| `audit-control` | Who changed this and who approved it | Maker-checker; segregation of duties; immutable log; closing a period |

## Behavioural

| Topic key | Open with | Push on |
|---|---|---|
| `introduction` | Tell me about yourself | Under 2 minutes; relevance to this job |
| `motivation` | Why leave, why here | Negativity about the employer; generic reasons |
| `conflict-mistake` | A disagreement, or a mistake you made | Own part; what changed afterwards |
| `ai-usage` | How you use AI at work | How you verify its output; what you never give it; a piece of code you must explain without it |

## Mock interview

Order: `introduction` → `project-overview` → `own-story` with deep probing → 2–4 knowledge topics for the role → one `system-design` or finance scenario → one behavioural → "Bạn có câu hỏi gì cho chúng tôi không?" (graded too). Drop knowledge topics first when time is short.
