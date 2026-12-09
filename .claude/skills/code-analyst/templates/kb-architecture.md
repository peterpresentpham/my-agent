---
flow: Kiến trúc
verified_at: <git rev-parse --short HEAD lúc kiểm; kb_check.py --touch tự điền>
updated: <YYYY-MM-DD>
files:
  - <mọi file được dẫn trong thẻ>
tasks: [<slug các task đã thêm hoặc sửa thẻ này>]
---

# Kiến trúc: <tên repo>

<!--
Bức tranh chung của repo, tích luỹ dần qua từng task. Agent đọc ở đầu mỗi lần phân tích để biết nên tìm ở đâu.
- Tối đa khoảng 60 dòng. Muốn thêm thì gộp hoặc bỏ dòng cũ ít giá trị.
- Chỉ ghi điều task đã đọc thật, mỗi mục có "Nguồn:" và "Trích:" như thẻ luồng. Không quét thêm để điền cho đủ.
- Chỉ ghi điều giúp tìm code: lớp, module, dữ liệu chính, pattern và nơi đặt. Không ghi giải pháp, không ghi điều ai cũng biết.
- Chi tiết của từng luồng nằm ở flows/*.md, không chép sang đây.
-->

## Lớp và module
### A1. <lớp hoặc module>: <vai trò một câu>
- Nguồn: `<path>:<dòng>`
- Trích: `<một dòng chép nguyên văn>`

## Dữ liệu chính
### B1. <thực thể / bảng>: <ý nghĩa, quan hệ chính>
- Nguồn: `<path>:<dòng>`
- Trích: `<...>`

## Pattern đang dùng
### P1. <pattern, ví dụ outbox, repository, event bus, cache-aside>: <dùng ở đâu, hệ quả khi đổi dữ liệu>
- Nguồn: `<path>:<dòng>`
- Trích: `<...>`

## Quy ước
- <ví dụ: quyền kiểm ở middleware, không ở service> (Nguồn: `<path>:<dòng>`)
