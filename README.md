# my-agent

Bộ agent và skill cá nhân cho Claude Code, dùng ở mọi repo và mọi conversation.

Hướng dẫn đầy đủ về cài đặt và sử dụng: [docs/HUONG-DAN.md](docs/HUONG-DAN.md).

## Cài đặt (máy mới)

```bash
git clone git@github-personal:peterpresentpham/my-agent.git
cd my-agent && scripts/install.sh      # symlink skills/agents vào $CLAUDE_CONFIG_DIR hoặc ~/.claude
```

Gỡ: `scripts/install.sh --uninstall`. Vì là symlink, sửa trong repo này là mọi session mới nhận ngay.

## Agent hiện có

### code-analyst
Phân tích codebase cho một task: đọc code có bằng chứng `file:dòng`, hỏi lại các câu tự đủ nghĩa, rồi viết báo cáo thực trạng và giải pháp. Thiết kế: `docs/agents/code-analyst.md`.

```
/code-analyst <mô tả task, có thể mơ hồ>     # task mới
/code-analyst continue <slug>                 # làm tiếp (sau khi trả lời câu hỏi, hoặc mở conversation mới)
/code-analyst retro <slug> [base..head]       # sau khi task làm xong: so kế hoạch với diff thật, ghi learning
```

Output nằm ở `<repo>/.analysis/<slug>/`: `01-intake.md`, `02-evidence.md`, `03-questions.md`, `04-report.md`.

### self-improvement
```
/self-improvement review code-analyst         # chạy trong repo này: gom learning, đề xuất sửa skill để duyệt
python3 .claude/skills/self-improvement/scripts/learnings.py stats --agent code-analyst
```

## Cấu trúc
Xem `AGENTS.md`.
