# code-analyst: đọc code, hỏi đúng câu, đề xuất giải pháp bám mã nguồn

> Thiết kế v0 (2026-11-27). Agent đầu tiên của repo `my-agent`.

## 1. Bài toán

**Input:** một codebase + mô tả task/feature (có thể mơ hồ).
**Output trung gian:** danh sách câu hỏi cho người. Vừa để agent có đủ context, vừa để chính mình biết cần tìm hiểu gì trước khi giao việc.
**Output cuối:** mô tả thực trạng code liên quan + giải pháp (nếu cần), mọi khẳng định đều trỏ được về code thật.

### Các lỗi cần chặn và cơ chế chặn

| Lỗi thường gặp | Bằng chứng từ nghiên cứu/thực tế | Cơ chế trong thiết kế |
|---|---|---|
| Đọc không kỹ, suy diễn thay vì đọc | Khi file không có trong context, model không nói "không biết" mà đoán xem file đó *thường* trông thế nào | **Sổ bằng chứng (evidence ledger):** mỗi khẳng định phải kèm `file:dòng` + trích đoạn code. Script kiểm tự động trích đoạn có tồn tại thật không. Không có bằng chứng thì phải ghi là *giả định*. |
| Không biết đọc ở đâu | Code localization là bài toán riêng (LocAgent: đi theo đồ thị import/call/kế thừa); agent thường đọc nhiều nhưng dùng ít, hoặc trích đúng file nhưng sai đoạn (ContextBench, VulContextBench) | **Chiến lược định vị có checklist:** entry point → luồng gọi → model dữ liệu → test → config → lịch sử git. Bắt buộc ghi "đã tìm gì, ở đâu, thấy gì", kể cả chỗ tìm không ra. |
| Câu hỏi thiếu ngữ cảnh: agent ngầm coi người đã đọc những gì nó đọc | Quan sát thực tế khi dùng | **Luật tự đủ nghĩa** (P2): bối cảnh bằng lời thường, trích code ngay trong câu hỏi, giải thích thuật ngữ, lựa chọn kèm hệ quả. **Reader test:** subagent không có context phải diễn đạt lại được câu hỏi. |
| Không hỏi lại, hoặc hỏi tràn lan | Model khó phân biệt task rõ hay mơ hồ và mặc định không hỏi; khi được hỏi thì hiệu quả hồi phục đáng kể (Ambig-SWE, ICLR 2026). Hỏi ít mà trúng tốt hơn hỏi nhiều mà chung chung (ClarEval). Chỉ nên hỏi câu *làm thay đổi hành vi giải pháp* (CONTRA). | **Cổng hỏi có luật:** chỉ hỏi khi (a) code/docs/git không trả lời được *và* (b) các câu trả lời khác nhau dẫn tới giải pháp khác nhau. Còn lại ghi thành giả định mặc định để người xác nhận. |
| Giải pháp không khớp code hiện tại | Lập kế hoạch là bước đòn bẩy cao nhất: kế hoạch sai sinh ra hàng chục dòng code sai (Research → Plan → Implement) | **Tách pha + có người duyệt giữa các pha:** research xong mới hỏi, hỏi xong mới thiết kế. Giải pháp phải chỉ rõ sửa ở `file:dòng` nào, tái dùng cái gì có sẵn. Một reviewer độc lập kiểm giải pháp so với sổ bằng chứng. |
| Context đầy, chất lượng tụt | Nên giữ context dưới ~50% | Mỗi pha ghi kết quả ra file và nén lại; pha sau đọc file chứ không đọc lại toàn bộ lịch sử. Việc dò code nặng giao cho subagent và chỉ nhận về kết luận. |
| Mỗi lần lại học repo từ đầu | Bộ nhớ repo từ lịch sử commit cải thiện định vị code (Repository Memory, ICLR 2026) | **Repo map** lưu lại theo từng repo, gắn commit hash, được kiểm lại khi code đổi. |

## 2. Luồng làm việc

```
 task (mơ hồ) + repo
        │
        ▼
 ┌─────────────┐  01-intake.md: task hiểu thế nào, loại task, các điểm mơ hồ,
 │ P0 Intake   │  giả định ban đầu, câu hỏi "ngây thơ" chưa cần hỏi ngay
 └──────┬──────┘
        ▼
 ┌─────────────┐  subagent chỉ đọc (context riêng)
 │ P1 Recon    │  02-evidence.md: bản đồ code liên quan + sổ bằng chứng
 │             │  + "đã tìm mà không thấy" + câu hỏi code đã tự trả lời
 └──────┬──────┘
        ▼
 ┌─────────────┐  03-questions.md: câu hỏi phân loại, mỗi câu có lý do
 │ P2 Clarify  │  + giả định mặc định + chỗ code liên quan
 └──────┬──────┘
        ▼
   ⏸ DỪNG: người trả lời / xác nhận giả định / tự đi tìm hiểu
        │
        ├── câu trả lời mở ra vùng code mới? ──► quay lại P1 (chỉ dò phần mới)
        ▼
 ┌─────────────┐  04-report.md: thực trạng + giải pháp (+ phương án khác)
 │ P3 Design   │  + kế hoạch sửa theo file + rủi ro + cách test
 └──────┬──────┘
        ▼
 ┌─────────────┐  (a) script kiểm mọi trích dẫn file:dòng   ← chắc chắn, bằng code
 │ P4 Verify   │  (b) subagent reviewer độc lập chấm báo cáo ← phán đoán
 └──────┬──────┘  lỗi thì quay lại P3, tối đa 2 vòng
        ▼
   báo cáo cuối  ──►  (sau khi task làm xong) P5 Retro: so kế hoạch với code thực tế
```

Mọi output nằm trong repo đích: `.analysis/<task-slug>/` (gitignore được). Có file thì dừng giữa chừng được, hôm sau làm tiếp, hoặc đưa thẳng `04-report.md` cho agent khác implement.

**Chế độ nhanh:** task nhỏ, rõ ràng (sửa một hàm, chỗ sửa đã rõ) thì gộp P0–P2. Nếu không có câu hỏi chặn thì đi thẳng P3, nhưng vẫn bắt buộc có sổ bằng chứng và P4a.

## 3. Đặc tả từng pha

### P0 Intake
- Viết lại task bằng lời của agent: mục tiêu, phạm vi, "xong nghĩa là gì".
- Phân loại: *feature mới / sửa lỗi / refactor / chỉ hỏi thực trạng*. Mỗi loại có checklist dò code riêng ở P1.
- Liệt kê điểm mơ hồ và giả định ban đầu, **chưa hỏi vội**: nhiều câu code sẽ tự trả lời.

### P1 Recon (subagent, chỉ đọc)
Tool: Read, Grep, Glob, `git log/blame/show`, các lệnh liệt kê file. Không có Edit/Write, trừ việc ghi file kết quả.

Chiến lược định vị, đi theo thứ tự và ghi lại từng bước:
1. **Định hướng:** README, AGENTS.md/CLAUDE.md, cấu trúc thư mục, manifest (package.json, pyproject...), repo map nếu đã có.
2. **Điểm neo:** tìm theo từ khoá của task (tên màn hình, route, API, bảng DB, chuỗi giao diện, mã lỗi).
3. **Đi theo luồng:** từ điểm neo đi *lên* (ai gọi nó) và *xuống* (nó gọi gì) đến khi chạm biên: UI, API, DB, dịch vụ ngoài.
4. **Dữ liệu:** model/schema/migration/type liên quan.
5. **Test hiện có:** cho biết hành vi được kỳ vọng và cách test sẵn có.
6. **Quy ước:** tìm 1–2 chỗ đã làm việc *tương tự* để giải pháp đi theo cùng pattern.
7. **Lịch sử:** `git log` các file chính; commit hoặc PR gần đây cùng vùng; TODO/FIXME.
8. **Config và feature flag** ảnh hưởng tới luồng.

Format sổ bằng chứng:

```markdown
### E3: Giá được tính lại mỗi lần render giỏ hàng
- Nguồn: `src/cart/useCartTotal.ts:41-58`
- Trích: `const total = items.reduce((s, i) => s + i.price * i.qty, 0)`
- Độ chắc: đã đọc | suy ra từ E1+E3 | giả định
```

Kèm theo:
- **Đã tìm mà không thấy:** ví dụ "không có test cho `applyCoupon`, đã grep `applyCoupon` trong `**/*.test.*`". Thông tin "không có" cũng là bằng chứng.
- **Câu hỏi code đã tự trả lời:** giúp người thấy agent không hỏi thừa.
- **Ngân sách:** dừng khi đã chạm đủ các biên của luồng, *hoặc* sau N lần đọc mà không có bằng chứng mới. Ghi rõ đang dừng vì lý do nào.

### P2 Clarify
Mỗi câu hỏi phải qua **luật 2 điều kiện** (không tự trả lời được từ code *và* làm đổi giải pháp), và **luật tự đủ nghĩa** dưới đây.

#### Luật tự đủ nghĩa: câu hỏi phải hiểu được mà không cần đọc gì khác

Lỗi hay gặp: agent đã đọc 30 file nên ngầm coi người hỏi cũng đã đọc. Kết quả là câu hỏi đầy tên hàm, mã E#, thuật ngữ nội bộ mà người không hiểu, nên không trả lời được, hoặc trả lời sai. Mỗi câu hỏi phải viết cho **một người chưa thấy sổ bằng chứng và chưa đọc code**, nhưng hiểu sản phẩm:

1. **Bối cảnh trước, câu hỏi sau.** Mở đầu bằng 1–3 câu tả *hiện trạng bằng lời thường*: hệ thống đang làm gì, ở chỗ nào người dùng thấy được.
2. **Đưa code vào ngay trong câu hỏi**, không chỉ ghi `E3`. Trích đoạn ngắn (≤ 10 dòng) kèm `file:dòng` để người có thể mở ra xem.
3. **Giải thích mọi thuật ngữ, tên hàm, tên bảng** khi nhắc lần đầu: nó là gì, dùng để làm gì.
4. **Nêu rõ cần quyết định cái gì**, kèm các lựa chọn cụ thể. Mỗi lựa chọn ghi *hệ quả* (người dùng thấy gì khác, phải sửa những đâu, tốn bao nhiêu công).
5. **Vì sao agent không tự trả lời được:** đã tìm ở đâu, vì sao code hay docs không quyết định được (thường là chuyện nghiệp vụ, ý định sản phẩm, hoặc hệ thống nằm ngoài repo).
6. **Đề xuất mặc định + lý do**, để người chỉ cần trả lời "ok" nếu đồng ý.
7. **Một câu hỏi một quyết định.** Không gộp nhiều câu vào một gạch đầu dòng.
8. **Không dùng đại từ hay tham chiếu treo:** tránh viết "cái đó", "như trên", "luồng kia". Gọi đúng tên.

**Kiểm tra trước khi gửi (reader test):** một subagent có context sạch chỉ nhận `03-questions.md`, không có repo hay sổ bằng chứng. Với mỗi câu, nó phải (a) diễn đạt lại được câu hỏi bằng lời của nó, (b) nói được mỗi lựa chọn dẫn tới hệ quả gì. Câu nào nó diễn đạt sai, hoặc phải hỏi lại "X là gì?", thì viết lại rồi kiểm lần nữa.

Output chia 3 nhóm. Ví dụ đúng chuẩn:

```markdown
## A. Cần trả lời trước khi thiết kế (chặn)

### A1. Mã giảm giá trừ vào giá trước thuế hay sau thuế?

**Hiện trạng:** tổng tiền giỏ hàng hiện chỉ là tổng (giá × số lượng), chưa có thuế
và chưa có giảm giá. Phép tính nằm ở hook `useCartTotal` (hàm React tính tổng
tiền hiển thị ở trang giỏ hàng và trang thanh toán):

    // src/cart/useCartTotal.ts:41-44
    const total = items.reduce((s, i) => s + i.price * i.qty, 0)
    return { total }

Task yêu cầu thêm mã giảm giá, và theo ticket thì thuế VAT 10% cũng sắp được thêm,
nên thứ tự trừ giảm giá và cộng thuế ảnh hưởng tới số tiền khách trả.

**Cần quyết định:** giảm giá áp lên giá trước thuế hay sau thuế?
- **Trước thuế:** khách trả (100k − 20k) × 1.1 = 88k. Đây là cách phổ biến ở VN.
  Thuế tính trên số tiền đã giảm.
- **Sau thuế:** khách trả 100k × 1.1 − 20k = 90k. Tiền thuế không đổi theo giảm giá.

Hai cách cho ra hoá đơn khác nhau, và sửa lại sau khi đã chạy thật thì phải sửa cả
dữ liệu đơn hàng cũ.

**Vì sao không tự trả lời được:** repo chưa có code thuế nào (đã tìm "tax", "vat",
"thue" trong toàn repo, không thấy), và đây là quy định nghiệp vụ/kế toán, không
phải quyết định kỹ thuật.

**Đề xuất mặc định:** trước thuế. Nếu đồng ý thì chỉ cần trả lời "ok A1".
```

## B. Giả định agent sẽ dùng, sai thì sửa (không chặn)
- Chỉ làm cho web, chưa làm mobile, vì task không nhắc tới mobile và repo mobile ở chỗ khác.

## C. Nên tự tìm hiểu trước khi giao việc
- Luồng thanh toán đi qua 3 service (E7–E9). Nên đọc `docs/payment.md` và hỏi team
  backend về cơ chế retry, vì agent không thấy được code phía service đó.
```

Tối đa khoảng 5 câu nhóm A, xếp theo mức độ ảnh hưởng. Câu hỏi phải cụ thể, có lựa chọn nếu được, không hỏi kiểu "bạn muốn thế nào?". Nhóm B và C cũng phải theo luật tự đủ nghĩa, nhưng viết gọn hơn: một đoạn bối cảnh ngắn là đủ.

Ví dụ câu hỏi **sai chuẩn** (để đưa vào eval làm mẫu phản diện):
> "Discount nên apply trước hay sau `calcTotal`? (E3, E5)"

Vì sao sai: không nói hiện trạng, `calcTotal` là gì người hỏi không biết, E3/E5 là tham chiếu treo, không có lựa chọn hay hệ quả, không có đề xuất mặc định.

Khi người trả lời, agent **diễn đạt lại câu trả lời** thành quyết định cụ thể ("Đã chốt: giảm giá trừ trước thuế, áp dụng ở `useCartTotal`") và ghi vào `03-questions.md`. Như vậy hiểu sai được phát hiện ngay, trước khi thiết kế.

### P3 Design
Cấu trúc `04-report.md`:
1. **Tóm tắt thực trạng** (bám các E#): code hiện làm gì, nằm ở đâu, những ràng buộc quan trọng.
2. **Giải pháp đề xuất:** thay đổi theo từng file/điểm (`file:dòng`), tái dùng cái gì có sẵn, theo pattern nào trong repo.
3. **Phương án khác** (nếu có) + lý do không chọn.
4. **Rủi ro và ảnh hưởng ngược:** chỗ nào khác dùng chung code bị sửa (phải có bằng chứng từ grep).
5. **Kế hoạch test:** test nào sửa, test nào thêm, cách kiểm bằng tay.
6. **Giả định còn lại và câu hỏi mở.**
7. **Không làm gì:** phạm vi bị loại ra.

Task chỉ hỏi thực trạng thì dừng ở mục 1, cộng thêm "những điểm đáng lo".

### P4 Verify
- **(a) `verify_citations.py`:** đọc mọi `path:line[-line]` và trích đoạn trong `02-evidence.md` và `04-report.md`. Kiểm file tồn tại, dòng tồn tại, trích đoạn khớp với nội dung ở vùng đó (cho phép lệch vài dòng). Trích dẫn nào sai thì báo lại và agent phải sửa. Phần này là code, không phụ thuộc model.
- **(b) Subagent reviewer** (context sạch, chỉ đọc, chỉ nhận báo cáo + được đọc repo). Kiểm:
  - Khẳng định nào trong báo cáo không có E# đỡ?
  - Giải pháp có mâu thuẫn với bằng chứng không?
  - Có chỗ gọi hoặc dùng chung nào bị bỏ sót? Reviewer tự grep để kiểm.
  - Có giả định nào lẽ ra phải là câu hỏi?

### P5 Retro: nguồn của self-improvement
Chạy sau khi task được implement xong (bởi mình hoặc AI): so `04-report.md` với diff thật (`git diff <base>..<branch>`):
- File bị sửa trong thực tế nhưng **không có** trong bản đồ P1 → *miss định vị*.
- Giả định bị sai, câu hỏi lẽ ra phải hỏi → *miss làm rõ*.
- Bước trong kế hoạch bị bỏ hoặc làm khác → *miss thiết kế*.
- Trích dẫn sai ở P4a → *miss bằng chứng*.

Mỗi miss ghi thành một learning (mục 5).

## 4. Đóng gói

Đã triển khai (v0):

```
.claude/
├── agents/
│   ├── code-recon.md          # subagent P1: chỉ đọc (Write chỉ vào .analysis/), skills: code-recon
│   ├── analysis-reviewer.md   # subagent P4b: chỉ đọc, context sạch
│   └── question-reader.md     # subagent reader test ở P2: không nhận repo, chỉ nhận câu hỏi
└── skills/
    ├── code-analyst/          # điều phối P0→P5, chạy ở session chính
    │   ├── SKILL.md
    │   └── templates/         # 01-intake, 03-questions, 04-report, REPO_MAP
    ├── code-recon/            # chiến lược định vị + luật bằng chứng
    │   ├── SKILL.md
    │   ├── checklists.md      # checklist theo loại task: feature / bug / refactor / status
    │   └── templates/02-evidence.md
    ├── clarify-questions/     # luật 2 điều kiện + luật tự đủ nghĩa + nhóm A/B/C
    │   └── SKILL.md
    ├── grounding-check/
    │   ├── SKILL.md
    │   └── scripts/verify_citations.py
    └── self-improvement/      # chuyển thể từ pskoett/self-improving-agent
        ├── SKILL.md
        └── scripts/learnings.py   # add / list / stats / set-status / archive
scripts/install.sh             # symlink vào $CLAUDE_CONFIG_DIR (hoặc ~/.claude)
```

Vì sao chia như vậy:
- **`code-analyst` chạy ở session chính** để điều phối và dừng hỏi người được. Subagent không gọi được subagent khác và không dừng giữa chừng để hỏi người.
- **Recon và reviewer là subagent:** tách context để không làm đầy session chính. Reviewer đánh giá độc lập, không "thiên vị" giải pháp do chính nó viết.
- **`clarify-questions` và `grounding-check` là skill riêng** để agent khác dùng lại, ví dụ ui-fixer cũng cần hỏi đúng câu và trích dẫn đúng.

Cách gọi: `/code-analyst <mô tả task>`, hoặc "phân tích repo này cho task X".

### Repo map (bộ nhớ theo repo)
`.analysis/REPO_MAP.md` trong repo đích gồm: các module chính, entry point, luồng quan trọng, quy ước, "chỗ hay bị nhầm". Mỗi mục gắn commit hash lúc ghi. P1 đọc repo map trước, rồi kiểm lại những mục thuộc file đã đổi kể từ hash đó (`git diff --stat <hash>`). Sau mỗi task, P1 đề xuất cập nhật repo map.

## 5. Self-improvement

Mượn từ `pskoett/self-improving-agent` (đã tải ở `vendor/`): file `.learnings/`, ID, `Pattern-Key`, trạng thái, ngưỡng lặp lại, và nguyên tắc phải được người duyệt rõ ràng. Bổ sung thêm **cổng eval**.

**Hai cấp learnings:**
| Cấp | Nằm ở | Ví dụ | Promote vào |
|---|---|---|---|
| Theo repo | `<repo>/.analysis/.learnings/` | "Quyền truy cập kiểm ở middleware `authz.ts`, không ở controller" | `REPO_MAP.md` của repo đó |
| Theo agent | `my-agent/.learnings/code-analyst/` | "Hay bỏ sót chỗ gọi qua event bus, cần grep tên event chứ không chỉ tên hàm" | checklist/SKILL.md trong `my-agent` |

**Nguồn tín hiệu:**
1. P5 Retro (tự động so kế hoạch với diff thật): nguồn chất lượng nhất.
2. Mình sửa lại agent khi đang làm ("không, logic đó nằm ở ..."): bắt bằng cách ghi `correction`.
3. P4 thất bại (trích dẫn sai, reviewer bắt lỗi).
4. Hook `Stop`/`SessionEnd` quét transcript tìm lỗi tool. Viết lại cho Claude Code thay hook OpenClaw.

**Pattern-Key cho agent này** (dạng `vùng.triệu-chứng`):
`locate.missed-caller`, `locate.missed-config`, `locate.missed-event-path`, `evidence.unread-claim`, `evidence.wrong-line`, `clarify.should-have-asked`, `clarify.unnecessary-question`, `clarify.missing-context` (câu hỏi mình phải hỏi lại "cái này là gì?"), `clarify.misread-answer` (agent hiểu sai câu trả lời), `design.ignored-existing-pattern`, `design.missed-side-effect`.

Tín hiệu cho `clarify.missing-context` dễ bắt: mỗi lần mình trả lời một câu hỏi bằng câu hỏi ngược lại ("X là gì?", "ý là sao?", "ở đâu?") thì ghi một learning, kèm câu hỏi gốc và phần bối cảnh đã thiếu.

**Vòng promote:**
```
learning lặp ≥ 3 lần (≥ 2 task, 30 ngày)  hoặc  1 lần nhưng nghiêm trọng
        ▼
skill self-improvement đề xuất: sửa checklist/SKILL.md + THÊM eval case từ chính lỗi đó
        ▼
branch trong my-agent ──► chạy eval code-analyst (bản cũ vs bản mới, mỗi case ×3)
        ▼
không tệ hơn ở case cũ, đạt case mới ──► mình duyệt PR ──► merge ──► mọi repo dùng bản mới
```

## 6. Evals

**Nguồn case tốt nhất là PR thật đã merge.** Lấy commit *trước* PR làm codebase, mô tả issue/ticket làm task (có thể cố ý làm mơ hồ đi), còn diff thật là đáp án.

| Chỉ số | Cách đo | Kiểu chấm |
|---|---|---|
| Recall định vị | % file trong diff thật có mặt trong bản đồ P1 | code |
| Độ đúng trích dẫn | % trích dẫn qua `verify_citations.py` | code |
| Khẳng định không có bằng chứng | số câu trong report không có E# | model chấm |
| Độ phủ câu hỏi then chốt | case có cài sẵn điểm mơ hồ, câu hỏi có trúng không (như ClarEval) | model chấm theo rubric |
| Câu hỏi thừa | câu hỏi mà code đã trả lời được | model chấm |
| Câu hỏi tự đủ nghĩa | reader test: model không có context diễn đạt lại đúng câu hỏi và hệ quả từng lựa chọn; checklist 8 luật | model chấm + mình chấm mẫu |
| Độ khớp giải pháp | giải pháp so với diff thật: cùng chỗ sửa, cùng hướng? | model chấm + mình chấm mẫu |

Bộ khởi đầu: 5–10 PR thật từ repo mình hay làm, đủ loại (feature, bug, refactor, chỉ hỏi thực trạng).

## 7. Lộ trình triển khai

| Bước | Việc | Xong khi |
|---|---|---|
| 1 | `code-analyst` + `code-recon` + `clarify-questions` (template, checklist cơ bản) | Chạy được end-to-end trên một repo thật |
| 2 | `verify_citations.py` + subagent `analysis-reviewer` | P4 bắt được trích dẫn bịa trong case thử |
| 3 | 5 eval case từ PR thật + script chạy eval | Có số liệu baseline |
| 4 | `self-improvement` (chuyển thể) + P5 Retro + hook Claude Code | Một learning thật đi trọn vòng thành PR qua eval |
| 5 | Repo map | Lần phân tích thứ 2 trên cùng repo nhanh hơn, ít miss hơn |

## Tham khảo
- [Ambig-SWE: Interactive Agents to Overcome Underspecificity in SE](https://arxiv.org/abs/2502.13069) (ICLR 2026)
- [ClarEval: benchmark làm rõ yêu cầu cho code agent](https://arxiv.org/html/2603.00187)
- [CONTRA: selective clarification, câu hỏi làm đổi hành vi](https://arxiv.org/pdf/2610.01769)
- [Ask Early, Ask Late, Ask Right: thời điểm hỏi lại](https://arxiv.org/pdf/2605.07937)
- [Citation-Grounded Code Comprehension: kiểm trích dẫn file:dòng bằng code](https://arxiv.org/abs/2512.12117)
- [LocAgent: định vị code theo đồ thị](https://arxiv.org/abs/2503.09089) · [Improving Code Localization with Repository Memory](https://arxiv.org/abs/2510.01003)
- [VulContextBench](https://arxiv.org/pdf/2609.32601)
- [Advanced context engineering for coding agents (Research → Plan → Implement)](https://dev.to/ametel01/advanced-context-engineering-for-coding-agents-11p7)
- [VS Code: context engineering guide](https://code.visualstudio.com/docs/agents/guides/context-engineering-guide)
- [Spec-driven development (arXiv)](https://arxiv.org/html/2602.00180) · [GitHub Spec Kit](https://github.blog/ai-and-ml/generative-ai/spec-driven-development-with-ai-get-started-with-a-new-open-source-toolkit/)
- `vendor/self-improving-agent/`: pskoett/self-improving-agent v4.0.5
