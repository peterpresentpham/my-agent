# So sánh code-analyst với các agent tương tự

> **Mục đích:** ghi lại các agent tương tự đã đọc, điểm khác nhau, và các ý đã mượn hay không mượn (kèm lý do). · **Cập nhật:** 2026-12-03 · **Liên quan:** [thiết kế code-analyst](code-analyst.md), [thiết kế code-planner](code-planner.md), [external-skills.md](../external-skills.md)

## 1. Nguồn đã đọc

Đọc từ mã nguồn ngày 2026-11-28.

| Nguồn | File đã đọc |
|---|---|
| `feature-dev` (plugin chính thức của Anthropic) | [anthropics/claude-plugins-official/plugins/feature-dev](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/feature-dev): `commands/feature-dev.md`, `agents/code-explorer.md`, `agents/code-architect.md`, `agents/code-reviewer.md` |
| HumanLayer RPI | [humanlayer/humanlayer/apps/riptide-rpi-claude-plugin](https://github.com/humanlayer/humanlayer/tree/main/apps/riptide-rpi-claude-plugin): `skills/create-research-questions`, `skills/create-research`, `skills/create-plan`, `skills/create-structure-outline` (kèm template) |
| GitHub Spec Kit | [github/spec-kit](https://github.com/github/spec-kit): `templates/commands/clarify.md` |
| superpowers | [obra/superpowers](https://github.com/obra/superpowers) (commit `22f0b46`): `skills/brainstorming`, `skills/writing-plans` |

## 2. Mỗi bên làm gì

| | Tìm hiểu code | Hỏi người dùng | Đề xuất giải pháp | Kiểm lại |
|---|---|---|---|---|
| **feature-dev** | 2–3 `code-explorer` song song, mỗi cái một góc (feature tương tự, kiến trúc, điểm mở rộng); sau đó agent chính tự đọc lại 5–10 file quan trọng | Bắt buộc ("DO NOT SKIP"), hỏi hết một lần: edge case, lỗi, tích hợp, phạm vi, tương thích ngược | 2–3 `code-architect` song song: sửa ít nhất / sạch / cân bằng; agent chính đề xuất một, người dùng chọn | 3 reviewer song song, chỉ báo lỗi có độ tin ≥ 80/100 |
| **HumanLayer** | Bước riêng tạo 2–8 **câu hỏi nghiên cứu** chỉ về hiện trạng; agent nghiên cứu **không được đọc ticket** để khỏi thiên vị | Không (câu hỏi là cho agent nghiên cứu) | Ở bước sau: dàn ý rồi kế hoạch theo pha | Câu hỏi còn mở thì cho subagent tìm thêm 1 lượt trước khi hỏi người |
| **Spec Kit `/clarify`** | Không đọc code, chỉ đọc spec | Quét **10 nhóm** mơ hồ, ưu tiên theo ảnh hưởng × độ không chắc; tối đa 5 câu, **từng câu một**; mỗi câu có "vì sao quan trọng", **đề xuất đặt lên đầu**, bảng lựa chọn A/B/C; trả lời "yes" là nhận đề xuất | Không | Ghi câu trả lời vào spec ngay; câu mâu thuẫn thì **thay hẳn**, không ghi thêm |
| **superpowers** | "Look before you ask": đọc tới khi giải thích được phần liên quan | Câu đầu **nhắc lại yêu cầu** cho người dùng sửa; chưa biết **vì sao** thì hỏi một câu mở về lý do; sau đó từng câu một | Đưa các hướng kèm đánh đổi; `writing-plans` chia task nhỏ có file, interface, test, lệnh kiểm | Người dùng duyệt thiết kế và kế hoạch |

## 3. Điểm riêng của code-analyst

Các bên trên đều không có:
- Script kiểm trích dẫn `file:dòng` và đoạn code trích (`verify_citations.py`). Các bên khác chỉ dặn model "hãy ghi file:line".
- Thẻ luồng dùng lại giữa các task, kèm script `kb_check.py` kiểm thẻ còn khớp code (theo đoạn trích, không chỉ theo commit).
- Độ sâu phân tích theo kích thước task (nhỏ / vừa / lớn), mức nhỏ không cần subagent.
- Mục "Giả định" trong báo cáo thay cho câu hỏi không cần thiết.
- Self-improvement và retro so với diff thật.
- Kết quả nằm trong file, mở conversation khác vẫn làm tiếp được.

## 4. Ý đã mượn

Tất cả đã áp dụng ngày 2026-11-28, trừ mục 7. **Ngày 2026-12-03 đã bỏ ý 1–3 và thu hẹp ý 4–5** sau khi dùng thật: câu hỏi đầy đủ các thành phần trở nên dài, khó dùng, và danh mục quét đẩy agent tạo câu hỏi cho đủ. Câu hỏi giờ ngắn, chỉ hỏi khi bị chặn thật; câu hỏi nghiên cứu chỉ còn cho phần thẻ luồng chưa có; 2–3 phương án chỉ khi thật sự có nhiều hướng.

| # | Ý | Lấy từ | Vấn đề nó giải quyết | Áp dụng ở |
|---|---|---|---|---|
| 1 | ~~Mục **"Cách hiểu task"** và câu **A0** hỏi lý do~~ (đã bỏ; cách hiểu task còn một dòng ở P0 và ở đầu báo cáo) | superpowers | Hiểu sai mục tiêu thì mọi câu hỏi sau đều lệch | `clarify-questions`, `03-questions.md` |
| 2 | ~~**Danh mục quét** 9 nhóm mơ hồ~~ (đã bỏ), ưu tiên theo ảnh hưởng × độ không chắc | Spec Kit | Luật 2 điều kiện chỉ cho biết câu nào *không* nên hỏi, chưa giúp *tìm ra* câu nên hỏi | `clarify-questions`, bảng quét trong `03-questions.md` |
| 3 | Câu hỏi có ~~"Vì sao quan trọng"~~, **đề xuất**, lựa chọn A/B, trả lời "ok" (giữ phần đề xuất và lựa chọn, bỏ phần dài) | Spec Kit | Câu hỏi dài, đề xuất nằm cuối, khó trả lời nhanh | `clarify-questions`, `03-questions.md` |
| 4 | **Câu hỏi nghiên cứu**: recon chỉ nhận câu hỏi về hiện trạng và mục tiêu 1 dòng | HumanLayer | Recon nhận cả hướng làm thì dễ chỉ tìm thứ ủng hộ nó | `code-analyst` P0–P1, `code-recon`, `01-intake.md`, `02-evidence.md` |
| 5 | **2–3 phương án** (sửa ít nhất / sạch nhất / cân bằng) có bảng so sánh | feature-dev | Giải pháp thường là ý đầu tiên model nghĩ ra | `code-analyst` P3, `04-report.md`, `analysis-reviewer` |
| 6 | Thực trạng **dễ đọc**: tiêu đề nêu kết luận, call-stack tree, cây file, "Test hiện có" | HumanLayer | Báo cáo dài, khó nắm hệ thống | `04-report.md`, `analysis-reviewer` |
| 7 | Reviewer chấm độ tin 0–100, chỉ báo từ 80 | feature-dev | Phát hiện sai làm tốn công sửa | **Chưa làm**; xem lại sau khi chạy thật |
| — | Kế hoạch theo pha: dàn ý trước, interface giữa các pha, lệnh kiểm, không viết sẵn code | superpowers `writing-plans`, HumanLayer `create-plan` | Không có bước lập kế hoạch cho task lớn | Skill mới `code-planner` ([thiết kế](code-planner.md)) |

Điều chỉnh so với bản gốc:
- **Ý 4:** HumanLayer giấu hẳn ticket khỏi agent nghiên cứu. `code-analyst` vẫn cho recon biết mục tiêu trong 1 dòng, vì task của người dùng thường mơ hồ và recon cần biết vùng nào liên quan.
- **Ý 5:** không chạy 3 subagent thiết kế song song như feature-dev, vì tốn token và sổ bằng chứng đã có sẵn trong file.

## 5. Ý không mượn

| Ý | Của | Lý do |
|---|---|---|
| Hỏi từng câu một | Spec Kit, superpowers | Người dùng làm nhiều conversation song song và trả lời không liền mạch; đọc mọi câu một lượt tiện hơn. Câu hỏi in đủ trong chat và ghi vào file |
| Agent chính tự đọc lại mọi file subagent đã đọc | feature-dev | Tốn context, mất lý do dùng subagent. Chỉ mở file khi cần kiểm một khẳng định quan trọng |
| Đi tới bước viết code | feature-dev, superpowers | `code-analyst` và `code-planner` chỉ phân tích và lập kế hoạch |
| Mỗi task trong kế hoạch giao một subagent, git worktree, TDD bắt buộc | superpowers | Chỉ đáng với task rất lớn, tốn nhiều token; người dùng chủ yếu làm task khá lớn |
| Hook `SessionStart` ép kiểm skill trước mọi câu trả lời | superpowers | Đổi hành vi mọi conversation, kể cả conversation không liên quan |
