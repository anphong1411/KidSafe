# Đánh giá giao diện và animation KidSafe

**Cập nhật D056:** hai lỗi còn lại D047 (polling làm mất focus, sidebar mobile thiếu vòng đời bàn phím) đã sửa và kiểm tra thực bằng Chrome; hover cảm ứng đã sửa D048. Đồng thời sửa menu landing ẩn liên kết trên mobile, font/touch target, auth fallback GET và hướng dẫn xin giờ cũ. Các kết luận “chưa duyệt” bên dưới là lịch sử trước sửa. [Kết quả mới nhất](../docs/evidence/d056-web-polish/README.md)

Ngày 2026-11-07. Đối chiếu R-A05, R-F3-02/03, R-F4-02/04 và các yêu cầu thiết kế D026, D040–D044. Đây là báo cáo đánh giá theo yêu cầu người dùng.

Cập nhật D048: hover CTA trang tải đã được giới hạn cho chuột và kiểm tra lại bằng thao tác chạm. Hai phát hiện về polling/focus và menu dashboard chưa được sửa trong hạng mục trang tải. [Bằng chứng](../docs/evidence/d048-video-motion/README.md)

## Phạm vi và bằng chứng

Đã đọc CSS/JS/template của dashboard, trang trẻ, đăng nhập và trang tải. Đã rà phần preview Streamlit và tray Windows để xác định phạm vi chuyển động. Dùng Taste Skill 2.5, Emil, improve-animations và review-animations.

- Chrome trên Windows kiểm tra 11 trang ứng dụng tại 1440, 1280, 1024, 768, 390 và 360 px, tổng cộng 66 bố cục. Kết quả không tràn ngang, không có chữ nhỏ hơn 14px trong các trang được đo, không lỗi JavaScript, không phát hiện lệch lưới lịch, nhãn hồ sơ hay đáy KPI.
- Đã xem ảnh desktop của Tổng quan, Thời gian & lịch, Ứng dụng, Điều khiển nhanh, Báo cáo và ảnh mobile của Lọc website, đăng nhập, trang trẻ. Đã kiểm tra trang tải với giảm chuyển động và thao tác chạm qua Chrome.
- Dữ liệu ứng dụng lấy từ hồ sơ QA riêng trên cổng 8447. Lệnh kiểm tra lỗi mạng được chặn ngay trong bộ nhớ trình duyệt và trả lỗi giả lập, không gửi lệnh điều khiển đến agent.
- Đã quan sát polling 15 giây, vị trí focus, menu mobile, modal xin thêm giờ, hover bằng cảm ứng và reduced motion. Phiên kiểm tra không ghi nhận lỗi JavaScript.

## Đánh giá giao diện

Tổng thể đã cân đối và dễ đọc. Dashboard dùng màu kem/nâu/xanh rêu thống nhất, thẻ và nút có cùng nhịp, lưới thời gian thẳng hàng. Trang trẻ nhẹ hơn, lời chào rõ và nút xin thêm giờ dễ nhận ra. Trang tải có ảnh và hội thoại giúp giải thích sản phẩm, các góc nhìn và thẻ cài đặt thể hiện đúng các lựa chọn D044.

Khoảng trống cuối trang Tổng quan xuất hiện khi các cột có lượng dữ liệu khác nhau. Đây là điểm có thể tinh gọn khi nâng cấp thiết kế, chưa phải lỗi bố cục. Bản QA có dữ liệu ít nên biểu đồ và thẻ hoạt động còn thưa.

Đánh giá bằng mắt là giao diện ứng dụng đã ở mức tốt để demo. Phần tương tác còn ba phát hiện dưới đây trước khi chốt hoàn thiện.

## Phát hiện đã xác nhận

Các giá trị trong cột After là đề xuất.

| Mức | Vị trí | Before | After | Why |
| --- | --- | --- | --- | --- |
| Cao | [app.js](<D:/DoAN MMT/dashboard/static/app.js:41>), [load](<D:/DoAN MMT/dashboard/static/app.js:752>) | Sau 15 giây, toàn bộ nội dung màn hình được thay. Dropdown đang focus bị tháo khỏi DOM, activeElement trở về BODY. Giá trị máy đã chọn vẫn được giữ. | Cập nhật từng vùng dữ liệu hoặc giữ trạng thái và focus theo khóa ổn định. Có thể trì hoãn lần thay DOM khi đang thao tác trong màn hình. | Người dùng bàn phím mất vị trí đang chọn ngay cả khi không chuyển trang. |
| Trung bình | [menu mobile](<D:/DoAN MMT/dashboard/static/app.js:930>), [Escape handler](<D:/DoAN MMT/dashboard/static/app.js:880>) | Menu mở dạng lớp phủ nhưng Escape không đóng. Có thể đặt focus vào ô chọn hồ sơ đang nằm sau sidebar. | Quản lý chuyển và trả focus, đóng bằng Escape, đồng bộ aria-expanded và khả năng tương tác của vùng bị che. | Trên điện thoại có bàn phím, người dùng có thể thao tác vào nội dung không nhìn thấy. |
| Trung bình | [hover CTA](<D:/DoAN MMT/dashboard/static/download.css:226>) | Trên Chrome cảm ứng 390×844, sau nhả chạm và chờ 650ms, nút tải vẫn khớp :hover và giữ translateY(-2px). Thiết bị báo hover:none, pointer:coarse. | Bọc chuyển động hover trong @media (hover: hover) and (pointer: fine). Giữ focus-visible cho bàn phím. | Cảm ứng có trạng thái hover tồn tại sau thao tác, nên phản hồi nút thiếu nhất quán. |

## Kết luận về chuyển động

**Chưa duyệt hoàn thiện tương tác.** Ưu tiên xử lý focus khi polling và menu mobile, sau đó giới hạn hover cho đúng thiết bị.

Dashboard, đăng nhập và trang trẻ hiện không có khai báo animation/transition riêng. Đổi màu tức thì phù hợp với các thao tác lặp lại. Trang tải có animation CSS; parallax, hai hướng xuất hiện, thẻ sticky, hội thoại và ánh xanh FAQ là yêu cầu có chủ đích D044. Reduced motion đưa trang tải về trạng thái đứng yên, nội dung vẫn hiển thị.

Preview Streamlit dùng lại CSS dashboard. Tray dùng thông báo/hộp thoại của Windows, không có bộ animation tùy biến để đánh giá trong mã. Chưa đo dropped frames/FPS trên điện thoại thật hoặc hiệu năng thiết bị thấp.

## Hai cơ hội bổ sung có ích

- Nút bấm bằng chuột/cảm ứng có thể thêm phản hồi nhấn ngắn, scale 0.97 trong 100–160ms, để thao tác có cảm giác rõ hơn. Với hành động bàn phím hoặc lặp lại nhiều, ưu tiên phản hồi tức thì.
- Modal xin thêm giờ hoặc nhật ký có thể thử chuyển trạng thái 160–200ms với transform/opacity, origin ở giữa. Với reduced motion, giữ phản hồi màu/độ mờ và bỏ dịch chuyển. Đây là phần tinh chỉnh sau khi các lỗi focus được giải quyết.

## Các giả thuyết đã loại

- Nút điều khiển không bị giữ disabled sau lỗi API. Browser giả lập HTTP503 xác nhận nút được bật lại nhờ finally ở cuối click handler.
- Mở phần hướng dẫn cấp tài khoản khi thẻ cài đang sticky không làm nhảy vị trí dòng được bấm. scrollY và vị trí summary giữ nguyên trong lần kiểm tra.
- Thời lượng animation marketing 620ms/1600ms không bị xếp như lỗi thời lượng tương tác dashboard.

## Ảnh kiểm tra

[Menu mobile đang che vùng focus](ui-audit-assets/mobile-menu.png) · [Modal xin thêm giờ](ui-audit-assets/child-request.png)
