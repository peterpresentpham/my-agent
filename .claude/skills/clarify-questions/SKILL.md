---
name: clarify-questions
description: Quy tắc viết câu hỏi làm rõ yêu cầu cho người dùng sao cho đúng câu cần hỏi, ít mà trúng, và tự đủ nghĩa (người đọc không cần xem code hay lịch sử chat vẫn hiểu và trả lời được). Dùng mỗi khi agent cần hỏi lại người dùng trước khi thiết kế hoặc làm một task mơ hồ.
---

# clarify-questions

## Luật 1: chỉ hỏi khi đủ 2 điều kiện

Một điểm mơ hồ chỉ thành câu hỏi khi **cả hai** đều đúng:
1. **Không tự trả lời được** từ code, docs, git history, ticket. Phải tìm trước rồi mới hỏi.
2. **Các câu trả lời khác nhau dẫn tới giải pháp khác nhau.** Trả lời kiểu nào cũng làm như nhau thì không hỏi.

Chỉ đúng điều kiện 2 nhưng có cách mặc định hợp lý, rủi ro thấp? Đưa vào **nhóm B (giả định)**, không vào nhóm A.

Thường là câu hỏi đáng hỏi: quy tắc nghiệp vụ, ý định sản phẩm, ưu tiên giữa các mục tiêu xung đột, hệ thống nằm ngoài repo, phạm vi (làm tới đâu), dữ liệu cũ xử lý thế nào, tương thích ngược.

Thường là câu hỏi **không** nên hỏi: những gì code đã cho thấy (framework, pattern, tên bảng); sở thích code style; chuyện nhỏ đảo ngược được dễ dàng.

## Luật 2: tự đủ nghĩa

Người đọc **chưa thấy** những gì mày đã đọc. Viết cho một người hiểu sản phẩm nhưng chưa mở code và chưa đọc sổ bằng chứng.

1. **Bối cảnh trước, câu hỏi sau.** Mở đầu bằng 1–3 câu lời thường: hệ thống đang làm gì, người dùng thấy ở đâu.
2. **Đưa code vào ngay trong câu hỏi.** Dùng code block, dòng đầu là comment `file:dòng`, chép nguyên văn, ≤ 10 dòng. Không chỉ viết "xem E3".
3. **Giải thích mọi tên hàm, tên bảng, thuật ngữ, viết tắt** khi nhắc lần đầu: nó là gì, dùng để làm gì.
4. **Nêu đúng điều cần quyết định**, kèm 2–4 lựa chọn cụ thể. Mỗi lựa chọn ghi *hệ quả*: người dùng thấy gì khác, phải sửa những đâu, công sức, rủi ro. Có số liệu thì tính ra ví dụ cụ thể.
5. **Vì sao không tự trả lời được:** đã tìm gì, ở đâu, vì sao code không quyết định được.
6. **Đề xuất mặc định + lý do**, để người dùng chỉ cần trả lời "ok A1".
7. **Một câu hỏi = một quyết định.**
8. **Không dùng tham chiếu treo:** không viết "cái đó", "như trên", "luồng kia", "E3", "phương án 2 ở trên". Gọi đúng tên.

## Ba nhóm

- **A. Chặn:** phải trả lời trước khi thiết kế. Tối đa khoảng 5 câu, xếp theo mức ảnh hưởng. Viết đầy đủ theo luật 2.
- **B. Giả định:** agent sẽ làm theo nếu người dùng không phản đối. Mỗi giả định 1–3 câu, có căn cứ.
- **C. Nên tự tìm hiểu:** điều người dùng nên tìm hiểu hoặc hỏi người khác trước khi giao việc cho AI. Thường là phần hệ thống agent không thấy được, hoặc kiến thức nghiệp vụ.

Template: `templates/03-questions.md` của skill `code-analyst`.

## Mẫu sai và sửa lại

Sai:
> A1. Discount nên apply trước hay sau `calcTotal`? (E3, E5)

Vì sao sai: không có hiện trạng; người đọc không biết `calcTotal` là gì; `E3`, `E5` là tham chiếu treo; không có lựa chọn, hệ quả hay đề xuất mặc định.

Đúng: có hiện trạng bằng lời thường ("tổng tiền giỏ hàng hiện chỉ là tổng giá × số lượng, chưa có thuế"), có trích code `useCartTotal` kèm giải thích nó là gì, có hai lựa chọn kèm con số (88k và 90k), có lý do không tự trả lời được (repo chưa có code thuế, đã grep "tax/vat/thue"), có đề xuất mặc định.

## Reader test

Trước khi gửi, đưa **chỉ toàn văn câu hỏi** cho subagent `question-reader`. Không đưa repo hay sổ bằng chứng. Câu bị chấm `FAIL` thì viết lại theo góp ý của nó.

## Sau khi người dùng trả lời

- Diễn đạt lại thành quyết định cụ thể, ghi vào mục "Đã chốt", và in ra cho người dùng thấy.
- Người dùng hỏi ngược lại ("X là gì?", "ý là sao?", "ở đâu?") nghĩa là câu hỏi đã thiếu ngữ cảnh. Viết lại câu đó, và ghi learning `clarify.missing-context` kèm câu gốc và phần bối cảnh đã thiếu.
- Mày hiểu sai câu trả lời và người dùng phải sửa: ghi learning `clarify.misread-answer`.
