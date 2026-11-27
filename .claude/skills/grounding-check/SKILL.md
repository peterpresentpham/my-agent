---
name: grounding-check
description: Kiểm bằng script rằng mọi trích dẫn file:dòng và đoạn code trích trong một file Markdown (báo cáo, sổ bằng chứng, câu hỏi) có tồn tại thật trong repo. Dùng sau khi viết bất kỳ tài liệu nào khẳng định điều gì đó về code, trước khi đưa cho người dùng.
---

# grounding-check

Chạy:

```bash
python3 <thư mục skill này>/scripts/verify_citations.py --root <repo root> <file.md> [file.md ...]
```

Tuỳ chọn:
- `--slack N`: cho phép trích đoạn lệch tối đa N dòng so với range đã ghi (mặc định 3).
- `--json`: in kết quả dạng JSON.

Script kiểm, cho mỗi file Markdown:
1. **Mọi trích dẫn** `path:dòng` hoặc `path:dòng-dòng` (nằm trong backtick, hoặc ở dòng comment đầu code block): file có tồn tại không (tính từ `--root`), dòng có nằm trong độ dài file không.
2. **Mọi trích đoạn** gắn với một trích dẫn:
   - code block có dòng đầu chứa trích dẫn, kiểu `// src/a.ts:10-14`;
   - code block hoặc inline code ngay sau dòng `Trích:`, khi trích dẫn nằm ở dòng `Nguồn:` ngay trước đó;

   Từng dòng của trích đoạn (bỏ khoảng trắng thừa, bỏ dòng `...`) phải có mặt trong file thật, trong khoảng `[đầu − slack, cuối + slack]`.

Exit code: `0` khi mọi thứ đúng, `1` khi có lỗi, `2` khi dùng sai lệnh.

Script không kiểm được *ý nghĩa* của khẳng định, chỉ kiểm được nguồn có thật. Việc kiểm ý nghĩa là của reviewer.

Gặp lỗi:
- `FILE_NOT_FOUND`: đường dẫn sai. Tìm lại bằng Glob, sửa đường dẫn tính từ repo root.
- `LINE_OUT_OF_RANGE`: dòng vượt quá độ dài file. Mở lại file, lấy số dòng từ output của Read.
- `SNIPPET_MISMATCH`: trích đoạn không khớp. Mở lại đúng vùng rồi chép nguyên văn. Nếu code đã đổi sau khi đọc thì đọc lại và cập nhật cả khẳng định.

Lỗi nào cũng ghi learning `evidence.wrong-line`. Nếu hoá ra khẳng định dựa trên thứ chưa đọc thì ghi `evidence.unread-claim`.
