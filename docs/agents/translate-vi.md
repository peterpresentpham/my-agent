# translate-vi

Dịch truyện tiếng Anh sang tiếng Việt, đọc như văn viết bằng tiếng Việt mà không mất gì của bản gốc. Không dành cho tài liệu kỹ thuật, phụ đề hay giao diện.

```
/translate-vi <file>            # bắt đầu
/translate-vi continue <slug>   # làm tiếp, kể cả ở conversation mới
/translate-vi check <slug>      # chỉ kiểm, không sửa
```

Cách dùng chi tiết: [GUIDE](../GUIDE.md#5-using-translate-vi).

## Cách chạy

```mermaid
flowchart TD
    P0["P0 Chuẩn bị<br/>tách đoạn, đọc truyện"]
    P1["P1 Sổ tay dịch<br/>nhân vật, xưng hô, thuật ngữ"]
    OK[["⏸ Bạn duyệt và trả lời câu hỏi"]]
    P2["P2 Dịch từng đoạn<br/>script kiểm sau mỗi đoạn"]
    P3["P3 Biên tập<br/>script, translation-reviewer"]
    P4["P4 Ghép bản dịch"]
    DONE(["translation.vi.md"])
    P0 --> P1
    P1 --> OK
    OK --> P2
    P2 --> P3
    P3 --> P4
    P4 --> DONE
```

- **P1** dừng chờ duyệt vì xưng hô là thứ khó đổi nhất về sau. Tối đa 5 câu hỏi.
- **P2** gặp chỗ chưa chắc thì đánh dấu `[[? câu hỏi]]` rồi dịch tiếp.
- **P3** có tối đa 2 vòng. Nói "dịch nhanh" để bỏ reviewer, vẫn giữ script.

## Kết quả

```
translations/<slug>/
├── 00-brief.md           # câu hỏi và câu trả lời
├── 01-bible.md           # sổ tay dịch
├── segments/NNN.en.md    # đoạn gốc, không sửa
├── segments/NNN.vi.md    # đoạn dịch
├── reviews/NNN.md        # nhận xét của reviewer
└── translation.vi.md     # bản hoàn chỉnh
```

Đơn vị làm việc là **khối**: phần nằm giữa hai dòng trống. Mỗi khối gốc ứng với đúng một khối dịch, nên chỉ lỗi được bằng mã như `003#12`. Bên trong khối, câu được viết lại tự do.

## Cơ chế chống sai

| Dễ sai | Cách chặn |
|---|---|
| Xưng hô sai hoặc đổi giữa chừng | Bảng xưng hô theo từng chiều người nói → người nghe, và cột "Người kể gọi là" |
| Văn dịch | Luật trong `style-vi.md`; reviewer đọc bản tiếng Việt trước khi so với gốc |
| Sót hoặc thêm ý | `tv.py check` báo lỗi khi lệch khối, cảnh báo khi độ dài bất thường; reviewer so nghĩa từng khối |
| Tên, số, thuật ngữ không khớp | `tv.py check` so với bản gốc và sổ tay |
| Trôi giọng trong sách dài | Một sổ tay cho cả tác phẩm, dịch theo thứ tự, có "Tóm tắt đã dịch" |

## Tuỳ chỉnh

Đường dẫn tính từ `.claude/skills/translate-vi/`.

| Muốn đổi | Sửa |
|---|---|
| Quy trình, số câu hỏi, loại lỗi | `SKILL.md` |
| Luật văn phong | `style-vi.md` |
| Mẫu văn dịch mà script bắt | `scripts/translationese.tsv` |
| Các kiểm tra và ngưỡng | `scripts/tv.py` |
| Bố cục sổ tay, câu hỏi | `templates/`; giữ tên mục và cột "Nhân vật", "Thuật ngữ" vì `tv.py` đọc chúng |
| Những gì reviewer kiểm | `../../agents/translation-reviewer.md` |

Mỗi lần bạn sửa bản dịch là một learning; cải tiến bằng `/self-improvement review translate-vi`.

## Giới hạn

- Script không biết xưng hô, nghĩa hay giọng có đúng không; đó là việc của reviewer và của bạn.
- Chưa có learning, eval hay số đo chi phí nào cho agent này.
