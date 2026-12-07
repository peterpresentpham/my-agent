---
slug: <slug>
level: small | medium | large
repo_commit: <git rev-parse --short HEAD>
---

# Sổ bằng chứng: <tên task>

## Thẻ kb đã dùng

| Thẻ | Trạng thái (kb_check) | Đã đọc lại |
|---|---|---|
| `flows/<thẻ>.md` | fresh / changed / stale / broken | <bước nào, hoặc "không"> |

<Không có thẻ nào thì ghi "Chưa có thẻ cho luồng này".>

## Luồng

### <Tên luồng, ví dụ "Tạo đơn hàng">

| # | Bước | Dữ liệu vào → ra | Bằng chứng |
|---|---|---|---|
| K | <kích hoạt: màn hình / API / cron / event> | | E1 |
| 1 | <xử lý> | <vào> → <ra> | E2 |
| L | <lưu: bảng, field> | | E3 |
| H | <hiệu ứng phụ> | | E4 |
| D | <nơi đọc lại> | | E5 |

**Nhánh:** <flag / env / điều kiện làm luồng rẽ, kèm E#>

## Nơi dùng vùng sẽ đổi

| Hàm / bảng / event | Cách tìm | Nơi dùng | Ghi / đọc | Đã mở |
|---|---|---|---|---|
| `<tên>` | `<pattern grep>` | `<path>:<dòng>`, ... | ghi / đọc / cả hai; <ghi vòng qua đường chính?> | có (E#) / chưa đọc / chưa xác minh |

<!-- Task đổi dữ liệu: thêm các dòng cho trigger, view, function, policy, cascade tìm thấy trong migration. -->

## Trả lời câu hỏi nghiên cứu

| # | Câu hỏi (rút gọn) | Trả lời ngắn | Bằng chứng |
|---|---|---|---|
| R1 | <câu hỏi> | <1–2 câu> | E1, E3 |

## Bằng chứng

### E1: <khẳng định, một câu>
- Nguồn: `<path>:<dòng>-<dòng>`
- Trích:
```<ngôn ngữ>
<chép nguyên văn từ file>
```
- Độ chắc: đã đọc

### E2: <khẳng định>
- Nguồn: `<path>:<dòng>`
- Trích: `<một dòng chép nguyên văn>`
- Độ chắc: từ thẻ kb `flows/<thẻ>.md`

## Đã tìm mà không thấy
- <điều cần tìm>: `<pattern>`, không có kết quả trong `<phạm vi>`

## Mơ hồ code không trả lời được
- <điểm> (vì sao code không quyết định được)

## Chưa dò
- <vùng hoặc luồng> → có thể ảnh hưởng <gì>

## Nhật ký dò
1. <bước>: <đã làm gì> → <thấy gì>
