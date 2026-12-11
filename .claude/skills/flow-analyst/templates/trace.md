---
flow: <tên luồng, ngắn>
entry: <path:line của điểm đầu vào>
commit: <git rev-parse --short HEAD lúc phân tích>
status: draft
reviewed: <YYYY-MM-DD hoặc để trống>
updated: <YYYY-MM-DD>
---

# Luồng: <tên luồng>

<!--
Quy tắc chung (xoá các comment này khi viết):
- Mỗi mục mở đầu bằng kết luận, rồi mới tới chi tiết.
- Mọi khẳng định về code có `path:line` đầy đủ từ gốc repo. Trích nguyên văn nằm ở mục 10.
- Mỗi tương tác giữa các thành phần hoặc tiến trình phải ghi cơ chế theo bộ từ vựng trong reference.md. Không viết "A gọi B".
- Nhãn: [Chưa xác minh] (kèm lý do), [Suy luận] (kèm nguồn), "Đã chốt (bạn xác nhận YYYY-MM-DD)".
- Mẫu đã điền đầy đủ: templates/example.md.
- Giữ nguyên các heading "## " bên dưới; script kiểm phụ thuộc vào chúng.
-->

## 1. Tóm tắt

<!-- 3–5 câu: luồng làm gì về mặt nghiệp vụ, đi qua những tiến trình nào, các cơ chế chính (sync/async), kiểu kiến trúc nếu thấy rõ, và rủi ro lớn nhất. -->

## 2. Luồng nghiệp vụ

<!-- Viết bằng lời cho người không đọc code, không dùng tên hàm hay tên file. Đánh số các bước nếu có thứ tự. -->

## 3. Luồng kỹ thuật

<!-- Một câu kết luận, rồi sequenceDiagram (quy tắc trong reference.md mục 5), rồi bảng bước.
Bảng bước: mỗi chặng một dòng. "Giao tiếp" = cơ chế sang chặng sau, đủ thuộc tính. "Pattern" để trống nếu không có. -->

```mermaid
sequenceDiagram
```

| Bước | Ở đâu | Làm gì | Giao tiếp | Pattern |
|---|---|---|---|---|
| 1 | `<path:line>` (<tiến trình>) | <dữ liệu vào → ra> | <cơ chế + thuộc tính> | <tên chuẩn hoặc trống> |

## 4. Dữ liệu và kết nối

<!-- Các chỗ lưu dữ liệu mà luồng chạm tới: ai sở hữu, ai ghi, ai đọc lại (đã grep). Rồi cách mỗi tiến trình kết nối tới chúng (driver, pool, pooler, mode, env var). Có thể thêm flowchart các khối nếu luồng đi qua từ 3 tiến trình trở lên. -->

| Chỗ lưu | Chủ sở hữu | Ai ghi | Ai đọc | Nguồn |
|---|---|---|---|---|

## 5. Khi lỗi

<!-- Đi theo các bước ở mục 3. Mỗi tình huống lỗi chính: điều gì xảy ra, ai thấy lỗi, có retry không, có thể chạy trùng không, dữ liệu để lại ở trạng thái nào. -->

| Bước | Lỗi | Điều gì xảy ra | Retry / trùng | Trạng thái để lại |
|---|---|---|---|---|

## 6. Phụ thuộc ngoài

<!-- Mọi dịch vụ, API, SaaS, model, thư viện gọi mạng mà luồng dùng. Không có thì ghi "Không có" và đã tìm thế nào. -->

| Dịch vụ | Cơ chế | Chính thức? | Giới hạn | Auth (tên env) | Khi lỗi hoặc thay đổi |
|---|---|---|---|---|---|

## 7. So với tài liệu của repo

<!-- Điều README/docs nói về luồng này, đối chiếu với code. Không có tài liệu nào nói về luồng này thì ghi rõ đã đọc những file nào. -->

| Tài liệu nói | Ở đâu | Code thực tế | Kết luận |
|---|---|---|---|

## 8. Rủi ro

<!-- Điều có thể sai hôm nay và vì sao, kèm nguồn. Không đề xuất cách sửa. Xếp từ nặng tới nhẹ. -->

## 9. Chưa đi tới và chưa chắc

<!-- Các nhánh chưa đi (và vì sao), các điểm [Chưa xác minh], những gì chỉ biết qua migration hay cấu hình mẫu. Người dùng sẽ chọn đào sâu từ danh sách này. -->

## 10. Bằng chứng

<!-- Trích nguyên văn cho các khẳng định quan trọng, mỗi khối có dòng đầu là comment chứa path:line. Tối đa ~10 dòng mỗi khối; bỏ dòng thì dùng một dòng "...". -->

## 11. Kiểm tra

<!-- Kết quả verify_citations và trace_lint; tóm tắt reviewer: bắt được gì, đã sửa gì, giữ gì và vì sao. -->
