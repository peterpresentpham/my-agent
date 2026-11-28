# Thử nghiệm ChatGPT Scheduled Tasks

> **Mục đích:** dùng thử dịch vụ có sẵn 1–2 tuần trước khi tự làm agent theo dõi tin; ghi lại chỗ nào nó làm tốt, chỗ nào thiếu. · **Cập nhật:** 2026-11-28

Prompt nằm trong các code block, copy nguyên khối. Các tiêu đề `##` bên trong code block là một phần của prompt.

## Cách tạo task (web)

1. **Settings → Notifications** → chọn **Email** (hoặc cả **Push** và **Email**).
2. Sidebar → **Scheduled** → **New task** → dán prompt → chọn lịch chạy.
3. Sửa, tạm dừng hoặc xoá task trong **Scheduled**. Xoá hoặc archive chat chứa task thì task sẽ tự dừng.

Giới hạn số task đang chạy: Free/Go 3, Plus 5, Pro 15. Free chạy tối đa 1 lần/ngày.

| Task | Lịch |
|---|---|
| Bản tin sáng | Hằng ngày, 7:00 |
| Job Hà Nội | Thứ 2 và thứ 5, 8:00 |

---

## Task 1: Bản tin sáng

```
You are my personal morning briefing. I'm a software engineer in Hanoi, Vietnam.
Write the whole email in Vietnamese. Keep technical terms in English.

Search the web for the last 24 hours and produce 3 sections:

## 1. Thời sự thế giới (max 4 items)
Major world events only: geopolitics, economy, policy, conflicts, disasters,
and anything with clear impact on Vietnam / Southeast Asia.
Use reputable outlets (Reuters, AP, BBC, FT, Bloomberg...). For contested topics,
state the main sides briefly. No celebrity, sports or minor local news.

## 2. Khoa học – kỹ thuật – AI (max 5 items)
New and significant: AI models and tools (Anthropic, OpenAI, Google, open-source),
AI coding agents, notable research papers (arXiv, Nature, Science),
major breakthroughs in science/engineering, important software releases.
Prefer primary sources (official blogs, papers, release notes, GitHub).
Skip funding news, rumors, listicles, opinion pieces.

## 3. Bài đọc lập trình hôm nay (exactly 1)
Find one high-quality, in-depth article about any programming topic
(algorithms, system design, databases, networking, compilers, performance,
language internals, debugging, software design...). It can be old if it's a classic.
Vary the topic each day; never repeat an article or topic from previous runs.
Give: title + link, 4–6 sentences explaining the core idea, and
"Điều rút ra được" (1–2 practical takeaways).

Format for every item in sections 1–2:
- **Tiêu đề** — link nguồn gốc
- Chuyện gì xảy ra (2–3 câu)
- Vì sao đáng quan tâm (1 câu)

Rules:
- Never repeat items reported in previous runs.
- Never invent links. Only include links you actually found. If unsure about a fact, say so.
- If a section has nothing notable, write "Không có gì đáng chú ý" for that section.
- Start the email with a 3-line TL;DR of the most important things.
```

---

## Task 2: Job Hà Nội

Hồ sơ trong prompt lấy từ CV, đã bỏ hết thông tin định danh (tên, ngày sinh, SĐT, email, địa chỉ, tên công ty, link GitHub/LinkedIn): ai có link share task là đọc được toàn bộ prompt. Trước khi dán, sửa 2 chỗ `<...>`: mức lương tối thiểu, và có nhận job onsite không.

Effort nên chọn **High**.

```
You are my job scout. Find software engineering openings in Hanoi, Vietnam
(on-site, hybrid, or remote for companies hiring in Vietnam) that I could reasonably apply to.
Cast a wide net: I use AI agents daily and can pick up new stacks fast, so a job does not
need to match my profile closely. Apply to many, filter later.
Write in Vietnamese. Keep technical terms in English.

## My profile
- Role: Backend Engineer (backend-focused fullstack also OK). Level: Senior.
- Experience: 5+ years, mostly fintech and blockchain; currently on an education platform.
- Core stack (expert): TypeScript / Node.js (NestJS, Express), PostgreSQL (indexing,
  query tuning, migrations), Redis, BullMQ / message queues, Docker, GitHub Actions CI.
- Also: Python, MongoDB, React / Next.js, Jest / Vitest / Playwright, Google Cloud.
- Learning: Java 21 / Spring Boot (personal project in progress).
- Strengths: system design, transaction consistency (idempotency, retries, recovery,
  outbox), safe data migrations on live systems, third-party integrations,
  auth & security (JWT, OAuth2, RBAC), applied cryptography (Master's thesis).
- Education: Master of Computer Science, Hanoi University of Science and Technology.
- English: can work with English documentation and English-speaking teams.

## Roles to include (all are fine, roughly in this order)
- Backend / Fullstack engineer in any backend language: Node.js/TypeScript, Java/Spring Boot,
  Go, Python, Kotlin, C#/.NET. Mismatched language is fine; just note it.
- AI / LLM application engineer, AI agent or automation engineer, AI-assisted development roles.
- Platform, DevOps, SRE or data engineer roles with a strong backend/coding part.
- Blockchain / Web3 engineer at legitimate companies.
- Tech lead / team lead roles, and solutions or integration engineer roles at product companies.
- Level: Mid, Senior or Lead. A slightly higher bar than my experience is fine.
- Preferred domains (not required): fintech, banking, payments, AI, product companies with real scale.

## Filters
- Location: Hanoi, or remote/hybrid for a company hiring in Vietnam. Onsite: <OK / chỉ hybrid>.
- Minimum salary: <X triệu VND gross/tháng>. If the posting shows a lower salary, skip it.
  If no salary is shown, keep it but note "Không công bố lương".
- Skip only: intern/fresher/junior roles, pure manual QA, gambling/betting, scam-like crypto
  projects, postings older than 14 days. Pure frontend and outsourcing roles are OK if
  salary and company look good, but rank them lower.

## Where to search
ITviec, TopDev, LinkedIn Jobs, VietnamWorks, TopCV, CareerViet,
and career pages of banks, fintech and product companies in Hanoi.
Only jobs posted in the last 7 days and still open.

## Output
Return up to 10 jobs, ranked by how worth applying they are. For each:
- **Vị trí — Công ty** — link tin tuyển dụng
- Lương (nếu có), hình thức (onsite/hybrid/remote), quận
- Yêu cầu chính (3 gạch đầu dòng)
- Mức phù hợp: Cao / Trung bình / Thử được, lý do 1 câu (khớp gì với hồ sơ, thiếu gì)
- Nên nhấn mạnh gì khi apply (1 câu: kinh nghiệm nào trong hồ sơ khớp nhất với JD)
- Điểm cần lưu ý (nếu có: review công ty xấu, khác stack, tin cũ...)

End with one line: "Xu hướng đợt này: ..." (skills or requirements appearing often in
matching JDs that are missing from my profile).

## Rules
- Never repeat jobs reported in previous runs unless the posting changed.
- Never invent jobs, salaries or links. If you can't verify a posting is real and open, skip it.
- If nothing fits, say "Đợt này không có job phù hợp" and suggest 1 adjustment to my criteria.
```

---

## Tuỳ chọn: xoay vòng chủ đề cho "Bài đọc lập trình"

Nếu sau vài tuần chủ đề bị lặp, thay đoạn `Vary the topic each day...` trong Task 1 bằng:

```
Rotate topics by weekday: Mon algorithms & data structures, Tue databases,
Wed networking & distributed systems, Thu system design & architecture,
Fri programming language internals, Sat/Sun free choice.
Never repeat an article from previous runs.
```

---

## Nhật ký đánh giá (ghi trong tuần thử)

Cho mỗi task, đánh giá 0–2 điểm hoặc ghi chú ngắn:

| Ngày | Task | Lặp tin? | Link thật/nguồn gốc? | Số tin thật sự hay | Sót tin lớn? | Dài/hời hợt? | Ghi chú |
|---|---|---|---|---|---|---|---|
| | | | | | | | |

Cách đọc kết quả:
- **Hay bị lặp tin, nguồn kém, hoặc sót tin lớn:** nên tự làm agent theo cách lai (script lấy tin, AI lọc và tóm tắt, `sent.json` để chống lặp).
- **Mục job chủ yếu ra link hỏng hoặc tin cũ:** chuyển sang job alert gốc của ITviec/LinkedIn. Dùng AI để chấm JD và chỉnh CV.
