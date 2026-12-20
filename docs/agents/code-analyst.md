# code-analyst

Phân tích codebase cho một task, kể cả khi task mô tả mơ hồ. Trả về báo cáo: **luồng liên quan đang chạy thế nào** và **nên sửa ở đâu**, mọi khẳng định đều trỏ về code thật. Không sửa code.

```
/code-analyst <task>                  # agent tự chọn mức
/code-analyst nhỏ|vừa|lớn <task>      # ép mức
/code-analyst continue <slug>         # làm tiếp
/code-analyst lớn <slug>              # nâng bản đã có lên mức lớn
/code-analyst retro <slug>            # sau khi code xong
```

Cách dùng chi tiết: [GUIDE](../GUIDE.md#3-using-code-analyst). Bước tiếp theo với task lớn: [code-planner](code-planner.md).

## Cách chạy

```mermaid
flowchart TD
    P0["P0 Intake<br/>đọc kb và luật repo, chọn mức"]
    P1["P1 Recon<br/>dò luồng, ghi bằng chứng"]
    P2{"P2 Clarify<br/>có điều phải hỏi?"}
    ASK[["⏸ Hỏi và chờ bạn"]]
    P3["P3 Design<br/>viết báo cáo"]
    P4["P4 Verify<br/>script, rồi tự soát hoặc reviewer"]
    P5["P5 Lưu kb<br/>cập nhật thẻ luồng"]
    DONE(["Tóm tắt và báo cáo"])
    P0 --> P1
    P1 --> P2
    P2 -->|"có"| ASK
    P2 -->|"không"| P3
    ASK --> P3
    P3 --> P4
    P4 -->|"đạt"| P5
    P5 --> DONE
```

- **Điều phối** nằm trong conversation của bạn, vì cần dừng để hỏi.
- **Đọc nhiều** và **soát** giao cho subagent có context riêng: `code-recon` và `analysis-reviewer`.
- **Việc máy móc** do script làm: kiểm trích dẫn, kiểm thẻ, ghi learning.
- Agent cũng dừng hỏi ở P0 nếu không tìm được code nằm ở đâu.

### Ba mức

| | Nhỏ | Vừa (mặc định) | Lớn |
|---|---|---|---|
| Khi nào | Biết chỗ sửa, ~1–3 file, không rủi ro | Còn lại | Tiền, quyền, xoá hoặc migrate dữ liệu, API công khai, nhiều module |
| Ai dò code | Agent chính, ~8 file | 1 subagent, ~15 file | Một hoặc nhiều subagent |
| Ai soát | Tự soát | Tự soát | `analysis-reviewer`, tối đa 2 vòng |
| Trạng thái | `checked` | `checked` | `reviewed` |

Agent có thể tự nâng mức, nhưng không hạ mức bạn đã đặt.

## Kết quả

```
<repo>/.analysis/
├── <slug>/
│   ├── 01-intake.md      # cách hiểu task, mức, luật của repo
│   ├── 02-evidence.md    # bằng chứng: file:dòng và trích đoạn
│   ├── 03-questions.md   # chỉ có khi phải hỏi
│   └── 04-report.md      # luồng, phương án, giải pháp, ảnh hưởng, giả định
└── kb/                   # dùng lại giữa các task
    ├── INDEX.md
    ├── architecture.md   # lớp, dữ liệu chính, pattern, quy ước
    └── flows/*.md        # mỗi luồng một thẻ
```

Thẻ trong `kb/` giúp task sau đọc ít hơn. Trước khi dùng, `kb_check.py` so thẻ với code:

| Script báo | Agent làm |
|---|---|
| `fresh` | Dùng luôn |
| `changed`: file đổi, đoạn trích vẫn còn | Đọc `git diff`, đọc lại bước bị chạm |
| `stale`: mất đoạn trích | Đọc lại bước đó và các bước sau |
| `broken`: mất file hoặc commit | Dò lại, dùng thẻ làm gợi ý |

Dù thẻ còn mới, chỗ sẽ sửa và hai bước liền kề luôn được đọc lại từ code.

## Cơ chế chống sai

| Dễ sai | Cách chặn |
|---|---|
| Đoán thay vì đọc | Mỗi khẳng định có `file:dòng`; `verify_citations.py` kiểm trích dẫn có thật |
| Sót nơi bị ảnh hưởng | Mức nào cũng phải tìm nơi dùng phần sẽ đổi: caller, event, job, config, nơi đọc lại |
| Quên dữ liệu đã có | Grep tên bảng thật; nói rõ dữ liệu dạng cũ được xử lý thế nào sau deploy |
| Tìm thứ ủng hộ ý có sẵn | Subagent recon chỉ biết mục tiêu, không biết giải pháp đang cân nhắc |
| Hỏi tràn lan | Chỉ hỏi khi code không trả lời được **và** câu trả lời ảnh hưởng giải pháp hoặc cần bạn xác nhận; còn lại ghi vào "Giả định" |
| Trái luật của repo | P0 đọc `AGENTS.md` và `CLAUDE.md` |

## Tự cải tiến

Agent ghi learning khi bạn sửa nó, khi script hoặc reviewer bắt lỗi, và khi retro. Nó **không tự sửa skill**: bạn chạy `/self-improvement review code-analyst` rồi duyệt từng đề xuất. Luật sinh ra từ learning có ghi `(learning: <id>)`.

## Tuỳ chỉnh

Đường dẫn tính từ `.claude/skills/`.

| Muốn đổi | Sửa |
|---|---|
| Các pha, ba mức, nội dung giải pháp | `code-analyst/SKILL.md` |
| Cách dò luồng, ngân sách đọc | `code-recon/SKILL.md`, `code-recon/checklists.md` |
| Khi nào hỏi, cách viết câu hỏi | `clarify-questions/SKILL.md` |
| Bố cục báo cáo và thẻ | `code-analyst/templates/` |
| Những gì reviewer kiểm | `../agents/analysis-reviewer.md` |
| Retro, danh sách loại lỗi | `code-analyst/retro.md`, `code-analyst/pattern-keys.md` |

Đổi heading trong template thì sửa luôn skill và reviewer có nhắc tới heading đó.

## Giới hạn

- Script biết trích dẫn có thật, không biết kết luận có đúng không.
- Ngân sách đọc và quyền "chỉ đọc" qua `Bash` của subagent là lời dặn, không có code nào ép.
- Chưa có eval và chưa đo lại chi phí.

## Nguồn ý tưởng

| Nguồn | Đã mượn | Không mượn |
|---|---|---|
| [HumanLayer](https://github.com/humanlayer/humanlayer/tree/main/apps/riptide-rpi-claude-plugin) | Tách câu hỏi về hiện trạng khỏi hướng làm | Giấu hẳn mục tiêu khỏi recon |
| [Spec Kit](https://github.com/github/spec-kit) | Câu hỏi có lựa chọn và đề xuất | Hỏi từng câu một; danh mục quét (đã thử rồi bỏ vì sinh câu hỏi thừa) |
| [feature-dev](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/feature-dev) | Nhiều phương án kèm bảng, chỉ khi thật sự có | Luôn chạy nhiều subagent thiết kế; viết code luôn |
| [superpowers](https://github.com/obra/superpowers) | Kế hoạch theo pha, thành `code-planner` | Hook ép kiểm skill ở mọi session |
| [self-improving-agent](https://github.com/pskoett/self-improving-agent) | Learning, Pattern-Key, ngưỡng lặp lại | Mọi learning chung một file |
