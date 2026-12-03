# Thiết kế translate-vi

> **Mục đích:** vì sao `translate-vi` được thiết kế như hiện tại. Chi tiết hành vi nằm trong `.claude/skills/translate-vi/SKILL.md`; khi tài liệu và skill lệch nhau thì skill là chuẩn. · **Cập nhật:** 2026-12-02 · **Liên quan:** [hướng dẫn sử dụng](../HUONG-DAN.md), [skill bên ngoài đã xem](../external-skills.md)

## 1. Bài toán

- **Input:** truyện tiếng Anh (`.md`, `.txt`, hoặc `.docx` đã chuyển sang text): trước mắt là truyện ngắn, sau này có thể là sách dài.
- **Output:** `translations/<slug>/translation.vi.md`, đọc như văn viết bằng tiếng Việt, không mất gì của bản gốc.
- **Không làm:** dịch tài liệu kỹ thuật, phụ đề, giao diện; dàn trang in.

Chưa có skill nào phổ biến và đã kiểm chứng cho đúng việc này (xem [external-skills.md](../external-skills.md#dịch-anh--việt)). Các skill đa ngôn ngữ không xử lý xưng hô tiếng Việt; skill duy nhất xử lý tốt xưng hô (`translate-fmv-vi`) dành cho phụ đề game và không có license, nên chỉ mượn ý tưởng.

## 2. Lỗi cần chặn

| Lỗi | Cơ chế |
|---|---|
| **Xưng hô sai hoặc trôi** giữa các đoạn ("tôi – bạn" cho mọi cặp; người kể lúc gọi "anh", lúc gọi "hắn") | **Bảng xưng hô theo từng chiều người nói → người nghe**, có cột "Từ đoạn" khi quan hệ đổi; cột **"Người kể gọi là"** cho từng nhân vật. Lập trước khi dịch, **người dùng duyệt**. Reviewer kiểm từng câu thoại theo bảng |
| **Văn dịch**: bị động "được… bởi", "một cách + tính từ", "của anh ấy" khắp nơi, lặp chủ ngữ | `style-vi.md` (luật và ví dụ), gợi ý từ `translationese.tsv` qua `tv.py check`, reviewer **đọc bản tiếng Việt riêng trước** khi so với gốc |
| **Sót hoặc thêm ý** mà không ai biết | Mỗi khối gốc tương ứng đúng một khối dịch. Script kiểm số khối, loại khối (tiêu đề, ngắt cảnh, thoại), độ dài bất thường, số liệu; reviewer so nghĩa từng khối |
| **Tên, thuật ngữ không thống nhất** | Bảng "Nhân vật" và "Thuật ngữ" trong sổ tay; script cảnh báo khi khối gốc có tên mà khối dịch thiếu cách dịch đã chốt |
| **Trôi giọng trong sách dài** | Một sổ tay cho cả tác phẩm, mục "Tóm tắt đã dịch", dịch theo thứ tự; dịch song song chỉ khi người dùng yêu cầu |
| **Agent đoán thay vì hỏi** | Tối đa 5 câu hỏi có đề xuất trước khi dịch; chỗ chưa chắc trong lúc dịch đánh dấu `[[? ]]` rồi dịch tiếp, cuối cùng báo lại |

## 3. Hình thức

- **Skill `translate-vi`** chạy trong conversation chính, vì cần dừng chờ duyệt sổ tay.
- **Subagent `translation-reviewer`** (chỉ đọc) biên tập độc lập: không thiên vị bản dịch do chính nó viết.
- **Script `tv.py`** (thư viện chuẩn Python): việc máy móc, kết quả lặp lại được: tách đoạn, kiểm, xem cặp gốc–dịch, ghép.
- Dữ liệu của mỗi bản dịch nằm trong file (`translations/<slug>/`), nên làm tiếp được ở conversation mới.

## 4. Các pha

| Pha | Việc | Output |
|---|---|---|
| **P0 Chuẩn bị** | Chuyển định dạng, `tv.py init` tách thành đoạn ~2.500 chữ (không cắt ngang cảnh nếu được, không gộp chương), đọc toàn bộ truyện (sách dài: đọc dần) | `segments/*.en.md`, `manifest.json` |
| **P1 Sổ tay ⏸** | Nhân vật, bảng xưng hô, người kể gọi là, thuật ngữ, thành ngữ và chơi chữ, giọng văn; tối đa 5 câu hỏi. **Dừng chờ duyệt** | `01-bible.md`, `00-brief.md` |
| **P2 Dịch** | Từng đoạn theo thứ tự, giữ số khối; `[[? ]]` khi chưa chắc; `tv.py check --segment` sau mỗi đoạn; cập nhật "Tóm tắt đã dịch" | `segments/*.vi.md` |
| **P3 Biên tập** | `tv.py check` toàn bộ (0 lỗi), rồi `translation-reviewer`; `blocker` thì sửa và gửi lại **chỉ các khối đã sửa**, tối đa 2 vòng | `reviews/*.md` |
| **P4 Hoàn tất** | `tv.py merge`, báo `[[? ]]` còn mở và các dòng "(chưa chắc)" | `translation.vi.md` |

## 5. Vì sao "khối" là đơn vị

- Một khối là phần giữa hai dòng trống: đoạn văn, câu thoại, tiêu đề, ngắt cảnh. Giữ đúng số khối thì:
  - script phát hiện ngay khi một đoạn bị gộp, tách hoặc bỏ;
  - reviewer và người dùng chỉ đúng chỗ bằng mã `003#12`, `tv.py show` in cặp gốc–dịch;
  - sửa một chỗ không phải đọc lại cả đoạn.
- Bên trong một khối, câu được viết lại tự do theo trật tự tiếng Việt. Ràng buộc chỉ ở ranh giới khối, không ở từng câu.

## 6. Những gì script kiểm, và không kiểm

| Kiểm (`tv.py check`) | Mức |
|---|---|
| Số khối, loại khối khác bản gốc | lỗi (chặn `merge`) |
| Khối dịch ngắn dưới 55% hoặc dài trên 260% khối gốc (khối ≥ 60 ký tự) | cảnh báo: có thể sót, thêm |
| Từ tiếng Anh thông dụng còn sót (the, and, his…: không trùng chữ tiếng Việt không dấu) | cảnh báo |
| Số có từ 2 chữ số trở lên ở gốc mà không có ở bản dịch | cảnh báo |
| Tên, thuật ngữ có trong sổ tay mà khối dịch không dùng cách dịch đã chốt | cảnh báo |
| Mẫu văn dịch trong `translationese.tsv` | gợi ý, phải xét theo ngữ cảnh |
| Dấu `[[? ]]` còn mở; file gốc của đoạn bị sửa sau `init` | cảnh báo |

**Không kiểm được bằng script:** xưng hô đúng hay sai (phải hiểu ai nói với ai), nghĩa có đúng không, giọng có hợp không. Đó là việc của reviewer.

## 7. Self-improvement

Learning ghi vào agent `translate-vi`. Mỗi lần người dùng sửa bản dịch là một learning. Key: `pronoun.wrong-pair`, `pronoun.narrator`, `meaning.mistranslation`, `meaning.omission`, `term.inconsistent`, `style.translationese`, `style.register`, `brief.should-have-asked`, `other`. Mẫu văn dịch mới hoặc mẫu hay báo sai được đề xuất sửa vào `translationese.tsv` qua `/self-improvement review translate-vi`.

## 8. Chi phí (ước lượng, chưa đo)

- **Truyện ngắn ~8.000 chữ** (~11k token tiếng Anh, ~15k token tiếng Việt): đọc và lập sổ tay, dịch 3–4 đoạn, một lượt review đọc cả gốc lẫn dịch. Ước khoảng 0,5–1M token input cộng dồn và 30–50k output. Phần lớn input là cache read.
- **Sách ~80.000 chữ:** tăng gần tuyến tính theo số đoạn, cộng phần sổ tay và tóm tắt đọc lại ở mỗi đoạn; mở conversation mới mỗi ~5 đoạn để context không phình.
- Muốn rẻ hơn: "dịch nhanh" bỏ reviewer (vẫn giữ script). Đổi lại, lỗi nghĩa và xưng hô chỉ còn agent tự kiểm.

## 9. Trạng thái

| Việc | Trạng thái |
|---|---|
| Skill, subagent, template, script | Đã làm |
| `tv.py` | Đã chạy thử trên truyện mẫu với lỗi cài sẵn: bắt được lệch khối, sót số, sót tiếng Anh, thiếu thuật ngữ, khối quá ngắn, mẫu văn dịch |
| Dịch một truyện thật end-to-end | **Chưa.** Cần đo token, xem reviewer bắt được gì, chỉnh `style-vi.md` và `translationese.tsv` theo learning |
| Eval | Chưa có |
