---
slug: <slug>
type: feature | bug | refactor | status
level: small | medium | large
repo_commit: <hash lúc viết báo cáo>
status: draft | checked | reviewed  # checked: script trích dẫn đã qua + tự soát, chưa có reviewer độc lập
approach: <tên phương án đã chọn>
---

# Báo cáo: <tên task>

> **Task:** <1–2 câu: hiểu task là gì, cho ai, xong khi nào.>

## 1. Luồng hiện tại

<!--
Cách viết:
- Bắt đầu bằng sơ đồ luồng chính (Mermaid flowchart hoặc sequence), rồi bảng các bước. Lấy từ mục "Luồng" của sổ bằng chứng.
- Đánh dấu trên sơ đồ chỗ sẽ thay đổi (ví dụ node tô đậm hoặc ghi "⚑ sửa ở đây").
- Sau đó là các mục con ngắn. Tiêu đề NÊU KẾT LUẬN, không nêu chủ đề.
  Sai: "### Tính giá"   Đúng: "### Giá được tính lại ở server ngay trước khi tạo đơn"
- Viết khái niệm trước, vị trí sau: "X làm Y (`file:10-25`)". Mọi khẳng định về code dẫn E# hoặc `file:dòng`.
-->

```mermaid
flowchart LR
  K["<kích hoạt>"] --> S1["<bước 1>"] --> L[("<lưu: bảng>")]
  S1 --> H["<hiệu ứng phụ>"]
  L --> D["<nơi đọc lại>"]
```

| # | Bước | Ở đâu | Dữ liệu vào → ra | Bằng chứng |
|---|---|---|---|---|
| K | <kích hoạt> | `<file>:<dòng>` | | E1 |
| 1 | <xử lý> | `<file>:<dòng>` | <vào> → <ra> | E2 |

### 1.1 <Kết luận về một phần của luồng>

<Giải thích ngắn, dẫn E#/`file:dòng`.>

**Test hiện có:** <file test, loại, cách mock. Đã tìm mà không có thì ghi "Không có test"; chưa tìm thì ghi "chưa kiểm tra".>

## 2. Các phương án

<!-- Bỏ mục 2–6 nếu type = status. Chỉ có một hướng hợp lý thì ghi một phương án, bỏ bảng.
     Nhiều hướng thật sự khác nhau thì 2–3 phương án và bảng; không bịa thêm cho đủ. -->

| | <Phương án 1> | <Phương án 2> |
|---|---|---|
| Ý chính | <1 câu> | |
| File phải sửa / tạo | <n> / <n> | |
| Theo pattern sẵn có | <có, ở `file:dòng` / không> | |
| Rủi ro | <thấp/vừa/cao + vì sao> | |
| Công sức | <S/M/L> | |

**Đề xuất: <phương án>.** <2–3 câu lý do.>

## 3. Giải pháp chi tiết

### Thay đổi theo file
1. **`<file>:<dòng>`**: <sửa gì, vì sao>. Theo pattern ở `<file tương tự>:<dòng>`.
2. **`<file mới>`** (tạo mới): <nội dung chính>.

### Tái dùng
- <hàm, component, util có sẵn sẽ dùng>: `<file>:<dòng>`

## 4. Rủi ro và ảnh hưởng

<!-- Suy từ luồng: mọi thứ phía sau chỗ sửa (bước sau, hiệu ứng phụ, nơi đọc lại) và mọi nơi dùng recon tìm được. -->

<!-- Chỉ khi task đổi dữ liệu ở mức large, hoặc luật repo bắt buộc: -->
| Bảng / view / event | Nơi ghi | Nơi đọc | Luồng nghiệp vụ | Migration / backfill | Test | Rollback / đối soát |
|---|---|---|---|---|---|---|
| `<tên>` | `<path>:<dòng>` (đường chính), `<path>:<dòng>` (vòng qua: chuyển / chặn / giữ vì ...) | `<path>:<dòng>` | <luồng> | <cần / không> | <test> | <cách hoàn tác, câu kiểm đếm> |

- <bước / hiệu ứng phụ / nơi đọc lại bị ảnh hưởng>: <ảnh hưởng gì> (E#)
- <hàm / bảng dùng chung>: tìm bằng `<pattern>`, thấy <n> chỗ: `<file>:<dòng>` (đã đọc), `<file>:<dòng>` (chưa đọc)

## 5. Kế hoạch test
- Sửa: <test có sẵn cần sửa>
- Thêm: <test mới>
- Kiểm tay: <các bước>

## 6. Không làm
- <phạm vi bị loại ra>

## 7. Giả định
<!-- Điều agent tự quyết vì không đủ điều kiện để hỏi. Người dùng thấy sai thì sửa. -->
- **G1.** <giả định>: <căn cứ>

## 8. Điểm đáng lo
<Nợ kỹ thuật, bug tiềm ẩn thấy khi đọc. Không bắt buộc sửa trong task này.>

## 9. Giới hạn của lần phân tích
<!-- Bắt buộc với level small và medium. Level large thì xoá mục này, trừ khi vẫn còn phần chưa kiểm tra. -->
- **Dùng từ thẻ kb (không đọc lại):** <thẻ, bước>
- **Chưa đọc:** <vùng, nơi dùng "chưa đọc"> → có thể bỏ sót <rủi ro gì>
