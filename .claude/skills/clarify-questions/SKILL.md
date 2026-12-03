---
name: clarify-questions
description: Rules for deciding whether to ask the user anything before designing a task, and for writing the questions short and plain. Ask only what the code cannot answer and what changes the solution or needs the user's confirmation; zero questions is a good outcome. Use whenever an agent needs to ask the user something before designing or doing a vague task.
---

# clarify-questions

**Language:** questions are written in Vietnamese for the user; keep code identifiers and technical terms in English. Address the user as "bạn" and yourself as "tôi", or omit pronouns; never use "mày/tao".

## When to ask

Ask only when **the code, docs, git history or the task text cannot answer it** (search first), **and** at least one holds:
1. Different answers lead to **different solutions** (different files, data model, scope or effort).
2. The change **alters a flow that runs today** or what users see now, and the user has not asked for that change.
3. It **reverses behaviour the code or docs mark as deliberate** (a comment, an ADR, a test that pins it).
4. It touches **money, permissions, deleting or migrating data, or a public API/contract**, and guessing wrong is costly.
5. The **scope** is unclear enough to change the amount of work significantly.

Also ask, before reading much, when you cannot find where the code lives (no anchor, no kb card): one question asking the user to point to a screen, route, table or file.

Everything else you decide yourself and write as an **assumption** in the report ("Giả định" section), with its grounds, so the user can correct it. This includes: what the code already shows, code style, small reversible choices, implementation details.

There is **no quota** in either direction. Never invent a question to look thorough, and never skip one that meets the rule to look fast. **Zero questions is a normal outcome**: then do not stop; go on to the report.

## How to write a question

Short and in plain product language. The user has not read the code.

```
**1. <câu hỏi hoàn chỉnh, một quyết định>?**
<1–2 câu bối cảnh: hệ thống đang làm gì, người dùng thấy ở đâu; vì sao cần hỏi.>
- **A.** <lựa chọn>: <hệ quả chính, một ý>
- **B.** <lựa chọn>: <hệ quả chính>
Đề xuất: **A**, <lý do ngắn>.
```

- One question = one decision. Number them 1, 2, 3…
- Describe behaviour, not code: "khi huỷ đơn, hệ thống đang hoàn tiền ngay" rather than "`cancelOrder` gọi `refund()`". Use a code name only if the user must know it, and say what it is in a few words.
- No code blocks, no E# references, no "như trên".
- Open questions (why the task is needed, where the code is) have no options or recommendation.
- If you cannot recommend, write "Đề xuất: chưa đủ căn cứ" and say what is missing.

Bad: "A1. Discount nên apply trước hay sau `calcTotal`? (E3)": unexplained name, dangling reference, no consequence.
Good: "**1. Mã giảm giá trừ vào giá trước thuế hay sau thuế?** Hiện giỏ hàng chưa tính thuế; thêm thuế 10% thì thứ tự này đổi số tiền khách trả. - **A.** Trước thuế: đơn 100k, mã 10k, khách trả 99k. - **B.** Sau thuế: khách trả 100k. Đề xuất: **A**, thuế tính trên giá sau giảm."

## Sending and waiting

- Print the questions **in full in the chat**; the user answers there ("ok" = all recommendations, "1: B", or free text). Also write them to `.analysis/<slug>/03-questions.md` (template `templates/03-questions.md` of skill `code-analyst`) so a later session can resume.
- If there are questions, **⏸ stop and wait**. Open questions need the user's own words; "ok" does not answer them.
- Also list in one line the most important assumptions you will make, so the user can object in the same reply.

## Answer slots

Every question in `03-questions.md` ends with two lines:
- `**Trả lời:**` belongs to the user. Never alter it. If they answered in chat, copy their words verbatim into the empty slot.
- `**Đã chốt:**` belongs to the agent: the answer rephrased as a concrete decision.

## After the user answers

- Re-read `03-questions.md` first (the user may have edited it); change it only with small targeted edits.
- Write each decision after `**Đã chốt:**` and print the decisions in one short list.
- If chat and file disagree, ask which one to use.
- If the user asks back ("X là gì?", "ý là sao?"), the question lacked context: rewrite it shorter and plainer, keep what they wrote, and log learning `clarify.missing-context`.
- If you misread an answer and the user corrects you: log `clarify.misread-answer`.
