---
name: clarify-questions
description: Rules for writing clarifying questions to the user so that you ask the right questions, few but on target, and each one is self-contained (the reader understands and can answer it without seeing the code or the chat history). Use whenever an agent needs to ask the user something before designing or doing a vague task.
---

# clarify-questions

**Language:** questions are written in Vietnamese for the user; keep code identifiers and technical terms in English. Address the user as "bạn" and yourself as "tôi", or omit pronouns; never use "mày/tao".

When called by `code-analyst` with `mode: lite`, the rules in its `lite.md` override this file where they differ (context questions first, rule 1, question limit, shorter scan table, no reader test).

## Step 0: restate the task

Before any question, write the section **"Cách hiểu task"** (3–5 lines, plain words):
- what is wanted, for whom, and why (as far as the user has said);
- code findings that change how the task should be understood: constraints, conflicts, a much cheaper path.

End with one line inviting corrections: "Sai chỗ nào thì sửa giúp."

If the user **has not said why** they need this task, even if you can guess, the first question is **A0**: one open question about the reason, **without** options. Reason: the user's own words carry intent that options invented by the agent cannot capture. Example: "Màn hình đơn hàng hiện đã lọc được theo trạng thái và ngày. Cần thêm lọc theo kho để giải quyết việc gì: nhân viên kho tìm đơn của kho mình, hay báo cáo tồn theo kho? Hai việc này dẫn tới hai thiết kế khác nhau."

## Step 1: scan for ambiguity by category

Go through each category and mark it **Rõ / Một phần / Thiếu** (clear / partial / missing) based on the task, the intake and the evidence ledger:

| Category (Vietnamese label used in the file) | Look at |
|---|---|
| Phạm vi | Goal, "done" criteria, what is out of scope |
| Người dùng và luồng | Who uses it, main steps, error/empty/loading states |
| Dữ liệu | Entities, relations, state lifecycle, uniqueness, volume |
| Dữ liệu cũ và tương thích | Existing data handling, old API clients breaking, migration |
| Nghiệp vụ | Calculation rules, permissions, business exceptions |
| Tích hợp ngoài | External services; what happens when they fail or are slow |
| Edge case | Concurrency, duplicates, limits, retries, event order |
| Phi chức năng | Performance, security, logs/metrics, per-environment config |
| Thuật ngữ | One concept with several names, or one name for several things |

Every **Một phần** or **Thiếu** category is a candidate question. Pass each candidate through rule 1. Prioritize by **impact × uncertainty**. Write the condensed scan table (category, status, outcome as A#/B#/dropped) into `03-questions.md` so the retro can compare.

## Rule 1: ask only when both conditions hold

An ambiguity becomes a question only when **both** are true:
1. **You cannot answer it yourself** from code, docs, git history or the ticket. Search first, then ask.
2. **Different answers lead to different solutions.** If every answer leads to the same work, do not ask.

Only condition 2 holds but there is a reasonable, low-risk default? Put it in **group B (assumption)**, not group A.

Usually worth asking: business rules, product intent, priorities between conflicting goals, systems outside the repo, scope (how far to go), handling of existing data, backward compatibility.

Usually **not** worth asking: what the code already shows (framework, pattern, table names); code style preferences; small, easily reversible matters; implementation details the agent can decide.

## Rule 2: self-contained

The reader has **not** seen what you read. Write for someone who knows the product but has not opened the code or the evidence ledger.

1. **The question is a complete question** ending with `?`, understandable on its own. Never use a topic label ("Xử lý dữ liệu cũ") as the question.
2. **Why it matters:** right under the question, one plain sentence: what goes wrong if answered wrongly.
3. **Recommendation first:** put your recommended option and its reason right after, so the user can just reply "ok".
4. **Context:** 1–3 plain sentences: what the system does now, where the user sees it.
5. **Put the code inside the question.** Use a code block whose first line is a `file:line` comment, copied verbatim, ≤ 10 lines. Never just write "see E3".
6. **Explain every function name, table, term or abbreviation** the first time it appears: what it is, what it is for.
7. **Letter the options A/B/C…** (2–4 options). Each option states its *consequences*: what the user sees differently, what must change, effort, risk. If numbers are involved, work out a concrete example.
8. **Why you cannot answer it yourself:** what you searched, where, and why the code does not decide it.
9. **One question = one decision.**
10. **No dangling references:** never write "cái đó", "như trên", "luồng kia", "E3", "phương án 2 ở trên". Name things explicitly.

A0 (the question about the reason) is the exception: it needs only context and an open question, no options or recommendation.

## Three groups

- **A. Blocking:** must be answered before design. At most about 5 questions (A0 not counted), ordered by impact. Written fully per rule 2.
- **B. Assumptions:** the agent will proceed with them unless the user objects. 1–3 sentences each, with grounds.
- **C. Worth learning first:** what the user should read up on or ask others before handing the work to AI. Usually parts of the system the agent cannot see, or business knowledge.

Send all of group A at once (do not ask one by one): the user works on several tasks in parallel and answers through the file or another conversation.

## Answer slots

The user answers **inside the file, right below each question**. "Cách hiểu task" and every A, B and C item end with these two lines, each followed by a blank line and left empty when you send the questions. Never collect answers or decisions in a separate section at the end of the file.

- `**Trả lời:**` belongs to the user. An answer is everything between `**Trả lời:**` and `**Đã chốt:**`, on the same line or over several lines.
- `**Đã chốt:**` belongs to the agent: the answer rephrased as a concrete decision.

How to read a slot:
- **Group A:** "ok" accepts the recommendation; a letter picks that option; anything else is free text. **Empty means unanswered**, never accepted. A0 has no recommendation, so it always needs the user's own words.
- **"Cách hiểu task" and group B:** empty means accepted.
- **Group C:** optional. Use any information given there.

The user may also answer in chat: "A2: B", "A1 ok, A3: C", free text, or "ok hết" (accept the recommendation for every A question that is still empty, except A0; it never replaces an answer already in the file).

Template: `templates/03-questions.md` of skill `code-analyst`.

## Bad example and fix

Bad:
> A1. Discount nên apply trước hay sau `calcTotal`? (E3, E5)

Why it is bad: no current state; the reader does not know what `calcTotal` is; `E3`, `E5` are dangling references; no "why it matters", options, consequences or recommendation.

Good: a complete question ("Mã giảm giá trừ vào giá trước thuế hay sau thuế?"); why it matters ("lệch nhau 2k trên mỗi đơn 100k, và hoá đơn sẽ khác số kế toán đang dùng"); recommendation first ("Đề xuất: A, trước thuế, vì luật thuế tính trên giá sau giảm"); the current state in plain words ("tổng tiền giỏ hàng hiện chỉ là tổng giá × số lượng, chưa có thuế"); a quote of `useCartTotal` with an explanation of what it is; options A/B with numbers (88k vs 90k); why it cannot be answered from the code (the repo has no tax code yet; grepped "tax/vat/thue").

## Reader test

Before sending, give **only the full text of the questions** ("Cách hiểu task", A, B, C) to the `question-reader` subagent. Never give it the repo or the evidence ledger. Rewrite any question graded `FAIL` per its feedback.

## After the user answers

- **Re-read the file first**: the user may have edited it. Change it only with small targeted edits; never regenerate the whole file once the questions have been sent.
- **Never change or delete what the user wrote** after `**Trả lời:**`. If they answered in chat, copy their words verbatim into that slot when it is empty. If chat and file disagree, ask which one to use; then add the chosen answer below the old text, marked "Cập nhật:".
- Rephrase each answer as a concrete decision after that item's `**Đã chốt:**`, and print all decisions for the user to check. For an empty B item write "dùng giả định này". Leave it blank for an empty C item. If an answer changes later, update its `**Đã chốt:**`.
- If the user corrects "Cách hiểu task", rewrite the description above its slot (keep their answer); leave no contradicting old version.
- If the user asks back ("X là gì?", "ý là sao?", "ở đâu?"), the question lacked context. Rewrite the question above the slot, keep what they wrote, add a line "Trả lời lại:" below it inside the slot, and leave `**Đã chốt:**` empty: the item stays unanswered until they write after "Trả lời lại:" (or answer in chat). Log learning `clarify.missing-context` with the original question and the missing context.
- If you misread an answer and the user has to correct you: log learning `clarify.misread-answer`.
- If the user corrects your understanding in "Cách hiểu task": log learning `clarify.misread-task`.
