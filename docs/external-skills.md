# Skill và công cụ bên ngoài

> **Mục đích:** skill, agent và công cụ của người khác đã xem: link, chức năng, đánh giá cho repo này, quyết định. Chỉ lưu link, không chép code của bên thứ ba vào repo. · **Cập nhật:** 2026-12-02 · **Liên quan:** [nguồn ý tưởng của code-analyst](agents/code-analyst.md#nguồn-ý-tưởng)

Trạng thái: `đang xem` · `nên cài` · `chỉ tham khảo` · `đã cài` · `bỏ`

---

## pskoett/self-improving-agent
- **Link:** https://github.com/pskoett/self-improving-agent · bản đa nền tảng: https://github.com/pskoett/pskoett-ai-skills
- **Loại:** skill (OpenClaw)
- **Chức năng:** ghi lỗi, lần bị sửa, bài học vào `.learnings/`; promote pattern lặp lại thành quy tắc thường trực.
- **Đánh giá:** đã mượn ý tưởng cho skill `self-improvement` (Pattern-Key, ngưỡng lặp, phải được người dùng duyệt).
- **Trạng thái:** `chỉ tham khảo` (đã đọc ở commit `e958afb`, không giữ bản copy trong repo).

---

## phucnt-bazone-vietnam/ba-zone-user-story-ac-writer
- **Link:** https://github.com/phucnt-bazone-vietnam/ba-zone-user-story-ac-writer
- **Loại:** skill (Agent Skills), Markdown thuần, khoảng 45 KB, tiếng Việt. MIT, **bắt buộc giữ attribution** "Phúc NT / BA Zone" khi phân phối lại. Commit cuối 2026-05-19.
- **Chức năng:** viết User Story + Acceptance Criteria cho BA/PO.
  - 3 mode: viết mới từ mô tả feature / refine US có sẵn / bổ sung AC.
  - Bắt buộc có 4 input (persona, goal, business value, scope); thiếu thì phải hỏi, không được bịa.
  - Tự kiểm theo 6 tiêu chí INVEST; AC theo Given-When-Then, tối thiểu 3 AC (happy path, edge case, negative path).
  - Có danh sách anti-pattern và quy tắc khi nào cần tách story.
  - Ví dụ mẫu thuộc domain EdTech.
- **Đánh giá cho repo này:** hữu ích ở mức vừa, chủ yếu để tham khảo.
  - **Bổ sung tốt cho `code-analyst`:** biến task mơ hồ thành US + AC *trước khi* phân tích code. Mục "Xong khi" trong `01-intake.md` có thể mượn format Given-When-Then, để P5 Retro có tiêu chí rõ mà so.
  - Cách "thiếu input thì hỏi, không bịa" khớp với triết lý của `clarify-questions`.
  - Hạn chế: nặng về góc nhìn BA/PO, không đọc code. Ví dụ thuộc domain EdTech, nếu dùng thật phải thay bằng domain của mình.
- **Đề xuất:** chỉ cài khi bạn thường xuyên phải tự viết ticket/US. Nếu không, mượn format AC và danh sách anti-pattern vào P0 Intake của `code-analyst`.
- **Trạng thái:** `đang xem`

---

## cathrynlavery/diagram-design
- **Link:** https://github.com/cathrynlavery/diagram-design · web: https://diagramdesign.dev
- **Loại:** skill + plugin (Claude Code, Codex, Cursor và các host đọc Agent Skills). MIT. Đang phát triển tích cực (v2.6.181, commit 2026-11-26, có CI và ADR).
- **Chức năng:** vẽ diagram bằng lời thường, output là **một file HTML + SVG tự chứa** (mở bằng trình duyệt).
  - 52 loại: architecture, flowchart, sequence, state machine, ER/DB schema, swimlane, timeline, Gantt, org chart, quadrant, Wardley, user journey, service blueprint, UML class, cùng nhiều loại chart (bar, line, Sankey, treemap, heatmap...).
  - Lấy màu và font theo brand từ một website hoặc design system ("onboarding"), lưu profile ở `~/.diagram-design/profiles/`.
  - Import từ draw.io, Mermaid, Excalidraw, PlantUML; export SVG/PNG. Có slash command `/export-diagram`, `/import-mermaid`...
  - Privacy: không có server, không thu telemetry; diagram tải font từ Google Fonts khi mở.
- **Đánh giá cho repo này:** hữu ích, chất lượng cao, nhưng nặng.
  - Dùng được cho: sơ đồ kiến trúc hoặc luồng trong báo cáo của `code-analyst` khi cần trình bày cho người khác, tài liệu kỹ thuật, slide.
  - Hạn chế: `SKILL.md` dài khoảng 33 KB (cỡ 8–10k token mỗi lần nạp), tổng 326 file. Output là HTML, không xem trực tiếp được trong Markdown hay GitHub.
- **Đề xuất:** cài qua plugin marketplace khi cần vẽ diagram đẹp để trình bày (`/plugin marketplace add cathrynlavery/diagram-design`). Không gắn vào luồng mặc định của `code-analyst`.
- **Trạng thái:** `nên cài` (khi có nhu cầu)

---

## mermaid-js/mermaid
- **Link:** https://github.com/mermaid-js/mermaid · docs: https://mermaid.ai/open-source/ · live editor: https://mermaid.ai/live/
- **Loại:** **không phải agent hay skill**: thư viện JavaScript "diagram as code", vẽ diagram từ cú pháp giống Markdown.
- **Chức năng:** viết flowchart, sequence, class, state, ER, Gantt, git graph... bằng text trong code block ` ```mermaid `. GitHub, VS Code, Obsidian và nhiều tool render sẵn.
- **Đánh giá cho repo này:** rất hữu ích *như một định dạng output*, không phải để cài.
  - Báo cáo `.analysis/<slug>/04-report.md` có thể nhúng sơ đồ luồng hoặc sequence bằng Mermaid: xem được ngay trên GitHub và VS Code, diff được, AI viết và sửa dễ.
  - Nhẹ hơn hẳn diagram-design. Đổi lại thì trông kém đẹp hơn (README của diagram-design gọi thẳng là "Mermaid slop"). Hai cái bổ sung nhau: Mermaid cho tài liệu làm việc hằng ngày, diagram-design cho bản trình bày (nó import được Mermaid).
- **Đề xuất:** thêm vào template `04-report.md` của `code-analyst` một mục tuỳ chọn "Sơ đồ luồng (Mermaid)" cho các task có luồng nhiều bước. Sơ đồ phải bám các E# trong sổ bằng chứng.
- **Trạng thái:** `chỉ tham khảo` (dùng làm định dạng)

---

## anthropics/claude-plugins-official: feature-dev
- **Link:** https://github.com/anthropics/claude-plugins-official/tree/main/plugins/feature-dev
- **Loại:** plugin chính thức của Anthropic (1 command + 3 subagent), Markdown thuần.
- **Chức năng:** làm feature qua 7 pha: discovery → explore code (2–3 `code-explorer` song song) → hỏi làm rõ → thiết kế (2–3 `code-architect`: sửa ít nhất / sạch / cân bằng) → code → review (3 reviewer, chỉ báo lỗi có độ tin ≥ 80) → tổng kết.
- **Đánh giá cho repo này:** giống `code-analyst` nhất, nhưng đi tới tận bước code và không kiểm trích dẫn. Đã mượn ý, xem [nguồn ý tưởng](agents/code-analyst.md#nguồn-ý-tưởng).
- **Đề xuất:** chạy thử song song với `code-analyst` trên cùng một task để so (`/plugin install feature-dev@claude-plugins-official`).
- **Trạng thái:** `đang xem`

---

## humanlayer/humanlayer: RPI plugin
- **Link:** https://github.com/humanlayer/humanlayer/tree/main/apps/riptide-rpi-claude-plugin
- **Loại:** plugin (skills Markdown + vài script), quy trình Research → Plan → Implement.
- **Chức năng:** tạo câu hỏi nghiên cứu chỉ mô tả hiện trạng → research bằng subagent locator/analyzer/pattern-finder, **không cho đọc ticket** để không bị thiên → plan → implement.
- **Đánh giá cho repo này:** đáng mượn cách tách câu hỏi nghiên cứu và cách trình bày tài liệu nghiên cứu (tiêu đề nêu kết luận, call-stack tree, pseudocode). Không cài: gắn với hạ tầng riêng của HumanLayer (`.humanlayer/tasks`, cloud permalink).
- **Trạng thái:** `chỉ tham khảo`

---

## github/spec-kit
- **Link:** https://github.com/github/spec-kit
- **Loại:** bộ công cụ Spec-Driven Development (CLI + command Markdown).
- **Chức năng:** `/specify` → `/clarify` → `/plan` → `/tasks` → `/implement`. `/clarify` quét spec theo danh mục 10 nhóm mơ hồ, hỏi tối đa 5 câu, mỗi câu có đề xuất đặt lên đầu và bảng lựa chọn.
- **Đánh giá cho repo này:** mượn danh mục quét và định dạng câu hỏi cho `clarify-questions`. Không cài: quy trình nặng, xoay quanh spec cho feature mới.
- **Trạng thái:** `chỉ tham khảo`

---

## obra/superpowers
- **Link:** https://github.com/obra/superpowers
- **Loại:** plugin đa nền tảng. Phần lớn là skill Markdown (112 file `.md`), nhưng có thêm khoảng 80 file code (sh/js/py), hook `SessionStart` chèn nội dung vào **mọi** session, và một server cục bộ cho brainstorming.
- **Chức năng:** brainstorming, writing-plans, executing-plans, TDD, systematic-debugging, subagent-driven-development, code review, git worktrees, verification-before-completion.
- **Đánh giá cho repo này:** bổ sung cho `code-analyst` ở phần lập kế hoạch, code, test, debug. Đã mượn ý "nhắc lại cách hiểu + hỏi vì sao" từ brainstorming. Hook SessionStart thay đổi hành vi mọi conversation, nên cần thử trước khi dùng lâu dài.
- **Đề xuất:** không chép vào repo (không phải Markdown thuần). Muốn dùng thì cài qua plugin: `/plugin install superpowers@claude-plugins-official`.
- **Trạng thái:** `đang xem`

---

## Dịch Anh → Việt

Đã xem ngày 2026-12-02 để làm skill `translate-vi`. Bản clone để đọc nằm ở `external/` (git bỏ qua). Không chép nội dung vào repo; `translate-vi` tự viết lại các ý tưởng.

### dngphuu/claude-fmv-game-translation (`translate-fmv-vi`)
- **Link:** https://github.com/dngphuu/claude-fmv-game-translation · đọc ở commit `2b657d2`
- **Loại:** skill + 3 agent + khoảng 20 script Python. **Không có license** (mặc định không được dùng lại mã). 0 sao.
- **Chức năng:** Việt hoá phụ đề game FMV, phim tương tác từ Trung, Nhật, Hàn, Anh: tách theo cảnh, **ma trận xưng hô** có pha quan hệ, kiểm tốc độ đọc phụ đề, giữ thẻ kỹ thuật.
- **Đã mượn ý:** xưng hô theo từng cặp người nói → người nghe, đổi theo giai đoạn quan hệ; dịch theo cảnh; danh sách văn dịch cần tránh.
- **Trạng thái:** `chỉ tham khảo`

### JimLiu/baoyu-skills (`baoyu-translate`)
- **Link:** https://github.com/JimLiu/baoyu-skills · đọc ở commit `bf1ff07`
- **Loại:** bộ skill lớn (28.000 sao, MIT); `baoyu-translate` có script chia đoạn bằng TypeScript (cần bun).
- **Chức năng:** dịch bài viết, 3 chế độ (nhanh / phân tích rồi dịch / dịch → phê bình → sửa → trau chuốt), bảng thuật ngữ, chia đoạn dài cho subagent dịch song song. Mặc định hướng tới tiếng Trung.
- **Đã mượn ý:** tách "phê bình" (chỉ chẩn đoán) khỏi "sửa"; phân tích nội dung và khó khăn trước khi dịch.
- **Trạng thái:** `chỉ tham khảo`

### trussary/vietnamese-language-skill
- **Link:** https://github.com/trussary/vietnamese-language-skill · đọc ở commit `9ab8443`
- **Loại:** 5 skill viết tiếng Việt (quảng cáo, kỹ thuật, công việc, tài chính, giáo dục), MIT, 109 sao.
- **Chức năng:** tránh văn dịch, xưng hô đúng đối tượng, đúng luật quảng cáo và cách viết số tiền Việt Nam. Không có phần văn chương.
- **Đề xuất:** dùng `vietnamese-tech-writing` khi dịch tài liệu kỹ thuật; không cần cho truyện.
- **Trạng thái:** `chỉ tham khảo`

### trananhtung/translate-book
- **Link:** https://github.com/trananhtung/translate-book (fork của deusyu/translate-book) · đọc ở commit `553f427`
- **Loại:** skill + script Python, MIT, 3 sao. Cần Calibre, Pandoc, WeasyPrint.
- **Chức năng:** dịch cả cuốn sách PDF, DOCX, EPUB bằng nhiều subagent song song (8 cùng lúc), bảng thuật ngữ chung, xuất PDF in đẹp, có vòng kiểm hình ảnh trang in.
- **Đề xuất:** tham khảo khi cần xuất bản in; dịch song song dễ lệch giọng và xưng hô với văn chương tiếng Việt.
- **Trạng thái:** `chỉ tham khảo`

---

## danjdewhurst/story-skills
- **Link:** https://github.com/danjdewhurst/story-skills · bản clone ở `external/story-skills` (commit `929d6a5`)
- **Loại:** 24 skill + CLI `story` (Node ≥ 18, không có dependency), MIT, 476 sao, có CI và test.
- **Chức năng:** quản lý truyện bằng Markdown + YAML frontmatter; CLI kiểm mạch truyện **không dùng AI**: nhân vật đã chết vẫn xuất hiện, chi tiết trả trước khi cài, câu hỏi giải trước khi đặt, trạng thái đồ vật và kiến thức nhân vật.
- **Đánh giá:** CLI không gọi mạng; chỉ gọi `git` (và trình dựng PDF khi build PDF). Soát văn (`story prose`) không hỗ trợ tiếng Việt; phần kiểm mạch truyện thì dùng được vì chỉ đọc dữ liệu đã đánh dấu.
- **Trạng thái:** `đang xem` (chạy bằng `node external/story-skills/bin/story.js`)
