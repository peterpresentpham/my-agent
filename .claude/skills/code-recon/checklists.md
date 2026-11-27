# Checklist dò code theo loại task

Dùng thêm vào chiến lược chung trong `SKILL.md`. Mục nào không áp dụng thì ghi "N/A + lý do" trong nhật ký dò.

<!-- Self-improvement: các dòng thêm từ learning ghi kèm (learning: <id>) ở cuối dòng. -->

## feature
- [ ] Chỗ người dùng sẽ chạm tới tính năng (màn hình, route, API, lệnh CLI) đã tồn tại chưa
- [ ] Tính năng tương tự nhất trong repo, để đi theo pattern của nó
- [ ] Model/schema hiện có có đủ field chưa, hay cần migration
- [ ] Quyền và phân quyền: kiểm ở đâu (middleware, guard, policy)
- [ ] Validation input: ở client, server, hay cả hai
- [ ] i18n/chuỗi hiển thị: đặt ở đâu
- [ ] Feature flag: repo có cơ chế bật/tắt tính năng không
- [ ] Analytics/logging: tính năng tương tự có bắn event không

## bug
- [ ] Tái hiện: đường đi từ hành động người dùng tới chỗ lỗi
- [ ] Code sinh ra giá trị sai, và code *hiển thị* hoặc *dùng* giá trị đó
- [ ] Lịch sử: commit gần nhất đụng vào vùng này (`git log -p -5 -- <file>`)
- [ ] Test hiện có có bao trường hợp lỗi không; vì sao test không bắt được
- [ ] Những chỗ khác cùng mắc pattern lỗi này (grep cùng cách viết)
- [ ] Xử lý lỗi, giá trị null, giá trị biên, timezone, làm tròn số, race condition

## refactor
- [ ] Mọi chỗ dùng symbol sẽ đổi: grep tên, import, re-export, chuỗi tên động
- [ ] API công khai hoặc contract với bên ngoài (REST, event schema, package export)
- [ ] Độ phủ test của vùng sắp refactor
- [ ] Code sinh tự động hoặc config tham chiếu tới tên sắp đổi

## status
- [ ] Kiến trúc tổng quát của vùng: module, ranh giới, luồng dữ liệu chính
- [ ] Mức độ test và chất lượng test
- [ ] Nợ kỹ thuật thấy được: TODO/FIXME, code trùng lặp, hàm quá dài, phụ thuộc cũ
- [ ] Điểm rủi ro: không có test + thay đổi nhiều (`git log --format= --name-only | sort | uniq -c | sort -rn | head`)
