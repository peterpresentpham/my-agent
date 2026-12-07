# Luồng hoạt động của code-analyst và code-planner

> **Mục đích:** chuyện gì thực sự xảy ra khi bạn gõ `/code-analyst` hay `/code-planner`: ai làm gì, chạy ở đâu, file nào được tạo, chỗ nào AI phán đoán, chỗ nào code chạy chắc chắn. · **Cập nhật:** 2026-12-03 · **Liên quan:** [thiết kế code-analyst](code-analyst.md), [thiết kế code-planner](code-planner.md), [hướng dẫn](../HUONG-DAN.md)

Sơ đồ viết bằng [Mermaid](https://github.com/mermaid-js/mermaid). GitHub và VS Code tự vẽ thành hình (VS Code cần extension xem trước Markdown có hỗ trợ Mermaid).

## 1. Ý tưởng cốt lõi

- `code-analyst` **không phải chương trình chạy riêng**. Nó là một **bản hướng dẫn** (`SKILL.md`) mà Claude trong conversation của bạn đọc rồi làm theo.
- Phân tích đi theo **luồng dữ liệu**: dữ liệu vào từ đâu, được xử lý thế nào, lưu ở đâu, kéo theo hiệu ứng phụ gì, ai đọc lại.
- **Độ sâu theo kích thước task** (nhỏ / vừa / lớn): task nhỏ không gọi subagent, không có reviewer.
- Mỗi task để lại **thẻ luồng** trong `.analysis/kb/`. Task sau dùng lại thẻ sau khi script xác nhận thẻ còn khớp code, nên càng về sau càng đọc ít.
- Mọi kết quả được **ghi ra file** trong repo đang phân tích: dừng giữa chừng, làm tiếp ở conversation khác, hay giao cho người khác đều được.
- Có **3 script Python** chạy chắc chắn, không phụ thuộc AI: kiểm trích dẫn, kiểm độ mới của thẻ luồng, ghi learning.

## 2. Các thành phần

```mermaid
flowchart TB
    U(["👤 Bạn"])

    subgraph S["Conversation của bạn"]
        C["Claude<br/>làm theo skill code-analyst / code-planner"]
    end

    subgraph SUB["Subagent: context riêng, chỉ nhận đúng phần được giao"]
        R["code-recon<br/>dò luồng, ghi sổ bằng chứng<br/>(mức vừa, lớn)"]
        V["analysis-reviewer<br/>soát báo cáo (mức lớn)"]
        PR["plan-reviewer<br/>soát kế hoạch"]
    end

    subgraph SC["Script Python: chạy chắc chắn"]
        KC["kb_check.py<br/>thẻ luồng còn khớp code?"]
        VC["verify_citations.py<br/>kiểm file:dòng + trích đoạn"]
        LP["learnings.py<br/>ghi / thống kê learning"]
    end

    subgraph FT["Repo đang phân tích"]
        CODE[("Code")]
        KB[(".analysis/kb/<br/>INDEX.md + flows/*.md")]
        AN[(".analysis/&lt;slug&gt;/<br/>01 → 05 .md")]
        RL[(".analysis/.learnings/")]
    end

    subgraph FM["Repo my-agent"]
        SK[("Skill, subagent, template")]
        ML[(".learnings/code-analyst/")]
    end

    U <-->|"giao task, trả lời, duyệt"| C
    SK -.->|"nạp hướng dẫn"| C
    C -->|"giao việc"| R & V & PR
    R & C -->|"đọc"| KB
    R & C -->|"chạy"| KC
    KC -->|"so với"| CODE
    R -->|"đọc"| CODE
    R -->|"ghi"| AN
    V & PR -->|"đọc"| CODE & AN
    C -->|"ghi"| AN & KB
    C -->|"chạy"| VC
    VC -->|"so với"| CODE
    C -->|"chạy"| LP
    LP --> ML & RL
```

| Thành phần | Là gì | Được làm gì |
|---|---|---|
| **Claude trong conversation** | Claude bạn đang chat cùng | Điều phối, tự dò ở mức nhỏ, hỏi bạn, viết báo cáo, ghi thẻ luồng, viết kế hoạch |
| **code-recon** | Subagent, context trống, nạp skill `code-recon` | Đọc code và thẻ; chỉ được ghi vào `.analysis/<slug>/` |
| **analysis-reviewer**, **plan-reviewer** | Subagent, context trống | Đọc code, báo cáo, kế hoạch; không sửa gì |
| **kb_check.py** | Script | Báo thẻ `fresh` / `changed` / `stale` / `broken`; tự dời số dòng; đánh dấu thẻ đã kiểm ở commit nào |
| **verify_citations.py** | Script | Kiểm mọi `file:dòng` và đoạn code trích khớp file thật |
| **learnings.py** | Script | Ghi learning thành file, thống kê theo loại lỗi |

**Vì sao cần subagent ở mức vừa và lớn?** Subagent bắt đầu với context trống, đọc 15–30 file nhưng chỉ trả về bản tóm tắt khoảng 30 dòng, nên conversation chính không bị đầy. Ở mức nhỏ chỉ đọc vài file, khởi động subagent lại tốn hơn, nên Claude chính tự làm. Reviewer *không biết* Claude chính đã nghĩ gì, nên đánh giá khách quan hơn.

## 3. Một lần chạy code-analyst (mức vừa)

```mermaid
sequenceDiagram
    autonumber
    actor U as Bạn
    participant C as Claude (conversation)
    participant KC as kb_check.py
    participant R as code-recon
    participant VC as verify_citations.py
    participant F as .analysis/

    U->>C: /code-analyst thêm mã giảm giá vào giỏ hàng
    Note over C: P0 Intake
    C->>F: đọc kb/INDEX.md → có thẻ "tinh-tong-gio-hang"
    C->>F: 01-intake.md (mức vừa, thẻ liên quan, điểm neo)
    C->>U: "Mức vừa vì đụng 2 module. Hiểu là: …"

    Note over C,R: P1 Recon
    C->>R: mục tiêu 1 dòng + mức + thẻ liên quan (không đưa hướng làm)
    R->>KC: kiểm thẻ
    KC-->>R: changed: cart/total.ts đổi, đoạn trích còn (đã dời dòng)
    R->>R: đọc git diff của cart/total.ts, đọc chỗ sẽ sửa,<br/>dò phần luồng chưa có thẻ (checkout), grep nơi dùng
    R->>F: 02-evidence.md (Luồng, nơi dùng vùng sẽ đổi, E1, E2…)
    R->>VC: tự kiểm sổ bằng chứng
    R-->>C: tóm tắt ≤ 30 dòng

    Note over C: P2 Clarify: chỉ khi cần
    C->>U: 1. Giảm trước hay sau thuế? A/B, đề xuất A
    rect rgb(255, 240, 200)
    Note over U,C: ⏸ DỪNG, chờ bạn trả lời
    U->>C: ok
    end
    C->>F: 03-questions.md: Trả lời + Đã chốt

    Note over C: P3 Design
    C->>F: 04-report.md (sơ đồ luồng, phương án, giải pháp, ảnh hưởng, giả định)

    Note over C: P4 Verify
    C->>VC: kiểm 02, 03, 04
    C->>C: tự soát → status: checked

    Note over C: P5 Lưu kb
    C->>F: cập nhật thẻ tinh-tong-gio-hang, tạo thẻ thanh-toan, sửa INDEX
    C->>KC: --fix --touch → fresh

    C->>U: luồng hiện tại, giải pháp, rủi ro, chưa kiểm gì, đường dẫn báo cáo
```

Mức nhỏ: bước 6–11 do Claude chính tự làm. Mức lớn: có thể nhiều `code-recon` song song, và sau P4a có `analysis-reviewer` (tối đa 2 vòng), xong thì `status: reviewed`.

## 4. Các pha và điểm dừng

```mermaid
flowchart TD
    START(["/code-analyst"]) --> MODE{"Lệnh?"}
    MODE -->|"task mới"| P0
    MODE -->|"continue &lt;slug&gt;"| RESUME["Đọc .analysis/&lt;slug&gt;/<br/>xác định pha đang dở"]
    MODE -->|"lớn &lt;slug&gt;"| UP["Nâng lên mức lớn:<br/>dò phần chưa đọc, rồi P2→P5"]
    MODE -->|"retro &lt;slug&gt;"| RETRO

    RESUME --> P2 & P3 & P5

    P0["P0 Intake: đọc kb/INDEX.md<br/>và luật repo (AGENTS.md),<br/>chọn mức, 01-intake.md"] --> ANCHOR{"Có thẻ<br/>hoặc điểm neo?"}
    ANCHOR -->|"không"| ASKW[["⏸ Hỏi bạn code nằm ở đâu"]] --> P1
    ANCHOR -->|"có"| P1["P1 Recon<br/>nhỏ: tự dò · vừa/lớn: subagent<br/>02-evidence.md"]

    P1 --> P2{"P2: có điều code không<br/>trả lời được mà đổi giải pháp?"}
    P2 -->|"không"| P3
    P2 -->|"có"| WAIT[["⏸ Hỏi trong chat, chờ bạn"]]
    WAIT --> NEWAREA{"Câu trả lời mở<br/>vùng code mới?"}
    NEWAREA -->|"có"| P1
    NEWAREA -->|"không"| P3

    P3["P3 Design<br/>04-report.md"] --> P4A["P4a verify_citations.py"]
    P4A -->|"lỗi"| FIX1["sửa trích dẫn<br/>+ ghi learning"] --> P4A
    P4A -->|"OK"| LV{"Mức?"}
    LV -->|"nhỏ, vừa"| SELF["Tự soát<br/>status: checked"]
    LV -->|"lớn"| P4B["analysis-reviewer"]
    P4B -->|"blocker (tối đa 2 vòng)"| P3
    P4B -->|"pass: status: reviewed"| P5
    SELF --> P5["P5 Lưu kb<br/>thẻ luồng + INDEX + kb_check --touch"]
    P5 --> DONE(["Kết quả cho bạn"])

    DONE -. "task lớn" .-> PLAN["/code-planner (mục 9)"]
    DONE -. "sau khi task đã code xong" .-> RETRO["Retro<br/>so báo cáo, kế hoạch với diff thật"]
    RETRO --> LEARN[("ghi learning<br/>+ sửa thẻ luồng")]
```

Có tối đa **hai điểm dừng chờ bạn**, và thường là không có điểm nào:
- P0: không có thẻ và không tìm được chỗ bắt đầu, nên agent hỏi bạn code nằm ở đâu.
- P2: có điều code không trả lời được mà làm đổi giải pháp, đổi một luồng đang chạy, đảo hành vi cố ý, đụng tiền/quyền/dữ liệu/API công khai, hoặc phạm vi chưa rõ.

Bảng chi tiết từng pha và từng mức: [code-analyst.md, mục 4](code-analyst.md#4-các-pha).

## 5. Phần nào chắc chắn, phần nào phụ thuộc AI

```mermaid
flowchart LR
    subgraph DET["✅ Chạy chắc chắn (code)"]
        D1["verify_citations.py:<br/>trích dẫn sai là bị bắt"]
        D2["kb_check.py:<br/>thẻ lệch code là bị bắt"]
        D3["learnings.py:<br/>format, ID, che secret"]
        D4["Giới hạn tool của subagent:<br/>reviewer không có quyền sửa file"]
    end
    subgraph AI["⚠️ Phụ thuộc AI làm theo hướng dẫn"]
        A1["Đi đủ luồng, tìm đủ nơi dùng"]
        A2["Chọn đúng mức"]
        A3["Chỉ hỏi đúng câu cần hỏi"]
        A4["Đọc diff khi thẻ changed"]
        A5["Nhớ gọi script, nhớ lưu kb"]
        A6["Phương án và giải pháp hợp lý"]
    end
```

- `verify_citations.py` **chỉ bắt được trích dẫn bịa hoặc sai dòng**. Nó không biết kết luận rút ra từ đoạn code đó có đúng không; ở mức lớn việc đó là của reviewer, mà reviewer cũng là AI.
- `kb_check.py` biết đoạn trích trong thẻ còn trong code hay không, nhưng **không biết code mới chen vào giữa các bước** (ví dụ thêm một event). Vì vậy khi thẻ `changed`, agent phải đọc cả diff; và chỗ sẽ sửa luôn được đọc lại.
- Các mục bên phải có thể bị bỏ qua, nhất là "nhớ ghi learning". Hook (chưa làm, xem [code-analyst.md, mục 8](code-analyst.md#8-trạng-thái-và-việc-còn-lại)) sẽ biến vài mục này thành chạy chắc chắn.

## 6. File được tạo ra

```mermaid
flowchart LR
    KB[("kb/INDEX.md<br/>kb/flows/*.md")] -. "đọc trước, kb_check" .-> I
    T["Task của bạn"] --> I["01-intake.md<br/><i>cách hiểu, mức, thẻ liên quan</i>"]
    I --> E["02-evidence.md<br/><i>Luồng, nơi dùng, E1, E2…</i>"]
    E --> Q["03-questions.md<br/><i>chỉ khi cần hỏi</i>"]
    E --> RP["04-report.md<br/><i>luồng hiện tại, phương án, giải pháp</i>"]
    Q --> RP
    E -->|"P5"| KB
    RP --> PL["05-plan.md<br/><i>kế hoạch theo pha (task lớn)</i>"]
    RP --> IMPL["Bạn hoặc AI khác làm"]
    PL --> IMPL
    IMPL --> RETRO["retro: so với diff thật"]
    RETRO -->|"sửa thẻ"| KB
```

Ví dụ một mục trong `02-evidence.md` và trong thẻ luồng (cùng định dạng `Nguồn:` + `Trích:`):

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

`verify_citations.py` mở `src/cart/useCartTotal.ts`, xem dòng 38–45 (cho lệch 3 dòng), và kiểm từng dòng trích đoạn có mặt ở đó không. `kb_check.py` làm thêm một việc: nếu đoạn trích không ở chỗ cũ, nó tìm trong cả file; thấy đúng một chỗ thì báo dời dòng (và sửa, với `--fix`), không thấy thì báo `stale`.

## 7. Self-improvement: learning đi đâu, khi nào agent thật sự thay đổi

```mermaid
flowchart TD
    subgraph USE["Mỗi lần dùng (do skill dặn)"]
        S1["Bạn sửa cách hiểu task, một giả định,<br/>hoặc hỏi lại 'X là gì?'"] --> W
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

    RL -->|"review đề xuất, bạn duyệt"| KB[("thẻ luồng, mục Chỗ hay nhầm")]
    KB --> NEXT
```

Ba điều cần nhớ:
1. **Trong lúc làm task, agent chỉ ghi learning, không tự sửa skill.** Learning ghi vào không làm đổi hành vi ngay. Ghi thẻ luồng là một phần của task, không phải sửa skill.
2. **Skill chỉ thay đổi khi bạn chạy `review` và duyệt.**
3. Learning về **cách làm** luôn đổ về `my-agent`, dù đang làm ở repo nào. Script tự tìm đường qua symlink.

## 8. Ví dụ từ góc nhìn của bạn

> **Bạn:** `/code-analyst thêm mã giảm giá vào giỏ hàng, ticket SHOP-123`
>
> **Claude:** Mức vừa: đụng giỏ hàng và thanh toán. Hiểu là: thêm ô nhập mã ở trang giỏ hàng, giảm trên tổng tiền, cho khách mua lẻ. Có sẵn thẻ luồng "Tính tổng giỏ hàng"; đang giao code-recon dò phần còn thiếu…
>
> **Claude:** Recon xong: thẻ còn đúng (code chỉ dời dòng), đọc thêm 6 file ở luồng thanh toán. Cần hỏi một câu:
>
> **1. Mã giảm giá trừ vào giá trước thuế hay sau thuế?**
> Giỏ hàng hiện chưa tính thuế, nhưng ticket nhắc VAT 10% sắp có; thứ tự này đổi số tiền khách trả.
> - **A.** Trước thuế: đơn 100k, mã 10k, khách trả 99k
> - **B.** Sau thuế: khách trả 100k
>
> Đề xuất: **A**, thuế tính trên giá sau giảm.
>
> **Bạn:** ok
>
> **Claude:** Đã chốt: 1 → giảm trước thuế. Đang thiết kế…
>
> **Claude:** Xong. Luồng hiện tại: nhập giỏ → `useCartTotal` tính tổng → checkout tính lại ở server → lưu `orders.total` → email xác nhận và báo cáo doanh thu đọc lại. Đề xuất sửa ở 4 file … Ảnh hưởng: báo cáo doanh thu đọc `orders.total`, phải thêm cột giảm giá … Giả định: G1 mã chỉ áp cho một đơn … Chưa kiểm: trang admin (chưa đọc). Báo cáo `checked`, chưa có reviewer: muốn chắc hơn thì `/code-analyst lớn shop-123-coupon`. Đã cập nhật 1 thẻ luồng, tạo 1 thẻ mới.

## 9. code-planner

Task khá lớn trở lên thì sau khi có báo cáo, chạy `/code-planner <slug>`. Planner dùng chung thư mục `.analysis/<slug>/`, chung script kiểm trích dẫn và chung learning với `code-analyst`.

```mermaid
flowchart TD
    REP[("04-report.md<br/>reviewed, hoặc checked + bạn đồng ý")] --> C0
    C0["P0 Kiểm đầu vào<br/>báo cáo đã review? câu hỏi đã chốt?<br/>code có đổi từ repo_commit?"] -->|"thiếu"| BACK(["Bảo bạn chạy<br/>/code-analyst continue"])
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
