# code-planner

Biến báo cáo của [code-analyst](code-analyst.md) thành kế hoạch gồm các pha merge và deploy riêng được. Dùng cho task khá lớn trở lên; task nhỏ thì làm thẳng từ báo cáo.

```
/code-planner <slug>            # lập kế hoạch
/code-planner continue <slug>   # làm tiếp sau khi duyệt dàn ý
/code-planner next <slug>       # in brief của pha tiếp theo
```

Cách dùng chi tiết: [GUIDE](../GUIDE.md#4-using-code-planner).

## Cách chạy

```mermaid
flowchart TD
    C0["P0 Kiểm đầu vào<br/>báo cáo đạt chưa, code có đổi không"]
    C1["P1 Dàn ý<br/>3–7 pha"]
    OK[["⏸ Bạn duyệt dàn ý"]]
    C2["P2 Chi tiết từng pha"]
    C3["P3 Kiểm<br/>script, tự kiểm, plan-reviewer"]
    PLAN(["05-plan.md"])
    C0 --> C1
    C1 --> OK
    OK -->|"đồng ý"| C2
    C2 --> C3
    C3 -->|"đạt"| PLAN
```

- **P0** cần báo cáo `reviewed`, câu hỏi đã chốt và phương án đã chọn. Báo cáo mới `checked` thì agent dừng để bạn chọn: chạy reviewer, nâng mức, hay cứ lập kế hoạch.
- **P1** dừng chờ duyệt, vì sửa dàn ý rẻ hơn nhiều so với sửa kế hoạch chi tiết.
- **P3** có tối đa 2 vòng review.

## Kết quả

`.analysis/<slug>/05-plan.md`, viết cho người **chưa đọc báo cáo và chưa đọc code**. Mỗi pha có: mục tiêu, file, interface, các bước, test, lệnh kiểm, rollback, "xong khi".

Khi triển khai:
1. Chạy `/code-planner next <slug>`, dán brief sang conversation khác. Mỗi pha một conversation.
2. Làm khác kế hoạch thì ghi vào "Thay đổi so với kế hoạch".
3. Xong hết thì chạy `/code-analyst retro <slug>`.

## Luật chia pha

- Mỗi pha khoảng 1 PR, tối đa ~400 dòng diff, và hệ thống vẫn chạy đúng nếu dừng ở đó.
- Phần rủi ro làm trước: điều chưa chắc, tích hợp ngoài, đổi dữ liệu.
- Đổi DB hoặc API công khai: thêm cái mới → ghi cả hai nơi → backfill và đối soát → chuyển chỗ đọc → xoá cái cũ.
- Hơn 7 pha thì tách milestone và chỉ viết chi tiết milestone đầu.

## Cơ chế chống sai

| Dễ sai | Cách chặn |
|---|---|
| Viết sẵn code thay cho kế hoạch | Chỉ ghi chữ ký, tên test, assertion, diff ngắn |
| Câu bỏ ngỏ như "xử lý edge case" | Mỗi bước chỉ có một cách hiểu; tự kiểm quét các cụm này |
| Tên, kiểu lệch giữa các pha | Mục Interface ghi pha dùng gì và tạo ra gì |
| Bỏ quên dữ liệu dạng cũ | Ghi pha nào nhận cả hai dạng, pha nào bỏ dạng cũ; có test chạy lại một mục cũ |
| Dựa vào hành vi chưa đọc | Phải trích dẫn, hoặc thành một bước kiểm |
| Luật mới sai ở ca biên | Tính thử từng giá trị test theo luật trước khi ghi |

## Tuỳ chỉnh

Đường dẫn tính từ `.claude/skills/`.

| Muốn đổi | Sửa |
|---|---|
| Luật chia pha, nội dung pha, tự kiểm, brief | `code-planner/SKILL.md` |
| Bố cục kế hoạch | `code-planner/templates/05-plan.md` |
| Những gì reviewer kiểm | `../agents/plan-reviewer.md` |
| Danh sách loại lỗi `plan.*` | `code-analyst/pattern-keys.md` |

Learning ghi chung với `code-analyst`.
