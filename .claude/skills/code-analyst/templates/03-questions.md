# Câu hỏi: <tên task>

> Đọc file này không cần mở code. Mỗi câu có lý do, đề xuất, bối cảnh và lựa chọn.
> **Cách trả lời:** viết ngay sau **Trả lời:** ở từng câu ("ok" = theo đề xuất, "B", hoặc viết tự do, nhiều dòng cũng được), lưu file, rồi nhắn "xong" hoặc chạy `/code-analyst continue <slug>`.
> Nhóm A phải trả lời. "Cách hiểu task" và nhóm B: để trống là đồng ý. Nhóm C: không bắt buộc.
> Cũng có thể trả lời trong chat ("ok hết", "A1 ok, A2: B"). Dòng **Đã chốt:** do agent điền.

## Cách hiểu task

<3–5 dòng lời thường: muốn gì, cho ai, vì sao (theo những gì người dùng đã nói).>

<Phát hiện từ code làm thay đổi cách hiểu task, nếu có: ràng buộc, xung đột, đường làm rẻ hơn hẳn.>

Sai chỗ nào thì sửa giúp.

**Trả lời:**

**Đã chốt:**

## A. Cần trả lời trước khi thiết kế

### A0. <câu hỏi mở về lý do, chỉ có khi người dùng chưa nói vì sao cần task này>?

<1–2 câu bối cảnh lời thường, và vì sao lý do làm thay đổi thiết kế. Không đưa lựa chọn.>

**Trả lời:**

**Đã chốt:**

### A1. <câu hỏi hoàn chỉnh, một quyết định>?

**Vì sao quan trọng:** <1 câu: trả lời sai thì hậu quả gì>

**Đề xuất: <chữ cái>.** <lý do ngắn>

**Hiện trạng:** <1–3 câu lời thường: hệ thống đang làm gì, người dùng thấy ở đâu. Giải thích mọi tên hàm/bảng/thuật ngữ khi nhắc lần đầu.>

```<ngôn ngữ>
// <file>:<dòng>-<dòng>
<trích code ngắn, ≤ 10 dòng, chép đúng từ file>
```

| | Lựa chọn | Hệ quả |
|---|---|---|
| **A** | <lựa chọn> | <người dùng thấy gì, phải sửa những đâu, tốn công thế nào, rủi ro> |
| **B** | <lựa chọn> | <hệ quả> |

**Vì sao không tự trả lời được:** <đã tìm gì, ở đâu; vì sao code/docs không quyết định được>

**Trả lời:**

**Đã chốt:**

## B. Giả định sẽ dùng, sai thì sửa

### B1. <giả định>

<bối cảnh ngắn + căn cứ, kèm `file:dòng` nếu có>

**Trả lời:**

**Đã chốt:**

## C. Nên tự tìm hiểu trước khi giao việc

### C1. <chủ đề>

<vì sao quan trọng, agent không thấy được gì, nên đọc gì hoặc hỏi ai>

**Trả lời:**

**Đã chốt:**

## Bảng quét điểm mơ hồ

| Nhóm | Trạng thái | Xử lý |
|---|---|---|
| Phạm vi | Rõ / Một phần / Thiếu | <A#, B#, "code đã trả lời (E#)", hoặc "bỏ: không đổi giải pháp"> |
| Người dùng và luồng | | |
| Dữ liệu | | |
| Dữ liệu cũ và tương thích | | |
| Nghiệp vụ | | |
| Tích hợp ngoài | | |
| Edge case | | |
| Phi chức năng | | |
| Thuật ngữ | | |
