# Tài liệu my-agent

> **Mục đích:** mục lục tài liệu và quy ước viết tài liệu trong repo. · **Cập nhật:** 2026-12-30

## 1. Mục lục

| Tài liệu | Dành cho | Nội dung |
|---|---|---|
| [GUIDE.md](GUIDE.md) | Người dùng | Cài đặt, cách gọi từng agent, kết quả nằm đâu, self-improvement, xử lý sự cố |
| [agents/code-analyst.md](agents/code-analyst.md) | Người dùng và người sửa agent | Phân tích code cho một task: cách chạy, kết quả, cơ chế, tuỳ chỉnh |
| [agents/code-planner.md](agents/code-planner.md) | Người dùng và người sửa agent | Chia task lớn thành các pha: cách chạy, kết quả, cơ chế, tuỳ chỉnh |
| [agents/translate-vi.md](agents/translate-vi.md) | Người dùng và người sửa agent | Dịch truyện Anh sang Việt: cách chạy, kết quả, cơ chế, tuỳ chỉnh |
| [agents/flow-analyst.md](agents/flow-analyst.md) | Người dùng và người sửa agent | Giải thích một luồng đang chạy thế nào: cách chạy, kết quả, cơ chế, tuỳ chỉnh |
| [agents/impact-analyst.md](agents/impact-analyst.md) | Người dùng và người sửa agent | Tìm ảnh hưởng của một thay đổi đã viết: cách chạy, kết quả, cơ chế, tuỳ chỉnh |
| [agents/interview-coach.md](agents/interview-coach.md) | Người dùng và người sửa agent | Luyện phỏng vấn kỹ thuật: cách chạy, kết quả, cơ chế, tuỳ chỉnh |
| [plans/flow-analyst.md](plans/flow-analyst.md) | Người sửa agent | Kế hoạch xây `flow-analyst` |
| [plans/draw-mermaid.md](plans/draw-mermaid.md) | Người sửa agent | Bàn giao `draw-mermaid`: cách script hoạt động, việc đã làm, việc còn lại |
| [external-skills.md](external-skills.md) | Tham khảo | Skill, agent, công cụ của người khác đã xem và quyết định |
| [chatgpt-tasks.md](chatgpt-tasks.md) | Người dùng | Prompt cho ChatGPT Scheduled Tasks (bản tin sáng, tìm job) |

Quy ước cho AI khi sửa repo: [../AGENTS.md](../AGENTS.md).

## 2. Quy ước viết tài liệu

- **Ngôn ngữ:** tiếng Việt, xưng "bạn"/"tôi" hoặc nói trống không. Tên lệnh, tên file, identifier và thuật ngữ kỹ thuật giữ tiếng Anh.
- **Đầu file:** một tiêu đề `#`, ngay sau là một dòng trích dẫn gồm **Mục đích**, **Cập nhật** (ngày), và **Liên quan** (link) nếu có.
- **Mục:** `##` đánh số 1, 2, 3…; `###` không đánh số.
- **`agents/`:** mỗi agent đúng một file, không dùng dòng trích dẫn đầu file và không đánh số mục. Khung chung: agent làm gì và lệnh gọi → Cách chạy (sơ đồ) → Kết quả → Cơ chế chống sai → Tuỳ chỉnh → Giới hạn (nếu có).
- **Link** giữa các tài liệu dùng đường dẫn tương đối.
- **Sơ đồ** dùng Mermaid (GitHub và VS Code tự vẽ).
- **Nguồn đúng là skill:** tài liệu mô tả skill trong `.claude/`. Khi hai bên lệch nhau thì skill là chuẩn, và phải sửa tài liệu cho khớp.
- **Thuật ngữ thống nhất:**

| Dùng | Nghĩa |
|---|---|
| pha | một bước của agent (P0, P1…), hoặc một phần của kế hoạch triển khai |
| subagent | agent phụ có context riêng, được agent chính giao việc |
| sổ bằng chứng | file `02-evidence.md`: khẳng định về code kèm `file:dòng` và trích đoạn |
| thẻ luồng | file trong `.analysis/kb/flows/`: một luồng dữ liệu đã đọc, dùng lại giữa các task |
| mức | độ sâu phân tích của `code-analyst`: nhỏ, vừa, lớn |
| learning | một bài học agent ghi lại (một file), dùng để cải tiến agent |
| conversation | một phiên chat với Claude Code |
