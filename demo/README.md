# Demo KidSafe

Để mở web phụ huynh trên máy chính và chạy ứng dụng của con trong Windows VM, làm theo [hướng dẫn sử dụng trên một máy tính](../README.md).

**Xem trước online cho nhóm**. Gói Streamlit riêng có trang đăng nhập và giao diện phụ huynh với dữ liệu mẫu. Xem [cách đóng gói và deploy](streamlit_preview/README.md).

Hai giao diện chạy cùng backend HTTPS: `/login`, `/app/overview` cho parent và `/child` cho tài khoản trẻ. Khởi động nhanh bằng `Start-KidSafe.ps1`, hoặc từng lệnh bên dưới. Video nộp cuối chưa quay; dữ liệu do browser test tạo được ghi rõ tên “hồ sơ demo”, không giả làm số đo enforcement Windows.

Từ gốc kho, sau khi cài dependency:

```powershell
.\.venv\Scripts\python.exe -m scripts.init_lab
.\.venv\Scripts\python.exe -m scripts.seed_lab
.\.venv\Scripts\python.exe -m scripts.run_server
```

Với lệnh thủ công mặc định ở trên, mở `https://localhost:8443/download` rồi bấm **Đăng nhập**. Profile VM trong kịch bản dùng cổng 8446. Tài khoản phụ huynh được tạo riêng trong `lab.json` của từng profile. Chỉ tin CA công khai của đúng lab và giữ mật khẩu, khóa riêng, database trên host.

Script init từ chối ghi đè cấu hình đã có. Lần chạy sau bỏ bước init. Ctrl+C dừng server khi chạy trực tiếp. Loopback chỉ dùng trên một máy; khi dùng LAN cần cấp chứng chỉ có IP/DNS của server trong SAN và mở cổng theo lab thật, không chỉ đổi URL.

Sau khi ghép đôi, con đăng nhập bằng tài khoản Windows thường trong VM và mở KidSafe từ biểu tượng ở khay hệ thống.
