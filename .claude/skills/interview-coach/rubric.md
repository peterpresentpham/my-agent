# Rubric

One score per question, for the answer **including the probes**. Grade against the target level in `profile.md`: a middle engineer must know the mechanism and one failure case; a senior must also bring up trade-offs and failures unprompted.

| Score | Meaning | Interviewer's reaction |
|---|---|---|
| **1** | Wrong, or could not explain | Doubts the basics |
| **2** | Right direction, but vague, or fell apart when probed | Not convinced |
| **3** | Correct, survived the probes, had an example | Passes |
| **4** | Correct, raised trade-offs and failure cases unprompted, concise | Remembers this candidate |

Look at five things. The lowest one that matters for the question decides the score.

1. **Correct:** no technical mistake. A confident wrong claim caps the score at 2.
2. **Mechanism:** says how it works, not only the name. "Dùng transaction là xong" is a name.
3. **Failure and trade-off:** what breaks, what it costs, when not to use it.
4. **Evidence:** a real example with the user's own part stated truthfully.
5. **Delivery:** answers the question in the first sentence; about 1–2 minutes when spoken; no detours.

Typed answers are shorter than spoken ones: do not punish brevity when the content is there. Ignore typos.

## Calibration

Question: "Khách bấm thanh toán hai lần, làm sao không trừ tiền hai lần?"

- **1:** "Disable nút sau khi bấm." Client only; a retry or a second tab still charges twice.
- **2:** "Dùng idempotency key." Correct name. Asked where the key is stored and what happens when two requests arrive together: "chắc là check trong DB trước".
- **3:** "Client gửi một key cho mỗi lần định mua. Server lưu key với unique constraint trong cùng transaction với khoản thanh toán; request thứ hai vướng constraint thì trả lại kết quả cũ." Handles the concurrent case when probed.
- **4:** As 3, and adds unprompted: the same key with a different body is rejected; a timeout from the payment provider means "chưa biết", so query the provider before trying again; keys need an expiry.
