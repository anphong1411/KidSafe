# KidSafe LAN Server

Backend FastAPI + SQLAlchemy + SQLite WAL cho KidSafe (Python 3.11+). Nên chạy từ thư mục gốc bằng `Start-KidSafe.ps1` theo hướng dẫn ở [README gốc](../README.md). Server không tự sửa DNS, chứng chỉ Windows hay dịch vụ trên máy chạy.

## Biến môi trường & Khởi chạy

Trước khi import `server.main`, cần cấu hình:
- `KIDSAFE_DATABASE_URL`
- `KIDSAFE_ENCRYPTION_KEY` (base64, 32 byte cho AES-GCM)
- `KIDSAFE_SIGNING_SEED` (base64, 32 byte cho chữ ký Ed25519)
- `KIDSAFE_ALLOWED_HOSTS` (danh sách host/IP phân tách bằng dấu phẩy khớp chứng chỉ TLS)

Lưu toàn bộ khóa và database trong thư mục `.runtime/` (đã nằm trong `.gitignore`). Uvicorn chạy 1 worker để WebSocket và rate limit theo IP hoạt động nhất quán trên bộ nhớ tiến trình.

## Tính năng chính của API Web

- **Xác thực & 2FA**: Đăng ký `/api/auth/register`, đăng nhập `/api/auth/login` (Argon2id, hash `scrypt$` cũ được nâng cấp khi đăng nhập; khóa 15 phút sau 5 lần sai, cookie `HttpOnly`/`Secure`/`SameSite=Lax`, CSRF header), tùy chọn xác thực 2 bước TOTP RFC 6238 (`/api/auth/totp/setup`, `enable`, `disable`, `/api/auth/login/totp`) kèm mã QR SVG nội bộ, đổi mật khẩu `/api/auth/password`.
- **Hồ sơ, Chính sách & Nhóm ứng dụng**: Hỗ trợ `1 phụ huynh : n trẻ : m thiết bị`, tạo/đổi tên/xóa hồ sơ con, ký Ed25519 chính sách 7×48, 5 nhóm ứng dụng (SHA-256), tra cứu danh mục 235 tên miền `/api/web/catalog` và preset 6–11 tuổi `/api/children/{id}/web/preset-6-11`.
- **Báo cáo, Nhiệm vụ & Kiểm toán**: Báo cáo 7 ngày và 4 tuần (`/api/children/{id}/reports?days=28`), thống kê app/domain bị chặn, xuất CSV tuần, nhiệm vụ thưởng giờ (`/api/children/{id}/tasks`), bật thẻ nhắc nghỉ mắt 20-20-20 trên web `/child`, ghi trạng thái tạm nghỉ 2 giờ (agent chưa áp dụng), và nhật ký kiểm toán phân trang (`/api/children/{id}/audit`).

## Migration & dữ liệu mẫu

`server/database.py` tự tạo và nâng cấp lược đồ khi khởi động (bảng `schema_versions`). `scripts/seed_lab.py` tạo tài khoản demo; thêm `--sample-data` để có một hồ sơ mẫu ghi nhãn rõ với 7 ngày số liệu dựng sẵn.

## Kiểm thử

Chạy bộ test server từ thư mục gốc:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/server -q --basetemp=.tmp/pytest-server
```

Chi tiết payload xem tại [API Contract](../docs/API_CONTRACT.md) và [ACCOUNT_SETUP](../docs/ACCOUNT_SETUP.md).
