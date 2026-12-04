# Web KidSafe

Trên máy quản lý, làm theo [hướng dẫn mở web](../README.md#chọn-cách-dùng) rồi truy cập `/download`. Bấm **Đăng nhập** để vào bảng điều khiển.

## Bắt đầu quản lý

1. Chọn **Thêm hồ sơ**, nhập tên con rồi chọn đúng hồ sơ trong ô **Đang xem**.
2. Mở **Thời gian & lịch** để đặt hạn mức. Mỗi ô lịch tương ứng 30 phút. Mục **Chỉnh nhiều khung giờ** cho phép chọn cùng một khoảng giờ cho nhiều ngày. Bấm **Lưu lịch sử dụng** sau khi chỉnh.
3. Mở **Thiết bị & ghép đôi**, tải tệp kết nối, xác nhận đồng ý và tạo mã 8 ký tự. Mã dùng một lần và hết hạn sau 10 phút. [Cài ứng dụng trên máy của con](../README.md#5-cài-và-ghép-đôi-ứng-dụng-của-con)
4. Quản lý ứng dụng trong **Ứng dụng**, danh mục và tên miền trong **Lọc website**. Dùng **Yêu cầu từ con** để trả lời, hoặc **Điều khiển nhanh** để ra lệnh cho một máy.
5. Mở **Báo cáo** để xem hoạt động và tải CSV tuần. Nút **Xem báo cáo của con** mở góc nhìn đơn giản cho hồ sơ đã chọn. Con dùng ứng dụng Windows đã ghép đôi để xem dữ liệu và xin thêm giờ. [Cách dùng ứng dụng Windows](../docs/CHILD_APP.md)

Nếu hai tab cùng sửa quy tắc, tab dùng bản cũ có thể nhận thông báo làm mới. Sao chép nội dung đang nhập nếu cần, bấm **Làm mới** rồi chỉnh lại trên bản mới nhất. Khi gửi lệnh, xem trạng thái xác nhận của máy trong **Điều khiển nhanh**. Nếu máy mất kết nối, lệnh có thể hết hạn trước khi máy nhận.

Trong **Cài đặt tài khoản → Minh bạch & dữ liệu**, bạn có thể xem thay đổi và theo dõi xác nhận xóa. Khi xóa hồ sơ, máy chủ xóa dữ liệu và các máy đã ghép đôi xử lý xóa dữ liệu cục bộ khi kết nối lại. Nếu muốn gỡ ứng dụng trên máy của con, hãy thu hồi thiết bị và đợi xác nhận trước khi gỡ.

## Mã nguồn giao diện

`routes.py` dựng các trang Jinja2, `templates/` chứa HTML và `static/` chứa CSS, JavaScript, ảnh và HTMX 2.0.4. Web dùng cùng địa chỉ với máy chủ FastAPI. [Giấy phép HTMX](static/HTMX-LICENSE.txt) · [Máy chủ KidSafe](../server/README.md)

## Truy vết thay đổi web ngày 2026-12-04

| Yêu cầu | Vị trí và kiểm chứng |
| --- | --- |
| R-A05, R-F1-02 | [Giao diện lịch](static/app.js) chọn nhiều ngày theo ô 30 phút, dùng được bằng bàn phím. Kiểm tra trên Chrome ở 390, 768 và 1440 px. |
| R-F4-02/03/04 | [API chính sách](../server/app.py) từ chối bản ghi đè từ biểu mẫu cũ. Đã xác nhận bản nháp còn trên web và policy lưu trước đó được giữ. |
| R-P03/04, R-F3-04, R-F5-06 | [API trạng thái](../server/app.py) và [menu phụ huynh](templates/parent.html) hiển thị lệnh hết hạn, giữ phần giờ máy thu hồi chưa trả và theo dõi xác nhận xóa. Đã kiểm qua HTTPS bằng thiết bị mô phỏng và hai tài khoản phụ huynh. |
| R-F2-01/04/05, R-F3-02/06, R-P01, R-D09 | Rà luồng nhóm ứng dụng, tên miền riêng, báo cáo và CSV tuần, mã ghép 8 ký tự, trang tải và hướng dẫn mở web. Đã đối chiếu SHA-256 của bộ cài với tệp phát hành. |

Codex đối chiếu bản DoAn01 gốc và hỗ trợ sửa web, README, cấu hình Git. Kiểm tra Chrome dùng máy chủ HTTPS riêng với dữ liệu tạm. Nghiệm thu Windows thật, phép đo mạng, thời gian cài trên máy sạch và báo cáo nộp đồ án nằm ngoài lượt này.
