# flow-analyst reference

Read this file completely before tracing. It holds the questions every hop must answer, the mechanism vocabulary, the pattern names, and the writing and diagram rules. `scripts/trace_lint.py` reads the two `lint:` blocks at the end: keep their format (one entry per line, `#` starts a comment).

## 1. Questions every hop must answer

A **hop** is one step of the flow: the code that receives the data, what it does, and how the data moves on. For every hop on the main path, answer all seven. When the code cannot answer one, write `[Chưa xác minh]` and why (e.g. "pool size comes from env `DB_POOL_SIZE`, value not in the repo"). Never leave one out silently.

1. **Where:** `path:line` of the code, and the process it runs in (web server, worker, cron job, CLI, client, library caller). Two hops in different processes always communicate through a mechanism from section 2.
2. **What:** what data comes in, what goes out, what is validated, transformed or decided. Business meaning first, then technical detail.
3. **How it moves on:** exactly one mechanism type from section 2, with all its required attributes, and whether it is synchronous or asynchronous for the caller.
4. **What is stored, where:** table, file, cache key, queue, object. Who owns that store (which component creates its schema and is meant to write it). Who else writes it.
5. **Side effects:** events, jobs, notifications, emails, audit rows, cache invalidation, business-relevant logs or metrics.
6. **On failure:** timeout or rejection; retry (who, how many times, with what backoff); can the step run twice and what happens then; is data lost or left half-done; is the error swallowed, logged, or returned to the caller.
7. **Pattern:** only when the code clearly shows one; use the standard name from section 3. If it deviates, write "gần <tên>, khác ở: …".

After the main path, answer once for the whole flow:
- **Readers:** who reads the stored data later (other endpoints, jobs, reports, other services). Grep the table, key, topic or file name; do not stop at the first hit.
- **Repo docs:** what the README and docs say about this flow (limits, guarantees, which service is used, how to run it). Compare each claim with the code: `Khớp`, `Lệch` or `Chưa kiểm`.
- **Config and deployment:** defaults and env vars (names only, never secret values), timeouts, pool sizes, worker counts, schedules, the process that runs each hop.
- **External dependencies:** every service, API, SaaS, model or network library the flow uses. For each: official or not (an undocumented endpoint, scraping HTML, a private API used through a reverse-engineered client are `unofficial`), limits (quota, size, rate), where auth comes from, and what happens when it fails or changes.

## 2. Mechanism vocabulary

Every interaction between hops in **different components or processes**, every arrow in a diagram, and every cell in the "Giao tiếp" column uses one of these types with its required attributes. Unknown attributes are `[Chưa xác minh]`, never omitted. Never write "A gọi B", "A kết nối với B" or "A gửi sang B" without the mechanism.

| Type | Required attributes |
|---|---|
| `sync-api` (HTTP/REST, gRPC, GraphQL, RPC) | caller → callee; method + path or RPC name; auth; timeout; retry; idempotency |
| `webhook` | **who provides the endpoint** and who fires it; event; signature or auth check; sender's retry policy; duplicate handling |
| `queue` / `pub-sub` (broker) | broker; topic or queue; producer and consumer; delivery (at-most-once / at-least-once / exactly-once); ordering; dead-letter |
| `db-queue` (a table used as a queue) | table; who inserts, who takes; how work is claimed (polling, `SELECT … FOR UPDATE SKIP LOCKED`, lease/`locked_until`, `LISTEN/NOTIFY`); resume point or cursor; duplicate handling |
| `polling` / `cron` | schedule; what is polled; cursor or time window; what happens if a run overlaps the next one |
| `shared-db` (reading or writing another component's tables) | tables; owner of the schema; read or write |
| `db-connection` | driver or ORM; pool and its size; direct or through a pooler; pooler mode (session / transaction); which env var holds the address |
| `file` / `object-storage` | path or bucket and key; format; who writes, who reads; cleanup |
| `in-process` | direct function or method call inside one process; sync or async (event loop, thread, task) |
| `subprocess` / `ipc` | command; channel (stdin/stdout, socket, pipe); timeout; exit-code handling |
| `stream` (WebSocket, SSE, gRPC stream) | who opens the connection; direction of data; reconnect |
| `unofficial` | endpoint or page; how you know it is not an official API; how the response is parsed; what breaks if the other side changes |

Notes:
- `in-process` calls between functions of one process are normal steps of the table; they need no attribute list beyond sync/async. Use a mechanism attribute list whenever the data crosses a process, network, storage or language boundary.
- A database used for **both** storage and hand-off between processes is two things: `db-connection` (how each process connects) and `db-queue` or `shared-db` (how they hand off). Describe both.
- "Async" must say what kind: a queued job, a background task in the same process, a fire-and-forget HTTP call, an event loop `await` (which is still sequential for that request).

## 3. Pattern names

Name a pattern only with evidence (cite the code). Prefer the standard name; add the framework's own name in parentheses if it helps. If the code is close but not the same, write "gần <tên>, khác ở: …" and say what the difference means in practice (e.g. "no dedup, so a retry can send twice").

**Architecture styles:** Layered (N-tier); Hexagonal / Ports and Adapters; Clean Architecture; MVC / MVVM; Pipe-and-Filter (pipeline); Event-driven; Modular monolith; Microservices; Serverless functions; Batch / ETL; Client–server; Plugin architecture.

**Integration (Enterprise Integration Patterns, microservices.io):**
- Request–Reply: caller waits for the answer.
- Publish–Subscribe: one event, many independent consumers.
- Competing Consumers: several workers take from one queue; each item processed by one.
- Polling Consumer: the consumer asks for work on a schedule.
- Transactional Outbox: the business row and an outbox row are written in **one** transaction; a relay publishes the outbox later.
- Idempotent Receiver: duplicates detected by a key and ignored.
- Dead Letter Channel: items that keep failing are moved aside.
- Saga: a multi-step business transaction with compensating steps instead of one DB transaction.
- CQRS: separate write model and read model.
- API Gateway / Backend for Frontend: one entry service routing or aggregating for clients.
- Strangler Fig: new code gradually replacing an old system behind the same entry.
- Anti-Corruption Layer: an adapter translating another system's model into ours.
- Webhook / Callback: the other side calls an endpoint we provide when something happens.

**Resilience (Release It!):** Timeout; Retry with backoff (and jitter); Circuit Breaker; Bulkhead; Rate limiting / throttling; Lease with fencing token; Leader election; Graceful degradation / fallback.

**Data (PoEAA, DDD):** Repository; Unit of Work; Active Record; Data Mapper; Aggregate; Domain Event; Cache-aside; Write-through cache; Read replica; Connection pool; Optimistic locking (version column); Pessimistic locking (`SELECT … FOR UPDATE`); Soft delete; Event sourcing.

**Code level (GoF), only when it shapes how the system is extended:** Strategy; Adapter; Factory; Observer; Template Method; Decorator (middleware chains); Command.

## 4. Writing rules

- Write for a reader who knows software but not this repo. Start every section with its conclusion in one or two sentences, then the detail.
- The business flow (section "Luồng nghiệp vụ") uses no code names: what the user or system wants, what happens, what the result is.
- Explain each standard term the first time it appears, in a few words (e.g. "Polling Consumer: worker tự hỏi DB định kỳ xem có việc không").
- Confidence labels, literal: `[Chưa xác minh]` (could not be checked; say why), `[Suy luận]` (concluded from several cited places; cite them), `Đã chốt (bạn xác nhận YYYY-MM-DD)` (the user confirmed it in chat).
- Numbers state what they measure and where they come from (`timeout 30s, \`app/x.py:12\``).
- Failures are concrete: which error, who sees it, is it retried, can it duplicate, what state is left behind.
- Never describe what the code should do or how to change it. Risks say what can go wrong today and why, not the fix.

## 5. Diagram rules (Mermaid)

- **Flow:** `sequenceDiagram`. `->>` synchronous request, `-->>` its reply, `-)` asynchronous hand-off (fire-and-forget, enqueue, publish). Every request message names the mechanism, e.g. `API->>DB: INSERT export_jobs (db-connection, pool)`. Use `alt` / `opt` for the main failure branch. Use `participant X as Name` so names read well.
- **Blocks:** `flowchart LR`. Every edge has a label with the mechanism: `A -->|HTTPS POST /orders, sync| B`, `W -.->|db-queue: poll 5s, SKIP LOCKED| DB`. Solid edge = synchronous, dotted (`-.->`) = asynchronous. Shapes: `[(name)]` database, `[[name]]` queue or topic, `{{name}}` external service. `subgraph` for a process or system boundary.
- Do not use Mermaid `C4*` diagrams (experimental, render poorly).
- At most about 15 participants or nodes per diagram; split otherwise.
- Quote node text that contains special characters: `A["POST /orders"]`.

## 6. Lint blocks

Mechanism keywords: a label, "Giao tiếp" cell or sentence counts as naming a mechanism when it contains one of these (case-insensitive; ASCII words match whole words only).

```lint:mechanisms
# type names
sync-api
webhook
queue
pub-sub
db-queue
polling
cron
shared-db
db-connection
object-storage
in-process
subprocess
ipc
stream
unofficial
# synchronous calls
HTTP
HTTPS
REST
gRPC
GraphQL
RPC
GET
POST
PUT
PATCH
DELETE
sync
async
đồng bộ
bất đồng bộ
await
callback
# messaging
publish
subscribe
enqueue
consume
consumer
producer
topic
broker
pubsub
hàng đợi
# database
SQL
SELECT
INSERT
UPDATE
UPSERT
transaction
SKIP LOCKED
LISTEN
NOTIFY
lease
pool
pooler
ORM
driver
truy vấn
# scheduling
poll
schedule
scheduler
định kỳ
# files and processes
file
bucket
stdin
stdout
socket
pipe
spawn
exec
WebSocket
SSE
gọi hàm
function call
thread
event loop
scrape
không chính thức
```

Vague verbs: a sentence or cell containing one of these must also contain a mechanism keyword.

```lint:vague
gọi đến
gọi tới
gọi sang
gọi qua
kết nối với
kết nối tới
kết nối đến
tương tác với
giao tiếp với
liên kết với
gửi tới
gửi sang
gửi đến
đẩy sang
đẩy tới
talks to
connects to
communicates with
interacts with
sends to
```
