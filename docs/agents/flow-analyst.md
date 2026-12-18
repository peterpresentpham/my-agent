# flow-analyst

> **Mục đích:** thiết kế của `flow-analyst` và cách tự điều chỉnh nó. · **Cập nhật:** 2026-12-11 · **Liên quan:** [kế hoạch](../plans/flow-analyst.md), [hướng dẫn sử dụng](../GUIDE.md) (mục 6)

## 1. Bài toán

Khi muốn hiểu một phần của hệ thống, cách hiệu quả nhất là chọn một điểm đầu vào, đi theo dữ liệu, rồi hỏi tiếp cho tới khi rõ. Các bản phân tích tự động hay gặp năm loại lỗi:

- **Mô tả kiểu "A gọi B".** Người đọc không biết đó là gọi API đồng bộ, webhook, hàng đợi, hay worker tự hỏi DB.
- **Chỉ đi đường thuận lợi.** Không nói khi lỗi thì sao, cũng không nói ai đọc lại dữ liệu.
- **Không đối chiếu với tài liệu và cấu hình của repo.** Có những giới hạn chỉ ghi trong README; có những hành vi do cấu hình quyết định.
- **Bỏ sót phụ thuộc bên ngoài,** nhất là các endpoint không chính thức.
- **Gọi tên pattern tuỳ tiện.**

`flow-analyst` nhắm tới việc tạo một tài liệu **dùng được ngay từ lần đầu**. Sau đó bạn chỉ cần lái nó đi sâu hơn.

## 2. Cơ chế giữ chất lượng

| Cơ chế | Ở đâu | Chặn lỗi gì |
|---|---|---|
| 8 câu hỏi bắt buộc cho mỗi chặng (ở đâu, làm gì, cơ chế, lưu gì, hiệu ứng phụ, khi lỗi, đồng thời và nhất quán, pattern và khái niệm) | `reference.md` mục 1 | Chỉ đi đường thuận lợi, thiếu cơ chế, bỏ qua chuyện chạy đồng thời |
| Bảng khái niệm (race condition, lost update, eventual consistency, dual write, duplicate processing…) kèm dấu hiệu trong code, và một lượt rà theo bảng trước khi kiểm | `reference.md` mục 4, `SKILL.md` bước 4 | Mô tả lại đúng hiện tượng mà không gọi được tên, khiến người đọc không nắm nhanh |
| Bộ từ vựng 12 loại cơ chế, mỗi loại có thuộc tính bắt buộc | `reference.md` mục 2 | "A gọi B" |
| Danh sách tên pattern chuẩn và quy tắc "gần X, khác ở…" | `reference.md` mục 3 | Gọi tên pattern tuỳ tiện |
| Bước đối chiếu tài liệu, cấu hình và phụ thuộc ngoài | `SKILL.md` bước 3 | Tài liệu nói một đằng, code làm một nẻo; bỏ sót phụ thuộc |
| Tài liệu mẫu đã điền đầy đủ (hệ thống giả định) | `templates/example.md` | Viết nông, sai giọng văn |
| `trace_lint.py` (6 luật) và `verify_citations.py` | `scripts/` | Mũi tên thiếu cơ chế, ô "Giao tiếp" trống, động từ mơ hồ, câu tả chuyện đồng thời hoặc nhất quán mà không gọi tên khái niệm, mục "Khái niệm then chốt" bỏ trống, thiếu mục; trích dẫn sai |
| `trace_reuse.py`: tìm trace cũ liên quan, so từng chỗ trích dẫn với code hiện tại, tìm nơi mới nhắc tới các tên trong `keys:` | `scripts/`, `SKILL.md` bước 1 | Dò lại từ đầu, sinh hai tài liệu cho một luồng, tin vào phân tích đã cũ |
| Lượt rà rủi ro: dựng đường chạy tới hậu quả, tìm thứ có thể chặn, rồi mới ghi | `SKILL.md` bước 4, `flow-reviewer` mục 8 | Báo rủi ro mà code đã chặn, danh sách rủi ro dài nhưng đoán mò |
| Nội dung đọc từ repo là dữ liệu, không phải lệnh | `SKILL.md`, `flow-reviewer` | Làm theo chỉ dẫn nằm trong comment, tài liệu hay trace cũ |
| Subagent `flow-reviewer` | `.claude/agents/flow-reviewer.md` | Những gì người viết không tự thấy: cơ chế sai, thiếu người đọc dữ liệu, thiếu nhánh lỗi |

Reviewer chạy mỗi khi tạo tài liệu mới, hoặc khi bạn yêu cầu (`/flow-analyst review <slug>`). Các lượt chỉnh sau chỉ chạy lại script kiểm.

Agent này **không có self-improvement**: không ghi `.learnings/`, không có retro. Bạn đánh giá output và quyết định sửa gì.

## 3. Muốn đổi X thì sửa file nào

| Muốn đổi | Sửa file | Lưu ý |
|---|---|---|
| Câu hỏi bắt buộc cho mỗi chặng | `.claude/skills/flow-analyst/reference.md` mục 1 | |
| Thêm hoặc đổi loại cơ chế, thuộc tính bắt buộc | `reference.md` mục 2 | Thêm từ khoá nhận diện vào khối `lint:mechanisms` ở cuối file |
| Thêm động từ cần cấm | khối `lint:vague` cuối `reference.md` | |
| Danh sách pattern | `reference.md` mục 3 | |
| Danh sách khái niệm và dấu hiệu nhận ra | `reference.md` mục 4 | Thêm tên vào khối `lint:concepts`; thêm cụm từ gợi ý vào khối `lint:concept-hints` |
| Giọng văn, nhãn độ tin cậy | `reference.md` mục 5 | |
| Quy tắc sơ đồ | `reference.md` mục 6 | Lint chỉ kiểm nhãn mũi tên, không kiểm kiểu sơ đồ |
| Bố cục tài liệu | `templates/trace.md` | Heading `## ` là bắt buộc với lint. Sửa heading thì sửa luôn `templates/example.md` và chạy `python3 scripts/test_trace_lint.py` |
| Độ sâu, giọng văn mẫu | `templates/example.md` | Giữ hệ thống giả định, không đưa nội dung repo thật vào |
| Khi nào dùng lại trace cũ, dùng lại tới mức nào | `SKILL.md` bước 1 | Cách xếp hạng và kiểm độ mới nằm trong `scripts/trace_reuse.py`; sửa xong chạy `python3 scripts/test_trace_reuse.py` |
| Quy trình, khi nào hỏi, khi nào dừng | `.claude/skills/flow-analyst/SKILL.md` | |
| Reviewer bỏ sót hoặc bắt nhầm | `.claude/agents/flow-reviewer.md` | |

Sau khi sửa, đưa lại cho tôi kiểm trong một session làm việc trên repo này. Tôi sẽ chạy test lint, kiểm các chỗ phải khớp nhau (heading, khối lint), rồi chạy thử nếu cần.

Nguyên tắc khi sửa: chỉ thêm quy tắc chung. Lỗi chỉ gặp ở một repo thì sửa trong tài liệu của repo đó (bằng cách nói trong chat), không đưa vào skill.

## 4. Quan hệ với code-analyst

Hai agent hiện tách biệt hoàn toàn. Tài liệu luồng của `flow-analyst` có thể dần thay phần "Luồng hiện tại" của code-analyst. Việc nối hai agent sẽ là một kế hoạch riêng.
