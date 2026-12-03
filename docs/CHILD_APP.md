# App Windows của con

Phụ huynh quản lý trên website. Con dùng KidSafe trên Windows, không cần mở trang web hoặc đăng nhập tài khoản web của con.

## Bắt đầu

1. Phụ huynh đăng ký/đăng nhập website, thêm hồ sơ con và lấy tệp kết nối/mã ghép đôi.
2. Cài bộ cài Windows trên máy con, chọn tài khoản **Windows thường** và ghép bằng mã8 ký tự trong10 phút.
3. Khi đăng nhập tài khoản Windows của con, tray hiện và mở **Hôm nay của em**. Có thể mở lại bằng biểu tượng KidSafe hoặc KidSafe trong Start.

Trong **Hôm nay của em**, con xem được thời gian còn trên máy này, quỹ giải trí, hoạt động trong ngày và những thay đổi từ ba mẹ. Mục **Lịch sử xin giờ** hiển thị tối đa 100 lời xin gần nhất của máy, kể cả những ngày trước.

## Xin thêm giờ và nhận phản hồi

1. **Trên máy con**, chọn 5, 10 hoặc 15 phút rồi bấm **Xin thêm giờ**. Nếu mất mạng, KidSafe lưu lời xin và gửi khi kết nối lại. Với lời xin đang chờ, app nhắc con chờ 10 phút trước khi gửi tiếp.
2. **Trên web phụ huynh**, mở hồ sơ con và chọn **Yêu cầu từ con**. Tìm đúng máy, thời điểm và số phút. Có thể chọn một lý do có sẵn rồi bấm **Đồng ý** hoặc **Không đồng ý**. Khi đồng ý, máy nhận lệnh cộng đúng số phút con xin cho ngày duyệt. Khi từ chối, số phút còn lại giữ nguyên. Lịch sử dụng và danh sách chặn vẫn áp dụng.
3. **Trên máy con**, biểu tượng KidSafe ở khay hệ thống gửi thông báo khi nhận phản hồi, kể cả sau khi máy có mạng trở lại. Nếu bỏ lỡ thông báo, mở **Hôm nay của em → Lịch sử xin giờ** để xem thời điểm, số phút, kết quả và lý do. Trạng thái “Máy đang nhận thêm thời gian” cho biết ba mẹ đã đồng ý và máy đang chờ nhận lệnh cộng giờ.

Đóng cửa sổ chỉ thu về tray. Chọn **Thoát (agent cũng dừng)** mới dừng tray. Không có chế độ agent ẩn. `/child` trên web được giữ cho phụ huynh xem báo cáo và tương thích tài khoản cũ, không phải bước con phải sử dụng.

## Kiểm tra an toàn trên máy phát triển

```powershell
.\.venv\Scripts\python.exe -m agent.child_window --preview
.\.venv\Scripts\python.exe -m scripts.check_child_window --output .tmp/child-ui
```

Hai lệnh chỉ mở UI với dữ liệu mẫu; nút gửi bị tắt trong preview. Không có service, lease, khóa máy, kết thúc tiến trình hoặc đổi DNS. Công cụ chụp chỉ dùng `PrintWindow` của chính cửa sổ mẫu, không chụp desktop.

Bộ cài Windows 1.2.0 đã có giao diện phản hồi, lịch sử và Python đi kèm. Dùng máy ảo Windows mới để thử cả luồng. Nếu máy con đã cài bản cũ, cần gỡ bản cũ đúng quy trình trước khi cài lại và ghép đôi. Cài đặt service, hiển thị thông báo thật trong tài khoản Windows thường và áp dụng hạn mức cần được nghiệm thu trên máy con.
