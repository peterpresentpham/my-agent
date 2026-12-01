# Luồng hoạt động của code-analyst và code-planner

> **Mục đích:** chuyện gì thực sự xảy ra khi bạn gõ `/code-analyst` hay `/code-planner`: ai làm gì, chạy ở đâu, file nào được tạo, chỗ nào AI phán đoán, chỗ nào code chạy chắc chắn. · **Cập nhật:** 2026-11-30 · **Liên quan:** [thiết kế code-analyst](code-analyst.md), [thiết kế code-planner](code-planner.md), [hướng dẫn](../HUONG-DAN.md)

Sơ đồ viết bằng [Mermaid](https://github.com/mermaid-js/mermaid). GitHub và VS Code tự vẽ thành hình (VS Code cần extension xem trước Markdown có hỗ trợ Mermaid).

## 1. Ý tưởng cốt lõi

- `code-analyst` **không phải chương trình chạy riêng**. Nó là một **bản hướng dẫn** (`SKILL.md`) mà Claude trong conversation của bạn đọc rồi làm theo.
- Việc nặng (đọc nhiều code, review) được giao cho **subagent** có context riêng, nên conversation của bạn không bị đầy.
- Mọi kết quả được **ghi ra file** trong repo đang phân tích: dừng giữa chừng, làm tiếp ở conversation khác, hay giao cho người khác đều được.
- Có **2 script Python** chạy chắc chắn, không phụ thuộc AI: một kiểm trích dẫn code có thật không, một ghi learning.

## 2. Các thành phần

```mermaid
flowchart TB
    U(["👤 Bạn"])

    subgraph S["Conversation của bạn"]
        C["Claude<br/>làm theo skill code-analyst / code-planner"]
    end

    subgraph SUB["Subagent: context riêng, chỉ nhận đúng phần được giao"]
        R["code-recon<br/>dò code, ghi sổ bằng chứng"]
        Q["question-reader<br/>đóng vai người chưa đọc code"]
        V["analysis-reviewer<br/>soát báo cáo"]
        PR["plan-reviewer<br/>soát kế hoạch"]
    end

    subgraph SC["Script Python: chạy chắc chắn"]
        VC["verify_citations.py<br/>kiểm file:dòng + trích đoạn"]
        LP["learnings.py<br/>ghi / thống kê learning"]
    end

    subgraph FT["Repo đang phân tích"]
        CODE[("Code")]
        AN[(".analysis/&lt;slug&gt;/<br/>01 → 05 .md")]
        RL[(".analysis/.learnings/")]
    end

    subgraph FM["Repo my-agent"]
        SK[("Skill, subagent, template")]
        ML[(".learnings/code-analyst/")]
    end

    U <-->|"giao task, trả lời, duyệt"| C
    SK -.->|"nạp hướng dẫn"| C
    C -->|"giao việc"| R & Q & V & PR
    R -->|"đọc"| CODE
    R -->|"ghi"| AN
    V & PR -->|"đọc"| CODE & AN
    C -->|"ghi"| AN
    C -->|"chạy"| VC
    VC -->|"so với"| CODE
    C -->|"chạy"| LP
    LP --> ML & RL
```

| Thành phần | Là gì | Được làm gì |
|---|---|---|
| **Claude trong conversation** | Claude bạn đang chat cùng | Điều phối, hỏi bạn, viết câu hỏi, báo cáo, kế hoạch |
| **code-recon** | Subagent, context trống, nạp skill `code-recon` | Đọc code; chỉ được ghi vào `.analysis/` |
| **question-reader** | Subagent chạy Haiku, **không được giao repo** | Chỉ đọc câu hỏi, chấm PASS/FAIL |
| **analysis-reviewer**, **plan-reviewer** | Subagent, context trống | Đọc code, báo cáo, kế hoạch; không sửa gì |
| **verify_citations.py** | Script | Kiểm mọi `file:dòng` và đoạn code trích khớp file thật |
| **learnings.py** | Script | Ghi learning thành file, thống kê theo loại lỗi |

**Vì sao cần subagent?** Subagent bắt đầu với context trống, đọc 30 file nhưng chỉ trả về bản tóm tắt khoảng 40 dòng. Nếu Claude chính tự đọc, 30 file đó nằm luôn trong context, conversation nhanh đầy và chất lượng giảm. Ngoài ra, reviewer và question-reader *không biết* Claude chính đã nghĩ gì, nên đánh giá khách quan hơn.

## 3. Một lần chạy code-analyst

```mermaid
sequenceDiagram
    autonumber
    actor U as Bạn
    participant C as Claude (conversation)
    participant R as code-recon
    participant Q as question-reader
    participant VC as verify_citations.py
    participant V as analysis-reviewer
    participant F as Thư mục .analysis/slug

    U->>C: /code-analyst thêm mã giảm giá vào giỏ hàng
    Note over C: P0 Intake
    C->>F: 01-intake.md (cách hiểu task, câu hỏi nghiên cứu R1–R5, điểm neo)

    Note over C,R: P1 Recon
    C->>R: câu hỏi nghiên cứu + mục tiêu 1 dòng + loại task (không đưa hướng làm)
    R->>R: grep, đọc file, đi theo luồng, luồng gián tiếp, test, git log
    R->>F: 02-evidence.md (trả lời R1–R5, E1, E2… kèm file:dòng)
    R->>VC: tự kiểm sổ bằng chứng
    VC-->>R: OK / lỗi → sửa
    R-->>C: tóm tắt ≤ 40 dòng

    Note over C,Q: P2 Clarify
    C->>C: Cách hiểu task → quét 9 nhóm → lọc 2 điều kiện → nhóm A/B/C
    C->>Q: CHỈ toàn văn câu hỏi
    Q-->>C: A1 PASS, A2 FAIL "chưa giải thích applyRules"
    C->>C: viết lại A2
    C->>F: 03-questions.md
    C->>U: Cách hiểu task + nhóm A đầy đủ + tóm tắt B, C

    rect rgb(255, 240, 200)
    Note over U,C: ⏸ DỪNG, chờ bạn trả lời
    U->>F: viết vào ô Trả lời dưới từng câu
    U->>C: xong (hoặc trả lời trong chat: ok hết)
    end
    C->>F: đọc lại 03-questions.md, ghi "Đã chốt" dưới từng câu
    C->>U: Đã chốt: A1 → …, A2 → … (để bạn kiểm hiểu đúng chưa)

    Note over C: P3 Design
    C->>F: 04-report.md (thực trạng, 2–3 phương án, giải pháp, rủi ro, test)

    Note over C,V: P4 Verify
    C->>VC: kiểm 02, 03, 04
    VC-->>C: 1 lỗi SNIPPET_MISMATCH
    C->>C: mở lại file thật, sửa, ghi learning
    C->>V: repo + 02, 03, 04
    V-->>C: [major] bỏ sót chỗ gọi ở checkout · VERDICT: revise
    C->>F: sửa 04-report.md, đặt status: reviewed

    C->>U: tóm tắt, các phương án, giải pháp, đường dẫn báo cáo, gợi ý /code-planner
```

Thời gian và chi phí chủ yếu nằm ở P1 (recon đọc code) và P4b (reviewer đọc lại).

## 4. Các pha và điểm dừng

```mermaid
flowchart TD
    START(["/code-analyst"]) --> MODE{"Chế độ?"}
    MODE -->|"task mới"| P0
    MODE -->|"continue &lt;slug&gt;"| RESUME["Đọc .analysis/&lt;slug&gt;/<br/>xác định pha đang dở"]
    MODE -->|"retro &lt;slug&gt;"| P5

    RESUME --> P2 & P3

    P0["P0 Intake<br/>01-intake.md"] --> QUICK{"Task nhỏ,<br/>rõ chỗ sửa?"}
    QUICK -->|"có: chế độ nhanh"| P1Q["Claude tự dò<br/>(không subagent)"]
    QUICK -->|"không"| P1["P1 Recon (subagent)<br/>02-evidence.md"]
    P1Q --> P2
    P1 --> P2

    P2["P2 Clarify<br/>03-questions.md"] --> HASQ{"Có câu nhóm A<br/>(kể cả A0)?"}
    HASQ -->|"không"| P3
    HASQ -->|"có"| WAIT[["⏸ Chờ bạn trả lời"]]
    WAIT --> NEWAREA{"Câu trả lời mở<br/>vùng code mới?"}
    NEWAREA -->|"có"| P1
    NEWAREA -->|"không"| P3

    P3["P3 Design<br/>04-report.md"] --> P4A["P4a verify_citations.py"]
    P4A -->|"lỗi"| FIX1["sửa trích dẫn<br/>+ ghi learning"] --> P4A
    P4A -->|"OK"| P4B["P4b analysis-reviewer"]
    P4B -->|"blocker (tối đa 2 vòng)"| P3
    P4B -->|"pass"| DONE(["Kết quả cho bạn<br/>status: reviewed"])

    DONE -. "task lớn" .-> PLAN["/code-planner (mục 9)"]
    DONE -. "sau khi task đã code xong" .-> P5["P5 Retro<br/>so báo cáo, kế hoạch với diff thật"]
    P5 --> LEARN[("ghi learning<br/>+ đề xuất REPO_MAP")]
```

Sơ đồ trên là chế độ đầy đủ và chế độ nhanh. **Chế độ lite** đi theo luồng ngắn hơn:

```mermaid
flowchart TD
    L0["P0: hỏi tối đa 5 câu ngữ cảnh"] --> LW[["⏸ Chờ bạn trả lời<br/>(bỏ qua nếu đã đủ thông tin)"]]
    LW --> L1["P1: recon có giới hạn<br/>≤ 8 file, khoảng 25 lần gọi tool"]
    L1 --> L2["P2: tối đa 8 câu nhóm A<br/>(không question-reader)"]
    L2 --> LW2[["⏸ Chờ bạn trả lời<br/>(nếu có câu nhóm A)"]]
    LW2 -. "thật cần: dò thêm tối đa 1 lượt" .-> L1B["≤ 3 file, 8 lần gọi tool"]
    L1B -.-> L3
    LW2 --> L3["P3: 1 phương án<br/>+ Giới hạn của lần phân tích"]
    L3 --> L4["P4a: script + tự kiểm nhanh"]
    L4 --> LD(["status: checked<br/>(chưa có reviewer)"])
    LD -. "nhờ chạy reviewer, đạt" .-> LR(["status: reviewed"])
    LD -. "/code-analyst full &lt;slug&gt;" .-> LF["Dò phần còn thiếu,<br/>rồi đi tiếp như chế độ đầy đủ"]
```

Ở chế độ đầy đủ và chế độ nhanh, chỉ có **một điểm dừng chờ bạn**: sau P2, khi còn câu nhóm A chưa trả lời. Không có câu nhóm A nào thì agent vẫn in "Cách hiểu task" và nhóm B rồi chạy tiếp. Bạn trả lời ngay dưới từng câu trong file rồi nhắn "xong", hoặc trả lời trong chat. Câu A để trống là chưa trả lời. Nói "ok hết" hoặc "cứ dùng mặc định" là nhận đề xuất cho các câu A còn trống, trừ A0.

Bảng chi tiết từng pha: [code-analyst.md, mục 4](code-analyst.md#4-các-pha).

## 5. Phần nào chắc chắn, phần nào phụ thuộc AI

```mermaid
flowchart LR
    subgraph DET["✅ Chạy chắc chắn (code)"]
        D1["verify_citations.py:<br/>trích dẫn sai là bị bắt"]
        D2["learnings.py:<br/>format, ID, che secret"]
        D3["Giới hạn tool của subagent:<br/>reviewer không có quyền sửa file"]
        D4["question-reader<br/>không được giao repo"]
    end
    subgraph AI["⚠️ Phụ thuộc AI làm theo hướng dẫn"]
        A1["Đọc đủ chỗ, đi đúng luồng"]
        A2["Chọn đúng câu cần hỏi"]
        A3["Nhớ dừng chờ bạn"]
        A4["Nhớ gọi script kiểm"]
        A5["Nhớ ghi learning"]
        A6["Phương án và giải pháp hợp lý"]
    end
```

- Script **chỉ bắt được trích dẫn bịa hoặc sai dòng**. Nó không biết kết luận rút ra từ đoạn code đó có đúng không; việc đó là của reviewer, mà reviewer cũng là AI.
- Các mục bên phải có thể bị bỏ qua, nhất là "nhớ ghi learning". Hook (chưa làm, xem [code-analyst.md, mục 8](code-analyst.md#8-trạng-thái-và-việc-còn-lại)) sẽ biến vài mục này thành chạy chắc chắn.

## 6. File được tạo ra

```mermaid
flowchart LR
    T["Task của bạn"] --> I["01-intake.md<br/><i>cách hiểu, câu hỏi nghiên cứu</i>"]
    I --> E["02-evidence.md<br/><i>trả lời R#, E1, E2…</i>"]
    E --> Q["03-questions.md<br/><i>câu hỏi, Trả lời, Đã chốt</i>"]
    Q -->|"bạn trả lời"| Q
    E --> RP["04-report.md<br/><i>thực trạng, phương án, giải pháp</i>"]
    Q --> RP
    RP --> PL["05-plan.md<br/><i>kế hoạch theo pha (task lớn)</i>"]
    RP --> IMPL["Bạn hoặc AI khác làm"]
    PL --> IMPL
    IMPL --> RETRO["retro: so với diff thật"]
    RETRO --> MAP["REPO_MAP.md<br/><i>bộ nhớ dài hạn của repo</i>"]
    MAP -. "lần phân tích sau đọc trước" .-> E
```

Ví dụ một mục trong `02-evidence.md`:

````markdown
### E3: Tổng tiền giỏ hàng tính bằng tổng giá × số lượng, chưa có thuế
- Nguồn: `src/cart/useCartTotal.ts:41-42`
- Trích:
```ts
const total = items.reduce((s, i) => s + i.price * i.qty, 0)
return { total }
```
- Độ chắc: đã đọc
````

Script P4a mở `src/cart/useCartTotal.ts`, xem dòng 38–45 (cho lệch 3 dòng), và kiểm từng dòng trích đoạn có mặt ở đó không.

## 7. Self-improvement: learning đi đâu, khi nào agent thật sự thay đổi

```mermaid
flowchart TD
    subgraph USE["Mỗi lần dùng (do skill dặn)"]
        S1["Bạn sửa 'Cách hiểu task'<br/>hoặc hỏi lại 'X là gì?'"] --> W
        S2["Script báo trích dẫn sai"] --> W
        S3["Reviewer bắt lỗi"] --> W
        S4["Retro: so với diff thật"] --> W
        W["learnings.py add"]
    end

    W -->|"lỗi về cách làm"| ML[("my-agent/.learnings/code-analyst/<br/>mỗi learning 1 file")]
    W -->|"kiến thức về repo"| RL[(".analysis/.learnings/")]

    subgraph MANUAL["Thủ công: bạn gọi trong repo my-agent"]
        RV["/self-improvement review code-analyst"]
        RV --> ST["stats: gom theo Pattern-Key<br/>lặp ≥ 3 lần, ≥ 2 task, 30 ngày"]
        ST --> PR["đề xuất sửa skill / checklist"]
        PR --> OK{"Bạn duyệt?"}
    end

    ML --> RV
    OK -->|"có"| MERGE["merge → skill mới"]
    OK -->|"không"| WF["wont_fix"]
    MERGE -->|"symlink: mọi session mới dùng ngay"| NEXT(["Lần dùng sau tốt hơn"])

    RL -->|"retro đề xuất, bạn duyệt"| MAP[("REPO_MAP.md")]
    MAP --> NEXT
```

Ba điều cần nhớ:
1. **Trong lúc làm task, agent chỉ ghi learning, không tự sửa mình.** Learning ghi vào không làm đổi hành vi ngay.
2. **Agent chỉ thay đổi khi bạn chạy `review` và duyệt.**
3. Learning về **cách làm** luôn đổ về `my-agent`, dù đang làm ở repo nào. Script tự tìm đường qua symlink.

## 8. Ví dụ từ góc nhìn của bạn

> **Bạn:** `/code-analyst thêm mã giảm giá vào giỏ hàng, ticket SHOP-123`
>
> **Claude:** P0: đã ghi `.analysis/shop-123-coupon/01-intake.md`. P1: đang giao code-recon dò code…
>
> **Claude:** Recon xong: 9 file liên quan, 14 bằng chứng.
>
> **Cách hiểu task:** thêm ô nhập mã giảm giá ở trang giỏ hàng, giảm trên tổng tiền, cho khách mua lẻ. Code hiện chưa có khái niệm thuế, nhưng ticket nhắc VAT sắp có, nên thứ tự giảm giá và thuế cần chốt ngay. Sai chỗ nào thì sửa giúp.
>
> **A1. Mã giảm giá trừ vào giá trước thuế hay sau thuế?**
> *Vì sao quan trọng:* lệch 2k trên mỗi đơn 100k, sửa sau phải sửa cả dữ liệu đơn cũ.
> *Đề xuất: A*, vì thuế thường tính trên giá đã giảm.
> *Hiện trạng:* tổng tiền tính trong hook `useCartTotal` (hàm React tính tổng tiền ở trang giỏ hàng)…
>
> | | Lựa chọn | Hệ quả |
> |---|---|---|
> | A | Trước thuế | khách trả 88k |
> | B | Sau thuế | khách trả 90k |
>
> **A2.** …
>
> **Bạn:** ok hết
>
> **Claude:** Đã chốt: A1 → giảm giá trừ trước thuế, áp ở `useCartTotal`. A2 → … Đang thiết kế…
>
> **Claude:** Xong. Thực trạng: … Phương án: sửa ít nhất (2 file) / sạch nhất (tách `pricing` module, 6 file) / cân bằng (4 file), đề xuất cân bằng vì … Rủi ro: `useCartTotal` còn được dùng ở trang checkout … Báo cáo: `.analysis/shop-123-coupon/04-report.md`. Task này nhiều PR, nên chạy `/code-planner shop-123-coupon`.

## 9. code-planner

Task khá lớn trở lên thì sau khi có báo cáo, chạy `/code-planner <slug>`. Planner dùng chung thư mục `.analysis/<slug>/`, chung script kiểm trích dẫn và chung learning với `code-analyst`.

```mermaid
flowchart TD
    REP[("04-report.md<br/>status: reviewed")] --> C0
    C0["P0 Kiểm đầu vào<br/>báo cáo đã review? nhóm A đã chốt?<br/>code có đổi từ repo_commit?"] -->|"thiếu"| BACK(["Bảo bạn chạy<br/>/code-analyst continue"])
    C0 -->|"đủ"| C1["P1 Dàn ý 3–7 pha<br/>mỗi pha ~1 PR, deploy riêng được"]
    C1 --> W[["⏸ Bạn duyệt dàn ý"]]
    W -->|"sửa"| C1
    W -->|"ok"| C2["P2 Chi tiết từng pha<br/>file · interface · bước · test · kiểm · rollback"]
    C2 --> C3A["P3a verify_citations.py"]
    C3A --> C3B["P3b tự kiểm 6 điểm"]
    C3B --> C3C["P3c plan-reviewer"]
    C3C -->|"blocker (tối đa 2 vòng)"| C2
    C3C -->|"pass"| PLAN[("05-plan.md<br/>status: reviewed")]
    PLAN --> NEXT["/code-planner next &lt;slug&gt;<br/>in brief của pha tiếp theo"]
    NEXT --> IMPL["Conversation khác làm pha đó<br/>đánh dấu checkbox, ghi 'Thay đổi so với kế hoạch'"]
    IMPL -->|"còn pha"| NEXT
    IMPL -->|"xong hết"| RETRO["/code-analyst retro &lt;slug&gt;"]
```

Điểm dừng chờ bạn: **duyệt dàn ý** ở P1. Luật chia pha và nội dung từng pha: [code-planner.md](code-planner.md).
