# App Windows của con

Phụ huynh quản lý trên website. Con dùng KidSafe trên Windows, không cần mở trang web hoặc đăng nhập tài khoản web của con.

## Bắt đầu

1. Phụ huynh đăng ký/đăng nhập website, thêm hồ sơ con và lấy tệp kết nối/mã ghép đôi.
2. Cài bộ cài Windows trên máy con, chọn tài khoản **Windows thường** và ghép bằng mã8 ký tự trong10 phút.
3. Khi đăng nhập tài khoản Windows của con, tray hiện và mở **Hôm nay của em**. Có thể mở lại bằng biểu tượng KidSafe hoặc KidSafe trong Start.

**Ghép đôi và bắt đầu dùng máy.** Máy ba mẹ chạy web. Chỉ tài khoản Windows của con chạy bộ đếm. Bộ cài báo “Đã kết nối thành công”, sau đó khi KidSafe hiện trong phiên của con, app mới đếm thời gian sử dụng. Với máy đầu tiên của hồ sơ mới, trong lịch cho phép của một ngày thường, đồng hồ bắt đầu ở 120/120 phút. Sau một giây sử dụng, đồng hồ hiện 119 phút 59 giây / 120 phút. Mở lại app trong ngày tiếp tục từ số còn lại.

**Nếu cùng một máy xuất hiện hai lần.** Gỡ rồi ghép lại có thể tạo hai mã thiết bị cho cùng một tên Windows. Ở bước tạo mã, web hiển thị phần giờ còn có thể cấp. Khi một lần ghép trước đã giữ quỹ offline, server cần xác nhận trả giờ từ lần ghép đó. Máy ba mẹ không chiếm phần giờ này.

**Khóa và mở tạm thời.** Khi ba mẹ bấm khóa, KidSafe hiện thông báo nổi trong khoảng hai giây trước khi khóa màn hình. Nếu ba mẹ đổi ý trong khoảng đó, app hủy cảnh báo khi nhận lệnh mới. Ba mẹ có thể bấm mở tạm thời ngay trên cùng máy. Nếu Windows đã khóa màn hình, con đăng nhập lại bằng tài khoản Windows như thường lệ.

Trong **Hôm nay của em**, con xem được thời gian còn trên máy này, quỹ giải trí, hoạt động trong ngày và những thay đổi từ ba mẹ. Mục **Lịch sử xin giờ** hiển thị tối đa 100 lời xin gần nhất của máy, kể cả những ngày trước.

Thanh xanh hiển thị số phút còn lại trên tổng số phút được cấp cho máy hôm nay. Ví dụ, đang còn 70/120 phút, ba mẹ cho thêm 23 phút thì máy hiện 93/143 phút sau khi nhận lệnh. Giờ chơi trò chơi và xem video nằm trong giờ dùng máy. Mục hoạt động cho biết thời gian dùng ứng dụng và số lượt truy vấn tên miền. KidSafe nhắc con lưu bài khi còn 10, 5 và 1 phút.

Hồ sơ mới có 120 phút từ thứ Hai đến thứ Sáu và 150 phút vào cuối tuần. Trong mục quản lý thời gian của web, ba mẹ có thể chọn **Ngày lễ của con** để áp dụng hạn mức cuối tuần cho một ngày cụ thể. Các máy chia nhau quỹ của hồ sơ.

## Xin thêm giờ và nhận phản hồi

1. **Trên máy con**, nhập số phút (1–1440), viết lời nhắn nếu muốn (tối đa 200 ký tự) rồi bấm **Xin thêm giờ**. Nếu mất mạng, KidSafe lưu cả lời nhắn và số phút rồi gửi khi kết nối lại. Với lời xin đang chờ, app nhắc con chờ 10 phút trước khi gửi tiếp.
2. **Trên web phụ huynh**, mở hồ sơ con và chọn **Yêu cầu từ con**. Tìm đúng máy, thời điểm và số phút. Có thể chọn một lý do có sẵn rồi bấm **Đồng ý** hoặc **Không đồng ý**. Khi đồng ý, máy nhận lệnh cộng đúng số phút con xin cho ngày duyệt. Khi từ chối, số phút còn lại giữ nguyên. Lịch sử dụng và danh sách chặn vẫn áp dụng.
3. **Trên máy con**, biểu tượng KidSafe ở khay hệ thống gửi thông báo khi nhận phản hồi, kể cả sau khi máy có mạng trở lại. Nếu bỏ lỡ thông báo, mở **Hôm nay của em → Lịch sử xin giờ** để xem thời điểm, số phút, kết quả và lý do. Trạng thái “Máy đang nhận thêm thời gian” cho biết ba mẹ đã đồng ý và máy đang chờ nhận lệnh cộng giờ.

Từ 1.3.1, khi con gửi lời xin, app đánh thức tác vụ gửi ngay sau khi lưu. Khi ba mẹ duyệt, lệnh cộng phút mang cả lời nhắn. Máy con có thể hiện cả hai trong cùng lần cập nhật. Trang yêu cầu đang mở của ba mẹ cập nhật theo nhịp làm mới của web.

Đóng cửa sổ chỉ thu về tray. Chọn **Thoát (agent cũng dừng)** mới dừng tray. Không có chế độ agent ẩn. `/child` trên web được giữ cho phụ huynh xem báo cáo và tương thích tài khoản cũ, không phải bước con phải sử dụng.

## Kiểm tra an toàn trên máy phát triển

```powershell
.\.venv\Scripts\python.exe -m agent.child_window --preview
.\.venv\Scripts\python.exe -m scripts.check_child_window --output .tmp/child-ui
```

Hai lệnh chỉ mở UI với dữ liệu mẫu; nút gửi bị tắt trong preview. Không có service, lease, khóa máy, kết thúc tiến trình hoặc đổi DNS. Công cụ chụp chỉ dùng `PrintWindow` của chính cửa sổ mẫu, không chụp desktop.

Bộ cài Windows 1.3.0 cần đi cùng máy chủ đã cập nhật. Trước khi ghép lại, gỡ bản cũ trên máy con bằng mật khẩu phụ huynh trong lúc máy chủ đang chạy. Không thu hồi thiết bị hoặc xóa hồ sơ con trên web trước khi gỡ: khi đó bộ gỡ sẽ không xác nhận được mật khẩu. Gỡ thành công thì máy chủ tự thu hồi thiết bị. Nếu máy mới hiện 0/0 phút, kiểm tra phần chia trong **Thiết bị & ghép đôi**. Quỹ mà máy cũ đã nhận vẫn được giữ đến khi có xác nhận. Nếu máy thay thế là máy hoạt động duy nhất và đang giữ 0 phút, khi máy cũ xác nhận trả quỹ, máy thay thế có thể dùng phần trả lại từ ngày kế tiếp. Ba mẹ có thể cộng giờ riêng cho hôm nay trong **Điều khiển nhanh**. Cài service, hiển thị thông báo trong tài khoản Windows thường và khóa máy đúng hạn cần được nghiệm thu trên máy con.
