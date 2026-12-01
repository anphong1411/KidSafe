# Kiểm chứng bản bàn giao Git

Đối chiếu DoAn01.docx có SHA-256 `ff806ec2b9c2b1ab5313f2c9ab8d4f6187bbd9b0793777407687a3ee14893078`. Các mục liên quan gồm R-A01/A04/A05, R-D01/D02/D04 và giao tiếp máy con. Bản bàn giao dùng bộ cài KidSafe 1.0.1 có SHA-256 `8d59a4fbec4d40900c8aed280978e507cf9b29f74e6628190966caf15fce896e`. Bản cài gốc có Python nhúng và mã agent đối chiếu khớp với mã hiện tại.

Codex rà danh sách tệp chia sẻ, chỉnh tuyến mở trang tải và viết hướng dẫn cho thành viên nhóm. Dữ liệu hệ thống được tạo riêng cho thử nghiệm. Kết quả chạy local và kiểm thử giao thức cần phân biệt với nghiệm thu app Windows đã cài trên máy con thật.

## Kết quả

- Checkout Git mới bắt đầu với thư mục làm việc sạch, chưa có `.venv` hoặc `.runtime`. `Start-KidSafe.ps1` tạo cả hai, cài thư viện khóa phiên bản bằng pip, tạo chứng chỉ và tài khoản demo. `pip check` đạt.
- Server HTTPS trên loopback 8466 trả trang tải khi mở `/`. `scripts.check_lab --port 8466 --check-installer` xác minh CA, bảo vệ trang phụ huynh trước khi đăng nhập và tải đủ bộ cài đúng SHA-256.
- [Chrome](browser.json) bắt đầu tại trang tải, bấm Đăng nhập, tạo hồ sơ thử và mở đủ tám mục phụ huynh. Không ghi nhận lỗi console. [Trang tải](checkout-download.png) · [Tổng quan](checkout-overview.png)
- [Pytest](pytest-summary.json) đạt 158 ca, gồm ghép thiết bị, đồng bộ quy tắc, gửi lệnh và nhận xác nhận qua TLS trên loopback. Có một cảnh báo deprecation hiện có của Starlette/httpx.
- [Cửa sổ native](native/native.json) mở bằng Python nhúng trong payload với dữ liệu thử. Đã kiểm tab hoạt động, tab thay đổi, ba mức xin thêm giờ, kích thước tối thiểu và trạng thái chờ đồng bộ. Chưa nghiệm thu cài/gỡ bộ cài trên máy con, service, DNS, thao tác khóa máy hoặc ghép qua Wi-Fi/LAN thật.
- Không tìm thấy dữ liệu SQLite, khối khóa riêng hoặc giá trị bí mật đã sinh trong hồ sơ local khi quét các tệp bàn giao. Bộ cài chưa ký số.
- Đã đẩy bản bàn giao lên GitHub. Đã clone lại commit `8957619` từ nhánh mặc định `codex/kidsafe-handoff`, kiểm tra có hướng dẫn bàn giao, `.exe` khớp SHA-256 và không có `.runtime` trong checkout.
