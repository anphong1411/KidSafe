# Máy chủ KidSafe

Máy chủ phục vụ trang tải, web phụ huynh và kết nối với ứng dụng Windows của con. Cài Python x64 theo [README chính](../README.md), chạy `Start-KidSafe.ps1` từ gốc kho và dùng địa chỉ `/download` launcher in ra. Chọn đúng hồ sơ web, LAN hoặc Windows VM. Giữ cửa sổ máy chủ mở trong lúc dùng và nhấn **Ctrl+C** để dừng.

## Tài khoản và dữ liệu

- Trên trang tải, bấm **Đăng nhập**. Bạn có thể đăng ký phụ huynh mới hoặc dùng tài khoản demo của hồ sơ đang chạy. Mật khẩu demo nằm trong `lab.json` trong thư mục cấu hình tương ứng.
- Sao lưu cả thư mục hồ sơ khi cần chuyển máy hoặc phục hồi. Thư mục này chứa cơ sở dữ liệu SQLite, cấu hình, chứng chỉ và khóa dùng để đọc dữ liệu đã mã hóa. Dừng máy chủ trước khi sao lưu.
- Hồ sơ mới mặc định 120 phút ngày thường và 150 phút cuối tuần. Nên chỉnh hạn mức và lịch trước lần ghép đầu tiên. Máy đầu nhận phần giờ còn trống. Khi đổi phần chia offline, máy đang giữ giờ phải xác nhận trả trước khi phần giờ đó được chuyển từ ngày kế tiếp. [Quản lý tài khoản](../docs/ACCOUNT_SETUP.md)

## Dành cho người phát triển

- Cài thư viện từ `requirements.lock` ở gốc kho. Máy chủ dùng FastAPI, SQLAlchemy, SQLite WAL, HTTPS TLS 1.2+ và một tiến trình Uvicorn. Trạng thái kết nối WebSocket và bộ đếm giới hạn IP nằm trong tiến trình đó. Profile mặc định dùng mạng nội bộ.
- Launcher tạo cấu hình nếu thư mục chưa có `lab.json`. Khi chạy thủ công, `scripts.run_server --config <lab.json>` nạp `KIDSAFE_DATABASE_URL`, `KIDSAFE_ENCRYPTION_KEY`, `KIDSAFE_SIGNING_SEED` và `KIDSAFE_ALLOWED_HOSTS` từ cấu hình. Danh sách host cần khớp địa chỉ và chứng chỉ TLS của máy chủ.
- Khi khởi động, ứng dụng nâng phiên bản lược đồ theo thứ tự và giữ dữ liệu hiện có. Bảng sự kiện dùng bảy trường của đề. Dữ liệu chống đồng bộ trùng và audit nằm ở bảng riêng. [Đặc tả API](../docs/API_CONTRACT.md)
- Chạy bộ kiểm tra máy chủ từ gốc kho bằng `.venv/Scripts/python.exe -m pytest tests/server --basetemp=.tmp/pytest-server`. Dùng tên thư mục tạm riêng nếu đang có lượt chạy khác. Kiểm chứng Windows và DNS thực hiện trên máy con trong lab.
