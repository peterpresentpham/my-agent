---
slug: <slug>
type: feature | bug | refactor | status
repo_commit: <hash lúc viết báo cáo>
status: draft | reviewed
---

# Báo cáo: <tên task>

## 1. Thực trạng
<Code hiện làm gì, nằm ở đâu, ràng buộc quan trọng. Mỗi khẳng định dẫn E# hoặc `file:dòng`.>

## 2. Giải pháp đề xuất
<Bỏ mục 2–5 nếu type = status.>

### Thay đổi theo file
1. **`<file>:<dòng>`**: <sửa gì, vì sao>. Theo pattern ở `<file tương tự>:<dòng>`.
2. **`<file mới>`** (tạo mới): <nội dung chính>.

### Tái dùng
- <hàm, component, util có sẵn sẽ dùng>: `<file>:<dòng>`

## 3. Phương án khác
- **<phương án>:** <vì sao không chọn>

## 4. Rủi ro và ảnh hưởng
- <chỗ dùng chung bị ảnh hưởng>: tìm bằng `<lệnh grep đã chạy>`, thấy <n> chỗ: `<file>:<dòng>`, ...

## 5. Kế hoạch test
- Sửa: <test có sẵn cần sửa>
- Thêm: <test mới>
- Kiểm tay: <các bước>

## 6. Điểm đáng lo
<Nợ kỹ thuật, bug tiềm ẩn thấy khi đọc. Không bắt buộc sửa trong task này.>

## 7. Giả định còn lại và câu hỏi mở
- <giả định chưa được xác nhận>

## 8. Không làm
- <phạm vi bị loại ra>
