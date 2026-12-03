---
flow: <tên luồng nghiệp vụ, ví dụ "Tạo đơn hàng">
verified_at: <git rev-parse --short HEAD lúc kiểm; kb_check.py --touch tự điền>
updated: <YYYY-MM-DD>
files:
  - <mọi file được dẫn trong thẻ>
tasks: [<slug các task đã dùng hoặc sửa thẻ này>]
---

# Luồng: <tên luồng>

<1–2 câu lời thường: luồng này làm gì, cho ai.>

<!--
Thẻ luồng là bộ nhớ của code-analyst cho repo này, dùng lại ở task sau.
- Mỗi mục có "Nguồn:" (`file:dòng`) và "Trích:" (chép nguyên văn, chọn 1–3 dòng đặc trưng nhất).
  kb_check.py dùng đoạn trích để biết code đã đổi chưa và tự dời số dòng.
- Chỉ ghi điều đã đọc thật. Chưa đọc thì đưa vào "Chưa dò".
- Ngắn: thẻ là bản đồ, không phải báo cáo. Không ghi giải pháp của task.
-->

## Kích hoạt

### K1. <màn hình / API / cron / event khởi động luồng>
- Nguồn: `<path>:<dòng>`
- Trích: `<một dòng chép nguyên văn>`

## Các bước

### 1. <việc bước này làm, một câu>
- Nguồn: `<path>:<dòng>-<dòng>`
- Trích: `<một dòng chép nguyên văn>`
- Dữ liệu: <vào> → <ra>

### 2. <...>

## Lưu dữ liệu

### L1. <bảng / collection / cache / file, các field chính bị ghi>
- Nguồn: `<path>:<dòng>`
- Trích: `<...>`

## Hiệu ứng phụ

### H1. <event, job, thông báo, webhook, gọi service ngoài>
- Nguồn: `<path>:<dòng>`
- Trích: `<...>`

## Nơi đọc lại dữ liệu

### D1. <màn hình / API / báo cáo đọc dữ liệu luồng này ghi>
- Nguồn: `<path>:<dòng>`
- Trích: `<...>`

## Nhánh và cấu hình

### N1. <flag / env / điều kiện làm luồng rẽ>
- Nguồn: `<path>:<dòng>`
- Trích: `<...>`

## Test
- <file test, loại test; hoặc "Không có test" nếu đã tìm>

## Chỗ hay nhầm
- <điều dễ hiểu sai về luồng này, kèm learning id nếu có>

## Chưa dò
- <nhánh, file hoặc đường gián tiếp chưa đọc>
