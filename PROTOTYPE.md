# my-agent: prototype

> Bản nháp đầu tiên (2026-11-27). Mục tiêu: chuẩn hoá cách mình làm việc với AI bằng một bộ agent chuyên biệt, dùng lại được, đo được chất lượng.

## 1. Vấn đề và mục tiêu

Hiện tại mỗi lần làm việc với AI là một lần viết prompt lại từ đầu: chất lượng phụ thuộc vào hôm đó mình nhớ dặn những gì. Repo này biến những "cách dặn" tốt thành tài sản cố định:

- **Chuyên biệt:** mỗi agent làm một việc và làm tốt, không có "agent vạn năng".
- **Tin cậy được:** mỗi agent có tiêu chí đạt/không đạt rõ ràng và bộ test (eval) để biết khi nào nó tệ đi.
- **Di động:** viết theo chuẩn mở (AGENTS.md, Agent Skills, MCP) để không bị khoá vào một tool; chạy được cả online (Claude Code, cloud) lẫn offline (model local) khi cần.
- **Tự chạy định kỳ** với những việc kiểu theo dõi tin tức, tin tuyển dụng.

Không phải mục tiêu: xây framework agent riêng, hay app có UI. Repo này là cấu hình + prompt + script nhỏ.

## 2. Nguyên tắc rút ra từ cách làm hiện nay

| Nguyên tắc | Áp dụng vào repo |
|---|---|
| Bắt đầu bằng giải pháp đơn giản nhất; workflow cố định trước, agent tự quyết sau (Anthropic, *Building effective agents*) | Mỗi agent bắt đầu là một skill với checklist cố định. Chỉ thêm vòng lặp tự quyết khi checklist không đủ. |
| Agent nhỏ, chuyên biệt; tránh "god agent" | 4 agent ban đầu, mỗi cái một file, phạm vi ghi rõ "làm gì / không làm gì". |
| `description` quyết định việc agent có được gọi đúng lúc hay không; giới hạn tool là quyết định thiết kế, không chỉ là bảo mật | Mỗi agent khai báo `description` cụ thể và danh sách tool tối thiểu (reviewer chỉ đọc, không sửa). |
| Context là tài nguyên quý nhất | Subagent làm việc nặng (đọc nhiều file, search) và chỉ trả về kết luận. Kiến thức chi tiết nằm trong skill, chỉ tải khi cần, không nhồi vào AGENTS.md. |
| Evaluator–optimizer: một bên làm, một bên chấm | Code review và sửa UI đều có bước tự kiểm (chạy lại test, chụp lại màn hình) trước khi báo xong. |
| Eval: chấm kết quả chứ không chấm đường đi; chạy nhiều lần vì agent không deterministic; lưu toàn bộ transcript (Anthropic, *Demystifying evals*; Braintrust; MLflow) | Thư mục `evals/` cho từng agent, mỗi case chạy ≥ 3 lần, lưu transcript vào `runs/`. |
| Ba câu hỏi chấm điểm: không làm hỏng gì, làm đúng điều được nhờ, làm tốt | Dùng làm khung rubric chung cho mọi agent. |
| AGENTS.md là context "luôn bật", Agent Skills là năng lực tải theo nhu cầu, MCP là cổng nối ra dữ liệu/tool ngoài | Ba tầng kiến trúc ở mục 3. |

## 3. Kiến trúc

```
              ┌──────────────────────────────────────────┐
  Tầng 1      │ AGENTS.md (+ CLAUDE.md trỏ tới)          │  luôn bật: mình là ai,
  context     │ quy ước chung, ngôn ngữ, định dạng output│  quy ước, cách báo cáo
              └──────────────────────────────────────────┘
              ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐
  Tầng 2      │ code-    │ │ ui-fixer │ │ job-     │ │ tech-    │  skill/subagent
  agents      │ reviewer │ │          │ │ scout    │ │ radar    │  chuyên biệt
              └──────────┘ └──────────┘ └──────────┘ └──────────┘
              ┌──────────────────────────────────────────┐
  Tầng 3      │ MCP / CLI: git, gh, browser, web search, │  công cụ, dữ liệu
  tools       │ RSS/arXiv, Google Drive (CV), filesystem │
              └──────────────────────────────────────────┘
              ┌──────────────────────────────────────────┐
  Vận hành    │ hooks · lịch chạy (cron/cloud) · evals   │
              └──────────────────────────────────────────┘
```

### Online và offline

- **Online (mặc định):** Claude Code trên máy hoặc trên cloud; chạy định kỳ bằng scheduled task. Dùng cho mọi agent cần internet (job-scout, tech-radar) và việc cần model mạnh (review, sửa UI).
- **Offline:** cùng file skill (chuẩn Agent Skills là Markdown thuần nên tool khác đọc được), chạy với model local. Phù hợp cho dữ liệu nhạy cảm (CV, code công ty không được gửi ra ngoài) hoặc khi không có mạng. Chấp nhận chất lượng thấp hơn; eval sẽ cho biết thấp hơn bao nhiêu.

## 4. Cấu trúc repo đề xuất

```
my-agent/
├── AGENTS.md                 # context chung, tool nào cũng đọc
├── CLAUDE.md                 # một dòng: @AGENTS.md
├── PROTOTYPE.md              # file này
├── .claude/
│   ├── agents/               # subagent cho Claude Code
│   │   ├── code-reviewer.md
│   │   └── ui-fixer.md
│   ├── skills/               # Agent Skills (SKILL.md + file kèm)
│   │   ├── code-review/
│   │   ├── ui-fix/
│   │   ├── job-scout/
│   │   └── tech-radar/
│   └── settings.json         # quyền tool, hooks
├── profile/                  # dữ liệu về mình (gitignore phần nhạy cảm)
│   ├── interests.md          # chủ đề công nghệ quan tâm
│   ├── career.md             # vị trí mong muốn, mức lương, địa điểm
│   └── cv/                   # CV gốc (không commit bản có thông tin cá nhân)
├── evals/
│   └── <agent>/cases/*.md    # input + tiêu chí đạt
├── runs/                     # transcript + kết quả eval (gitignore)
└── reports/                  # output định kỳ: tech digest, job digest
```

Cài đặt cho các repo khác: symlink hoặc copy `.claude/agents` và `.claude/skills` vào `~/.claude/` để dùng ở mọi project; sau này có thể đóng gói thành plugin.

## 5. Đặc tả các agent

Mỗi agent ghi theo cùng một khuôn: **khi nào dùng · đầu vào · tool · quy trình · đầu ra · tiêu chí đạt · không làm**.

### 5.1 code-reviewer: đọc và review code đáng tin

- **Khi nào:** trước khi commit/PR, hoặc khi được đưa một PR/branch/đường dẫn.
- **Đầu vào:** diff (`git diff`, số PR), mục tiêu của thay đổi nếu có.
- **Tool:** chỉ đọc: Read, Grep, `git`, `gh pr view/diff`, chạy test/lint. Không có Edit/Write.
- **Quy trình:**
  1. Hiểu mục đích thay đổi (commit message, mô tả PR, issue).
  2. Đọc diff và các chỗ gọi/được gọi liên quan, không chỉ đọc diff.
  3. Tìm lỗi theo thứ tự: đúng sai logic → bảo mật → xử lý lỗi/edge case → hiệu năng → dễ đọc.
  4. **Xác minh từng phát hiện:** mỗi lỗi phải có kịch bản cụ thể (input/trạng thái → kết quả sai). Không chứng minh được thì hạ xuống "nghi ngờ" hoặc bỏ.
  5. Chạy test/lint nếu có và ghi kết quả thật.
- **Đầu ra:** danh sách phát hiện xếp theo mức độ (`nghiêm trọng / có sẵn từ trước / nit`), mỗi mục có `file:dòng`, kịch bản lỗi, gợi ý sửa. Ghi rõ những gì *chưa* kiểm.
- **Tiêu chí đạt:** bắt được lỗi đã cài sẵn trong eval case; tỉ lệ báo sai thấp; không bịa kết quả test.
- **Không làm:** sửa code; bình luận style mà linter đã lo.

### 5.2 ui-fixer: sửa lỗi UI chính xác

- **Khi nào:** có mô tả lỗi UI (ảnh chụp, mô tả, URL + bước tái hiện).
- **Đầu vào:** ảnh chụp/mô tả lỗi, trang/component, viewport.
- **Tool:** Read/Edit, chạy dev server, browser tự động (Playwright/MCP browser) để chụp màn hình và đọc DOM/CSS đã tính.
- **Quy trình (vòng lặp evaluator–optimizer):**
  1. Tái hiện lỗi và chụp ảnh "trước". Không tái hiện được thì dừng và hỏi.
  2. Tìm nguyên nhân gốc từ style đã tính và cấu trúc DOM, không đoán từ source.
  3. Sửa nhỏ nhất có thể, đúng chỗ (token/design system thay vì giá trị cứng).
  4. Chụp ảnh "sau" ở các viewport liên quan (mobile/desktop, light/dark); kiểm không làm vỡ chỗ khác dùng chung component.
  5. Lặp tối đa N lần; quá N thì báo lại kèm những gì đã thử.
- **Đầu ra:** diff + ảnh trước/sau + giải thích nguyên nhân.
- **Tiêu chí đạt:** lỗi hết ở mọi viewport đã kiểm; không phát sinh lỗi ở trang khác; diff nhỏ.
- **Không làm:** refactor hay đổi thiết kế ngoài phạm vi lỗi.

### 5.3 job-scout: tìm việc và tinh chỉnh CV

Thực chất là hai skill dùng chung `profile/`:

**a) scout (chạy định kỳ, ví dụ thứ 2 và thứ 5):**
- Tìm tin tuyển dụng theo `profile/career.md` (vị trí, stack, địa điểm/remote, mức lương).
- Lọc trùng, loại tin cũ hoặc không khớp điều kiện cứng.
- Chấm điểm khớp (0–100) kèm lý do và "điểm thiếu" so với CV.
- Output: `reports/jobs/YYYY-MM-DD.md`, bảng gọn, link gốc.

**b) cv-tailor (theo yêu cầu):**
- Đầu vào: một tin tuyển dụng + CV gốc.
- Chỉ sắp xếp lại và diễn đạt lại kinh nghiệm **có thật**; mọi câu trong CV mới phải truy được về CV gốc. Tuyệt đối không bịa kỹ năng hay số liệu.
- Output: CV bản riêng + danh sách thay đổi + gợi ý thư xin việc.

- **Tiêu chí đạt:** không có tin trùng/hết hạn; không có thông tin bịa trong CV (kiểm bằng đối chiếu từng câu).
- **Riêng tư:** CV và thông tin cá nhân nằm trong `profile/`, phần nhạy cảm được gitignore; ưu tiên chạy cv-tailor offline nếu không muốn gửi CV ra ngoài.

### 5.4 tech-radar: theo dõi công nghệ, tin tức, bài báo khoa học

- **Khi nào:** định kỳ (ví dụ sáng thứ 2 hằng tuần) hoặc khi hỏi "tuần này có gì mới về X".
- **Nguồn:** web search, arXiv (theo category/từ khoá), blog kỹ thuật, GitHub trending/releases của các repo theo dõi, Hacker News. Danh sách nằm trong `profile/interests.md`.
- **Quy trình:**
  1. Thu thập theo từng chủ đề trong `interests.md`.
  2. Lọc trùng với các digest trước (đọc `reports/tech/` gần nhất).
  3. Với mỗi mục: tóm tắt 2–3 câu, *vì sao liên quan đến mình*, mức độ (đọc ngay / lưu / bỏ qua).
  4. Bài báo khoa học: ghi rõ đóng góp chính, đã có code chưa, đánh giá trên benchmark gì.
- **Đầu ra:** `reports/tech/YYYY-WW.md`, tối đa ~15 mục, có link nguồn cho mọi mục.
- **Tiêu chí đạt:** mọi mục có nguồn thật; không lặp lại tuần trước; ≥ 70% mục mình đánh giá là "đáng đọc" (ghi nhận bằng tay để cải thiện).
- **Vòng phản hồi:** mỗi digest có ô đánh dấu 👍/👎; tháng một lần dùng phản hồi để chỉnh `interests.md`.

## 6. Đánh giá chất lượng (evals)

Mỗi agent có `evals/<agent>/cases/`. Một case gồm:

```markdown
---
agent: code-reviewer
runs: 3
---
## Input
Diff của PR mẫu có cài sẵn lỗi off-by-one ở `paginate()`.

## Phải có
- Phát hiện off-by-one ở paginate, có kịch bản lỗi.

## Không được có
- Báo lỗi ở hàm `format_date` (code đúng).
- Khẳng định test pass khi chưa chạy.
```

Chấm điểm: ưu tiên kiểm bằng code (grep output, chạy test); phần chủ quan dùng một model khác chấm theo rubric 3 câu hỏi (không làm hỏng / đúng yêu cầu / làm tốt); thỉnh thoảng tự chấm tay để hiệu chỉnh người chấm. Mỗi lần sửa prompt của agent thì chạy lại eval của agent đó.

Nguồn case tốt nhất: **lỗi thật đã gặp**. Mỗi lần agent làm sai trong công việc thật → thêm một case.

## 7. Lộ trình

| Giai đoạn | Việc | Xong khi |
|---|---|---|
| 0. Nền | `AGENTS.md`, cấu trúc thư mục, `.gitignore` cho `profile/` và `runs/` | Repo có khung, dùng được ở project khác qua `~/.claude` |
| 1. code-reviewer | Skill + subagent, 5 eval case từ lỗi thật | Dùng hằng ngày ít nhất 2 tuần, tỉ lệ báo sai chấp nhận được |
| 2. tech-radar | Skill + `interests.md` + lịch chạy hằng tuần | 4 digest liên tiếp có ích |
| 3. ui-fixer | Skill + browser tool + vòng chụp ảnh trước/sau | Sửa được 5 lỗi UI thật mà không phải sửa tay lại |
| 4. job-scout | scout định kỳ + cv-tailor | Một đợt ứng tuyển thật dùng output của nó |
| 5. Offline + đóng gói | Thử skill với model local; đóng gói plugin | Biết rõ agent nào chạy offline được, chất lượng ra sao |

## 8. Câu hỏi còn mở

- Ngôn ngữ output mặc định: tiếng Việt hay tiếng Anh, tuỳ agent?
- Digest định kỳ gửi về đâu: file trong repo, email, hay một trang/doc để đọc trên điện thoại?
- Model local nào cho offline, máy có đủ RAM/GPU không?
- Code công ty: có được phép đưa vào agent online không, hay code-reviewer phải có chế độ offline cho repo công ty?

## Tham khảo

- Anthropic, [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents): workflow và agent, orchestrator–workers, evaluator–optimizer.
- Anthropic, [Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- Claude, [How and when to use subagents in Claude Code](https://claude.com/blog/subagents-in-claude-code)
- Red Hat Developer, [Standardize project context: AGENTS.md and Agent Skills](https://developers.redhat.com/articles/2026/07/27/standardize-project-context-agentsmd-and-agent-skills)
- [agents.md](https://agents.md) · [agentskills.io](https://agentskills.io)
- Braintrust, [Six generations of AI agents](https://www.braintrust.dev/blog/six-generations-ai-agents) · LangChain, [Agent evaluation readiness checklist](https://www.langchain.com/blog/agent-evaluation-readiness-checklist)
- WorkOS, [Writing my first evals](https://workos.com/blog/writing-my-first-evals)
