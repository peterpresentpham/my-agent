# Hướng dẫn cài đặt và sử dụng my-agent

> **Mục đích:** cài thế nào, gọi thế nào, kết quả nằm đâu, làm gì khi có trục trặc. · **Cập nhật:** 2026-12-03 · **Liên quan:** [thiết kế code-analyst](agents/code-analyst.md), [thiết kế code-planner](agents/code-planner.md), [luồng hoạt động](agents/code-analyst-flow.md), [thiết kế translate-vi](agents/translate-vi.md)

## 1. Repo này là gì

`my-agent` chứa các **skill** và **subagent** cá nhân cho Claude Code. Tất cả là file Markdown, cộng hai script Python nhỏ.

- **Skill:** một thư mục có `SKILL.md`, mô tả *cách làm* một việc. Claude nạp skill vào conversation khi bạn gọi `/tên-skill`, hoặc khi việc đang làm khớp với mô tả của skill.
- **Subagent:** một file `.md` mô tả một agent làm việc riêng: context riêng, chỉ được dùng một số tool, làm xong thì trả về bản tóm tắt.

Hướng dẫn của skill và subagent viết bằng tiếng Anh để tốn ít token và được làm theo ổn định hơn. Mọi thứ bạn đọc (câu hỏi, báo cáo, kế hoạch, tin nhắn) vẫn bằng tiếng Việt.

| Tên | Loại | Làm gì |
|---|---|---|
| `code-analyst` | skill, **lệnh chính** | Phân tích code cho một task theo luồng dữ liệu, có bằng chứng, chỉ hỏi khi cần, viết báo cáo luồng hiện tại và giải pháp |
| `code-planner` | skill, **lệnh chính** | Từ báo cáo của `code-analyst`, lập kế hoạch triển khai theo pha |
| `code-recon` | skill + subagent + script | Dò code theo luồng dữ liệu, dùng lại thẻ luồng, ghi sổ bằng chứng `file:dòng` |
| `clarify-questions` | skill | Luật quyết định có cần hỏi không, và viết câu hỏi ngắn, dễ hiểu |
| `analysis-reviewer` | subagent | Review độc lập báo cáo trước khi đưa cho bạn |
| `plan-reviewer` | subagent | Review độc lập kế hoạch triển khai |
| `grounding-check` | skill + script | Kiểm mọi trích dẫn `file:dòng` có thật không |
| `self-improvement` | skill + script | Ghi learning, gom lại để cải tiến agent |
| `translate-vi` | skill + script, **lệnh chính** | Dịch truyện, sách từ tiếng Anh sang tiếng Việt |
| `translation-reviewer` | subagent | Biên tập độc lập bản dịch của `translate-vi` |

Bình thường bạn chỉ gọi **`/code-analyst`**, **`/code-planner`** và **`/translate-vi`**. Các phần còn lại được gọi tự động.

## 2. Cài đặt

### Yêu cầu

- Claude Code (CLI) đã cài và đăng nhập.
- Python 3.9 trở lên (`python3 --version`).
- Git.

### Cài

```bash
git clone git@github-personal:peterpresentpham/my-agent.git ~/Documents/personal/my-agent
cd ~/Documents/personal/my-agent
scripts/install.sh --help                  # xem các lệnh và tên hợp lệ
scripts/install.sh --list                  # xem mục nào đã cài, cần gì
scripts/install.sh --dry-run code-analyst  # xem trước
scripts/install.sh code-analyst            # cài cả bộ, gồm code-planner
scripts/install.sh                         # hoặc cài tất cả
```

- Có thể ghi một hoặc nhiều tên skill, subagent. Script **tự cài kèm mọi thứ chúng cần**, theo khai báo trong `scripts/deps.txt`. Ví dụ `code-analyst` kéo theo 5 skill (có `code-planner`) và 3 subagent. `code-analyst` và `code-planner` luôn được cài cùng nhau, ghi tên nào cũng được.
- Tên trùng giữa skill và subagent (như `code-recon`) thì chọn cả hai. Muốn chọn một thì ghi `skills/code-recon` hoặc `agents/code-recon`; phần phụ thuộc vẫn được cài kèm.
- Gõ sai tên thì script báo lỗi và không thay đổi gì.
- Cài riêng không gỡ những thứ đã cài trước đó.

Script **không copy** gì, chỉ tạo **symlink** (đường link trỏ về thư mục thật trong repo) trong thư mục config của Claude Code:

```
<config>/skills/code-analyst  →  ~/Documents/personal/my-agent/.claude/skills/code-analyst
<config>/agents/code-recon.md →  ~/Documents/personal/my-agent/.claude/agents/code-recon.md
```

Hệ quả:
- Sửa skill trong repo thì mọi session **mới** nhận bản mới, không cần cài lại.
- Script không bao giờ ghi đè file hay thư mục không phải do nó tạo; gặp trùng tên thì báo `SKIP`.
- **Di chuyển** repo sang chỗ khác thì link bị gãy. Chạy lại `scripts/install.sh` ở vị trí mới.

### Cài vào config nào

`<config>` là thư mục trong biến `CLAUDE_CONFIG_DIR`, không có biến này thì là `~/.claude`. Máy hiện tại dùng `~/.claude-personal`.

Có nhiều bộ config (ví dụ một cho cá nhân, một cho công việc) và muốn dùng ở cả hai:

```bash
CLAUDE_CONFIG_DIR=~/.claude scripts/install.sh code-analyst
```

Xem session đang dùng config nào: trong Claude Code gõ `! echo $CLAUDE_CONFIG_DIR`.

### Kiểm tra sau khi cài

Mở một **session mới** (session cũ không tự nạp skill mới) ở một repo bất kỳ:

- Gõ `/`: phải thấy `code-analyst` và `code-planner`.
- Trong terminal, chạy `scripts/install.sh --list` (kèm cùng `CLAUDE_CONFIG_DIR` như lúc cài): các mục đã cài có dấu `[x]`.

### Gỡ cài đặt

```bash
cd ~/Documents/personal/my-agent
scripts/install.sh --uninstall code-analyst  # gỡ cả bộ
scripts/install.sh --uninstall               # gỡ tất cả
```

Gỡ riêng một mục thì các phần nó cần cũng được gỡ, **trừ** những phần mà mục khác đang cài còn cần (script báo `KEEP`) và các agent chính (`@main` trong `scripts/deps.txt`). Gỡ `code-analyst` sẽ gỡ luôn `code-planner`. Không gỡ riêng `code-planner` được: script báo `KEEP` vì `code-analyst` cần nó. Script không nhớ mục nào bạn từng cài riêng, nên một skill phụ cài riêng có thể bị gỡ theo. Nên chạy kèm `--dry-run` để xem trước.

Lệnh gỡ chỉ xoá các symlink trỏ vào repo này. File trong repo, learning và kết quả phân tích ở các repo khác **không bị xoá**.

Lưu ý: mở Claude Code *ngay trong thư mục `my-agent`* thì vẫn thấy các skill kể cả sau khi gỡ, vì Claude Code tự nạp thư mục `.claude/` của project đang mở.

## 3. Dùng code-analyst

### Khi nào dùng

- Sắp làm một task và muốn biết **code hiện tại thế nào**, **nên sửa ở đâu**, **cần hỏi ai cái gì** trước khi bắt tay vào làm.
- Muốn có bản **mô tả thực trạng** của một vùng code (task loại `status`).
- Muốn giao task cho AI nhưng sợ AI đọc ẩu và đề xuất sai.

### Lệnh

```
/code-analyst <mô tả task>              # task mới, agent tự chọn mức
/code-analyst nhỏ <mô tả task>          # ép mức nhỏ (lite, "tiết kiệm token" cũng là mức nhỏ)
/code-analyst lớn <mô tả task>          # ép mức lớn, có reviewer độc lập
/code-analyst --no-arch <mô tả task>    # không đọc, không cập nhật thẻ kiến trúc lần này
/code-analyst lớn <slug>                # nâng một phân tích đã có lên mức lớn
/code-analyst continue <slug>           # làm tiếp task đang dở (kể cả ở conversation khác)
/code-analyst retro <slug> [base..head] # sau khi task đã code xong, để agent tự học
```

Mô tả task **có thể mơ hồ**. Có link ticket hay mô tả của PM thì dán vào luôn. Gọi bằng lời thường ("phân tích code cho task …") cũng được.

### Các bước

```
P0 Intake    đọc bản đồ luồng (.analysis/kb/) và luật của repo (AGENTS.md/CLAUDE.md),
             hiểu task, chọn mức, báo bạn một dòng
P1 Recon     dò theo luồng dữ liệu: kích hoạt → xử lý → lưu → hiệu ứng phụ → nơi đọc lại
             luồng đã có thẻ còn mới thì không đọc lại
P2 Clarify   chỉ khi có điều code không trả lời được mà đổi giải pháp  ← ⏸ DỪNG CHỜ BẠN
P3 Design    báo cáo: luồng hiện tại, phương án, giải pháp, ảnh hưởng
P4 Verify    script kiểm trích dẫn + tự soát (mức lớn: reviewer độc lập)
P5 Lưu kb    ghi hoặc cập nhật thẻ luồng để task sau dùng lại
Kết quả      tóm tắt trong conversation + đường dẫn tới báo cáo
```

### Ba mức

| | Nhỏ | Vừa (mặc định) | Lớn |
|---|---|---|---|
| Khi nào | Biết chỗ sửa, khoảng 1–3 file, không đụng vùng rủi ro | Còn lại | Tiền, quyền, xoá/migrate dữ liệu, API công khai, nhiều module, hoặc bạn yêu cầu |
| Ai dò code | Agent chính, khoảng 8 file | Một subagent `code-recon`, khoảng 15 file | Một hoặc vài subagent, không giới hạn cứng |
| Phương án | 1 | 1, hoặc 2–3 nếu thật sự có nhiều hướng | 2–3 nếu có, kèm bảng so sánh |
| Kiểm | Script trích dẫn + tự soát | Script trích dẫn + tự soát | Script + reviewer độc lập |
| Trạng thái khi xong | `checked` | `checked` | `reviewed` |

Agent tự chọn mức và báo cho bạn. Dò ra task rủi ro hơn dự kiến thì nó tự nâng mức. Mức bạn đặt thì nó không hạ. Giới hạn số file là quy tắc trong hướng dẫn, không bị khoá bằng code.

Ở mọi mức, có hai phần **không được bỏ**: mọi điều nói về code đều có `file:dòng` đã đọc, và mọi nơi dùng phần sẽ sửa (caller, event, job, nơi đọc dữ liệu, config) đều phải được tìm ra. Nơi nào tìm ra mà chưa mở thì ghi "chưa đọc" trong mục **"Giới hạn của lần phân tích"** của báo cáo.

Task **đổi dữ liệu lưu trữ** (ghi, đổi schema, đổi ý nghĩa dữ liệu) được dò kỹ hơn: agent grep tên bảng/cột thật để tìm mọi chỗ ghi và đọc (kể cả SQL thô, seed, script, job), đánh dấu chỗ ghi đi vòng qua đường chính, và tìm trigger, view, function, RLS, cascade trong migration. Chỗ nào chưa chứng minh được là không còn chạy thì ghi "chưa xác minh", không ghi "không dùng". Ở mức lớn, báo cáo có **bảng ảnh hưởng**: bảng nào, ai ghi, ai đọc, migration, test, rollback.

Repo có `AGENTS.md`/`CLAUDE.md` thì agent đọc ở lần đầu, tóm các luật liên quan tới phân tích vào mục "Luật của repo" trong `kb/INDEX.md`, và chỉ đọc lại khi các file đó đổi. Báo cáo phải đáp ứng các luật này, hoặc nói rõ vì sao không.

Báo cáo `checked` mà muốn chắc hơn: nhắn "chạy reviewer cho báo cáo này", hoặc `/code-analyst lớn <slug>` để đọc thêm phần còn thiếu rồi review.

### Bản đồ luồng: phân tích càng về sau càng nhanh

Mỗi task xong, agent ghi lại các luồng nó đã đọc vào `.analysis/kb/flows/`, mỗi luồng một **thẻ**: kích hoạt, các bước, chỗ lưu dữ liệu, hiệu ứng phụ, nơi đọc lại, nhánh và cấu hình, chỗ hay nhầm. Mỗi mục có `file:dòng` và một đoạn trích code. `kb/INDEX.md` là mục lục, mỗi luồng một dòng kèm từ khoá.

Ngoài thẻ luồng còn có **thẻ kiến trúc** `kb/architecture.md`: các lớp và module, dữ liệu chính, pattern repo đang dùng (outbox, repository, cache…) và nơi đặt, quy ước. Thẻ chỉ được thêm những gì task đã đọc thật, có trích dẫn, và giữ ngắn khoảng 60 dòng. Mỗi lần phân tích, agent đọc thẻ này trước (mặc định bật) để biết nên đi theo lớp nào, và pattern nào kéo theo hiệu ứng phụ ở chỗ khác. Không muốn dùng thì thêm `--no-arch`: tốn ít hơn khoảng 1–2k token, nhưng mất phần gợi ý này.

Task sau đọc mục lục, lấy các thẻ liên quan, rồi chạy script `kb_check.py` để biết thẻ còn đúng không:

| Script báo | Agent làm gì |
|---|---|
| `fresh`: file không đổi | Dùng thẻ, không đọc lại |
| `changed`: file đổi, đoạn trích vẫn còn (có thể dời dòng) | Script tự sửa số dòng; agent chỉ đọc `git diff` của file đổi |
| `stale`: đoạn trích không còn | Đọc lại bước đó và các bước phía sau |
| `broken`: file bị xoá hoặc đổi tên | Dò lại luồng, dùng thẻ làm điểm xuất phát |

Thẻ còn mới đến đâu thì **chỗ sẽ sửa** vẫn luôn được đọc lại từ code thật. Thẻ không chứa giải pháp hay quyết định của task nào, chỉ mô tả code đang chạy thế nào. Kiểm tay: `python3 ~/Documents/personal/my-agent/.claude/skills/code-recon/scripts/kb_check.py --root .`

### Trả lời câu hỏi

Agent chỉ hỏi khi code không trả lời được **và** câu trả lời làm đổi giải pháp, đổi một luồng đang chạy, đảo hành vi mà code ghi là cố ý, đụng tiền/quyền/dữ liệu/API công khai, hoặc phạm vi chưa rõ. Không có gì như vậy thì nó **không hỏi** và đi thẳng tới báo cáo. Không có giới hạn số câu.

Câu hỏi in đầy đủ trong chat, ngắn, bằng lời nghiệp vụ:

```
1. Khi huỷ đơn đã thanh toán, có hoàn tiền tự động không?
Hiện huỷ đơn chỉ đổi trạng thái; tiền phải hoàn tay ở trang quản trị.
- A. Hoàn tự động: khách nhận tiền ngay, phải gọi cổng thanh toán khi huỷ
- B. Giữ hoàn tay: chỉ thêm nhắc việc cho kế toán
Đề xuất: B, vì chưa có xử lý lỗi khi cổng thanh toán từ chối hoàn.
```

Trả lời trong chat: `ok` (theo mọi đề xuất), `1: A`, hoặc viết tự do. Câu hỏi cũng được ghi vào `03-questions.md` kèm ô **Trả lời:**, để làm tiếp ở conversation khác; viết vào ô rồi nhắn "xong" cũng được. Agent ghi cách hiểu của nó vào **Đã chốt:** và in lại cho bạn kiểm. Câu hỏi khó hiểu thì cứ hỏi lại: agent viết lại ngắn hơn và ghi learning.

Những gì agent tự quyết nằm ở mục **"Giả định"** của báo cáo. Thấy sai thì bảo nó sửa.

### Kết quả nằm ở đâu

Trong **repo đang phân tích**, không phải trong `my-agent`:

```
<repo>/.analysis/
├── kb/                      # bản đồ luồng, dùng lại giữa các task
│   ├── INDEX.md             # mục lục: luồng, thẻ, từ khoá, file chính
│   ├── architecture.md      # thẻ kiến trúc: lớp, dữ liệu chính, pattern, quy ước (≤ ~60 dòng)
│   └── flows/<luồng>.md     # thẻ luồng, có file:dòng + trích, gắn commit đã kiểm
├── .learnings/              # learning về riêng repo này
└── <slug>/                  # mỗi task một thư mục, ví dụ shop-123-coupon
    ├── 01-intake.md         # cách hiểu task, mức, thẻ liên quan, điểm neo
    ├── 02-evidence.md       # sổ bằng chứng: luồng, nơi dùng vùng sẽ đổi, E1, E2… kèm file:dòng
    ├── 03-questions.md      # câu hỏi và trả lời (chỉ có khi agent cần hỏi)
    ├── 04-report.md         # luồng hiện tại, phương án, giải pháp, ảnh hưởng, giả định, test
    └── 05-plan.md           # kế hoạch triển khai (nếu chạy code-planner)
```

Lần đầu dùng ở một repo, agent hỏi có thêm `.analysis/` vào `.gitignore` không. **Ở repo công ty nên đồng ý**, vì các file này chứa trích đoạn code. Khi đó `kb/` chỉ nằm trên máy bạn.

### Dùng với nhiều conversation

Mỗi task một thư mục `<slug>`, nên nhiều conversation chạy song song không đè lên nhau. Vì kết quả là file:
- **Mở conversation mới vẫn làm tiếp được:** `/code-analyst continue <slug>`.
- **Đổi phương án:** bảo "chọn phương án khác", agent viết lại phần giải pháp.
- **Giao cho conversation khác làm:** task nhỏ thì "đọc `.analysis/<slug>/04-report.md` rồi làm theo phương án đề xuất"; task lớn thì lập kế hoạch trước (mục 4).
- **Dừng giữa chừng được:** hôm sau trả lời câu hỏi cũng không sao.

Hai conversation cùng lúc cập nhật một thẻ luồng thì bản ghi sau thắng. Hiếm gặp, và `kb_check.py` vẫn kiểm được thẻ ở lần dùng tiếp theo.

### Retro sau khi task đã code xong

```
/code-analyst retro shop-123-coupon main..feature/coupon
```

Hoặc đưa số PR. Agent so báo cáo (và kế hoạch, nếu có) với **code thật đã sửa**: file nào bị sửa mà nó không tìm ra, giả định nào sai, câu nào lẽ ra phải hỏi, thẻ luồng nào sai, pha nào bị làm khác. Rồi nó ghi learning và **sửa thẻ luồng** theo code mới. **Đây là nguồn quan trọng nhất để agent tốt dần lên**, nên chạy sau mỗi task đáng kể.

## 4. Dùng code-planner

### Khi nào dùng

Sau khi `code-analyst` xong (báo cáo đã qua review hoặc bạn chấp nhận bản `checked`, câu hỏi đã trả lời), với task **khá lớn trở lên**: nhiều file, nhiều PR, có đổi DB hoặc API. Task nhỏ thì đưa thẳng báo cáo cho Claude làm.

### Lệnh

```
/code-planner <slug>            # lập kế hoạch từ .analysis/<slug>/04-report.md
/code-planner continue <slug>   # làm tiếp (sau khi duyệt dàn ý)
/code-planner next <slug>       # in brief của pha tiếp theo để giao cho conversation khác
```

### Các bước

```
P0 Kiểm đầu vào  báo cáo đã review chưa, code có đổi kể từ lúc phân tích không
P1 Dàn ý         3–7 pha, mỗi pha ~1 PR, merge và deploy riêng được   ← ⏸ DỪNG CHỜ BẠN DUYỆT
P2 Chi tiết      mỗi pha: file, interface, các bước, test, lệnh kiểm, rollback, "xong khi"
P3 Kiểm          script kiểm trích dẫn + tự kiểm + subagent plan-reviewer
Kết quả          .analysis/<slug>/05-plan.md
```

Đổi DB hoặc API thì kế hoạch đi theo **expand → migrate → contract**: thêm cái mới, ghi cả hai nơi, backfill và đối soát, chuyển chỗ đọc, cuối cùng mới xoá cái cũ. Mỗi bước quay lui được.

**Duyệt dàn ý** là lúc rẻ nhất để sửa: đảo thứ tự pha, gộp hoặc tách pha, bỏ bớt phạm vi.

### Làm theo kế hoạch

1. Mỗi pha làm trong một conversation (hoặc một branch, một PR).
2. Chạy `/code-planner next <slug>`, copy brief in ra, dán vào conversation làm việc. Hoặc chỉ cần bảo "làm pha 2 trong `.analysis/<slug>/05-plan.md`".
3. Xong bước nào thì đánh dấu checkbox trong `05-plan.md`. Làm khác kế hoạch thì ghi vào mục **"Thay đổi so với kế hoạch"** kèm lý do; retro dùng mục này để agent học.
4. Xong hết thì chạy `/code-analyst retro <slug>`.

## 5. Dùng translate-vi

Dịch truyện ngắn, tiểu thuyết từ tiếng Anh sang tiếng Việt. Thiết kế: [agents/translate-vi.md](agents/translate-vi.md).

### Cài và gọi

```bash
scripts/install.sh translate-vi   # kèm translation-reviewer, self-improvement
```

```
/translate-vi <file.md|.txt|.docx>   # bắt đầu
/translate-vi continue <slug>        # làm tiếp, kể cả ở conversation mới
/translate-vi check <slug>           # chỉ kiểm, không sửa
```

Muốn nhanh, bỏ bước biên tập độc lập: thêm "dịch nhanh" hoặc "không cần review" vào yêu cầu.

### Các bước

1. **Chuẩn bị:** chuyển `.docx` sang text, tách truyện thành các đoạn khoảng 2.500 chữ (không cắt ngang chương), đọc toàn bộ truyện.
2. **Sổ tay dịch và câu hỏi ⏸:** agent viết `01-bible.md` (nhân vật, **bảng xưng hô theo từng cặp người nói → người nghe**, người kể gọi mỗi nhân vật là gì, thuật ngữ, cách xử lý thành ngữ, chơi chữ) và `00-brief.md` (tối đa 5 câu hỏi: dịch cho ai, giữ hay Việt hoá tên…). **Dừng chờ bạn trả lời và duyệt bảng xưng hô**: đây là lựa chọn khó sửa nhất về sau.
3. **Dịch** lần lượt từng đoạn. Mỗi khối (đoạn văn, câu thoại) trong bản gốc tương ứng đúng một khối trong bản dịch. Chỗ chưa chắc được đánh dấu `[[? câu hỏi]]` rồi dịch tiếp. Mỗi đoạn dịch xong được kiểm bằng script.
4. **Biên tập:** subagent `translation-reviewer` đọc bản tiếng Việt riêng trước (có tự nhiên không), rồi so với bản gốc từng khối (sai nghĩa, sót, xưng hô, tên, thuật ngữ). Agent sửa, tối đa 2 vòng.
5. **Ghép** thành `translation.vi.md`, báo các câu `[[? ]]` còn mở.

### Kết quả nằm ở đâu

```
translations/<slug>/            # trong thư mục bạn đang mở Claude
├── 00-brief.md                 # câu hỏi, bạn trả lời ngay dưới từng câu
├── 01-bible.md                 # sổ tay dịch
├── segments/001.en.md          # bản gốc từng đoạn (không sửa)
├── segments/001.vi.md          # bản dịch từng đoạn
├── reviews/001.md              # nhận xét của người biên tập
└── translation.vi.md           # bản dịch hoàn chỉnh
```

### Sửa bản dịch

- Chỉ chỗ sai theo dạng `003#12: …` (đoạn 003, khối 12). Xem cặp gốc–dịch bằng `python3 <config>/skills/translate-vi/scripts/tv.py show --dir translations/<slug> 003#12`.
- Sửa một quy tắc (một cách xưng hô, một thuật ngữ) thì agent sửa sổ tay trước, rồi sửa mọi chỗ bị ảnh hưởng trong toàn bộ bản dịch.
- Mỗi lần bạn sửa là một learning (`pronoun.*`, `term.*`, `style.*`…), dùng để cải tiến skill qua `/self-improvement review translate-vi`.

### Sách dài

- Dịch theo thứ tự. Sổ tay có mục "Tóm tắt đã dịch" để đoạn sau không phải đọc lại toàn bộ đoạn trước.
- Khoảng 5 đoạn một lần, nên mở conversation mới và chạy `/translate-vi continue <slug>`: mọi thứ cần thiết đã nằm trong file, và conversation ngắn thì đỡ tốn token.
- Dịch song song bằng nhiều subagent chỉ khi bạn yêu cầu và sổ tay đã duyệt; nhanh hơn nhưng dễ lệch giọng hơn.

## 6. Self-improvement

### Agent ghi lại gì

Trong lúc làm, agent ghi một **learning** (mỗi learning một file Markdown nhỏ) khi:
- bị bạn sửa, kể cả khi bạn sửa cách hiểu task, một giả định hay dàn ý kế hoạch;
- câu hỏi bị bạn hỏi lại;
- script kiểm trích dẫn báo sai;
- reviewer bắt lỗi;
- retro phát hiện bỏ sót.

Agent chỉ báo một dòng ("đã ghi learning …"), không làm gián đoạn task. Muốn chủ động bảo nó ghi thì nói: "ghi learning: lần này bỏ sót …".

| Loại learning | Lưu ở | Ví dụ |
|---|---|---|
| Về **cách làm của agent** | `my-agent/.learnings/<agent>/` | "Hay sót chỗ gọi qua event, cần grep tên event" |
| Về **một repo cụ thể** | `<repo>/.analysis/.learnings/<agent>/` | "Repo này kiểm quyền ở middleware" |

Learning về cách làm luôn được ghi về repo `my-agent`, **dù đang làm ở repo nào**. `code-planner` ghi chung vào `.learnings/code-analyst/`.

### Agent không tự sửa mình

Trong lúc làm task, agent chỉ ghi learning, **không sửa skill**. Việc cải tiến làm riêng và cần bạn duyệt.

### Cải tiến định kỳ

Ví dụ mỗi tuần, mở Claude Code trong repo `my-agent` rồi gõ:

```
/self-improvement review code-analyst
```

Agent sẽ:
1. Gom learning theo loại lỗi, đánh dấu loại lặp nhiều (≥ 3 lần, ở ≥ 2 task, trong 30 ngày) hoặc nghiêm trọng.
2. Đề xuất sửa **nhỏ nhất** vào skill: một dòng checklist, một luật, một ví dụ.
3. Tạo branch và đưa diff cho bạn duyệt. **Bạn quyết định merge hay không.**
4. Đánh dấu learning đã xử lý và chuyển vào `archive/`.

Xem nhanh tình hình bằng tay:

```bash
cd ~/Documents/personal/my-agent
python3 .claude/skills/self-improvement/scripts/learnings.py stats --agent code-analyst
python3 .claude/skills/self-improvement/scripts/learnings.py list  --agent code-analyst --status pending
```

Dung lượng rất nhỏ: mỗi learning khoảng 0,5–2 KB, một năm thường dưới vài MB.

## 7. Theo dõi cách đọc file (hook read-watch)

`read-watch` là một hook của Claude Code. Nó **chỉ theo dõi và báo cho bạn**, không chặn, không sửa lệnh và không thêm gì vào context của agent. Sửa hay tối ưu thế nào là do bạn quyết định.

### Nó làm gì

1. **Ghi lại:** mỗi lần một agent (conversation chính hoặc subagent) đọc nguyên một file từ 2k ký tự trở lên, bằng `Read` không có `offset/limit` hoặc `cat <file>` in ra màn hình, hook ghi một dòng gồm: agent nào (`agent_id`), file nào, số dòng, số ký tự, vân tay (thời điểm sửa và kích thước file). Không ghi nội dung file, không ghi nội dung lệnh. Khi conversation compact, hook ghi thêm một dấu mốc.
2. **Kiểm tra:** cuối mỗi lượt trả lời của conversation chính, hook đối chiếu các lần đọc trong session với 4 quy tắc:

| Quy tắc | Khi nào báo | Gợi ý |
|---|---|---|
| `fanout` | Từ 3 agent trở lên cùng đọc nguyên một file từ 10k ký tự | Mỗi agent chỉ cần một phần? Đưa phần đó vào prompt, hoặc tách file |
| `reread` | Một agent đọc lại nguyên một file không đổi, không có compact xen giữa | Lần đọc sau gần như chắc chắn thừa |
| `big` | Một lần đọc từ 40k ký tự | File có nên tách, hoặc đọc theo đoạn không |
| `heavy` | Một agent đọc tổng cộng từ 150k ký tự | Agent đang lan man hoặc thiếu chỉ dẫn |

3. **Báo:** có phát hiện mới thì bạn thấy vài dòng `read-watch: ...` dưới câu trả lời. Agent không thấy những dòng này. Mỗi phát hiện chỉ báo một lần trong một session.

Xem tổng hợp nhiều ngày:

```bash
python3 scripts/read_watch_report.py            # 7 ngày gần nhất, cả hai tài khoản
python3 scripts/read_watch_report.py --days 30
python3 scripts/read_watch_report.py --session <session_id>
```

### Dữ liệu nằm ở đâu

```
<config>/read-watch/
  sessions/<session_id>.jsonl   # các lần đọc của một conversation
  notified/<session_id>.json    # phát hiện đã báo
```

File cũ hơn 30 ngày tự bị xoá (kiểm tra tối đa một lần mỗi ngày). Một session ghi tối đa 512KB rồi dừng.

### Cài

Hook chưa nằm trong `scripts/install.sh`; cài tay trong `<config>/settings.json` của từng tài khoản, ghi rõ đường dẫn lưu dữ liệu của tài khoản đó:

```json
"hooks": {
  "PreToolUse": [{"matcher": "Read|Bash", "hooks": [{"type": "command",
    "command": "READ_WATCH_DIR=\"$HOME/.claude-personal/read-watch\" python3 \"$HOME/.claude-personal/hooks/read-watch.py\""}]}],
  "PreCompact": [{"hooks": [{"type": "command", "command": "<giống trên>"}]}],
  "Stop":       [{"hooks": [{"type": "command", "command": "<giống trên>"}]}]
}
```

`<config>/hooks/read-watch.py` là symlink tới `.claude/hooks/read-watch.py` trong repo. Ngưỡng chỉnh bằng biến môi trường ghi trước `python3` (xem đầu file hook). Thêm `READ_WATCH_NOTIFY=macos` để hiện cả thông báo của macOS. Test: `python3 scripts/test_read_watch.py`.

## 8. Riêng tư và an toàn

- **Repo `my-agent` trên GitHub nên để private**, vì `.learnings/` có thể chứa mô tả về các repo bạn làm.
- Skill dặn agent **không chép code nguyên văn, secret hay tên hệ thống nội bộ của công ty** vào learning của `my-agent`. Script tự che các chuỗi trông giống token hay key, nhưng nên thỉnh thoảng xem lại `.learnings/` trước khi commit.
- Code cụ thể của repo công ty chỉ nằm trong `.analysis/` của chính repo đó. Hãy gitignore nó.
- `code-recon` chỉ được ghi file vào `.analysis/<slug>/` (với thẻ luồng, chỉ được để script sửa số dòng). `analysis-reviewer` và `plan-reviewer` không được sửa file nào.
- Máy mới: clone `my-agent` rồi chạy `scripts/install.sh` (tất cả) hoặc `scripts/install.sh <tên>` (cài riêng) là đủ. Thiếu `.learnings/` thì agent vẫn chạy bình thường; nó chỉ cần cho việc cải tiến.

## 9. Xử lý sự cố

| Hiện tượng | Cách xử lý |
|---|---|
| Gõ `/code-analyst` không thấy | Mở session **mới**. Kiểm `! echo $CLAUDE_CONFIG_DIR` đúng thư mục đã cài chưa, rồi `ls -la <config>/skills`. |
| `scripts/install.sh` báo `SKIP` | Đã có file hoặc thư mục trùng tên không phải của my-agent. Xem nó là gì rồi tự quyết đổi tên hay xoá; script không bao giờ tự ghi đè. |
| Link gãy sau khi di chuyển repo | Chạy lại `scripts/install.sh` từ vị trí mới. |
| Agent đi thẳng tới giải pháp, không hỏi gì | Đây là bình thường khi code đã trả lời đủ. Xem mục "Giả định" trong báo cáo; giả định nào lẽ ra phải hỏi thì bảo nó ghi learning `clarify.should-have-asked`. |
| Câu hỏi khó hiểu | Hỏi lại ngay. Agent viết lại câu đó và ghi learning `clarify.missing-context`. |
| Báo cáo nói sai về code | Chỉ ra chỗ sai. Agent sửa và ghi learning `evidence.*`. Nếu chỗ sai có trích dẫn hợp lệ thì đó là lỗi suy luận mà reviewer lẽ ra phải bắt, nên báo luôn để ghi learning. |
| `code-planner` từ chối lập kế hoạch | Báo cáo chưa `status: reviewed` (báo cáo `checked` thì cần bạn đồng ý trước), còn câu hỏi chưa chốt, hoặc chưa chọn phương án. Chạy `/code-analyst continue <slug>`. |
| Agent đọc lại luồng đã phân tích trước đó | Xem `.analysis/kb/INDEX.md` có luồng đó không, và từ khoá có khớp cách bạn mô tả task không. Thẻ có thể đã `stale` vì code đổi; chạy `kb_check.py` để xem. |
| Thẻ luồng nói sai về code | Bảo agent sửa thẻ và ghi learning `locate.stale-kb`. Thẻ hỏng nặng thì xoá file thẻ và dòng của nó trong `INDEX.md`; lần sau agent dò lại. |
| Muốn kiểm trích dẫn bằng tay | `python3 <config>/skills/grounding-check/scripts/verify_citations.py --root <repo> <repo>/.analysis/<slug>/04-report.md`. Thêm `--fix` để script tự sửa số dòng bị lệch và tên file thiếu đường dẫn (đừng dùng `--fix` cho `03-questions.md`, file có câu trả lời của bạn). |

## 10. Cấu trúc repo

```
my-agent/
├── README.md                 # giới thiệu ngắn
├── AGENTS.md / CLAUDE.md     # quy ước cho AI khi làm việc trong repo này
├── PROTOTYPE.md              # tầm nhìn tổng và lộ trình các agent
├── docs/                     # tài liệu, mục lục ở docs/README.md
├── .claude/
│   ├── skills/               # skill: code-analyst, code-planner, code-recon, clarify-questions,
│   │                         #        grounding-check, self-improvement, translate-vi
│   └── agents/               # subagent: code-recon, analysis-reviewer, plan-reviewer,
│                             #           translation-reviewer
├── .learnings/               # learning về cách làm của agent (tự tạo khi có learning đầu tiên)
├── external/                 # repo của người khác clone về để đọc, thử (git bỏ qua)
│   └── hooks/                # hook: read-watch (theo dõi cách đọc file)
└── scripts/
    ├── install.sh            # cài / gỡ, tất cả hoặc từng mục
    ├── deps.txt              # mục nào cần mục nào
    └── read_watch_report.py  # báo cáo của read-watch
```
