# Hướng dẫn cài đặt và sử dụng my-agent

> **Mục đích:** cài thế nào, gọi thế nào, kết quả nằm đâu, làm gì khi có trục trặc. · **Cập nhật:** 2026-12-01 · **Liên quan:** [thiết kế code-analyst](agents/code-analyst.md), [thiết kế code-planner](agents/code-planner.md), [luồng hoạt động](agents/code-analyst-flow.md)

## 1. Repo này là gì

`my-agent` chứa các **skill** và **subagent** cá nhân cho Claude Code. Tất cả là file Markdown, cộng hai script Python nhỏ.

- **Skill:** một thư mục có `SKILL.md`, mô tả *cách làm* một việc. Claude nạp skill vào conversation khi bạn gọi `/tên-skill`, hoặc khi việc đang làm khớp với mô tả của skill.
- **Subagent:** một file `.md` mô tả một agent làm việc riêng: context riêng, chỉ được dùng một số tool, làm xong thì trả về bản tóm tắt.

Hướng dẫn của skill và subagent viết bằng tiếng Anh để tốn ít token và được làm theo ổn định hơn. Mọi thứ bạn đọc (câu hỏi, báo cáo, kế hoạch, tin nhắn) vẫn bằng tiếng Việt.

| Tên | Loại | Làm gì |
|---|---|---|
| `code-analyst` | skill, **lệnh chính** | Phân tích code cho một task: đọc có bằng chứng, hỏi lại, viết báo cáo thực trạng và giải pháp |
| `code-planner` | skill, **lệnh chính** | Từ báo cáo của `code-analyst`, lập kế hoạch triển khai theo pha |
| `code-recon` | skill + subagent | Dò code liên quan, ghi sổ bằng chứng `file:dòng` |
| `clarify-questions` | skill | Luật viết câu hỏi đúng câu cần hỏi và tự đủ nghĩa |
| `question-reader` | subagent | Đóng vai người chưa đọc code, kiểm câu hỏi có hiểu được không |
| `analysis-reviewer` | subagent | Review độc lập báo cáo trước khi đưa cho bạn |
| `plan-reviewer` | subagent | Review độc lập kế hoạch triển khai |
| `grounding-check` | skill + script | Kiểm mọi trích dẫn `file:dòng` có thật không |
| `self-improvement` | skill + script | Ghi learning, gom lại để cải tiến agent |

Bình thường bạn chỉ gọi **`/code-analyst`** và **`/code-planner`**. Các phần còn lại được gọi tự động.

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

- Có thể ghi một hoặc nhiều tên skill, subagent. Script **tự cài kèm mọi thứ chúng cần**, theo khai báo trong `scripts/deps.txt`. Ví dụ `code-analyst` kéo theo 5 skill (có `code-planner`) và 4 subagent. `code-analyst` và `code-planner` luôn được cài cùng nhau, ghi tên nào cũng được.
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
/code-analyst <mô tả task>              # task mới, phân tích đầy đủ
/code-analyst lite <mô tả task>         # task mới, tiết kiệm token
/code-analyst full <slug>               # nâng cấp bản lite thành đầy đủ
/code-analyst continue <slug>           # làm tiếp task đang dở (kể cả ở conversation khác)
/code-analyst retro <slug> [base..head] # sau khi task đã code xong, để agent tự học
```

Mô tả task **có thể mơ hồ**. Có link ticket hay mô tả của PM thì dán vào luôn. Gọi bằng lời thường ("phân tích code cho task …") cũng được.

### Các bước

```
P0 Intake    viết lại task theo cách hiểu, liệt kê điểm mơ hồ,
             đặt 3–8 câu hỏi nghiên cứu (chỉ hỏi code đang chạy thế nào)
P1 Recon     subagent dò code, trả lời câu hỏi nghiên cứu, ghi sổ bằng chứng
P2 Clarify   "Cách hiểu task" + câu hỏi cho bạn              ← ⏸ DỪNG CHỜ BẠN
P3 Design    báo cáo: thực trạng, 2–3 phương án, giải pháp chi tiết
P4 Verify    script kiểm trích dẫn + reviewer độc lập
Kết quả      tóm tắt trong conversation + đường dẫn tới báo cáo
```

Task nhỏ đã rõ chỗ sửa (1–2 file) thì agent chạy **chế độ nhanh**: không dùng subagent recon, chỉ một phương án, nhưng vẫn bắt buộc có bằng chứng và vẫn kiểm trích dẫn.

### Chế độ lite: tiết kiệm token

Agent **hỏi bạn trước để biết cần đọc ở đâu, rồi chỉ đọc trong giới hạn**. Đổi lại, bạn phải trả lời nhiều hơn, và agent dễ bỏ sót hơn. Agent không tự chọn lite. Bạn gọi bằng `/code-analyst lite <task>`, hoặc nói "tiết kiệm token"; nói giữa chừng thì lite áp dụng cho các pha còn lại.

| | Đầy đủ | Lite |
|---|---|---|
| Hỏi trước khi đọc code | Không | Tối đa 5 câu ngữ cảnh, ghi trong `01-intake.md`; bỏ qua nếu bạn đã cho đủ thông tin |
| Recon | 9 bước, không giới hạn số file | Tối đa 8 file và khoảng 25 lần gọi tool; nếu dùng subagent thì chạy Sonnet. Được dò thêm 1 lần: tối đa 3 file, 8 lần gọi tool |
| Câu hỏi nhóm A | Khoảng 5 câu | Tối đa 8 câu, có thể hỏi cả cách hệ thống đang chạy |
| Kiểm câu hỏi (`question-reader`) | Có | Không |
| Phương án | 2–3 | 1 |
| Script kiểm trích dẫn, tìm chỗ dùng chung | Có | **Có** |
| Reviewer độc lập | Có | Không; agent chỉ tự kiểm nhanh |
| Trạng thái khi xong | `reviewed` | `checked` (chưa có reviewer), kèm mục **"Giới hạn của lần phân tích"** |

Giới hạn số file và số lần gọi tool là **quy tắc trong hướng dẫn, không bị khoá bằng code**, nên agent có thể vượt một chút.

**Nên dùng** khi bạn biết khá rõ code nằm ở đâu, và sai thì dễ sửa. **Không nên dùng** cho thanh toán, phân quyền, xoá hoặc migrate dữ liệu, API công khai, hay vùng code bạn không biết gì. Agent sẽ cảnh báo khi gặp các loại task rủi ro này, nhưng bạn là người quyết định.

Để tiết kiệm nhất, hãy ghi sẵn lý do, vị trí code và phạm vi:

```
/code-analyst lite Thêm lọc theo kho ở màn đơn hàng.
Lý do: nhân viên kho tìm đơn của kho mình.
Code: src/orders/. Làm giống bộ lọc trạng thái.
Không làm: báo cáo tồn kho.
```

Không biết câu nào thì trả lời "không biết". Thông tin bạn đưa chỉ là gợi ý chỗ cần đọc; agent phải mở code để xác nhận, hoặc ghi rõ là giả định.

Có báo cáo lite rồi mà cần chắc hơn:
- **Chỉ thêm reviewer:** nhắn "chạy reviewer cho báo cáo này". Nếu đạt thì báo cáo thành `reviewed`, nhưng phần chưa đọc vẫn có thể còn rủi ro.
- **Nâng cấp thành đầy đủ:** `/code-analyst full <slug>`. Agent dùng lại bằng chứng và câu trả lời cũ, rồi đọc thêm phần còn thiếu. Nếu đã có `05-plan.md` thì phải lập lại kế hoạch.
- **Lập kế hoạch luôn:** `code-planner` sẽ cho xem phần chưa kiểm tra và hỏi bạn trước.

### Trả lời câu hỏi

File câu hỏi `03-questions.md` gồm:

- **Cách hiểu task:** task muốn gì, cho ai, vì sao, kèm những gì agent thấy trong code làm đổi cách hiểu. **Đọc kỹ mục này**: hiểu sai ở đây thì mọi thứ sau đều lệch.
- **A. Cần trả lời:** agent không thiết kế tiếp khi chưa có câu trả lời. Mỗi câu có: vì sao quan trọng, **đề xuất** (đặt lên đầu), hiện trạng, đoạn code liên quan, bảng lựa chọn A/B/C kèm hệ quả. Nếu bạn chưa nói vì sao cần task này, câu **A0** hỏi lý do (câu hỏi mở, không có lựa chọn).
- **B. Giả định:** agent sẽ làm theo nếu bạn không phản đối.
- **C. Nên tự tìm hiểu:** những điều *bạn* nên đọc hoặc hỏi người khác trước khi giao việc, thường là phần agent không thấy được (service khác, quy định nghiệp vụ).
- **Bảng quét điểm mơ hồ:** 9 nhóm (phạm vi, luồng, dữ liệu, tương thích, nghiệp vụ, tích hợp ngoài, edge case, phi chức năng, thuật ngữ) và cách mỗi nhóm được xử lý.

**Trả lời ngay trong file (nên dùng).** "Cách hiểu task" và mỗi câu A, B, C đều có ô riêng ngay bên dưới:

```markdown
**Trả lời:** B, nhưng chỉ áp cho đơn mới

**Đã chốt:**
```

1. Viết sau **Trả lời:**. Ghi `ok` (theo đề xuất), chữ cái của lựa chọn, hoặc viết tự do; nhiều dòng cũng được. Không cần điền **Đã chốt:**.
2. **Lưu file**, rồi nhắn "xong" hoặc chạy `/code-analyst continue <slug>`. Agent không tự biết khi file thay đổi.

| Phần | Để trống nghĩa là |
|---|---|
| Nhóm A, gồm cả A0 | **Chưa trả lời**: agent nhắc lại và chờ |
| Cách hiểu task, nhóm B | Đồng ý |
| Nhóm C | Không có thông tin thêm |

Agent không sửa hay xoá phần bạn viết. Trong lúc agent đang cập nhật file thì đừng sửa file, để tránh ghi đè lẫn nhau.

**Hoặc trả lời trong chat.** Agent chép nguyên văn vào đúng ô:

```
ok hết                      # nhận đề xuất ở các câu A còn trống, trừ A0
A1 ok, A2: B
A3: C, nhưng chỉ áp cho đơn mới
B1 sai, mobile cũng phải làm
```

Agent ghi cách hiểu của nó vào dòng **Đã chốt:** ngay dưới từng câu trả lời. Đọc lại các dòng này: nếu nó hiểu sai thì sửa ngay, trước khi nó thiết kế. Câu hỏi khó hiểu thì cứ hỏi lại ("X là gì?") trong chat hoặc ngay trong ô trả lời: agent viết lại câu đó, thêm dòng "Trả lời lại:" để bạn trả lời, và ghi một learning để lần sau viết rõ hơn.

### Kết quả nằm ở đâu

Trong **repo đang phân tích**, không phải trong `my-agent`:

```
<repo>/.analysis/
├── REPO_MAP.md              # bộ nhớ dài hạn về repo này (có dần sau các lần retro)
├── .learnings/              # learning về riêng repo này
└── <slug>/                  # mỗi task một thư mục, ví dụ shop-123-coupon
    ├── 01-intake.md         # cách hiểu task, câu hỏi nghiên cứu, điểm neo
    ├── 02-evidence.md       # sổ bằng chứng: trả lời câu hỏi nghiên cứu, E1, E2… kèm file:dòng
    ├── 03-questions.md      # cách hiểu task, câu hỏi kèm ô trả lời, bảng quét
    ├── 04-report.md         # thực trạng, các phương án, giải pháp, rủi ro, test
    └── 05-plan.md           # kế hoạch triển khai (nếu chạy code-planner)
```

Lần đầu dùng ở một repo, agent hỏi có thêm `.analysis/` vào `.gitignore` không. **Ở repo công ty nên đồng ý**, vì các file này chứa trích đoạn code.

### Dùng với nhiều conversation

Mỗi task một thư mục `<slug>`, nên nhiều conversation chạy song song không đè lên nhau. Vì kết quả là file:
- **Mở conversation mới vẫn làm tiếp được:** `/code-analyst continue <slug>`.
- **Đổi phương án:** bảo "chọn phương án sạch nhất", agent viết lại phần giải pháp.
- **Giao cho conversation khác làm:** task nhỏ thì "đọc `.analysis/<slug>/04-report.md` rồi làm theo phương án đề xuất"; task lớn thì lập kế hoạch trước (mục 4).
- **Dừng giữa chừng được:** hôm sau trả lời câu hỏi cũng không sao.

### Retro sau khi task đã code xong

```
/code-analyst retro shop-123-coupon main..feature/coupon
```

Hoặc đưa số PR. Agent so báo cáo (và kế hoạch, nếu có) với **code thật đã sửa**: file nào bị sửa mà nó không tìm ra, giả định nào sai, câu nào lẽ ra phải hỏi, pha nào bị làm khác. Rồi nó ghi learning và đề xuất cập nhật `REPO_MAP.md`. **Đây là nguồn quan trọng nhất để agent tốt dần lên**, nên chạy sau mỗi task đáng kể.

## 4. Dùng code-planner

### Khi nào dùng

Sau khi `code-analyst` xong (báo cáo đã qua review, nhóm A đã trả lời), với task **khá lớn trở lên**: nhiều file, nhiều PR, có đổi DB hoặc API. Task nhỏ thì đưa thẳng báo cáo cho Claude làm.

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

## 5. Self-improvement

### Agent ghi lại gì

Trong lúc làm, agent ghi một **learning** (mỗi learning một file Markdown nhỏ) khi:
- bị bạn sửa, kể cả khi bạn sửa mục "Cách hiểu task" hay dàn ý kế hoạch;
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

## 6. Riêng tư và an toàn

- **Repo `my-agent` trên GitHub nên để private**, vì `.learnings/` có thể chứa mô tả về các repo bạn làm.
- Skill dặn agent **không chép code nguyên văn, secret hay tên hệ thống nội bộ của công ty** vào learning của `my-agent`. Script tự che các chuỗi trông giống token hay key, nhưng nên thỉnh thoảng xem lại `.learnings/` trước khi commit.
- Code cụ thể của repo công ty chỉ nằm trong `.analysis/` của chính repo đó. Hãy gitignore nó.
- `code-recon` chỉ được ghi file vào `.analysis/`. `analysis-reviewer` và `plan-reviewer` không được sửa file nào. `question-reader` không được giao repo.
- Máy mới: clone `my-agent` rồi chạy `scripts/install.sh` (tất cả) hoặc `scripts/install.sh <tên>` (cài riêng) là đủ. Thiếu `.learnings/` thì agent vẫn chạy bình thường; nó chỉ cần cho việc cải tiến.

## 7. Xử lý sự cố

| Hiện tượng | Cách xử lý |
|---|---|
| Gõ `/code-analyst` không thấy | Mở session **mới**. Kiểm `! echo $CLAUDE_CONFIG_DIR` đúng thư mục đã cài chưa, rồi `ls -la <config>/skills`. |
| `scripts/install.sh` báo `SKIP` | Đã có file hoặc thư mục trùng tên không phải của my-agent. Xem nó là gì rồi tự quyết đổi tên hay xoá; script không bao giờ tự ghi đè. |
| Link gãy sau khi di chuyển repo | Chạy lại `scripts/install.sh` từ vị trí mới. |
| Agent đi thẳng tới giải pháp, không hỏi gì | Có thể nó coi task là rõ. Muốn chắc thì nói "dừng lại, hỏi tôi trước khi thiết kế"; nếu đúng là lẽ ra phải hỏi thì bảo nó ghi learning `clarify.should-have-asked`. |
| Câu hỏi khó hiểu | Hỏi lại ngay. Agent viết lại câu đó và ghi learning `clarify.missing-context`. |
| Báo cáo nói sai về code | Chỉ ra chỗ sai. Agent sửa và ghi learning `evidence.*`. Nếu chỗ sai có trích dẫn hợp lệ thì đó là lỗi suy luận mà reviewer lẽ ra phải bắt, nên báo luôn để ghi learning. |
| `code-planner` từ chối lập kế hoạch | Báo cáo chưa `status: reviewed` (báo cáo lite `checked` thì cần bạn đồng ý trước), nhóm A chưa chốt, hoặc chưa chọn phương án. Chạy `/code-analyst continue <slug>`. |
| Muốn kiểm trích dẫn bằng tay | `python3 <config>/skills/grounding-check/scripts/verify_citations.py --root <repo> <repo>/.analysis/<slug>/*.md` |

## 8. Cấu trúc repo

```
my-agent/
├── README.md                 # giới thiệu ngắn
├── AGENTS.md / CLAUDE.md     # quy ước cho AI khi làm việc trong repo này
├── PROTOTYPE.md              # tầm nhìn tổng và lộ trình các agent
├── docs/                     # tài liệu, mục lục ở docs/README.md
├── .claude/
│   ├── skills/               # skill: code-analyst, code-planner, code-recon, clarify-questions,
│   │                         #        grounding-check, self-improvement
│   └── agents/               # subagent: code-recon, question-reader, analysis-reviewer, plan-reviewer
├── .learnings/               # learning về cách làm của agent (tự tạo khi có learning đầu tiên)
└── scripts/
    ├── install.sh            # cài / gỡ, tất cả hoặc từng mục
    └── deps.txt              # mục nào cần mục nào
```
