# Giao diện Web KidSafe (`dashboard/`)

Giao diện dựng bằng **Jinja2 + HTMX 2.0.4 + CSS/JS nội bộ** (không cần Node/npm build, không phụ thuộc CDN ngoài, tuân thủ CSP `script-src 'self'`). Hỗ trợ responsive cho cả máy tính và trình duyệt điện thoại.

## Các trang chính

- **`/download`**: Trang giới thiệu, tải bộ cài Windows x64 và hướng dẫn 3 bước bắt đầu.
- **`/register` & `/login`**: Đăng ký tài khoản phụ huynh và đăng nhập (hỗ trợ nhập mã xác thực 2 bước TOTP 6 chữ số nếu đã bật).
- **`/app/overview`**: Tổng quan thời gian dùng máy, quỹ giải trí, yêu cầu chờ duyệt, biểu đồ 7 ngày và trạng thái thiết bị.
- **`/app/time`**: Hạn mức ngày thường/cuối tuần/giải trí, ngày lễ, lịch tuần 7×48 bước 30 phút và bật/tắt **Nhắc nghỉ mắt 20-20-20**.
- **`/app/apps`**: Quản lý 5 nhóm ứng dụng (tính mã SHA-256 ngay trên trình duyệt), xem thời lượng đã dùng trong ngày theo nhóm và quy tắc nâng cao.
- **`/app/web`**: Công tắc 7 danh mục website, SafeSearch, **Áp dụng mặc định 6–11 tuổi**, danh sách tên miền chặn riêng và bảng tra cứu 235 tên miền mẫu.
- **`/app/requests`**: Duyệt/từ chối lời xin thêm giờ kèm lý do, giao **Nhiệm vụ & Thưởng giờ**, và lịch sử lệnh đã gửi.
- **`/app/devices`**: Tạo mã ghép đôi 8 ký tự (hạn 10 phút), tải tệp kết nối `.kidsafe`, đổi phần chia offline, thu hồi hoặc xóa thiết bị.
- **`/app/quick-control`**: Khóa máy ngay, Mở khóa tạm thời, Cộng thêm giờ (kèm lý do) và **Tạm nghỉ của phụ huynh (2 giờ)** (ghi trạng thái và nhật ký; agent chưa ngừng áp dụng quy tắc).
- **`/app/reports`**: Chuyển đổi biểu đồ **7 ngày / 4 tuần**, thống kê lượt & top ứng dụng/tên miền bị chặn, xuất **CSV** hoặc **In / Lưu PDF**.
- **`/app/privacy`**: Bảng minh bạch, 10 thay đổi thân thiện gần nhất, **Nhật ký kiểm toán chi tiết** có phân trang (ai, lúc nào, IP, cũ/mới) và xóa toàn bộ dữ liệu con.
- **`/child`**: Màn hình **KidSafe · Hôm nay của em** cho phụ huynh xem trước hoặc tài khoản `child-view`, hiển thị thời gian còn lại, phản hồi xin giờ, nhiệm vụ, nhắc nghỉ mắt 20-20-20 và nhật ký thay đổi.

## Cài đặt tài khoản & Bảo mật

Từ menu tài khoản (góc dưới thanh bên trái), phụ huynh có thể đổi tên hồ sơ con, đổi mật khẩu phụ huynh, thiết lập **TOTP 2FA** (quét mã QR SVG nội bộ) hoặc xóa hồ sơ con.

HTMX 2.0.4 (giấy phép MIT) được lưu cục bộ tại `dashboard/static/htmx.min.js` kèm `HTMX-LICENSE.txt`.
