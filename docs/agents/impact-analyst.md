# impact-analyst

Trả lời một câu hỏi về thay đổi **đã viết**: nó ảnh hưởng tới đâu và có làm hỏng gì không? Tập trung vào thứ diff không hiện ra: dữ liệu cũ, repo khác, job đang chờ, bản app đã cài. Không sửa code.

```
/impact-analyst                     # nhánh hiện tại và phần chưa commit
/impact-analyst 812                 # một PR
/impact-analyst feat/x vào stg      # một nhánh và nhánh đích
/impact-analyst <slug>              # kiểm lại sau khi có commit mới
```

Cách dùng chi tiết: [GUIDE](../GUIDE.md#8-using-impact-analyst).

| Muốn biết | Dùng |
|---|---|
| Các dòng này có lỗi không | `/code-review` của Claude Code |
| Thay đổi này ảnh hưởng tới đâu | `/impact-analyst` |
| Luồng này đang chạy thế nào | [`/flow-analyst`](flow-analyst.md) |
| Task này nên làm thế nào | [`/code-analyst`](code-analyst.md) |

## Cách chạy

```mermaid
flowchart TD
    S1["1. Xác định thay đổi<br/>và nhánh đích"]
    S2["2. Đo phạm vi<br/>impact_scope.py"]
    S3["3. Lập bảng hành vi<br/>trước → sau"]
    S4["4. Chứng minh<br/>hoặc bỏ từng nghi ngờ"]
    S5["5. Viết, kiểm trích dẫn"]
    RISK{"Thay đổi rủi ro?"}
    RV["impact-reviewer soát"]
    DONE(["Kết luận và tài liệu"])
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
    S5 --> RISK
    RISK -->|"có"| RV
    RISK -->|"không"| DONE
    RV --> DONE
```

- **Bước 2** tìm luồng đã có trace bị chạm, và nơi còn dùng tên bị xoá hoặc sửa, kể cả ở repo khác trong workspace.
- **Bước 4** xếp mỗi nghi ngờ vào `Lỗi`, `Cần xác nhận` hoặc `Cần bạn quyết`. Code đã chặn thì bỏ.
- **Reviewer** chạy khi đụng tiền, quyền, dữ liệu cá nhân, schema, khoá, định dạng message, hợp đồng giữa các repo; khi có lỗi `chặn merge`; hoặc khi bạn yêu cầu.

## Kết quả

`.analysis/impacts/<slug>.md`. Dòng kết luận luôn đủ ba phần, ví dụ:

> 1 lỗi chặn merge · 1 điểm cần xác nhận trên production · chưa chạy test, chưa xem repo mobile

Kết luận chỉ đúng cho `base` và `head` ghi trong tài liệu.

## Cơ chế chống sai

| Dễ sai | Cách chặn |
|---|---|
| Chỉ nhìn diff | `checklist.md` hỏi về dữ liệu đã có, nơi phụ thuộc, deploy, rollback |
| Đọc nhầm nhánh | `impact_scope.py snapshot` tạo bản sao tạm, không đụng code đang làm dở |
| Báo sai hoặc báo lỗi cũ | Phải có đường chạy tới kết quả sai, và xem nhánh đích đã có lỗi đó chưa |
| Coi "chưa kiểm" là an toàn | Mục "Chưa kiểm" là bắt buộc |
| Người viết và người soát cùng sót | Reviewer tự lập danh sách ảnh hưởng trước khi đọc tài liệu |

## Tuỳ chỉnh

Đường dẫn tính từ `.claude/skills/impact-analyst/`.

| Muốn đổi | Sửa | Nhớ |
|---|---|---|
| Câu hỏi cho mỗi thay đổi | `checklist.md` | Luật riêng của một repo thì ghi vào `AGENTS.md` của repo đó |
| Quy trình, mức độ, khi nào chạy reviewer | `SKILL.md` | Đổi mức độ thì sửa cả template |
| Bố cục tài liệu | `templates/impact.md` | |
| Loại tên được tìm, từ bỏ qua | `scripts/impact_scope.py` | Chạy `python3 scripts/test_impact_scope.py` từ gốc repo |
| Những gì reviewer kiểm | `../../agents/impact-reviewer.md` | |

## Giới hạn

- Script so theo chữ: sót tên ghép lúc chạy, báo cả tên trùng. Kết quả trống không có nghĩa là không ảnh hưởng.
- Không có self-improvement. Cách thử tốt nhất: chạy trên một commit đã merge rồi phải sửa tiếp, không nói trước lỗi ở đâu, xem nó có tìm ra không.
