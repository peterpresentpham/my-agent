# Bàn giao: skill `draw-mermaid`

> **Mục đích:** ghi lại cách skill hoạt động, việc đã làm và việc còn lại. · **Cập nhật:** 2026-12-20 · **Liên quan:** [SKILL.md](../../.claude/skills/draw-mermaid/SKILL.md), [AGENTS.md](../../AGENTS.md)

Trạng thái: **đã hoàn thiện theo kế hoạch, chưa xem thử trên GitHub thật.**

## 1. Người dùng cần gì

- Một skill **nhỏ**: vẽ hoặc sắp xếp lại Mermaid cho dễ nhìn, ít đường cắt nhau, ô có liên kết nằm gần nhau.
- Nơi xem (GitHub, file md) **chỉ có code Mermaid**, không cài thêm được gì.
- Không cần tuyệt đối: chỉnh được bằng code thì chỉnh, không được thì thôi.
- Group chồng nhau vẽ bằng ô `:::group` nối nét chấm tới thành viên, không dùng `venn-beta`.

## 2. Các file

| File | Nội dung |
|---|---|
| `.claude/skills/draw-mermaid/SKILL.md` | Các bước, quy tắc vẽ, việc cần làm khi đổi thứ tự chưa đủ |
| `.claude/skills/draw-mermaid/scripts/tidy_mermaid.mjs` | Vẽ bằng Chrome, đếm đường cắt nhau, đổi thứ tự dòng, xuất ảnh |
| `scripts/test_tidy_mermaid.mjs` | Test, chạy bằng `node --test scripts/test_tidy_mermaid.mjs` |

## 3. Cách script hoạt động

Bộ xếp hình của Mermaid dựa một phần vào thứ tự dòng, nên đổi thứ tự là đổi được hình mà không đổi nội dung.

1. Vẽ bản gốc bằng cả dagre và ELK. Chưa biết GitHub dùng bản nào nên tính điểm cả hai.
2. Điểm = số cặp đường cắt nhau + 2 × số lần đường đè lên ô không liên quan. Bằng điểm thì chọn bản có tổng chiều dài đường nối ngắn hơn.
3. Thử trước thứ tự lấy từ vị trí các ô trong hình ELK, rồi hình dagre.
4. Còn rối thì tráo ngẫu nhiên các dòng cùng loại, cùng `subgraph`, cho tới khi hết thời gian.
5. Bỏ thứ tự nào làm Mermaid đọc ra ô, chữ, đường nối, kiểu nét hoặc thành viên `subgraph` khác bản gốc.

## 4. Đã chốt và đã sửa

- **Giữ Node:** Mermaid chỉ chạy trong JavaScript. Ngoại lệ đã ghi trong `AGENTS.md`.
- **Mượn thư viện** ở `~/Documents/personal/experiment-web/node_modules`; đổi bằng `--modules` hoặc `MERMAID_MODULES`.
- **Lỗi `linkStyle` với link viết liền (`a-->b`):** đã sửa ở cả bước nhận dạng đường nối lẫn bước so nội dung.
- **Đếm thừa "đè lên ô" với ô hình thoi:** đã sửa, không tính ô ở hai đầu của chính đường nối đó. Hai đầu lấy từ dữ liệu Mermaid đã đọc, không đoán từ tên, nên id như `user` và `user_db` không bị nhầm.
- **Comment `%%`:** dòng ngay dưới comment đứng yên, các dòng khác chỉ đổi chỗ trong phần giữa hai comment. Vì vậy sơ đồ nhiều comment sắp gọn được ít hơn.
- **Sơ đồ tự ghi `layout`:** vẫn đo bằng cả hai bộ xếp hình, nhờ khoá `layout` trong cấu hình `secure` của Mermaid.

## 5. Còn lại

- Xem thử trên GitHub thật. Khối `mermaid` chỉ có chữ `info` sẽ hiện phiên bản GitHub đang dùng.
- Để sau nếu cần: cho `flow-analyst` dùng skill này.
- `my-stuff/knowledge/so-do.md` đã được sắp gọn bằng tay, còn 1 chỗ cắt ở dagre. Người dùng chưa trả lời có muốn thay bằng bản 0 chỗ cắt hay không.

## 6. Sơ đồ để thử

Bản gốc của sơ đồ IAM, trước khi sắp gọn. Chạy lại phải về 0 ở cả hai bộ xếp hình (khoảng 27 giây ở lần đo).

```mermaid
flowchart TD
    p4["`Policy1<br/><span style='font-size:12px'>(*identity-based*)</span>`"]
    p1["`Policy2<br/><span style='font-size:12px'>(*identity-based*)</span>`"]
    p3["`Policy3<br/><span style='font-size:12px'>(*identity-based*)</span>`"]
    p2["`Policy4<br/><span style='font-size:12px'>(*identity-based*)</span>`"]
    g1(["Group1"])
    g3(["Group3"])
    g2(["Group2"])
    u1["IAM user1"]
    u2["IAM user2"]
    u3["IAM user3"]
    u4["IAM user4"]
    n1["Resource1"]
    n2["`Policy5 (principal IAM user1, IAM user3)<br/><span style='font-size:12px'>(*resource-based*)</span>`"]
    subgraph acc2["Another account"]
        n3["Resource2"]
        n4["`Policy6 (principal IAM user4)<br/><span style='font-size:12px'>(*resource-based*)</span>`"]
    end
    n5["`Policy7 (used for access to Resource2 from another account)<br/><span style='font-size:12px'>(*identity-based*)</span>`"]
    n6["`Policy3.1 (prevent IAM user3 from using Resource1)<br/><span style='font-size:12px'>(*identity-based*)</span>`"]
    n8["Role1"]
    n9["Resource3"]
    n10["`Policy8 - trust policy (principal IAM user1, allow assume Role1)<br/><span style='font-size:12px'>(*resource-based*)</span>`"]
    n11["`Policy9 - permission policy (allow Role1 to use Resource3)<br/><span style='font-size:12px'>(*identity-based*)</span>`"]
    p4 --> u1
    p1 --> g1
    p3 --> g3
    p2 --> g2
    g1 -.-|"thành viên"| u1
    g1 -.-|"thành viên"| u2
    g3 -.-|"thành viên"| u2
    g3 -.-|"thành viên"| u3
    g2 -.-|"thành viên"| u3
    g2 -.-|"thành viên"| u4
    n2 --> n1
    u1 -->|"Can use"| n1
    u3 -->|"Can't use"| n1
    n4 --> n3
    n5 --> u4
    u4 -->|"Can use"| n3
    n6 --> u3
    u2 -->|"Can't use"| n1
    n10 --> n8
    u1 -->|"assume"| n8
    n8 -->|"Can use"| n9
    n11 --> n8
    classDef group fill:transparent,stroke-dasharray:6 4
    class g1,g2,g3 group
    style acc2 stroke-dasharray:6 4,fill:transparent,stroke:#ea580c
```
