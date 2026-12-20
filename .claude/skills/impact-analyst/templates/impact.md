---
change: <PR #n | nhánh | commit>
repo: <repo>
base: <nhánh đích>@<sha>
head: <nhánh>@<sha, hoặc "working tree" + sha HEAD>
status: draft
updated: <YYYY-MM-DD>
---

# Ảnh hưởng: <thay đổi, bằng lời nghiệp vụ>

**Kết luận:** <số lỗi theo mức> · <số điểm cần quyết hoặc xác nhận> · <những gì chưa kiểm>

<2–4 câu: thay đổi này làm gì, vì sao, và điều đáng chú ý nhất về ảnh hưởng của nó. Chỉ đúng cho base và head ở trên.>

## 1. Hành vi thay đổi

| # | Trước | Sau | Ở đâu |
|---|---|---|---|
| 1 | <hành vi cũ> | <hành vi mới> | `<path>:<dòng>` |

## 2. Ảnh hưởng tới đâu

<!-- Mỗi nơi phụ thuộc vào hành vi đã đổi: luồng, màn hình, repo khác, job, dữ liệu đã có, bản app đã cài. Thêm sơ đồ Mermaid nhỏ nếu ảnh hưởng đi qua từ 3 thành phần trở lên. Có trace thì link tới trace. -->

| Nơi bị ảnh hưởng | Vì hành vi # | Kết quả | Nguồn |
|---|---|---|---|
| <luồng / repo / job / dữ liệu cũ> | 1 | <Hỏng (L1) / Đổi nhưng đúng ý / Không sao vì ... / Chưa kiểm> | `<path>:<dòng>` |

## 3. Vấn đề

<!-- Lỗi đã chứng minh, xếp từ nặng tới nhẹ. Không có thì ghi "Không tìm thấy lỗi trong phần đã kiểm". -->

### L1. [chặn merge | nên sửa | nhỏ] <hậu quả, bằng lời người dùng hiểu được>

- **Khi nào xảy ra:** <trạng thái hoặc thao tác cụ thể>
- **Đường chạy:** `<path>:<dòng>` → `<path>:<dòng>` → <kết quả sai>
- **Đã tìm thứ chặn được:** <đã tìm gì, ở đâu, không thấy>
- **Hướng sửa:** <1–2 câu>

## 4. Cần bạn quyết hoặc xác nhận

<!-- Cần bạn quyết: lựa chọn về sản phẩm, nghiệp vụ. Cần xác nhận: phụ thuộc thứ không thấy được trong code; ghi đúng câu lệnh hoặc chỗ cần xem, và mỗi câu trả lời nghĩa là gì. -->

- **Q1.** [quyết | xác nhận] <câu hỏi>. <Nếu ... thì ...; nếu ... thì ...>

## 5. Khi deploy

<!-- Thứ tự giữa các repo và migration, cấu hình cần có trước, rollback được tới đâu. Không có gì đặc biệt thì ghi một dòng và lý do. -->

## 6. Đã kiểm, không sao

<!-- Những điều người đọc dễ lo nhưng code đã xử lý, mỗi điều một dòng kèm nguồn. -->

## 7. Chưa kiểm

<!-- Bắt buộc. Repo không có ở máy, phần chưa đọc, test chưa chạy và vì sao, tên quá phổ biến để tìm hết, dữ liệu production. -->

- Test: <lệnh và kết quả thật, hoặc "chưa chạy" và lý do>

## 8. Kiểm tra

- `verify_citations.py`: <kết quả>
- Reviewer: <đã tìm gì, đã sửa gì, giữ gì và vì sao; hoặc "không chạy" và lý do>
