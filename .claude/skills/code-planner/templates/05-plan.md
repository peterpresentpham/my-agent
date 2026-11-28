---
slug: <slug>
report: 04-report.md
approach: <phương án lấy từ báo cáo>
repo_commit: <git rev-parse --short HEAD lúc lập kế hoạch>
status: outline | draft | reviewed
---

# Kế hoạch triển khai: <tên task>

> Đọc kèm `04-report.md` (cùng thư mục) khi cần lý do. Làm từng pha một; đánh dấu checkbox khi xong bước.
> Làm khác kế hoạch ở đâu thì ghi vào mục "Thay đổi so với kế hoạch" ở cuối.

## Mục tiêu
<1–2 câu: sau khi xong, hệ thống/người dùng làm được gì.>

## Trạng thái cuối mong muốn
- <điều sẽ đúng khi xong, kiểm được>

## Ràng buộc chung
<Áp cho mọi pha. Chép đúng giá trị từ báo cáo và "Đã chốt".>
- <ví dụ: không đổi response của `GET /orders` cho client cũ>

## Thứ tự deploy và feature flag
- <migration trước code / service A trước B / flag `<tên>` mặc định tắt, bật ở pha N>

## Dàn ý

- [ ] **Pha 1: <tên>** (~<n> dòng diff). <làm gì; vì sao đứng riêng được>
- [ ] **Pha 2: <tên>** (~<n> dòng diff). <...>

<!-- P1 dừng ở đây chờ duyệt. Phần dưới viết ở P2. -->

## Điểm dễ vỡ

| # | Tình huống | Hành vi mong đợi | Test bắt nó |
|---|---|---|---|
| D1 | <input/điều kiện/lỗi> | <hệ thống nên làm gì> | Pha <n>: `<tên test>` |

---

## Pha 1: <tên>

**Mục tiêu:** <1–2 câu>

**File:**
- Sửa: `<path>:<dòng>-<dòng>` (theo pattern ở `<path>:<dòng>`)
- Tạo: `<path>`
- Test: `<path>`

**Interface:**
- Dùng: <từ pha trước: tên, chữ ký; pha 1 thì "không">
- Tạo ra: <cho pha sau: `functionName(param: Type): ReturnType` ở `<path>`, route, schema>

**Các bước:**
- [ ] <bước, một hành động có kết quả kiểm được>
- [ ] <...>

```<ngôn ngữ>
// <path> (diff)
<diff ngắn hoặc chữ ký; không viết sẵn thân hàm>
```

**Test:**
- `<tên test>`: <assertion chính, có giá trị cụ thể>

**Kiểm:**
- [ ] `<lệnh>` → <output nghĩa là đạt>
- [ ] Kiểm tay: <bước>

**Rollback:** <revert PR / tắt flag / migration down / khôi phục dữ liệu>

**Xong khi:** <điều kiện cụ thể>

---

## Pha 2: <tên>

...

---

## Thay đổi so với kế hoạch

<!-- người làm (người hoặc AI) ghi khi làm khác kế hoạch; retro dùng mục này -->
- Pha <n>, <ngày>: <làm khác gì> — <vì sao>
