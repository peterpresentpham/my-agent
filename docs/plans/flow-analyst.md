# Kế hoạch: agent `flow-analyst`

Trạng thái: **đã làm bước 1–4** và đã cài vào `~/.claude` và `~/.claude-personal` (commit `c8bb701`); bước 5 đang chạy thử.
Ngày: 2026-12-11. Bản này thay cho bản nháp `architecture-analyst.md` trước đó, đã xoá vì quá phức tạp.

## 1. Mục tiêu

`flow-analyst` là một agent **tổng quát**, dùng cho mọi loại repo: web service, worker, CLI, thư viện, data pipeline, monorepo. Agent bắt đầu từ **một điểm đầu vào** rồi đi theo luồng dữ liệu và luồng nghiệp vụ, để giải thích hệ thống **đang chạy thế nào**.

- **Output phải dùng được ngay từ lần đầu.** Bạn chỉ cần góp ý để đào sâu hoặc chỉnh hướng, không cần sửa lại những thứ cơ bản.
- **Cách dùng đơn giản:** một lệnh, nhận về một tài liệu. Cơ chế giữ chất lượng chạy ngầm bên trong.
- **Không viết "A gọi B".** Mỗi tương tác phải nói rõ cơ chế: API đồng bộ, webhook (ai cung cấp endpoint), queue, DB làm queue, cron, kết nối DB qua pool hay pooler ở mode nào…
- **Mọi khẳng định về code có `file:line` và trích dẫn thật.** Điều chưa kiểm được thì đánh dấu là chưa kiểm.

**Không làm:**
- Không đụng tới code-analyst. Về sau agent này có thể thay phần "luồng hiện tại" của code-analyst, nhưng đó là việc riêng.
- Không có self-improvement:
  - không ghi `.learnings/`;
  - không có retro.

  Bạn tự đánh giá, tự chỉnh, rồi đưa tôi kiểm.

  **Đã đổi ngày 2026-12-28:** agent có ghi `.learnings/` (lỗi reviewer bắt được, lỗi bạn chỉ ra và lỗi agent tự phát hiện sau khi bàn giao), vẫn không có retro. Xem [agents/flow-analyst.md](../agents/flow-analyst.md#self-improvement).
- Không đề xuất giải pháp. Agent chỉ mô tả hiện trạng và rủi ro.

**Nguyên tắc khi xây:** các ví dụ đã dùng để thiết kế (lần chạy code-analyst trên VI-Translate, tài liệu kiến trúc TeenCare) chỉ là nguồn để rút ra **các loại lỗi** và **phong cách viết**. Không quy tắc, template hay đoạn mẫu nào được nhắc tới repo, dịch vụ, ngôn ngữ hay framework cụ thể. Quy tắc phải đúng cho phần lớn trường hợp, không được tối ưu cho một vài trường hợp.

## 2. Vì sao chọn cấu trúc này

| Giữ lại | Lý do |
|---|---|
| **Bộ câu hỏi bắt buộc cho mỗi chặng** | Các vòng chỉnh tài liệu thủ công thường lặp lại cùng một nhóm câu hỏi: cơ chế, sync/async, khi lỗi, dữ liệu nằm đâu, ai đọc lại. Đưa sẵn chúng vào quy tắc thì agent tự trả lời trước khi người dùng phải hỏi |
| **Reviewer độc lập** (1 subagent) | Một lượt đọc lại bằng context mới bắt được những thiếu sót mà người viết không thấy. Ở code-analyst, reviewer thường bắt được nhiều lỗi major |
| **Đoạn mẫu trong template** | Model bắt chước ví dụ đáng tin hơn bắt chước mô tả |
| **Kiểm bằng script** (`verify_citations` và một lint nhỏ) | Lỗi cơ học như trích dẫn sai hay mũi tên thiếu nhãn thì máy kiểm đáng tin hơn model tự soát |
| **Bắt buộc đối chiếu tài liệu, cấu hình và phụ thuộc ngoài** | Đây là những loại thiếu sót phổ biến: tài liệu repo nói một đằng, code làm một nẻo; hành vi thật phụ thuộc cấu hình; phụ thuộc ngoài không chính thức |

| Bỏ | Lý do |
|---|---|
| Chia vùng, chạy recon song song | Một luồng thì đi một mạch là đủ. Chỉ thêm khi gặp vấn đề thật (xem mục 8) |
| Sổ bằng chứng tách riêng, hệ ID nhiều loại | Bằng chứng ghi thẳng trong tài liệu. Không có hai nơi lưu thì không có chuyện "sổ có mà tài liệu rơi" |
| Chế độ refresh, chế độ hệ con, lint nhiều luật | Chưa chứng minh được là cần |

## 3. Cách dùng

- `/flow-analyst <điểm đầu vào hoặc câu hỏi>`, ví dụ "luồng tạo đơn hàng từ API", "job đồng bộ hằng đêm", "lệnh `build` của CLI".
- `/flow-analyst` không đối số: agent liệt kê các điểm đầu vào tìm được (route, lệnh CLI, cron/scheduler, consumer, webhook handler, hàm public của thư viện), mỗi cái một dòng, rồi hỏi bạn chọn.
- Các lượt sau là trò chuyện bình thường trên cùng tài liệu. Ví dụ: "đào sâu bước 3", "đi nhánh retry", "chỗ này sai, thực ra là…". Agent sửa đúng file đó và chạy lại phần kiểm.

**Đầu ra:** `.analysis/traces/<tên-luồng>.md`, một file cho mỗi luồng. Lần đầu tạo `.analysis/` trong một repo, agent hỏi bạn có thêm vào `.gitignore` không.

## 4. Quy trình bên trong

**B1. Xác định điểm đầu vào**
- Tìm theo mô tả. Nếu có nhiều ứng viên và chọn sai sẽ ra một luồng khác hẳn, agent hỏi một câu (theo skill `clarify-questions`). Nếu không, agent in một dòng "bắt đầu từ `file:line`" rồi chạy tiếp.

**B2. Đi theo luồng**
- Đi từng chặng theo **dữ liệu**: dữ liệu vào → biến đổi → lưu → hiệu ứng phụ → ai đọc lại.
- Mỗi chặng phải trả lời đủ bộ câu hỏi ở mục 5.1. Câu nào code không trả lời được thì ghi `[Chưa xác minh]` kèm lý do, không bỏ trống.
- Gặp nhánh rẽ: đi đường chính trước. Nhánh lỗi chính cũng phải đi. Các nhánh khác ghi vào "Chưa đi tới".
- Dừng khi dữ liệu đã nằm ở chỗ lưu cuối và đã biết ai đọc lại, hoặc khi luồng ra khỏi repo (dịch vụ ngoài, repo khác).

**B3. Đối chiếu**
- Đọc phần README và docs **liên quan tới luồng này**. Mỗi điều tài liệu khẳng định thì đối chiếu với code: khớp, lệch hay chưa kiểm.
- Đọc cấu hình và triển khai ảnh hưởng tới luồng: giá trị mặc định, tên env var (không đọc giá trị bí mật), timeout, pool, số worker, lịch chạy.
- Mỗi phụ thuộc ngoài cần ghi rõ:
  - chính thức hay không;
  - giới hạn (quota, kích thước, rate);
  - auth lấy từ đâu;
  - điều gì xảy ra khi phụ thuộc đó lỗi hoặc thay đổi.

**B4. Viết** tài liệu theo template ở mục 5.3.

**B5. Kiểm rồi mới giao**
1. Chạy `verify_citations.py --fix` và `trace_lint.py`. Sửa tới khi sạch.
2. Gọi subagent `flow-reviewer`, sửa mọi lỗi blocker và major. Ghi tóm tắt vào cuối tài liệu: reviewer bắt gì, đã sửa gì, giữ gì và vì sao.
3. Gửi bạn 5–8 dòng gồm: luồng làm gì, các cơ chế chính, 3 rủi ro lớn nhất, số điểm chưa xác minh, và đường dẫn file.

**Lượt chỉnh sau:** sửa đúng phần bạn nói. Nếu phần sửa đụng tới khẳng định về code thì chạy lại B5.1. Reviewer chỉ chạy lại khi phần sửa lớn, ví dụ khi thêm hẳn một nhánh mới.

## 5. Nội dung chuẩn

### 5.1 Bộ câu hỏi cho mỗi chặng (`reference.md`)

1. **Ở đâu:** `file:line`, và nó chạy trong tiến trình nào (web, worker, cron, CLI, client).
2. **Làm gì** với dữ liệu: vào → ra, kiểm tra hay biến đổi gì.
3. **Đi sang chặng sau bằng cơ chế nào:** đúng một loại trong bộ từ vựng ở 5.2, kèm các thuộc tính bắt buộc. Đồng bộ hay bất đồng bộ.
4. **Lưu gì, ở đâu:** bảng, file, cache, queue. Ai là chủ sở hữu của chỗ lưu đó.
5. **Hiệu ứng phụ:** sự kiện, job, thông báo, ghi log có ý nghĩa nghiệp vụ.
6. **Khi lỗi:** timeout hay bị từ chối; có retry không; có thể bị trùng không; dữ liệu có bị mất hay ở trạng thái dở dang không; lỗi có bị nuốt im lặng không.
7. **Pattern:** chỉ gọi tên khi code thể hiện rõ, và dùng tên chuẩn. Lệch chuẩn thì ghi "gần X, khác ở…".

### 5.2 Bộ từ vựng cơ chế (`reference.md`)

| Loại | Thuộc tính bắt buộc |
|---|---|
| `sync-api` (HTTP, gRPC, GraphQL) | method + path hoặc RPC; auth; timeout; retry; idempotency |
| `webhook` | **ai cung cấp endpoint**, ai bắn; xác thực chữ ký; retry; xử lý trùng |
| `queue` / `pub-sub` | broker; topic/queue; at-most / at-least-once; thứ tự; DLQ |
| `db-queue` | bảng; cách lấy việc (polling, `SKIP LOCKED`, lease, LISTEN/NOTIFY); điểm tiếp tục; xử lý trùng |
| `polling` / `cron` | lịch; nguồn được hỏi; con trỏ; chạy chồng thì sao |
| `shared-db` | bảng; ai sở hữu schema; đọc hay ghi |
| `db-connection` | driver/ORM; pool; trực tiếp hay qua pooler; session hay transaction mode; lấy địa chỉ từ env nào |
| `file` / `object-storage` | đường dẫn hoặc bucket; định dạng; ai ghi, ai đọc; dọn dẹp |
| `in-process` | gọi hàm trực tiếp, sync hay async (event loop, thread, task) |
| `subprocess` / `ipc` | lệnh; kênh trao đổi (stdio, socket, pipe); timeout |
| `stream` | WebSocket, SSE, gRPC stream: ai mở kết nối; chiều dữ liệu; reconnect |
| `unofficial` | endpoint không công bố, scrape: vì sao biết là không chính thức; cách parse; rủi ro khi bên kia đổi |

Cùng file còn có:
- **Danh sách tên pattern chuẩn,** gọn trong khoảng 40 dòng, mỗi tên có một dòng dấu hiệu nhận ra. Nhóm theo:
  - kiểu kiến trúc;
  - tích hợp (EIP, microservices.io);
  - độ bền (Release It!);
  - dữ liệu (PoEAA, DDD).
- **Quy tắc viết:**
  - mở đầu mỗi mục bằng kết luận;
  - giải thích thuật ngữ ở lần dùng đầu tiên;
  - nhãn tin cậy `[Chưa xác minh]`, `[Suy luận]`, "Đã chốt (bạn xác nhận ngày)".
- **Quy tắc Mermaid:**
  - luồng vẽ bằng `sequenceDiagram`: `->>` cho đồng bộ, `--)` cho bất đồng bộ, `alt` cho nhánh lỗi chính;
  - sơ đồ khối vẽ bằng `flowchart`, mũi tên nào cũng có nhãn cơ chế;
  - không dùng cú pháp `C4*` vì nó vẫn còn thử nghiệm;
  - mỗi sơ đồ tối đa khoảng 15 node.
- **Một khối danh sách để lint đọc:** các keyword cơ chế và các động từ mơ hồ. Mọi thứ chỉ định nghĩa ở một nơi.

### 5.3 Template tài liệu (`templates/trace.md`, tiếng Việt)

1. **Tóm tắt:** luồng làm gì về mặt nghiệp vụ, trong 3–5 câu.
2. **Luồng nghiệp vụ:** viết bằng lời cho người không đọc code.
3. **Luồng kỹ thuật:** `sequenceDiagram` cùng bảng Bước | Ở đâu | Làm gì | Giao tiếp | Pattern.
4. **Dữ liệu và kết nối:** chỗ lưu, ai ghi, ai đọc; cách kết nối.
5. **Khi lỗi:** các tình huống lỗi chính, đi theo đúng các bước ở mục 3.
6. **Phụ thuộc ngoài:** bảng Dịch vụ | Cơ chế | Chính thức? | Giới hạn | Auth (tên env) | Khi lỗi.
7. **So với tài liệu của repo:** bảng Tài liệu nói | Code thực tế | Khớp / Lệch / Chưa kiểm. Không có tài liệu thì ghi rõ là không có.
8. **Rủi ro.**
9. **Chưa đi tới và chưa chắc.**
10. **Kiểm tra:** kết quả script kiểm và tóm tắt của reviewer.

**Đoạn mẫu** nằm trong template, ở dạng comment. Nó là một luồng giả định **trung tính**: một chặng `sync-api`, một chặng `db-queue`, một chặng gọi dịch vụ ngoài. Mẫu có đủ bảng bước, mục "khi lỗi" và một dòng pattern "gần X, khác ở…". Mẫu không lấy từ repo thật nào.

### 5.4 `trace_lint.py` (chỉ dùng thư viện chuẩn)

| Luật | Kiểm |
|---|---|
| T1 | Mũi tên trong `flowchart` có nhãn, và nhãn chứa keyword cơ chế |
| T2 | Cột "Giao tiếp" trong bảng bước không trống và có keyword cơ chế |
| T3 | Câu có động từ mơ hồ ("gọi đến", "kết nối với", "tương tác với"…) nhưng cùng câu không có keyword cơ chế → cảnh báo |
| T4 | Đủ các heading bắt buộc của template |

Có `scripts/test_trace_lint.py`: mỗi luật một ca bắt đúng và một ca không được báo nhầm.

### 5.5 Subagent `flow-reviewer` (chỉ đọc)

Reviewer đọc tài liệu rồi mở code để kiểm:
1. Mỗi chặng đã trả lời đủ bộ câu hỏi 5.1 chưa? Thuộc tính cơ chế có đúng với code không (ví dụ: ghi đồng bộ nhưng code thật là bất đồng bộ)?
2. Có hiệu ứng phụ, nơi đọc lại hay nhánh lỗi nào trong code mà tài liệu bỏ qua không?
3. Tên pattern có đúng không? Có chỗ nào gọi là chuẩn trong khi code lệch không?
4. Phụ thuộc ngoài và phần đối chiếu tài liệu đã đủ và đúng chưa?
5. Có khẳng định nào thiếu trích dẫn, hoặc thiếu nhãn tin cậy không?

Mỗi phát hiện ghi dạng `[blocker|major|minor] <vị trí> — <vấn đề> — <bằng chứng>`. Kết thúc bằng `VERDICT: pass | fix`.

## 6. Các file

```
.claude/skills/flow-analyst/
  SKILL.md               # quy trình B1–B5 và quy tắc bằng chứng (~100 dòng, tiếng Anh)
  reference.md           # bộ câu hỏi, bộ từ vựng, tên pattern, quy tắc viết và Mermaid
  templates/trace.md     # khung tài liệu và đoạn mẫu (tiếng Việt)
  scripts/trace_lint.py
.claude/agents/flow-reviewer.md
scripts/test_trace_lint.py
docs/agents/flow-analyst.md   # thiết kế ngắn và bảng "muốn đổi X thì sửa file nào"
```

`deps.txt`:

```
@main: skills/code-analyst skills/translate-vi skills/flow-analyst
skills/flow-analyst: skills/clarify-questions skills/grounding-check agents/flow-reviewer
```

## 7. Các bước làm và tiêu chí xong

Tôi không commit nếu bạn không yêu cầu.

| Bước | Việc | Xong khi |
|---|---|---|
| 1 | `reference.md` và `templates/trace.md` có đoạn mẫu | **Bạn đọc và duyệt.** Đây là phần quyết định chất lượng output |
| 2 | `trace_lint.py` và test | Test qua; lint chạy trên đoạn mẫu thì không báo lỗi |
| 3 | `SKILL.md` và `flow-reviewer` | — |
| 4 | Nối vào hệ thống: `deps.txt`, cài vào hai account, `docs/GUIDE.md`, `docs/agents/flow-analyst.md`, `AGENTS.md`, `README.md` | `install.sh --list` hiện đúng; một session mới gọi được `/flow-analyst` |
| 5 | **Chạy thử trên 2–3 repo khác loại**, ví dụ một service có DB hoặc queue, một CLI hay tool, một repo có tích hợp bên ngoài. Bạn chọn repo | Xem mục 8 |

## 8. Đánh giá lần chạy thử

Dùng cùng một bộ tiêu chí cho mọi repo, không đặt tiêu chí riêng cho từng repo:
1. Bạn đọc lần đầu thấy **dùng được ngay**. Góp ý chỉ là đào sâu hoặc chỉnh hướng, không phải sửa những thứ cơ bản như thiếu cơ chế, sai luồng hay thiếu nhánh lỗi.
2. Không có tương tác nào thiếu cơ chế (lint sạch, reviewer không báo).
3. Phụ thuộc ngoài và phần đối chiếu tài liệu có mặt và đúng.
4. Trích dẫn đều qua `verify_citations`.

Nếu chạy thử bộc lộ một loại lỗi **lặp lại ở nhiều repo**, tôi sửa quy tắc chung (bảng ở `docs/agents/flow-analyst.md`). Lỗi chỉ gặp ở một repo thì không thêm quy tắc riêng cho nó.

Chỉ thêm subagent dò luồng khi thấy thật sự cần, tức là luồng dài làm tràn context trong các lần chạy thật.

## 9. Đã chốt

1. Tên: `flow-analyst`, `flow-reviewer` (bạn xác nhận 2026-12-11).
2. Đầu ra: `.analysis/traces/<tên-luồng>.md` (bạn xác nhận 2026-12-11).
3. Reviewer chạy khi tạo tài liệu mới, hoặc khi bạn bảo chạy (`/flow-analyst review <slug>`). Lượt chỉnh nhỏ thì không chạy (bạn xác nhận 2026-12-11).
4. Repo chạy thử: chưa chọn.

## 10. Khác so với bản nháp khi làm

- **Đoạn mẫu tách thành một file riêng,** `templates/example.md`. Đây là một tài liệu đầy đủ cho hệ thống giả định "xuất báo cáo PDF" (API đồng bộ, DB làm queue, dịch vụ render ngoài, object storage). Một tài liệu mẫu trọn vẹn cho agent thấy rõ độ sâu cần đạt hơn là một đoạn mẫu nằm trong comment. Lint chạy trên file mẫu không báo lỗi.
- **Template thêm mục "10. Bằng chứng"** để chứa các trích dẫn nguyên văn, vì `verify_citations` chỉ kiểm được nội dung trích dẫn khi chúng nằm trong khối code có dòng `path:line`. Mục kiểm tra chuyển thành số 11.
- **Lint còn kiểm cả các message trong `sequenceDiagram`,** trừ message trả lời (`-->>`), chứ không chỉ kiểm `flowchart`.
- Danh sách từ khoá và động từ mơ hồ nằm trong hai khối `lint:` ở cuối `reference.md`. Danh sách heading bắt buộc lấy từ `templates/trace.md`. Nhờ vậy mỗi thứ chỉ định nghĩa ở một nơi.

## 11. Điều chỉnh sau khi chạy thử

**2026-12-15. Không gọi tên các khái niệm như race condition, eventual consistency** (bạn nhận xét sau khi chạy thử). Agent mô tả lại đúng hiện tượng nhưng không nói ra từ khoá, kể cả ở tính năng chính.

Nguyên nhân: danh mục chỉ có pattern (giải pháp), không có khái niệm (vấn đề và tính chất); bộ câu hỏi không có câu về đồng thời và nhất quán; không có bước rà theo danh sách.

Đã sửa:
- `reference.md`:
  - thêm câu hỏi 7 "đồng thời và nhất quán" (thành 8 câu);
  - thêm mục 4, bảng khoảng 24 khái niệm, mỗi khái niệm kèm dấu hiệu trong code và hệ quả thường gặp;
  - thêm quy tắc gọi tên: chỉ gọi khi có dấu hiệu trong code; khái niệm đã được code chặn cũng ghi; phụ thuộc vào triển khai thì ghi `[Suy luận]`;
  - thêm Asynchronous Request–Reply vào danh sách pattern.
- Template: thêm mục "2. Khái niệm then chốt"; cột "Pattern" đổi thành "Pattern / khái niệm".
- `SKILL.md`: thêm lượt rà khái niệm theo bảng trước bước kiểm; các chỗ trỏ tới mục trong tài liệu đổi sang trỏ theo tên mục.
- Lint:
  - T5 (cảnh báo): câu hoặc dòng bảng tả chuyện đồng thời hoặc nhất quán mà không có tên khái niệm;
  - T6 (lỗi): mục "Khái niệm then chốt" bỏ trống.
- Reviewer: thêm bước kiểm khái niệm. Reviewer tự tìm dấu hiệu trong code; khái niệm ảnh hưởng tới kết quả nghiệp vụ chính mà không được gọi tên thì xếp `major`.
- Tài liệu mẫu: có mục khái niệm với 5 dòng, gồm 1 khái niệm đã được code chặn.

**2026-12-18. Không chủ động dùng lại trace cũ** (bạn nhận xét: task lớn và nhiều dần, không thể tự nhớ file nào dùng lại được; code cũng có thể đã đổi).

Đã sửa:
- `scripts/trace_reuse.py`, kèm test:
  - `find`: xếp hạng trace theo từ của task và theo tên file, bảng, route; chỉ ra mục khớp để không phải đọc cả file;
  - `check`: so từng chỗ trích dẫn với code hiện tại, theo từng repo (một trace có thể trải qua nhiều repo, nhiều nhánh), và tìm file mới nhắc tới các tên trong `keys:`;
  - `stamp`: ghi mốc commit từng repo vào phần đầu trace.
- `SKILL.md` bước 1: luôn tìm trace cũ trước khi dò. Cùng luồng thì cập nhật file cũ; trùng một đoạn thì dùng lại đoạn đó; code đã đổi thì dò lại chặng bị ảnh hưởng.
- Template: `commit:` thay bằng `keys:` (agent điền) và `baseline:` (script ghi).

Giới hạn: `check` chỉ thấy thay đổi ở file được trích dẫn và file nhắc tới `keys:`. Vì vậy skill vẫn bắt grep lại nơi đọc, nơi ghi và cấu hình, và mở lại code ở các điểm quyết định kết quả chính.
