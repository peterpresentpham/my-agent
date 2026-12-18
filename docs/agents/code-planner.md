# Thiết kế code-planner

> **Mục đích:** vì sao `code-planner` được thiết kế như hiện tại. Chi tiết hành vi nằm trong `.claude/skills/code-planner/SKILL.md`; khi tài liệu và skill lệch nhau thì skill là chuẩn. · **Cập nhật:** 2026-11-30 · **Liên quan:** [code-analyst](code-analyst.md), [luồng hoạt động](code-analyst-flow.md#9-code-planner)

## 1. Bài toán

- **Input:** báo cáo của `code-analyst` (`.analysis/<slug>/04-report.md`) đã qua review (hoặc bản `checked` người dùng chấp nhận), câu hỏi (nếu có) đã chốt, đã chọn phương án.
- **Output:** `.analysis/<slug>/05-plan.md`, kế hoạch triển khai theo pha.
- **Phạm vi:** task khá lớn đến lớn; task rất lớn thì hiếm gặp. Task nhỏ không cần kế hoạch.
- **Người đọc kế hoạch:** một kỹ sư (người hoặc AI, thường ở conversation khác) **chưa đọc báo cáo và chưa đọc code**. Kế hoạch đưa ra các quyết định họ không tự đưa ra được (file nào, tên và chữ ký gì, test nào chứng minh pha đã xong), phần còn lại để họ tự làm.

Ý tưởng lấy từ superpowers `writing-plans` và HumanLayer (`create-structure-outline`, `create-plan`), bỏ các phần chỉ hợp với task rất lớn (giao mỗi task cho một subagent, git worktree, TDD bắt buộc).

## 2. Lỗi cần chặn

| Lỗi | Cơ chế |
|---|---|
| Kế hoạch viết sẵn code (dài hơn code nó mô tả) | Chỉ ghi chữ ký, tên test, assertion, diff ngắn. Tự kiểm "cân xứng" |
| Câu bỏ ngỏ: "TBD", "xử lý edge case", "thêm validation phù hợp" | Mỗi bước phải để người làm chỉ viết ra *một* thứ hợp lý. Tự kiểm quét các cụm từ này |
| Pha không đứng riêng được: merge xong hệ thống hỏng | Luật **lát dọc**; reviewer kiểm "chỉ merge tới pha N thì còn chạy không" |
| Sai thứ tự deploy, hỏng dữ liệu khi đổi DB/API | **expand → migrate → contract**; ghi thứ tự deploy và feature flag; mỗi pha rủi ro có rollback |
| Đổi khoá hoặc định dạng làm dữ liệu cũ không còn được nhận ra, hoặc bị xử lý hai lần | Dàn ý ghi pha nào chấp nhận **cả hai dạng**, pha nào bỏ dạng cũ và dựa vào bằng chứng gì; có test chạy lại một mục dạng cũ |
| Tên và kiểu dữ liệu giữa các pha lệch nhau | Mục **Interface** (dùng gì / tạo ra gì) cho mỗi pha; tự kiểm khớp |
| Kế hoạch dựa trên code đã thay đổi | P0 so `repo_commit` của báo cáo với HEAD, chạy lại script kiểm trích dẫn |
| Sửa kế hoạch chi tiết tốn kém | **Dừng duyệt dàn ý** trước khi viết chi tiết |

## 3. Hình thức

- **Skill `code-planner`** chạy trong conversation chính, vì cần dừng chờ người dùng duyệt dàn ý.
- **Subagent `plan-reviewer`** (chỉ đọc) review độc lập ở cuối.
- Dùng chung `.analysis/<slug>/` và `verify_citations.py` với `code-analyst`. Learning ghi chung vào agent `code-analyst`, key `plan.*`.

```
/code-planner <slug>              # lập kế hoạch
/code-planner continue <slug>     # làm tiếp sau khi duyệt dàn ý
/code-planner next <slug>         # in brief của pha tiếp theo để giao cho conversation khác
```

## 4. Các pha

| Pha | Việc | Output |
|---|---|---|
| **P0 Kiểm đầu vào** | Báo cáo `status: reviewed` (báo cáo `checked` của mức nhỏ, vừa thì cho xem phần chưa kiểm tra và hỏi người dùng trước), mỗi câu trong `03-questions.md` (nếu có) có "Đã chốt" khớp với "Trả lời", `approach:` đã điền. Thiếu thì dừng, bảo chạy `/code-analyst continue`. Task `status` thì không lập kế hoạch. Code đã đổi thì chạy lại script kiểm và báo vùng lệch | — |
| **P1 Dàn ý** | Mục tiêu, trạng thái cuối, ràng buộc chung, thứ tự deploy, 3–7 pha (mỗi pha 2–3 dòng). **⏸ Dừng chờ duyệt** | đầu `05-plan.md`, `status: outline` |
| **P2 Chi tiết** | Ràng buộc chung, điểm dễ vỡ, chi tiết từng pha | `05-plan.md`, `status: draft` |
| **P3a** | `verify_citations.py` trên `05-plan*.md` | — |
| **P3b** | Tự kiểm 6 điểm: phủ báo cáo, câu bỏ ngỏ, interface khớp, đứng riêng được, rollback, cân xứng | — |
| **P3c** | `plan-reviewer`, 8 điểm kiểm; `blocker` thì sửa (tối đa 2 vòng) | `status: reviewed` |

## 5. Luật chia pha

- **3–7 pha.** Mỗi pha là một **lát dọc**: merge, deploy và test riêng được; hệ thống vẫn chạy đúng sau pha đó.
- **Khoảng 1 PR, ≤ ~400 dòng diff.** Lớn hơn thì chia nhỏ; nhỏ quá thì gộp vào pha cần nó (setup, config, scaffolding đi cùng pha dùng tới).
- **Rủi ro trước:** phần chưa chắc, tích hợp ngoài, đổi dữ liệu làm sớm để lộ vấn đề sớm; sau đó theo phụ thuộc.
- **Đổi DB hoặc API công khai** theo expand → migrate → contract:
  1. thêm cái mới, chưa ai dùng;
  2. ghi cả hai nơi;
  3. backfill dữ liệu cũ, đối soát;
  4. chuyển chỗ đọc sang cái mới;
  5. xoá cái cũ (thường để task sau).
- Ghi rõ **thứ tự deploy** và có cần **feature flag** không.
- **Hơn 7 pha** hoặc nhiều hệ thống con độc lập: tách milestone, mỗi milestone một file `05-plan-<milestone>.md`; chỉ chi tiết milestone đầu.

## 6. Nội dung kế hoạch

Đầu file: mục tiêu, trạng thái cuối mong muốn, **ràng buộc chung** (chép đúng giá trị từ báo cáo và "Đã chốt"), thứ tự deploy và feature flag, dàn ý dạng checkbox, **điểm dễ vỡ** (khoảng 5 tình huống báo cáo chưa nói tới, mỗi cái chỉ ra test nào ở pha nào bắt nó).

Mỗi pha:

| Mục | Nội dung |
|---|---|
| Mục tiêu | 1–2 câu |
| File | Tạo / Sửa `file:dòng` / Test, theo pattern ở `file:dòng` nào |
| Interface | Dùng gì từ pha trước, tạo ra gì cho pha sau: tên hàm, tham số, kiểu trả về, route, schema |
| Các bước | Checkbox, mỗi bước một hành động có kết quả kiểm được |
| Test | Tên test và assertion chính, có giá trị cụ thể. Không bắt buộc viết test trước |
| Kiểm | Lệnh chạy và output mong đợi; các bước kiểm tay |
| Rollback | Revert PR, tắt flag, migration down, khôi phục dữ liệu. Pha có backfill hoặc sửa dữ liệu: chạy thử trước, đếm trước/sau, câu đối soát, môi trường đích ghi rõ |
| Xong khi | Điều kiện cụ thể, ghi rõ đạt mức nào: `implemented` (đã merge), `verified` (đã kiểm trên môi trường thật), `rolled out` (đã bật cho người dùng) |

Cuối file có mục **"Thay đổi so với kế hoạch"** để người làm ghi lại chỗ làm khác và lý do. Retro dùng mục này.

**Code block trong kế hoạch:** trích code *hiện có* thì dòng đầu là `file:dòng-dòng` và script sẽ kiểm. Diff hoặc code *mới* thì dòng đầu là `// <path> (diff)` hoặc `// <path> (mới)`, không kèm số dòng, để script không coi là trích dẫn.

## 7. Dùng khi triển khai

- Mỗi pha làm trong một conversation (hoặc một PR).
- `/code-planner next <slug>` in một brief tự đủ nghĩa: mục tiêu chung, đường dẫn tới kế hoạch và báo cáo, ràng buộc chung, toàn văn pha đó, interface của các pha trước mà pha này dùng, điểm dễ vỡ của pha, và lời dặn (đánh dấu checkbox, ghi thay đổi, không làm sang pha khác).
- Xong hết thì `/code-analyst retro <slug>` so cả báo cáo và kế hoạch với diff thật, ghi learning `plan.*`.

## 8. Self-improvement

Learning ghi vào agent `code-analyst`. Người dùng sửa dàn ý (đảo, gộp, tách pha) cũng là learning và được ghi ngay.

| Key | Khi nào |
|---|---|
| `plan.wrong-order` | Thứ tự pha sai, phải đảo khi làm |
| `plan.missing-step` | Thiếu bước (migration, config, deploy) |
| `plan.phase-too-big` | Pha không vừa 1 PR, hoặc không deploy riêng được |
| `plan.interface-mismatch` | Tên hoặc kiểu dữ liệu giữa các pha không khớp |
| `plan.missing-rollback` | Pha rủi ro không có cách quay lại |
| `plan.over-specified` | Viết sẵn code thay cho kế hoạch |
| `plan.other` | Lỗi kế hoạch khác |

## 9. Chi phí

Thấp hơn `code-analyst`: chủ yếu đọc báo cáo, chỉ mở thêm vài file code để lấy chữ ký và lệnh test. Ước lượng 0,9–1,8M token input cộng dồn (phần lớn là cache read) và khoảng 17k output, trong đó `plan-reviewer` tốn nhất. Bảng đầy đủ ở [code-analyst.md](code-analyst.md#7-chi-phí-token-ước-lượng-chưa-đo).
