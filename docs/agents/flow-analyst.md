# flow-analyst

Giải thích **một luồng đang chạy thế nào**: bắt đầu từ một điểm đầu vào, đi theo dữ liệu từng chặng, nói rõ mỗi chặng giao tiếp bằng cơ chế gì. Chỉ mô tả hiện trạng và rủi ro, không đề xuất sửa.

```
/flow-analyst <điểm đầu vào hoặc câu hỏi>
/flow-analyst                   # liệt kê điểm đầu vào để chọn
/flow-analyst <slug>            # làm tiếp một tài liệu
/flow-analyst review <slug>     # chạy lại reviewer
```

Cách dùng chi tiết: [GUIDE](../GUIDE.md#6-using-flow-analyst).

## Cách chạy

```mermaid
flowchart TD
    S1["1. Tìm điểm đầu vào<br/>và trace cũ liên quan"]
    S2["2. Dò từng chặng<br/>8 câu hỏi mỗi chặng"]
    S3["3. Đối chiếu<br/>tài liệu, cấu hình, phụ thuộc ngoài"]
    S4["4. Viết<br/>rà khái niệm, rà rủi ro"]
    S5["5. Kiểm bằng script"]
    NEW{"Tài liệu mới?"}
    RV["flow-reviewer soát"]
    DONE(["Tài liệu"])
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
    S5 --> NEW
    NEW -->|"có"| RV
    NEW -->|"không"| DONE
    RV --> DONE
```

- **Trace cũ** chỉ cho biết nên nhìn ở đâu; code hiện tại quyết định điều gì đúng. Cùng luồng thì cập nhật file cũ, không tạo file thứ hai.
- **8 câu hỏi:** ở đâu, làm gì, chuyển tiếp bằng cơ chế nào, lưu gì, hiệu ứng phụ, khi lỗi, đồng thời và nhất quán, pattern và khái niệm.
- Agent chỉ dừng hỏi khi có nhiều điểm đầu vào dẫn tới các luồng khác nhau.

## Kết quả

`.analysis/traces/<slug>.md`: tóm tắt, khái niệm then chốt, sơ đồ và bảng các bước, khi lỗi, phụ thuộc ngoài, so với tài liệu của repo, rủi ro, phần chưa đi tới, bằng chứng.

Sau đó bạn lái tiếp trong chat: "đào sâu bước 3", "đi nhánh retry", "chỗ này sai". [impact-analyst](impact-analyst.md) cũng dùng các trace này. `code-analyst` thì không: nó có thẻ riêng trong `.analysis/kb/`.

## Cơ chế chống sai

| Dễ sai | Cách chặn |
|---|---|
| Viết "A gọi B" chung chung | Bộ từ vựng cơ chế có thuộc tính bắt buộc; `trace_lint.py` kiểm mũi tên và cột "Giao tiếp" |
| Tả dài mà không gọi tên vấn đề | Bảng khái niệm kèm dấu hiệu trong code: race condition, dual write, eventual consistency… |
| Báo rủi ro mà code đã chặn | Phải dựng được đường chạy tới hậu quả và tìm thứ chặn được |
| Tin vào trace đã cũ | `trace_reuse.py` so từng chỗ trích dẫn với code hiện tại |
| Trích dẫn sai | `verify_citations.py` |

## Tuỳ chỉnh

Đường dẫn tính từ `.claude/skills/flow-analyst/`.

| Muốn đổi | Sửa | Nhớ |
|---|---|---|
| Quy trình, khi nào hỏi hoặc dùng lại trace | `SKILL.md` | |
| Câu hỏi, cơ chế, pattern, khái niệm | `reference.md` mục 1–4 | Cơ chế và khái niệm mới phải thêm vào khối `lint:` cuối file |
| Giọng văn, sơ đồ | `reference.md` mục 5–6 | |
| Bố cục tài liệu | `templates/trace.md` | Sửa cả `templates/example.md` |
| Cách tìm và so trace cũ | `scripts/trace_reuse.py` | `impact-analyst` cũng dùng file này |
| Những gì reviewer kiểm | `../../agents/flow-reviewer.md` | |

Sửa xong, chạy từ gốc repo: `python3 scripts/test_trace_lint.py`, `python3 scripts/test_trace_reuse.py`. Nếu sửa `trace_reuse.py` thì chạy thêm `python3 scripts/test_impact_scope.py`.

Agent này không có self-improvement: bạn đánh giá kết quả và quyết định sửa gì. Chỉ thêm quy tắc chung; lỗi riêng của một repo thì sửa trong trace của repo đó.
