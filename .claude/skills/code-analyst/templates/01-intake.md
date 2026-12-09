---
slug: <slug>
type: feature | bug | refactor | status
level: small | medium | large
created: <YYYY-MM-DD>
repo_commit: <git rev-parse --short HEAD>
---

# Intake: <tên task>

## Task gốc
> <chép nguyên văn mô tả người dùng đưa, kèm link ticket nếu có>

## Hiểu là
- **Mục tiêu:** <người dùng/hệ thống sẽ làm được gì sau khi xong>
- **Phạm vi:** <trong / ngoài phạm vi, nếu đoán được>
- **Xong khi:** <tiêu chí kiểm được>
- **Đổi dữ liệu lưu trữ:** có / không  <!-- ghi, schema, ý nghĩa hoặc chủ sở hữu của dữ liệu đã lưu -->

## Mức phân tích
<small / medium / large> vì <lý do một dòng: quy mô, vùng rủi ro, hoặc người dùng chọn>

## Thẻ kb liên quan
- `flows/<thẻ>.md`: <luồng>  <!-- Không có thì ghi "Chưa có". -->

## Kiến trúc liên quan
- <mục trong kb/architecture.md liên quan task: lớp cần đi theo, pattern cần kiểm hiệu ứng phụ>  <!-- Chưa có thẻ, hoặc chạy với --no-arch, thì ghi "Không dùng". -->

## Luật của repo áp dụng cho task
- <luật>: `<AGENTS.md hoặc tài liệu>`  <!-- Không có thì ghi "Không có". -->

## Điểm neo cho recon
- Từ khoá: <tên màn hình, route, API, bảng, chuỗi UI, mã lỗi...>
- Nghi ở: <thư mục hoặc module, nếu có manh mối>

## Câu hỏi nghiên cứu cho recon
<!-- 0–5 câu, chỉ cho phần thẻ kb chưa trả lời. Chỉ hỏi hiện trạng (nằm ở đâu, chạy thế nào, ai đọc dữ liệu),
     KHÔNG hỏi "nên làm thế nào". Không cần thì ghi "Không có". -->
1. <ví dụ: Sau khi đơn bị huỷ, những nơi nào đọc lại trạng thái đơn?>
