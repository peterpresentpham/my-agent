---
slug: <slug>
type: feature | bug | refactor | status
mode: full | quick | lite
repo_commit: <hash lúc viết báo cáo>
status: draft | checked | reviewed  # checked: đã kiểm trích dẫn, chưa có reviewer (mode lite)
approach: <tên phương án đã chọn>
---

# Báo cáo: <tên task>

## 1. Thực trạng

<!--
Cách viết:
- Mỗi mục con là một kết luận. Tiêu đề NÊU KẾT LUẬN, không nêu chủ đề hay chép lại câu hỏi.
  Sai: "### Tính giá"   Sai: "### Giá được tính ở đâu?"
  Đúng: "### Giá được tính lại ở server ngay trước khi tạo đơn"
- Đọc lướt riêng các tiêu đề phải hiểu được hệ thống đang chạy thế nào.
- Đoạn văn ngắn. Ưu tiên hình hơn chữ, đặt mỗi hình ngay cạnh đoạn nó minh hoạ:
  call-stack tree (luồng gọi), cây file có chú thích (trách nhiệm từng file), bảng (so sánh, cấu hình),
  Mermaid (luồng dữ liệu, sequence), chữ ký hàm/route/schema (ranh giới), pseudocode (logic phức tạp).
- Viết theo khái niệm trước, vị trí sau: "X làm Y (`file:10-25`)". Dòng liền nhau thì dẫn một khoảng.
- Mọi khẳng định về code dẫn E# hoặc `file:dòng`.
-->

### 1.1 <Kết luận về phần thứ nhất>

<Giải thích ngắn, dẫn E#/`file:dòng`.>

```text
<call-stack tree / cây file / pseudocode, nếu giúp hiểu nhanh hơn>
```

**Test hiện có:** <file test, loại (unit/integration/e2e), cách mock. Không có thì ghi "Không có test".>

### 1.2 <Kết luận về phần tiếp theo>

...

## 2. Các phương án

<Bỏ mục 2–6 nếu type = status. Task mode quick hoặc lite: chỉ 1 phương án, bỏ bảng.>

| | Sửa ít nhất | Sạch nhất | Cân bằng |
|---|---|---|---|
| Ý chính | <1 câu> | <1 câu> | <1 câu> |
| File phải sửa / tạo | <n> / <n> | | |
| Theo pattern sẵn có | <có, ở `file:dòng` / không> | | |
| Rủi ro | <thấp/vừa/cao + vì sao> | | |
| Công sức | <S/M/L> | | |
| Hợp khi | <hoàn cảnh> | | |

**Đề xuất: <phương án>.** <2–3 câu lý do, dựa trên kích thước task, rủi ro, câu trả lời ở "Đã chốt".>

Phần dưới viết chi tiết cho phương án đề xuất. Người dùng chọn phương án khác thì viết lại mục 3–6.

## 3. Giải pháp chi tiết

### Thay đổi theo file
1. **`<file>:<dòng>`**: <sửa gì, vì sao>. Theo pattern ở `<file tương tự>:<dòng>`.
2. **`<file mới>`** (tạo mới): <nội dung chính>.

### Tái dùng
- <hàm, component, util có sẵn sẽ dùng>: `<file>:<dòng>`

## 4. Rủi ro và ảnh hưởng
- <chỗ dùng chung bị ảnh hưởng>: tìm bằng `<lệnh grep đã chạy>`, thấy <n> chỗ: `<file>:<dòng>`, ...

## 5. Kế hoạch test
- Sửa: <test có sẵn cần sửa>
- Thêm: <test mới>
- Kiểm tay: <các bước>

## 6. Không làm
- <phạm vi bị loại ra>

## 7. Điểm đáng lo
<Nợ kỹ thuật, bug tiềm ẩn thấy khi đọc. Không bắt buộc sửa trong task này.>

## 8. Giả định còn lại và câu hỏi mở
- <giả định chưa được xác nhận>

## 9. Giới hạn của lần phân tích
<!-- Bắt buộc với mode lite, kể cả task status. Mode khác thì xoá mục này, trừ khi nâng cấp từ lite mà vẫn còn phần chưa kiểm tra. -->
- **Đã đọc:** <file hoặc luồng>
- **Chưa đọc:** <vùng, bước bị bỏ qua> → có thể bỏ sót <rủi ro gì>
