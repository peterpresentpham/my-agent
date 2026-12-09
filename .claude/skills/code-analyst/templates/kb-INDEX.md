# Bản đồ luồng: <tên repo>

> Bộ nhớ của code-analyst cho repo này. Mỗi task xong sẽ thêm hoặc cập nhật thẻ trong `flows/`.
> Thẻ chỉ là gợi ý đã từng đúng: trước khi dùng, chạy `kb_check.py` (skill `code-recon`) để biết thẻ còn mới hay không.

Bức tranh chung (lớp, dữ liệu chính, pattern): `architecture.md`.

## Luồng

| Luồng | Thẻ | Từ khoá | File chính |
|---|---|---|---|
| <tên luồng> | `flows/<tên-thẻ>.md` | <tên màn hình, route, bảng, event, chuỗi UI> | `<path>`, `<path>` |

## Luật của repo
<!-- Tóm tắt luật trong AGENTS.md / CLAUDE.md và tài liệu bắt buộc có ảnh hưởng tới phân tích. <commit> = commit cuối đụng file (git log -1 --format=%h -- <file>); khác đi thì đọc lại file đó. -->
- Nguồn: `AGENTS.md` @ <commit>, `<tài liệu>` @ <commit>
- <luật>: <khi nào áp dụng>

## Quy ước chung của repo
- <ví dụ: quyền kiểm ở middleware, không ở controller; data fetching qua hook trong `src/api/`>
