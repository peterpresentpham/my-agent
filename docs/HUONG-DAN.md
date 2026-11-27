# Hướng dẫn cài đặt và sử dụng my-agent

Tài liệu cho người dùng: cài thế nào, gọi thế nào, kết quả nằm đâu, làm gì khi có trục trặc. Muốn biết vì sao agent được thiết kế như vậy thì đọc `docs/agents/code-analyst.md`.

---

## 1. Repo này là gì

`my-agent` chứa các **skill** và **agent** cá nhân cho Claude Code. Tất cả là file Markdown, cộng vài script Python nhỏ.

- **Skill:** một thư mục có `SKILL.md`, mô tả *cách làm* một việc. Claude nạp skill vào conversation khi mày gọi `/tên-skill`, hoặc khi việc đang làm khớp với mô tả của skill.
- **Agent (subagent):** một file `.md` mô tả *một người làm việc riêng*: context riêng, chỉ được dùng một số tool, làm xong thì trả về bản tóm tắt.

Hiện có:

| Tên | Loại | Làm gì |
|---|---|---|
| `code-analyst` | skill (lệnh chính) | Phân tích code cho một task: đọc kỹ, hỏi lại, viết báo cáo và giải pháp |
| `code-recon` | skill + subagent | Dò code liên quan, ghi sổ bằng chứng `file:dòng` |
| `clarify-questions` | skill | Luật viết câu hỏi dễ hiểu, đủ ngữ cảnh |
| `question-reader` | subagent | Đóng vai người chưa đọc code để kiểm câu hỏi có hiểu được không |
| `analysis-reviewer` | subagent | Review độc lập báo cáo trước khi đưa cho mày |
| `grounding-check` | skill + script | Kiểm mọi trích dẫn `file:dòng` có thật không |
| `self-improvement` | skill + script | Ghi lại lỗi và bài học, gom lại để cải tiến agent |

Bình thường mày chỉ cần gọi **`/code-analyst`**. Các phần còn lại nó tự gọi.

---

## 2. Cài đặt

### Yêu cầu
- Claude Code (CLI) đã cài và đăng nhập.
- Python 3.9 trở lên (`python3 --version`).
- Git.

### Cài

```bash
git clone git@github-personal:peterpresentpham/my-agent.git ~/Documents/personal/my-agent
cd ~/Documents/personal/my-agent
scripts/install.sh --dry-run     # xem trước sẽ làm gì
scripts/install.sh               # cài thật
```

Script **không copy** gì cả, chỉ tạo **symlink** (link trỏ về thư mục thật trong repo) vào thư mục config của Claude Code:

```
~/.claude-personal/skills/code-analyst  →  ~/Documents/personal/my-agent/.claude/skills/code-analyst
```

Hệ quả:
- Sửa skill trong repo thì mọi session **mới** nhận bản mới, không cần cài lại.
- Script không bao giờ ghi đè file hay thư mục không phải do nó tạo. Gặp trùng tên thì nó báo `SKIP`.
- Nếu **di chuyển** repo sang chỗ khác thì link bị gãy. Chạy lại `scripts/install.sh` ở vị trí mới.

### Cài vào config nào?

Script cài vào thư mục trong biến `CLAUDE_CONFIG_DIR`. Không có biến này thì cài vào `~/.claude`. Máy hiện tại dùng `~/.claude-personal`.

Có nhiều bộ config (ví dụ một cho cá nhân, một cho công việc) và muốn dùng ở cả hai:

```bash
CLAUDE_CONFIG_DIR=~/.claude scripts/install.sh
```

Xem session đang dùng config nào: trong Claude Code gõ `! echo $CLAUDE_CONFIG_DIR`.

### Kiểm tra sau khi cài

Mở một **session mới** (session cũ không tự nạp skill mới):

```bash
cd <repo bất kỳ>
claude
```

- Gõ `/agents`: phải thấy `code-recon`, `analysis-reviewer`, `question-reader`.
- Gõ `/`: phải thấy `code-analyst` trong danh sách lệnh.

### Gỡ cài đặt

```bash
cd ~/Documents/personal/my-agent
scripts/install.sh --uninstall
```

Lệnh này chỉ xoá các symlink trỏ vào repo này. File trong repo, learning và kết quả phân tích ở các repo khác **không bị xoá**.

Lưu ý: mở Claude Code *ngay trong thư mục `my-agent`* thì vẫn thấy các skill, kể cả sau khi gỡ, vì Claude Code tự nạp thư mục `.claude/` của project đang mở.

---

## 3. Dùng code-analyst

### Khi nào dùng
- Sắp làm một task hay feature và muốn biết **code hiện tại đang thế nào**, **nên sửa ở đâu**, **cần hỏi ai cái gì** trước khi bắt tay vào làm.
- Muốn có một bản **mô tả thực trạng** của một vùng code (task loại `status`).
- Muốn giao task cho AI nhưng sợ AI đọc ẩu và đề xuất sai.

### Ba lệnh

```
/code-analyst <mô tả task>              # bắt đầu task mới
/code-analyst continue <slug>           # làm tiếp task đang dở
/code-analyst retro <slug> [base..head] # sau khi task đã code xong, để agent tự học
```

Mô tả task **có thể mơ hồ**. Có link ticket hay mô tả của PM thì dán vào luôn. Gọi bằng lời thường ("phân tích code cho task ...") cũng được.

### Chuyện gì sẽ xảy ra

```
1. Intake    agent viết lại task theo cách nó hiểu, liệt kê điểm mơ hồ
2. Recon     subagent dò code, ghi sổ bằng chứng (mày không phải làm gì)
3. Câu hỏi   agent hiện câu hỏi trong conversation  ← ⏸ DỪNG CHỜ MÀY
4. Thiết kế  agent viết báo cáo thực trạng + giải pháp
5. Kiểm tra  script kiểm trích dẫn + reviewer độc lập soát báo cáo
6. Kết quả   tóm tắt trong conversation + đường dẫn tới báo cáo đầy đủ
```

Task nhỏ và rõ ràng (đã biết sửa ở 1–2 file) thì agent chạy **chế độ nhanh**: gộp các bước, nhưng vẫn bắt buộc có bằng chứng và vẫn kiểm trích dẫn.

### Trả lời câu hỏi

Câu hỏi chia 3 nhóm:

- **A. Cần trả lời:** agent không thiết kế tiếp khi chưa có câu trả lời. Mỗi câu có hiện trạng, đoạn code liên quan, các lựa chọn kèm hệ quả, và **đề xuất mặc định**.
- **B. Giả định:** agent sẽ làm theo nếu mày không phản đối.
- **C. Nên tự tìm hiểu:** những điều *mày* nên đọc hoặc hỏi người khác trước khi giao việc. Thường là phần agent không thấy được: service khác, quy định nghiệp vụ.

Trả lời ngắn là được:

```
ok A1
A2: chọn phương án 2, nhưng chỉ áp cho đơn mới
B1 sai, mobile cũng phải làm
cứ dùng mặc định hết
```

Agent sẽ diễn đạt lại thành "Đã chốt: ...". **Đọc lại phần này**: nếu nó hiểu sai thì sửa ngay, trước khi nó thiết kế.

Có câu hỏi khó hiểu? Cứ hỏi lại ("X là gì?"). Agent sẽ viết lại câu đó và tự ghi một learning để lần sau viết rõ hơn.

### Kết quả nằm ở đâu

Trong **repo đang phân tích**, không phải trong `my-agent`:

```
<repo>/.analysis/
├── REPO_MAP.md              # bộ nhớ dài hạn về repo này (tạo dần sau các lần retro)
└── <slug>/                  # mỗi task một thư mục, ví dụ shop-123-coupon
    ├── 01-intake.md         # agent hiểu task thế nào
    ├── 02-evidence.md       # sổ bằng chứng: code nào, ở đâu, trích đoạn
    ├── 03-questions.md      # câu hỏi + câu trả lời đã chốt
    └── 04-report.md         # báo cáo cuối: thực trạng, giải pháp, rủi ro, test
```

Lần đầu dùng ở một repo, agent sẽ hỏi có thêm `.analysis/` vào `.gitignore` không. **Ở repo công ty nên đồng ý**, vì các file này chứa trích đoạn code.

### Dùng với nhiều conversation

Mỗi conversation lo một task thì gọi `/code-analyst` trong conversation đó. Các task không đè lên nhau vì mỗi task một thư mục `<slug>`.

Kết quả là file, nên:
- **Mở conversation mới vẫn làm tiếp được:** `/code-analyst continue <slug>`.
- **Giao cho conversation khác implement:** "đọc `.analysis/<slug>/04-report.md` rồi làm theo phương án đề xuất".
- **Dừng giữa chừng được:** trả lời câu hỏi hôm sau cũng không sao.

### Sau khi task đã code xong: retro

```
/code-analyst retro shop-123-coupon main..feature/coupon
```

Hoặc đưa số PR. Agent so báo cáo với **code thật đã sửa**:
- file nào bị sửa mà nó không tìm ra;
- giả định nào sai, câu nào lẽ ra phải hỏi;
- bước nào trong kế hoạch bị làm khác.

Rồi nó ghi learning và đề xuất cập nhật `REPO_MAP.md`. **Đây là nguồn quan trọng nhất để agent tốt dần lên**, nên chạy retro sau mỗi task đáng kể.

---

## 4. Self-improvement: agent tự cải thiện thế nào

### Agent ghi lại gì

Trong lúc làm, mỗi khi gặp các tình huống dưới đây thì agent ghi một **learning**, mỗi learning một file Markdown nhỏ:
- bị mày sửa;
- câu hỏi bị mày hỏi lại;
- script kiểm trích dẫn báo sai;
- reviewer bắt lỗi;
- retro phát hiện bỏ sót.

Agent chỉ báo một dòng ("đã ghi learning ..."), không làm gián đoạn task. Muốn chủ động bảo nó ghi thì nói: "ghi learning: lần này mày bỏ sót ...".

| Loại learning | Lưu ở | Ví dụ |
|---|---|---|
| Về **cách làm của agent** | `my-agent/.learnings/<agent>/` | "Hay sót chỗ gọi qua event, cần grep tên event" |
| Về **một repo cụ thể** | `<repo>/.analysis/.learnings/<agent>/` | "Repo này kiểm quyền ở middleware" |

Learning về cách làm luôn được ghi về repo `my-agent`, **dù đang làm ở repo nào**.

### Agent **không** tự sửa mình

Trong lúc làm task, agent chỉ ghi learning. **Nó không sửa skill.** Việc cải tiến làm riêng, có mày duyệt.

### Cải tiến định kỳ (ví dụ mỗi tuần)

```bash
cd ~/Documents/personal/my-agent
claude
```
```
/self-improvement review code-analyst
```

Agent sẽ:
1. Gom learning theo loại lỗi và đánh dấu loại nào lặp lại nhiều: ≥ 3 lần, ở ≥ 2 task, trong 30 ngày; hoặc lỗi nghiêm trọng.
2. Đề xuất sửa **nhỏ nhất** vào skill: thêm một dòng checklist, một luật, một ví dụ.
3. Tạo branch và đưa diff cho mày duyệt. **Mày quyết định merge hay không.**
4. Đánh dấu các learning đã xử lý và chuyển vào `archive/`.

Xem nhanh tình hình bằng tay:

```bash
cd ~/Documents/personal/my-agent
python3 .claude/skills/self-improvement/scripts/learnings.py stats --agent code-analyst
python3 .claude/skills/self-improvement/scripts/learnings.py list  --agent code-analyst --status pending
```

### Dung lượng

Rất nhỏ. Mỗi learning khoảng 0,5–2 KB, một năm thường dưới vài MB. Learning đã xử lý được chuyển vào `archive/`.

---

## 5. Riêng tư và an toàn

- **Repo `my-agent` trên GitHub nên để private**, vì `.learnings/` có thể chứa mô tả về các repo mày làm.
- Skill dặn agent **không chép code nguyên văn, secret hay tên hệ thống nội bộ của công ty** vào learning của `my-agent`. Script tự che các chuỗi trông giống token hay key, nhưng nên thỉnh thoảng xem lại `.learnings/` trước khi commit.
- Code cụ thể của repo công ty chỉ nằm trong `.analysis/` của chính repo đó. Hãy gitignore nó.
- Subagent `code-recon` chỉ được ghi file vào `.analysis/`. `analysis-reviewer` không được sửa file nào.
- Máy mới: chỉ cần clone `my-agent` và chạy `scripts/install.sh`. Thiếu `.learnings/` thì agent vẫn chạy bình thường; nó chỉ cần cho việc cải tiến.

---

## 6. Gặp trục trặc

| Hiện tượng | Cách xử lý |
|---|---|
| Gõ `/code-analyst` không thấy | Mở session **mới**. Kiểm `! echo $CLAUDE_CONFIG_DIR` có đúng thư mục đã cài không. Kiểm `ls -la <config>/skills`. |
| `scripts/install.sh` báo `SKIP` | Đã có file hoặc thư mục trùng tên không phải của my-agent. Xem nó là gì rồi tự quyết đổi tên hay xoá. Script không bao giờ tự ghi đè. |
| Link gãy sau khi di chuyển repo | Chạy lại `scripts/install.sh` từ vị trí mới. |
| Agent đi thẳng tới giải pháp, không hỏi gì | Có thể nó coi task là rõ ràng. Muốn chắc thì nói "dừng lại, hỏi tao trước khi thiết kế", và ghi learning `clarify.should-have-asked` nếu đúng là lẽ ra phải hỏi. |
| Câu hỏi khó hiểu | Hỏi lại ngay. Agent sẽ viết lại và ghi learning `clarify.missing-context`. |
| Báo cáo nói sai về code | Chỉ ra chỗ sai. Agent sửa và ghi learning `evidence.*`. Nếu chỗ sai có trích dẫn hợp lệ thì đó là lỗi suy luận, reviewer lẽ ra phải bắt được, nên báo luôn để ghi learning. |
| Muốn kiểm trích dẫn bằng tay | `python3 ~/.claude-personal/skills/grounding-check/scripts/verify_citations.py --root <repo> <repo>/.analysis/<slug>/*.md` |

---

## 7. Cấu trúc repo

```
my-agent/
├── README.md                 # giới thiệu ngắn
├── AGENTS.md / CLAUDE.md     # quy ước cho AI khi làm việc trong repo này
├── PROTOTYPE.md              # tầm nhìn tổng và lộ trình các agent
├── docs/
│   ├── HUONG-DAN.md          # file này
│   └── agents/code-analyst.md  # thiết kế chi tiết code-analyst
├── .claude/
│   ├── skills/               # các skill (cách làm)
│   └── agents/               # các subagent (người làm)
├── .learnings/               # learning về cách làm của agent (tự tạo khi có learning đầu tiên)
├── scripts/install.sh        # cài / gỡ
└── vendor/                   # mã tham khảo bên thứ ba (self-improving-agent), không cài
```
