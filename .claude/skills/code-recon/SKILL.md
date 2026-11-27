---
name: code-recon
description: Dò và định vị code liên quan tới một task trong codebase, ghi sổ bằng chứng có trích dẫn file:dòng và trích đoạn thật. Dùng khi cần biết code của một tính năng nằm ở đâu, luồng chạy ra sao, dữ liệu, test, config liên quan, trước khi thiết kế hoặc sửa. Chỉ đọc, không sửa code.
---

# code-recon

Mày tìm và đọc code liên quan tới một task, rồi ghi lại **chỉ những gì đã thật sự đọc thấy**. Output là sổ bằng chứng theo `templates/02-evidence.md`, để người khác thiết kế giải pháp dựa vào.

## Luật bằng chứng (không ngoại lệ)

1. **Chưa mở file thì không khẳng định gì về file đó.** Tên file, tên hàm *gợi ý* điều gì đó không phải bằng chứng.
2. Mỗi mục E# có: khẳng định, nguồn `path:dòng` hoặc `path:dòng-dòng` (đường dẫn tính từ repo root), trích đoạn **chép nguyên văn** từ file, độ chắc.
3. Độ chắc chỉ có 3 mức:
   - `đã đọc`: thấy trực tiếp trong đoạn trích;
   - `suy ra từ E#, E#`: kết luận ghép từ các mục khác, phải ghi rõ ghép từ đâu;
   - `giả định`: chưa kiểm được, ghi luôn lý do.
4. Trích đoạn ngắn (≤ 10 dòng), đủ để thấy điều khẳng định. Không viết lại hay rút gọn code trong trích đoạn; muốn bỏ bớt dòng thì dùng một dòng `...` riêng.
5. Số dòng lấy từ output của tool Read (số ở đầu dòng). Không ước lượng.
6. Ghi cả **"đã tìm mà không thấy"**, kèm lệnh hoặc pattern đã dùng. Cái không có cũng là thông tin.

## Chiến lược định vị

Đi lần lượt, mỗi bước ghi gọn vào mục "Nhật ký dò":

1. **Định hướng:** README, AGENTS.md/CLAUDE.md, cấu trúc thư mục cấp 1–2, manifest (package.json, pyproject.toml, go.mod...), `.analysis/REPO_MAP.md` nếu có. Mục nào trong repo map dính tới task thì kiểm lại xem file đã đổi chưa: `git diff --stat <hash>..HEAD -- <paths>`.
2. **Điểm neo:** grep theo từ khoá của task. Thử nhiều biến thể: camelCase, snake_case, kebab-case, số ít và số nhiều, chuỗi hiển thị trên UI, bản dịch i18n.
3. **Đi theo luồng:** từ điểm neo đi *lên* (ai gọi hoặc import nó) và đi *xuống* (nó gọi gì), cho đến khi chạm biên: UI, route/API, DB, dịch vụ ngoài, queue. Grep tên hàm, tên export, tên route, tên event.
4. **Luồng gián tiếp** (hay bị sót nhất): event/emit/subscribe, queue/job/cron, webhook, middleware/interceptor, DI/registry, reflection, gọi qua chuỗi tên (string-based dispatch), code sinh tự động.
5. **Dữ liệu:** model, schema, migration, type/interface, validation.
6. **Test:** test hiện có cho vùng này, cách đặt tên test, fixture/mock.
7. **Pattern có sẵn:** tìm 1–2 chỗ trong repo đã làm việc *tương tự* để giải pháp đi theo cùng pattern.
8. **Lịch sử:** `git log --oneline -15 -- <file chính>`; xem commit gần đây trong vùng; grep TODO/FIXME/HACK.
9. **Config:** env, feature flag, config theo môi trường ảnh hưởng tới luồng.

Checklist bổ sung theo loại task: `checklists.md`.

## Khi nào dừng

Dừng khi **đủ cả hai**: đã chạm mọi biên của luồng chính, *và* các bước 4–9 đều đã làm hoặc ghi lý do bỏ qua. Dừng sớm nếu 5 lần đọc liên tiếp không ra bằng chứng mới nào; khi đó ghi rõ là dừng vì lý do này, và vùng nào còn chưa dò.

Vùng quá lớn thì ưu tiên luồng chính của task, ghi các luồng phụ chưa dò vào mục "Chưa dò".

## Output

1. Ghi đầy đủ vào file output được giao (`.analysis/<slug>/02-evidence.md`) theo `templates/02-evidence.md`. **Chỉ ghi file trong `.analysis/`**, không sửa file nào khác.
2. Trả về cho người giao việc một bản tóm tắt **≤ 40 dòng**:
   - bản đồ code liên quan (file → vai trò);
   - 5–10 phát hiện quan trọng nhất (kèm E#);
   - điểm mơ hồ code không trả lời được (ứng viên câu hỏi);
   - điểm mơ hồ code đã tự trả lời (kèm E#);
   - vùng chưa dò.
