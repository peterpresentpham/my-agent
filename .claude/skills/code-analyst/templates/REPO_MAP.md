# Repo map: <tên repo>

> Bộ nhớ dài hạn của code-analyst cho repo này. Mỗi mục gắn commit lúc ghi.
> Recon đọc file này trước, rồi kiểm lại mục nào thuộc file đã đổi: `git diff --stat <hash>..HEAD -- <paths>`.

## Module chính
- **<module>** (`<path>/`): <làm gì> · @<hash>

## Entry point
- <web route / API / CLI / job>: `<file>` · @<hash>

## Luồng quan trọng
- **<luồng>:** `<A>` → `<B>` → `<C>` · @<hash>

## Quy ước
- <ví dụ: data fetching dùng hook trong `src/api/`, không gọi fetch trực tiếp> · @<hash>

## Chỗ hay bị nhầm
- <ví dụ: quyền kiểm ở middleware `authz.ts`, không ở controller> · @<hash> · learning: <id>
