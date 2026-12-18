---
flow: <tên luồng, ngắn>
entry: <path:line của điểm đầu vào>
keys: <tên để lần sau tìm lại: bảng, route, event, queue, job, hàm chính; cách nhau bằng dấu phẩy>
status: draft
reviewed: <YYYY-MM-DD hoặc để trống>
updated: <YYYY-MM-DD>
---

<!-- trace_reuse.py stamp tự ghi `baseline:` (và `hashes:` nếu cần) vào phần đầu file; không viết tay. -->

# Luồng: <tên luồng>

<!--
Quy tắc chung (xoá các comment này khi viết):
- Mỗi mục mở đầu bằng kết luận, rồi mới tới chi tiết.
- Mọi khẳng định về code có `path:line` đầy đủ từ gốc repo. Trích nguyên văn nằm ở mục "Bằng chứng".
- Mỗi tương tác giữa các thành phần hoặc tiến trình phải ghi cơ chế theo bộ từ vựng trong reference.md. Không viết "A gọi B".
- Nhãn: [Chưa xác minh] (kèm lý do), [Suy luận] (kèm nguồn), "Đã chốt (bạn xác nhận YYYY-MM-DD)".
- Mẫu đã điền đầy đủ: templates/example.md.
- Giữ nguyên các heading "## " bên dưới; script kiểm phụ thuộc vào chúng.
-->

## 1. Tóm tắt

<!-- 3–5 câu: luồng làm gì về mặt nghiệp vụ, đi qua những tiến trình nào, các cơ chế chính (sync/async), kiểu kiến trúc nếu thấy rõ, các khái niệm then chốt (gọi tên), và rủi ro lớn nhất. -->

## 2. Khái niệm then chốt

<!-- Các vấn đề và tính chất của luồng, gọi bằng tên chuẩn (reference.md mục 4): race condition, lost update, eventual consistency, dual write, at-least-once… Rà bảng dấu hiệu trong reference.md với từng bước, không viết theo trí nhớ.
- Chỉ ghi khi chỉ ra được code tạo ra điều kiện đó. Không ép mọi bước vào một khái niệm.
- Khái niệm đã được code chặn cũng ghi, kèm "được chặn bằng gì".
- Phụ thuộc vào triển khai (số worker, số instance) thì ghi [Suy luận] và điều kiện.
- Xếp các khái niệm chạm tới kết quả nghiệp vụ chính lên đầu.
- Không có khái niệm nào thì ghi "Không có", kèm đã rà những gì. -->

| Khái niệm | Ở đâu (bước) | Điều kiện trong code | Hệ quả trong luồng này / được chặn bằng gì | Nguồn |
|---|---|---|---|---|

## 3. Luồng nghiệp vụ

<!-- Viết bằng lời cho người không đọc code, không dùng tên hàm hay tên file. Đánh số các bước nếu có thứ tự. -->

## 4. Luồng kỹ thuật

<!-- Một câu kết luận, rồi sequenceDiagram (quy tắc trong reference.md mục 6), rồi bảng bước.
Bảng bước: mỗi chặng một dòng. "Giao tiếp" = cơ chế sang chặng sau, đủ thuộc tính. "Pattern / khái niệm" để trống nếu không có. -->

```mermaid
sequenceDiagram
```

| Bước | Ở đâu | Làm gì | Giao tiếp | Pattern / khái niệm |
|---|---|---|---|---|
| 1 | `<path:line>` (<tiến trình>) | <dữ liệu vào → ra> | <cơ chế + thuộc tính> | <tên chuẩn hoặc trống> |

## 5. Dữ liệu và kết nối

<!-- Các chỗ lưu dữ liệu mà luồng chạm tới: ai sở hữu, ai ghi, ai đọc lại (đã grep). Rồi cách mỗi tiến trình kết nối tới chúng (driver, pool, pooler, mode, env var). Có thể thêm flowchart các khối nếu luồng đi qua từ 3 tiến trình trở lên. -->

| Chỗ lưu | Chủ sở hữu | Ai ghi | Ai đọc | Nguồn |
|---|---|---|---|---|

## 6. Khi lỗi

<!-- Đi theo các bước ở mục "Luồng kỹ thuật". Gọi tên khái niệm khi mô tả (duplicate processing, partial failure…). Mỗi tình huống lỗi chính: điều gì xảy ra, ai thấy lỗi, có retry không, có thể chạy trùng không, dữ liệu để lại ở trạng thái nào. -->

| Bước | Lỗi | Điều gì xảy ra | Retry / trùng | Trạng thái để lại |
|---|---|---|---|---|

## 7. Phụ thuộc ngoài

<!-- Mọi dịch vụ, API, SaaS, model, thư viện gọi mạng mà luồng dùng. Không có thì ghi "Không có" và đã tìm thế nào. -->

| Dịch vụ | Cơ chế | Chính thức? | Giới hạn | Auth (tên env) | Khi lỗi hoặc thay đổi |
|---|---|---|---|---|---|

## 8. So với tài liệu của repo

<!-- Điều README/docs nói về luồng này, đối chiếu với code. Không có tài liệu nào nói về luồng này thì ghi rõ đã đọc những file nào. -->

| Tài liệu nói | Ở đâu | Code thực tế | Kết luận |
|---|---|---|---|

## 9. Rủi ro

<!-- Điều có thể sai hôm nay, kèm nguồn. Mỗi mục nêu: khi nào xảy ra → hậu quả → đã tìm gì có thể chặn mà không thấy. Đã bị chặn thì không ghi ở đây, chuyển lên "Khái niệm then chốt". Không đề xuất cách sửa. Xếp từ nặng tới nhẹ. -->

## 10. Chưa đi tới và chưa chắc

<!-- Các nhánh chưa đi (và vì sao), các điểm [Chưa xác minh], những gì chỉ biết qua migration hay cấu hình mẫu. Người dùng sẽ chọn đào sâu từ danh sách này. -->

## 11. Bằng chứng

<!-- Trích nguyên văn cho các khẳng định quan trọng, mỗi khối có dòng đầu là comment chứa path:line. Tối đa ~10 dòng mỗi khối; bỏ dòng thì dùng một dòng "...". -->

## 12. Kiểm tra

<!-- Dùng lại: lấy phần nào từ trace nào (link), đã mở code kiểm lại chỗ nào, phần nào phải dò lại vì code đã đổi; không có thì ghi "Không dùng lại". Cập nhật trace cũ: ghi điều gì đã đổi so với bản trước.
Kết quả verify_citations và trace_lint; tóm tắt reviewer: bắt được gì, đã sửa gì, giữ gì và vì sao. -->
