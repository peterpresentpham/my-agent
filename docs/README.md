# Tài liệu my-agent

> **Mục đích:** mục lục tài liệu và quy ước viết tài liệu trong repo. · **Cập nhật:** 2026-12-18

## 1. Mục lục

| Tài liệu | Dành cho | Nội dung |
|---|---|---|
| [GUIDE.md](GUIDE.md) | Người dùng | Cài đặt, cách gọi từng agent, kết quả nằm đâu, self-improvement, xử lý sự cố |
| [agents/code-analyst.md](agents/code-analyst.md) | Người sửa agent | Thiết kế `code-analyst`: bài toán, cơ chế chặn lỗi, các pha, 3 mức, thẻ luồng, self-improvement, eval, chi phí |
| [agents/code-planner.md](agents/code-planner.md) | Người sửa agent | Thiết kế `code-planner`: luật chia pha, nội dung kế hoạch, kiểm tra |
| [agents/translate-vi.md](agents/translate-vi.md) | Người sửa agent | Thiết kế `translate-vi`: lỗi cần chặn, sổ tay dịch, bảng xưng hô, kiểm bằng script, biên tập |
| [agents/flow-analyst.md](agents/flow-analyst.md) | Người sửa agent | Thiết kế `flow-analyst`, cơ chế giữ chất lượng, muốn đổi gì thì sửa file nào |
| [plans/flow-analyst.md](plans/flow-analyst.md) | Người sửa agent | Kế hoạch xây `flow-analyst` |
| [plans/draw-mermaid.md](plans/draw-mermaid.md) | Người sửa agent | Bàn giao `draw-mermaid`: cách script hoạt động, việc đã làm, việc còn lại |
| [agents/code-analyst-flow.md](agents/code-analyst-flow.md) | Người dùng muốn hiểu sâu | Chuyện gì thực sự xảy ra khi chạy, có sơ đồ Mermaid |
| [agents/code-analyst-comparison.md](agents/code-analyst-comparison.md) | Người sửa agent | So sánh với feature-dev, HumanLayer, Spec Kit, superpowers; các ý đã mượn |
| [external-skills.md](external-skills.md) | Tham khảo | Skill, agent, công cụ của người khác đã xem và quyết định |
| [chatgpt-tasks.md](chatgpt-tasks.md) | Người dùng | Prompt cho ChatGPT Scheduled Tasks (bản tin sáng, tìm job) |

Tầm nhìn chung của repo và lộ trình các agent: [../PROTOTYPE.md](../PROTOTYPE.md). Quy ước cho AI khi sửa repo: [../AGENTS.md](../AGENTS.md).

## 2. Quy ước viết tài liệu

- **Ngôn ngữ:** tiếng Việt, xưng "bạn"/"tôi" hoặc nói trống không. Tên lệnh, tên file, identifier và thuật ngữ kỹ thuật giữ tiếng Anh.
- **Đầu file:** một tiêu đề `#`, ngay sau là một dòng trích dẫn gồm **Mục đích**, **Cập nhật** (ngày), và **Liên quan** (link) nếu có.
- **Mục:** `##` đánh số 1, 2, 3…; `###` không đánh số.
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
