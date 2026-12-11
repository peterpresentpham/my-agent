---
flow: Xuất báo cáo PDF
entry: app/exports/api.py:31
commit: 1a2b3c4
status: reviewed
reviewed: 2026-01-15
updated: 2026-01-15
---

<!--
ĐÂY LÀ MẪU VỀ CÁCH VIẾT, cho một hệ thống giả định. Các đường dẫn và trích dẫn là bịa, không phải repo thật.
Học cách viết, độ chi tiết và cách ghi cơ chế; không chép nội dung.
-->

# Luồng: Xuất báo cáo PDF

## 1. Tóm tắt

Người dùng yêu cầu xuất báo cáo; API chỉ ghi một dòng việc vào bảng `export_jobs` rồi trả về ngay (HTTP 202), còn việc dựng PDF chạy **bất đồng bộ** ở một worker riêng. Worker lấy việc bằng cách tự hỏi DB định kỳ (`db-queue`, `SELECT … FOR UPDATE SKIP LOCKED`), gọi dịch vụ render PDF bên ngoài qua HTTPS đồng bộ, rồi lưu file lên object storage. Kiểu kiến trúc là **monolith hai tiến trình dùng chung một Postgres** (web + worker), gần Modular monolith nhưng không tách schema theo module. Rủi ro lớn nhất: worker chết giữa chừng thì việc được chạy lại sau khi lease hết hạn, nên dịch vụ render có thể bị gọi hai lần cho cùng một báo cáo (tính phí hai lần) [Suy luận từ mục 5].

## 2. Luồng nghiệp vụ

1. Người dùng chọn loại báo cáo và khoảng thời gian, bấm "Xuất".
2. Hệ thống ghi nhận yêu cầu và báo ngay "đang xử lý", không bắt người dùng chờ.
3. Ở phía sau, hệ thống lấy dữ liệu, nhờ một dịch vụ bên ngoài dựng file PDF và cất file đó.
4. Màn hình tự hỏi lại vài giây một lần; khi xong, người dùng nhận một đường link tải file, link có hạn 24 giờ.

## 3. Luồng kỹ thuật

Luồng đi qua hai tiến trình của cùng một codebase: web (FastAPI) nhận yêu cầu, worker (vòng lặp Python chạy riêng) làm việc nặng; chúng không gọi nhau trực tiếp mà trao việc qua bảng `export_jobs`.

```mermaid
sequenceDiagram
    participant C as Trình duyệt
    participant API as Web API (FastAPI)
    participant DB as Postgres
    participant W as Export worker
    participant R as Render service (ngoài)
    participant S as Object storage
    C->>API: HTTPS POST /exports (sync, session cookie)
    API->>DB: INSERT export_jobs status=pending (db-connection, pool)
    API-->>C: 202 + job_id
    loop poll mỗi 5s
        W->>DB: SELECT ... FOR UPDATE SKIP LOCKED (db-queue)
    end
    W->>DB: SELECT dữ liệu báo cáo (SQL, đọc bảng orders)
    W->>R: HTTPS POST /v1/render (sync, timeout 30s)
    alt render lỗi hoặc timeout
        W->>DB: UPDATE status=failed, attempts+1 (transaction)
    else thành công
        W->>S: PUT exports/{job_id}.pdf (object-storage)
        W->>DB: UPDATE status=done, file_key (transaction)
    end
    C->>API: HTTPS GET /exports/{job_id} (polling 3s)
    API-->>C: status + signed URL 24h
```

| Bước | Ở đâu | Làm gì | Giao tiếp | Pattern |
|---|---|---|---|---|
| 1 | `app/exports/api.py:31` (web) | Nhận loại báo cáo + khoảng ngày, kiểm quyền, tạo job | `sync-api`: trình duyệt → web, HTTPS POST `/exports`, auth session cookie, không retry, không idempotency key | Request–Reply (trả 202 ngay) |
| 2 | `app/exports/api.py:40-46` (web) | Ghi dòng `export_jobs` trạng thái `pending` | `db-connection`: SQLAlchemy, pool 10, qua PgBouncer transaction mode (`DATABASE_URL`) | — |
| 3 | `worker/export_worker.py:18-27` (worker) | Mỗi 5s lấy 1 job `pending` hoặc lease đã hết hạn, đặt `locked_until = now()+10m` | `db-queue`: polling 5s, `FOR UPDATE SKIP LOCKED`, lease 10 phút, không có cursor | Polling Consumer; Competing Consumers (chạy nhiều worker được) |
| 4 | `worker/export_worker.py:41` (worker) | Đọc đơn hàng trong khoảng ngày, dựng JSON đầu vào | `in-process` → `db-connection` (cùng pool của worker, kết nối trực tiếp, không qua pooler) | — |
| 5 | `worker/render_client.py:12-20` (worker) | Gửi JSON sang dịch vụ render, nhận bytes PDF | `sync-api`: HTTPS POST `/v1/render`, header `Authorization` từ `RENDER_API_KEY`, timeout 30s, không retry, không idempotency key | Timeout (không có Retry, không có Circuit Breaker) |
| 6 | `worker/export_worker.py:55` (worker) | Lưu PDF với key `exports/{job_id}.pdf` | `object-storage`: S3 PUT, ghi đè nếu trùng key | gần Idempotent Receiver, khác ở: chỉ file là ghi đè an toàn, lời gọi render ở bước 5 vẫn bị lặp |
| 7 | `worker/export_worker.py:58-60` (worker) | Đặt `status=done`, `file_key` | `db-connection`: UPDATE trong một transaction | — |
| 8 | `app/exports/api.py:52-60` (web) | Trả trạng thái; nếu xong thì tạo signed URL hạn 24h | `sync-api`: trình duyệt polling 3s, HTTPS GET `/exports/{job_id}` | Polling (phía client) |

## 4. Dữ liệu và kết nối

Bảng `export_jobs` vừa là nơi lưu trạng thái vừa là hàng đợi giữa web và worker (DB-as-queue); không có broker riêng. Web đi qua PgBouncer ở transaction mode, worker kết nối thẳng Postgres; cả hai dùng chung một database.

| Chỗ lưu | Chủ sở hữu | Ai ghi | Ai đọc | Nguồn |
|---|---|---|---|---|
| bảng `export_jobs` | module exports (migration `migrations/0012_export_jobs.py:8`) | web (tạo, bước 2), worker (lease, kết quả, bước 3, 7) | web (bước 8), trang admin `app/admin/exports.py:22` | `app/exports/models.py:10-24` |
| bảng `orders` | module orders | không ghi trong luồng này | worker (bước 4) | `worker/export_worker.py:41` |
| object storage `exports/` | module exports | worker (bước 6) | trình duyệt qua signed URL (bước 8) | `worker/export_worker.py:55` |

Kết nối:
- Web: SQLAlchemy, pool 10, `DATABASE_URL` trỏ tới PgBouncer port 6432, transaction mode (`app/db.py:7-12`). Transaction mode hợp với bước 2 vì mỗi request chỉ có một transaction ngắn.
- Worker: SQLAlchemy, pool 2, `WORKER_DATABASE_URL` trỏ thẳng Postgres port 5432 (`worker/db.py:5`). Kết nối thẳng vì lease ở bước 3 giữ transaction mở trong lúc chọn việc [Suy luận từ `worker/export_worker.py:18-27`].
- Số worker chạy thật: `[Chưa xác minh]`, `docker-compose.yml:30` chỉ có 1 bản, cấu hình production không có trong repo.

## 5. Khi lỗi

Lỗi ở phía worker không bao giờ trả về người dùng trực tiếp; người dùng chỉ thấy `status=failed` khi polling. Không có retry tự động cho job `failed`.

| Bước | Lỗi | Điều gì xảy ra | Retry / trùng | Trạng thái để lại |
|---|---|---|---|---|
| 2 | DB không ghi được | Web trả 500, người dùng bấm lại | Bấm lại tạo job mới; không có idempotency key nên có thể ra hai job | Không có hoặc hai dòng `pending` |
| 5 | Render timeout 30s hoặc lỗi 5xx | Worker bắt exception, ghi `failed` | Không retry; `attempts` tăng nhưng không ai đọc (`grep attempts` chỉ thấy chỗ ghi) | `failed`, người dùng phải xuất lại |
| 5 | Render trả 429 (quá quota) | Xử lý như lỗi khác, ghi `failed` | Không backoff | `failed` |
| 3–7 | Worker chết sau bước 5, trước bước 7 | Lease hết hạn sau 10 phút, job được worker khác (hoặc chính nó khi khởi động lại) lấy lại | **Chạy lại toàn bộ**: render bị gọi lần hai (at-least-once); file ghi đè cùng key nên không thừa file | Đúng sau lần chạy lại; tốn thêm một lần render |

## 6. Phụ thuộc ngoài

| Dịch vụ | Cơ chế | Chính thức? | Giới hạn | Auth (tên env) | Khi lỗi hoặc thay đổi |
|---|---|---|---|---|---|
| Render service | `sync-api`: HTTPS POST `/v1/render` | Có, API công bố, client tự viết theo tài liệu (`worker/render_client.py:3`) | 60 request/phút, file ≤ 20MB (theo `docs/integrations.md:14`); code không tự kiểm giới hạn | `RENDER_API_KEY` | Job `failed`; quá quota cũng chỉ ra `failed`, không chờ |
| Object storage (S3) | `object-storage`: SDK boto3 | Có | — | `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY` | Exception ở bước 6, job `failed` sau khi **đã** tốn một lần render |

## 7. So với tài liệu của repo

Đã đọc `README.md` và `docs/integrations.md`; một điểm lệch.

| Tài liệu nói | Ở đâu | Code thực tế | Kết luận |
|---|---|---|---|
| Link tải file có hiệu lực 7 ngày | `README.md:48` | Signed URL hạn 24 giờ (`app/exports/api.py:58`) | Lệch |
| Render giới hạn 60 request/phút | `docs/integrations.md:14` | Code không có rate limit phía client | Khớp về giới hạn; code không xử lý nó |
| "Job lỗi được tự động thử lại" | `README.md:52` | Không có đoạn nào đọc `attempts` hay lấy lại job `failed` | Lệch |

## 8. Rủi ro

1. **Render có thể bị gọi hai lần cho một báo cáo** khi worker chết giữa bước 5 và bước 7 (mục 5). Nếu dịch vụ render tính phí theo lượt, đây là chi phí thừa. [Suy luận từ `worker/export_worker.py:18-27`, `worker/render_client.py:12-20`]
2. **Tài liệu hứa tự động thử lại nhưng code không làm** (mục 7): người dùng gặp `failed` phải tự xuất lại.
3. **Không có idempotency ở bước 1:** bấm hai lần ra hai job và hai lần render.
4. **Vượt quota render không được làm chậm lại**, chỉ ra `failed` hàng loạt khi nhiều người xuất cùng lúc.

## 9. Chưa đi tới và chưa chắc

- Nhánh admin xuất hàng loạt (`app/admin/exports.py:40`): chưa đi.
- Số worker ở production và cấu hình PgBouncer thật: `[Chưa xác minh]`, không có trong repo.
- Dọn file cũ trên object storage: không tìm thấy job dọn dẹp (`grep -rn "exports/" worker app` chỉ thấy bước 6 và 8); có thể nằm ở lifecycle rule của bucket, ngoài repo.

## 10. Bằng chứng

```python
# worker/export_worker.py:18-27
job = session.execute(
    select(ExportJob)
    .where(or_(ExportJob.status == "pending",
               ExportJob.locked_until < func.now()))
    .with_for_update(skip_locked=True)
    .limit(1)
).scalar_one_or_none()
...
job.locked_until = func.now() + timedelta(minutes=10)
```

```python
# worker/render_client.py:12-20
resp = httpx.post(
    f"{BASE_URL}/v1/render",
    json=payload,
    headers={"Authorization": f"Bearer {os.environ['RENDER_API_KEY']}"},
    timeout=30,
)
resp.raise_for_status()
return resp.content
```

```python
# app/exports/api.py:58
url = storage.signed_url(job.file_key, expires=timedelta(hours=24))
```

## 11. Kiểm tra

- `verify_citations.py`: 0 lỗi.
- `trace_lint.py`: 0 lỗi, 0 cảnh báo.
- Reviewer: 2 major, 1 minor.
  - Đã sửa: bước 4 ghi worker đi qua PgBouncer, thực tế kết nối thẳng (`worker/db.py:5`).
  - Đã sửa: thiếu trang admin trong danh sách người đọc `export_jobs`.
  - Giữ nguyên: reviewer gợi ý gọi bước 3 là Transactional Outbox. Không đúng, vì không có bảng nghiệp vụ nào được ghi cùng transaction với `export_jobs`; đây là DB-as-queue với Polling Consumer.
