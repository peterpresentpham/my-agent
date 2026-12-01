# Thiết kế code-analyst

> **Mục đích:** vì sao `code-analyst` được thiết kế như hiện tại: bài toán, lỗi cần chặn, các pha, self-improvement, eval, chi phí. Chi tiết hành vi nằm trong skill; khi tài liệu và skill lệch nhau thì skill là chuẩn. · **Cập nhật:** 2026-11-30 · **Liên quan:** [luồng hoạt động](code-analyst-flow.md), [code-planner](code-planner.md), [so sánh với agent tương tự](code-analyst-comparison.md)

## 1. Bài toán

- **Input:** một codebase và mô tả task (có thể mơ hồ).
- **Output trung gian:** câu hỏi cho người dùng. Chúng vừa giúp agent có đủ context, vừa cho người dùng biết cần tìm hiểu gì trước khi giao việc.
- **Output cuối:** mô tả thực trạng phần code liên quan, các phương án, và giải pháp. Mọi khẳng định về code đều trỏ được về code thật.

## 2. Lỗi cần chặn và cơ chế chặn

| Lỗi thường gặp | Căn cứ | Cơ chế |
|---|---|---|
| Suy diễn thay vì đọc | Khi file không có trong context, model không nói "không biết" mà đoán file đó *thường* trông thế nào | **Sổ bằng chứng:** mỗi khẳng định kèm `file:dòng` và trích đoạn chép nguyên văn, có mức độ chắc chắn. **Script** `verify_citations.py` kiểm trích dẫn có thật. Chưa đọc thì phải ghi là *giả định* |
| Đọc sai chỗ hoặc đọc thiếu | Định vị code là bài toán riêng (LocAgent); agent hay đọc nhiều nhưng dùng ít, hoặc đúng file sai đoạn (ContextBench, VulContextBench) | **Chiến lược định vị 9 bước** và checklist theo loại task, bắt buộc dò luồng gián tiếp (event, queue, DI). Ghi cả "đã tìm mà không thấy" |
| Chỉ tìm những gì ủng hộ hướng làm có sẵn | Agent nghiên cứu biết ticket muốn gì thì dễ thiên vị (HumanLayer RPI) | **Câu hỏi nghiên cứu:** recon chỉ nhận câu hỏi về hiện trạng và mục tiêu 1 dòng, không nhận hướng làm |
| Hiểu sai mục tiêu task | Task mơ hồ; agent xây theo điều nó *tưởng* người dùng muốn (superpowers brainstorming) | Mục **"Cách hiểu task"** cho người dùng sửa; chưa biết vì sao cần task thì hỏi **A0** |
| Không biết phải hỏi gì, hoặc hỏi tràn lan | Model khó phân biệt task rõ hay mơ hồ; hỏi đúng lúc thì hiệu quả hồi phục đáng kể (Ambig-SWE). Hỏi ít mà trúng tốt hơn (ClarEval). Chỉ nên hỏi câu làm đổi giải pháp (CONTRA) | **Danh mục quét** 9 nhóm mơ hồ, ưu tiên theo ảnh hưởng × độ không chắc. **Luật 2 điều kiện:** chỉ hỏi khi code không trả lời được *và* câu trả lời làm đổi giải pháp. Phần còn lại thành giả định (nhóm B) |
| Câu hỏi thiếu ngữ cảnh | Agent ngầm coi người dùng đã đọc những gì nó đọc (quan sát thực tế) | **Luật tự đủ nghĩa** (10 điểm: câu hỏi hoàn chỉnh, vì sao quan trọng, đề xuất trước, trích code, giải thích thuật ngữ, lựa chọn kèm hệ quả…). **Reader test** bằng subagent không có context |
| Giải pháp không khớp code, hoặc chỉ là ý đầu tiên | Kế hoạch sai sinh ra hàng chục dòng code sai (Research → Plan → Implement) | **Tách pha**, có người duyệt giữa các pha. **2–3 phương án** (sửa ít nhất / sạch nhất / cân bằng) có bảng so sánh. Giải pháp chỉ rõ `file:dòng`, pattern có sẵn, chỗ dùng chung bị ảnh hưởng. **Reviewer độc lập** |
| Báo cáo khó đọc | Tài liệu dài khiến người dùng không nắm được hệ thống | Tiêu đề mục **nêu kết luận**; ưu tiên call-stack tree, cây file, bảng, Mermaid; mỗi mục có "Test hiện có" |
| Context đầy, chất lượng tụt | Nên giữ context dưới khoảng 50% | Mỗi pha ghi ra file; việc đọc nặng giao cho subagent, chỉ nhận về tóm tắt ≤ 40 dòng |
| Mỗi lần học lại repo từ đầu | Bộ nhớ repo cải thiện định vị code (Repository Memory) | **`REPO_MAP.md`** theo từng repo, gắn commit hash, kiểm lại khi code đổi |

## 3. Kiến trúc

```
.claude/
├── skills/
│   ├── code-analyst/            # điều phối P0→P5, chạy trong conversation chính
│   │   ├── SKILL.md
│   │   ├── lite.md              # luật riêng của chế độ lite, chỉ nạp khi dùng
│   │   └── templates/           # 01-intake, 03-questions, 04-report, REPO_MAP (tiếng Việt)
│   ├── code-recon/              # chiến lược định vị + luật bằng chứng
│   │   ├── SKILL.md
│   │   ├── checklists.md        # theo loại task: feature / bug / refactor / status
│   │   └── templates/02-evidence.md
│   ├── clarify-questions/       # cách hiểu task, danh mục quét, luật 2 điều kiện, luật tự đủ nghĩa
│   ├── grounding-check/         # + scripts/verify_citations.py
│   ├── self-improvement/        # + scripts/learnings.py
│   └── code-planner/            # pha sau: kế hoạch triển khai (xem code-planner.md)
└── agents/
    ├── code-recon.md            # P1: chỉ đọc, chỉ được ghi vào .analysis/
    ├── question-reader.md       # P2: reader test, model Haiku, không được giao repo
    ├── analysis-reviewer.md     # P4b: chỉ đọc
    └── plan-reviewer.md         # dùng cho code-planner
```

Vì sao chia như vậy:
- **`code-analyst` chạy trong conversation chính** để điều phối và dừng hỏi người dùng được. Subagent không gọi được subagent khác và không dừng giữa chừng để hỏi.
- **Recon và reviewer là subagent:** tách context để không làm đầy conversation chính. Reviewer đánh giá độc lập, không thiên vị giải pháp do chính nó viết.
- **`clarify-questions` và `grounding-check` là skill riêng** để agent khác dùng lại.
- **Hướng dẫn viết tiếng Anh, template và output tiếng Việt:** tiếng Anh tốn ít token hơn (ước lượng ít hơn 25–35%) và được model làm theo ổn định hơn; người dùng đọc tiếng Việt.

## 4. Các pha

Mọi output nằm trong repo đang phân tích, ở `.analysis/<slug>/`. Luồng chi tiết kèm sơ đồ: [code-analyst-flow.md](code-analyst-flow.md).

| Pha | Ai làm | Output | Điểm chính |
|---|---|---|---|
| **P0 Intake** | conversation chính | `01-intake.md` | Cách hiểu task, loại task, điểm mơ hồ (chưa hỏi), 3–8 câu hỏi nghiên cứu, điểm neo |
| **P1 Recon** | subagent `code-recon` | `02-evidence.md` | Trả lời từng câu hỏi nghiên cứu bằng bằng chứng; 9 bước định vị; dừng khi đủ 3 điều kiện hoặc 5 lần đọc liền không có gì mới |
| **P2 Clarify** | conversation chính + `question-reader` | `03-questions.md` | Cách hiểu task → quét 9 nhóm → lọc 2 điều kiện → nhóm A/B/C → reader test (tối đa 2 vòng) → **⏸ chờ người dùng** trả lời ngay dưới từng câu (hoặc trong chat) → ghi "Đã chốt" dưới từng câu |
| **P3 Design** | conversation chính | `04-report.md` | Thực trạng dễ đọc, 2–3 phương án và đề xuất, giải pháp chi tiết theo file, rủi ro có grep, kế hoạch test, "Không làm" |
| **P4a Verify** | script | — | `verify_citations.py` trên 02, 03, 04 |
| **P4b Verify** | subagent `analysis-reviewer` | — | 9 điểm kiểm (thêm 1 điểm về giới hạn nếu là báo cáo lite), `blocker` thì sửa (tối đa 2 vòng). Qua thì đặt `status: reviewed` |
| **P5 Retro** | conversation chính | learning, đề xuất `REPO_MAP.md` | Người dùng gọi sau khi task đã code xong; so báo cáo và kế hoạch với diff thật |

**Chế độ nhanh** (`mode: quick`): task nhỏ, đã rõ chỗ sửa, 1–2 file. Recon tự làm trong conversation chính, chỉ 1 phương án, nhưng vẫn bắt buộc có sổ bằng chứng và P4a.

**Chế độ lite** (`mode: lite`): chỉ dùng khi người dùng yêu cầu. Luật riêng nằm ở `lite.md`, chỉ nạp khi cần để không làm tốn token của chế độ đầy đủ; giới hạn đọc nằm ở mục "Lite budget" của skill `code-recon`.
- **Hỏi trước, đọc sau:** P0 hỏi tối đa 5 câu để thu hẹp chỗ cần đọc, vì recon tốn token nhất. Câu trả lời chỉ là gợi ý, không phải bằng chứng.
- **Giới hạn recon:** tối đa 8 file, khoảng 25 lần gọi tool, thêm tối đa 1 lượt dò hẹp (3 file, 8 lần gọi). Subagent chạy Sonnet. Phần chưa đọc phải ghi vào "Chưa dò".
- **Bỏ bớt:** `question-reader`, bảng so sánh phương án và P4b. **Vẫn giữ:** sổ bằng chứng, P4a, tìm chỗ dùng chung và bước chờ người dùng trả lời.
- **Không che phần thiếu:** báo cáo có `status: checked` và mục "Giới hạn của lần phân tích". `code-planner` phải hỏi trước khi dùng báo cáo này. Retro không tính phần đã báo là chưa đọc thành lỗi của agent.
- **Nâng cấp:** `/code-analyst full <slug>` dùng lại kết quả cũ và chỉ dò phần còn thiếu.

**Repo map:** `.analysis/REPO_MAP.md` gồm module chính, entry point, luồng quan trọng, quy ước, "chỗ hay bị nhầm". Mỗi mục gắn commit hash; recon kiểm lại các mục thuộc file đã đổi (`git diff --stat <hash>..HEAD`). Retro đề xuất cập nhật, người dùng duyệt.

## 5. Self-improvement

Chuyển thể từ [pskoett/self-improving-agent](https://github.com/pskoett/self-improving-agent): file learning, ID, `Pattern-Key`, trạng thái, ngưỡng lặp lại, và nguyên tắc phải có người duyệt. Khác bản gốc ở ba điểm: mỗi learning một file, có hai scope, promote phải qua review (và eval khi đã có).

| Scope | Nằm ở | Ví dụ | Promote vào |
|---|---|---|---|
| `repo` | `<repo>/.analysis/.learnings/` | "Quyền kiểm ở middleware `authz.ts`, không ở controller" | `REPO_MAP.md` của repo đó |
| `agent` | `my-agent/.learnings/code-analyst/` | "Hay sót chỗ gọi qua event bus, cần grep tên event" | skill, checklist trong `my-agent` |

**Nguồn tín hiệu**, xếp theo chất lượng:
1. P5 Retro: so báo cáo và kế hoạch với diff thật.
2. Người dùng sửa agent: sửa "Cách hiểu task", hỏi lại "X là gì?", sửa câu trả lời bị hiểu sai, sửa dàn ý kế hoạch.
3. P4 thất bại: script báo trích dẫn sai, reviewer bắt lỗi.

**Pattern-Key** (dạng `vùng.triệu-chứng`, danh sách đầy đủ trong `code-analyst/SKILL.md`):

| Vùng | Key |
|---|---|
| `locate` | `missed-caller`, `missed-config`, `missed-event-path`, `missed-test`, `missed-other`, `wrong-research-answer`, `missing-research-question` |
| `evidence` | `unread-claim`, `wrong-line` |
| `clarify` | `should-have-asked`, `unnecessary-question`, `missing-context`, `misread-answer`, `misread-task` |
| `design` | `ignored-existing-pattern`, `missed-side-effect`, `single-option`, `other` |
| `plan` | `wrong-order`, `missing-step`, `phase-too-big`, `interface-mismatch`, `missing-rollback`, `over-specified`, `other` |

**Vòng promote:**

```mermaid
flowchart TD
    A["Learning lặp ≥ 3 lần (≥ 2 task, 30 ngày)<br/>hoặc 1 lần nhưng nghiêm trọng"] --> B["/self-improvement review code-analyst<br/>đề xuất sửa nhỏ nhất + eval case"]
    B --> C["Branch trong my-agent<br/>chạy eval bản cũ và bản mới (khi đã có eval)"]
    C --> D{"Người dùng duyệt?"}
    D -->|có| E["Merge: mọi session mới dùng bản mới"]
    D -->|không| F["wont_fix + lý do"]
```

## 6. Eval (chưa làm)

**Nguồn case tốt nhất là PR thật đã merge:** lấy commit *trước* PR làm codebase, mô tả ticket làm task (có thể cố ý làm mơ hồ đi), diff thật làm đáp án.

| Chỉ số | Cách đo | Kiểu chấm |
|---|---|---|
| Recall định vị | % file trong diff thật có trong bản đồ code ở P1 | code |
| Độ đúng trích dẫn | % trích dẫn qua `verify_citations.py` | code |
| Khẳng định không có bằng chứng | số câu trong báo cáo không có E# hay `file:dòng` | model chấm |
| Độ phủ câu hỏi then chốt | case cài sẵn điểm mơ hồ; câu hỏi có trúng không | model chấm theo rubric |
| Câu hỏi thừa | câu hỏi mà code đã trả lời được | model chấm |
| Câu hỏi tự đủ nghĩa | reader test + checklist luật tự đủ nghĩa | model chấm + người chấm mẫu |
| Độ khớp giải pháp | giải pháp so với diff thật: cùng chỗ sửa, cùng hướng | model chấm + người chấm mẫu |

Bộ khởi đầu: 5–10 PR thật từ các repo hay làm, đủ loại task.

## 7. Chi phí token (ước lượng, chưa đo)

Cho một task khá lớn (recon đọc khoảng 25–40 file):

| Bước | Ai chạy | Context lớn nhất | Tổng input cộng dồn | Output |
|---|---|---|---|---|
| P0 Intake | chính | ~20k | ~0,1M | ~2k |
| P1 Recon | subagent | 80–120k | 2–4M | ~10k |
| P2 Clarify + reader test | chính + Haiku | ~50k | 0,3–0,5M | ~8k |
| P3 Design | chính | ~60k | 0,3–0,6M | ~10k |
| P4 Verify | script + subagent | ~60k | 0,5–1M | ~5k |
| **Tổng `code-analyst`** | | | **~3,5–6M** | **~40k** |
| `code-planner` + `plan-reviewer` | chính + subagent | ~70k | 0,9–1,8M | ~17k |
| **Cả chuỗi tới khi có kế hoạch** | | | **~4,5–8M** | **~55–60k** |

- Mỗi lần gọi tool, model đọc lại toàn bộ context, nên tổng cộng dồn lớn hơn nhiều so với context lớn nhất. Khoảng 85–95% là cache read (giá khoảng 1/10), quy ra tương đương 0,6–1,2M token input giá thường, cộng output.
- **Recon chiếm 50–60%.** Muốn giảm thì giảm ở đây: cho subagent recon chạy Sonnet, dùng `REPO_MAP.md`, giới hạn số file.
- Chờ người dùng trả lời lâu hơn TTL của cache thì lượt sau phải đọc lại context với giá đầy đủ. Mở conversation mới và chạy `continue <slug>` sẽ rẻ hơn, vì trạng thái nằm hết trong file.
- **Chế độ lite** ước lượng khoảng 1,2–1,6M input cộng dồn, **thấp hơn khoảng 55–80%** so với `code-analyst` đầy đủ (3,5–6M). Giả định: recon gọi tool khoảng 25 lần với context trung bình khoảng 35k, cộng khoảng 0,3–0,7M cho các pha khác; không tính lượt dò thêm, reviewer hay nâng cấp. Đây là số token, không phải mức giảm chi phí: chi phí còn tuỳ cache, giá model và output. Nếu phải nâng cấp sau đó, tổng token có thể cao hơn chạy đầy đủ ngay từ đầu.
- **Số đo của `analysis-reviewer` (2026-12-01, 6 lần chạy thật, Opus 5.5, trước khi tối ưu):** mỗi lần 1,6–4,5M input cộng dồn và 27–53k output, trung bình 2 lần mỗi session. Dòng P4, các dòng tổng và mức giảm của lite ở trên **đang quá thấp hoặc chưa đáng tin**, cần đo lại. Ở 4 lần tốn nhất (3,4–4,5M), 39–47 lần gọi tool mất 37–45 lượt, gần như mỗi lượt gọi một lần. Hai lần còn lại gọi 31–40 lần trong 10–14 lượt, tốn 1,6–2,9M dù context lớn hơn. Vì vậy reviewer được dặn **gộp các lần gọi độc lập vào cùng một lượt và không đọc trùng**. Các mục kiểm, số vòng, model và số lần gọi tool không bị cắt giảm. Chưa đo lại sau khi sửa.
- Lần chạy thật đầu tiên cần đo bằng `/usage` để thay các số ước lượng này.

## 8. Trạng thái và việc còn lại

| Việc | Trạng thái |
|---|---|
| Skill, template, 4 subagent, 2 script | Đã làm; script đã test trên dữ liệu mẫu |
| 6 cải tiến mượn từ agent tương tự ([so sánh](code-analyst-comparison.md)) | Đã áp dụng |
| `code-planner` | Đã làm |
| **Chạy thật end-to-end** | **Chưa.** Việc tiếp theo: cài (`scripts/install.sh`) và chạy trên một task lớn thật, đo token, ghi learning |
| Reviewer chấm độ tin 0–100 (cải tiến 7) | Chờ chạy thật, nếu reviewer báo nhiều lỗi giả |
| Hook | Chưa làm: `SessionEnd` quét transcript tìm learning bị bỏ quên (0 token), `PostToolUse` tự chạy `verify_citations.py` khi ghi `.analysis/*.md`, `UserPromptSubmit` nhắc ghi learning khi người dùng sửa |
| Eval | Chưa làm (mục 6) |
| Lịch review learning | Chưa làm: chạy hằng tuần bằng `/schedule` hoặc cron |

## 9. Tham khảo

- [Ambig-SWE: Interactive Agents to Overcome Underspecificity in SE](https://arxiv.org/abs/2502.13069) (ICLR 2026)
- [ClarEval: benchmark làm rõ yêu cầu cho code agent](https://arxiv.org/html/2603.00187)
- [CONTRA: selective clarification](https://arxiv.org/pdf/2610.01769)
- [Ask Early, Ask Late, Ask Right: thời điểm hỏi lại](https://arxiv.org/pdf/2605.07937)
- [Citation-Grounded Code Comprehension](https://arxiv.org/abs/2512.12117)
- [LocAgent](https://arxiv.org/abs/2503.09089) · [Improving Code Localization with Repository Memory](https://arxiv.org/abs/2510.01003)
- [VulContextBench](https://arxiv.org/pdf/2609.32601)
- [Advanced context engineering for coding agents (Research → Plan → Implement)](https://dev.to/ametel01/advanced-context-engineering-for-coding-agents-11p7)
- [VS Code: context engineering guide](https://code.visualstudio.com/docs/agents/guides/context-engineering-guide)
- [Spec-driven development (arXiv)](https://arxiv.org/html/2602.00180) · [GitHub Spec Kit](https://github.com/github/spec-kit)
- [pskoett/self-improving-agent](https://github.com/pskoett/self-improving-agent) v4.0.5
- Các agent tương tự đã đọc: xem [code-analyst-comparison.md](code-analyst-comparison.md)
