# interview-coach

Luyện phỏng vấn kỹ thuật: agent đóng vai người phỏng vấn, hỏi từng câu, hỏi xoáy, chấm điểm và nhớ chỗ yếu cho buổi sau. Không viết CV hay tài liệu ôn.

```
/interview-coach                # luyện tiếp, ưu tiên chỗ yếu lần trước
/interview-coach <chủ đề>       # chỉ một chủ đề, ví dụ idempotency
/interview-coach thử 45         # phỏng vấn thử 45 phút, chỉ nhận xét ở cuối
/interview-coach tiến độ        # xem điểm và chỗ yếu
```

## Cách chạy

```mermaid
flowchart TD
    PICK["Chọn chủ đề<br/>chỗ yếu cũ trước"]
    ASK[["⏸ Hỏi một câu"]]
    PROBE[["⏸ Hỏi xoáy 2–3 lần"]]
    GRADE["Chấm theo rubric<br/>gợi ý cách nói lại"]
    SAVE["Ghi progress.md"]
    MORE{"Hỏi tiếp?"}
    END(["Tổng kết"])
    PICK --> ASK
    ASK --> PROBE
    PROBE --> GRADE
    GRADE --> SAVE
    SAVE --> MORE
    MORE -->|"có"| PICK
    MORE -->|"không"| END
```

- Buổi đầu hỏi một lần: vị trí, cấp độ, ngôn ngữ, ngày phỏng vấn. Các buổi sau vào thẳng câu hỏi.
- Chế độ "thử" không chấm giữa chừng, để giống phỏng vấn thật.
- Không dùng subagent. Tài liệu nguồn chỉ đọc đúng mục cần, vì chúng thường rất dài.

## Kết quả

Nằm trong `~/.interview-coach/` (hoặc `$INTERVIEW_COACH_HOME`), **không nằm trong repo này**:

- `profile.md`: vị trí nhắm tới, ngôn ngữ, danh sách tài liệu nguồn;
- `progress.md`: điểm theo chủ đề, chỗ yếu, nhật ký.

Có thể để `~/.interview-coach` là symlink tới một thư mục riêng tư. Nếu thư mục đó nằm trong một repo thì phải được gitignore.

## Cơ chế chống sai

| Dễ sai | Cách chặn |
|---|---|
| Lộ đáp án trước khi người dùng trả lời | Luật cứng: hỏi một câu rồi dừng; bí thì chỉ gợi ý một chút |
| Khen xã giao, chấm nhẹ tay | Thang 1–4 có ví dụ mẫu cho từng mức |
| Bịa kinh nghiệm cho người dùng | Chỉ lấy từ tài liệu hoặc lời của họ; tách "tôi làm", "tôi hiểu", "chưa làm" |
| Lộ thông tin công ty | Nhắc ngay trong lúc nhận xét, đưa cách nói trung tính |
| Quên chỗ yếu | Ghi `progress.md` sau từng câu; chỉ đóng khi trả lời tốt ở buổi sau |

## Tuỳ chỉnh

Đường dẫn tính từ `.claude/skills/interview-coach/`.

| Muốn đổi | Sửa |
|---|---|
| Luật buổi luyện, các chế độ | `SKILL.md` |
| Chủ đề, hướng hỏi xoáy, thứ tự phỏng vấn thử | `topics.md` |
| Thang điểm và ví dụ mẫu | `rubric.md` |
| Bố cục file cá nhân | `templates/` |

Khi bạn chê câu hỏi hoặc cách chấm, agent ghi learning; cải tiến bằng `/self-improvement review interview-coach`.

## Giới hạn

- Luyện bằng chữ nên không đánh giá được giọng nói, tốc độ hay sự tự tin.
- Điểm là ước lượng của model, chỉ nên dùng để so với chính mình qua các buổi.
