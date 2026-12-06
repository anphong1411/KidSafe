# Dữ liệu phân loại mẫu

`domain_categories.csv` là bảng gợi ý thủ công để trình bày sáu nhóm của đề và nhóm Mua sắm, không phải dịch vụ đánh giá độ an toàn của website. Chưa xác minh toàn bộ miền còn hoạt động hay mọi nội dung trên miền phù hợp trẻ em. Không truy cập nội dung người lớn để xây bảng này.

Nhóm Mua sắm chứa 10 miền mua bán. Hồ sơ mới bật lọc nội dung người lớn và để phụ huynh chọn chặn mua sắm. Agent 1.2.0 chuyển các truy vấn cần phân giải sang Cloudflare Families (1.1.1.3) khi bật lọc người lớn. Dịch vụ cũng lọc miền độc hại. Dòng adult-category.example là dữ liệu minh họa. Một miền giáo dục lớn có thể chứa nội dung dành cho người lớn tuổi hơn; nhãn giáo dục không bảo đảm toàn bộ nội dung thích hợp. Các miền con là mục lọc riêng, không được tính là website độc lập trong báo cáo độ bao phủ.

Nguồn: danh sách minh họa do Codex biên soạn từ tên tổ chức/dịch vụ công khai; `review_status=provisional_manual` chủ động giữ trạng thái chưa nghiệm thu. Script tái tạo: `python -m scripts.build_domain_data`. Không dùng bảng này làm bằng chứng đạt phép đo DNS 50 miền hoặc 20 miền giáo dục: các phép đo phải có tập expected/actual riêng và kết quả truy vấn thật. Cần kiểm tra thủ công nguồn/category trước khi nộp; không tuyên bố đạt R-F2-04 từ số dòng đơn thuần.

## Bộ dữ liệu kiểm thử DNS an toàn (`dns_test_corpus.csv`)

`dns_test_corpus.csv` gồm **60 tên miền công khai, an toàn** (tuyệt đối không dùng miền nội dung người lớn thật, tuân thủ `R-F2-09`), khớp cấu trúc Phụ lục đề gốc:
- **20** miền Giáo dục (kiểm tra 0 dương tính giả)
- **10** miền Giải trí phù hợp lứa tuổi
- **8** miền Mạng xã hội
- **7** miền Trò chơi trực tuyến
- **5** điểm cuối DNS-over-HTTPS (DoH + canary)
- **10** miền mô phỏng cần chặn dùng tên miền dành riêng chuẩn RFC 2606 (`blocked-test-01.example` … `blocked-test-10.example`)

Cột `in_50_set=true` đánh dấu chính xác tập con **50 tên miền** (20 giáo dục + 10 giải trí + 8 mạng xã hội + 7 trò chơi + 5 miền mô phỏng chặn) để đối chiếu ngưỡng ≥95% trên bộ 50 và 0/20 dương tính giả trên bộ giáo dục (`Q-SOURCE-01`). Kiểm thử tự động nằm tại `tests/agent/test_dns_corpus.py`.
