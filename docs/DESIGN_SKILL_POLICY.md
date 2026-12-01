# Vận dụng skill thiết kế cho KidSafe

## Phạm vi và nguồn

D064 — 2026-12-01. Người dùng yêu cầu chỉ dùng phần an toàn và phù hợp dự án. Đây là hướng dẫn bổ sung cho R-A05, R-F3-02/03 và các quyết định giao diện; không thay yêu cầu DoAn01 hay chức năng sản phẩm.

- Taste 2.5.0 trong `.agents/skills/design-taste-frontend/` vẫn là bản đã cài. Đã đọc bản 2.5.1 người dùng gửi và đối chiếu [SKILL.md upstream](https://github.com/Leonxlnx/taste-skill/blob/main/skills/taste-skill/SKILL.md); chưa nâng gói hoặc bật hook.
- UI UX Pro Max tiếp tục dùng bản tham khảo cục bộ ở `.local-tools/design-skills/ui-ux-pro-max/`, commit `713eef51b04efc98d6fa565323b495f7c9c89fd4`; xem [đánh giá nguồn](DESIGN_SKILL_REVIEW.md). Không coi đây là bản mới nhất hoặc skill toàn cục.
- Trang CLI tiếng Việt trả 403 trong lần đọc; đối chiếu [README chính thức](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill). Liên kết `main` có thể thay đổi, không phải dấu vân tay của bản đã cài.

## Nguyên tắc áp dụng khi làm UI

1. Viết tiếng Việt ngắn, tự nhiên, gọi đúng chức năng; không thêm số liệu, lời chứng thực hoặc trạng thái giả để trang trông đầy hơn.
2. Dùng lại token màu, font, khoảng cách và component sẵn có. Căn đều hai mép, giữ cấp chữ rõ, tránh nhãn gãy dòng và nút lệch hàng. Ưu tiên chữ nội dung khoảng 16px, chiều cao dòng thoáng; kiểm font tiếng Việt và zoom thay vì áp một cỡ cho mọi thành phần.
3. Dashboard phụ huynh giữ phong cách kem/nâu/xanh rêu D026, bố cục gọn để đọc dữ liệu. Trang tải giữ ảnh, gallery và hiệu ứng cuộn đã chốt; không tự thay bố cục chỉ để khớp template.
4. Con dùng app Windows đã ghép đôi D050. Nội dung đơn giản, thời gian còn lại và Xin thêm giờ dễ thấy. `/child` là báo cáo/legacy, không thành bước đăng nhập bắt buộc cho trẻ.
5. Kiểm tra desktop/mobile, tương phản, focus, nhãn form, lỗi sát ô nhập và trạng thái đang lưu/thất bại. Thao tác không phụ thuộc riêng vào hover; icon cần tên truy cập khi không có chữ.
6. Animation phục vụ phản hồi hoặc giải thích, không cản đọc và thao tác. Ưu tiên `transform`/`opacity`, tôn trọng `prefers-reduced-motion`, có nội dung/nền dự phòng; giảm hoạt động khi tab ẩn. Hiệu ứng landing không tự lan sang bảng số liệu hoặc cửa sổ native.

## Những quy tắc không áp đặt

Không bắt buộc mỗi section cao một màn hình, mỗi trang có cảnh chuyển động lớn, dùng ảnh khắp dashboard hoặc thêm shader mới. Không tự bỏ mô tả ảnh/nhãn hướng dẫn người dùng đã chốt. Giữ Jinja2 + HTMX, không thêm React/shadcn/GSAP hoặc dependency chỉ vì tài liệu mẫu yêu cầu. Dữ liệu, quyền riêng tư và luồng xác thực được ưu tiên hơn trang trí.

## Sử dụng công cụ bên ngoài

Đọc Markdown và tham khảo nguyên tắc không đòi hỏi cài CLI. Workflow đầy đủ có thể cần tài nguyên và mã thực thi đi kèm. Bản Taste 2.5.1 có khai báo hook gọi Node chạy `scripts/gate.mjs`; không sao chép/bật hook hoặc chạy script chưa xem xét. Trước khi bổ sung công cụ, kiểm nguồn/commit, mã và dependency liên quan, quyền truy cập, thao tác ghi và kết nối mạng; ưu tiên công cụ có sẵn và dữ liệu thử. Không chạy installer toàn cục hay với quyền admin chỉ để đọc skill. Đối chiếu hash xác nhận nguồn, không chứng minh mã không có lỗ hổng hoặc mã độc.

## Kiểm chứng cho thay đổi tiếp theo

Chọn kiểm tra theo phần UI thực sự sửa: ảnh responsive, chuột/bàn phím/cảm ứng, reduced motion và luồng lưu dữ liệu khi liên quan. Ghi bằng chứng và phần chưa thử; không coi checklist thiết kế là nghiệm thu Windows/service/DNS. D064 chỉ cập nhật tài liệu hướng dẫn, không thay UI, dependency hoặc bản skill đã cài, nên không chạy lại kiểm thử sản phẩm.
