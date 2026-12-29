# Khai báo sử dụng AI cho đồ án KidSafe

**29/12/2026 · Quay lại video demo hai màn hình.** Antigravity quay lại toàn bộ bản demo song song web phụ huynh (`1280×720`) và máy ảo Windows 11 `KidSafe-Child01` (`1280×720`) bằng Playwright CDP screencast và `VBoxManage screenshotpng`, ghép thành `KidSafe-Demo-2026-12-29.mp4` (`2560×720`, `30 fps`, `05:16.60`, không tiếng/phụ đề), kiểm tra giải mã và khung hình, tải lên Google Drive `DEMO-MMT` (`1_46w2ofzZ0AJlDX6CZC9TwcAbByCKOr2`), chuyển hai mục cũ vào thùng rác Drive và xóa toàn bộ tệp tạm trong `.tmp/`. Không sửa mã sản phẩm. [Chi tiết](IMPLEMENTATION_LOG.md#quay-demo-kidsafe).

**29/12/2026 · Quay demo (lượt đầu, đã thay thế).** Codex điều khiển web và máy ảo thử nghiệm, đồng bộ hai màn hình, ghép và kiểm tra 11 cảnh cũ (`KidSafe-Sanh-Khoa.mp4`, đã chuyển vào thùng rác Drive sau khi thay bằng bản mới). Bản raw không có tiếng hoặc phụ đề. Không sửa mã sản phẩm.

**29/12/2026 · Kịch bản video.** Codex đối chiếu phân công, đề gốc, báo cáo F1–F5 và phụ lục mạng. Theo yêu cầu của nhóm, Codex cập nhật thao tác, lời đọc và chú thích cho 11 cảnh trong Google Docs và [bản trong kho mã](DEMO_REVIEW_2026-12-29.md). Đã kiểm tra các mốc thời gian, nội dung lưu trên Docs và cách ngắt trang của bản xuất PDF. Chưa kiểm chứng video thành phẩm.

**28/12/2026 · Minh chứng chương 5 của Vĩnh.** Codex hỗ trợ đối chiếu mục 5 của DoAn01, điều khiển máy ảo thử nghiệm, chạy pytest, đo thời gian, chụp cửa sổ VM và web, kiểm tra CSV/JSON, tổng hợp bảng STRIDE và ASVS, cập nhật năm báo cáo Google Docs và bản cục bộ. Ảnh PowerShell ghi rõ tên tệp khi hiển thị lại dữ liệu đã đo. Phân biệt giờ đo với giờ chụp và kiểm thử cô lập với dịch vụ đã cài. [Nhật ký kiểm chứng](IMPLEMENTATION_LOG.md) ghi giới hạn và các kết quả chưa đạt. Không dùng hình tạo sinh thay ảnh thử và không thay đổi mã sản phẩm.

**2026-12-18 · Rà soát bài nộp.** Dùng Claude Code (Claude Opus 5.5) đối chiếu đề với bản git `0731c20`, đọc mã tìm lỗi, bổ sung script dữ liệu mẫu, sửa script kiểm tra, test và tài liệu. Mã app giữ nguyên theo quyết định của người dùng. Đã chạy 199 test và thử máy chủ HTTPS cục bộ. Kết quả nghiệm thu VM được trích từ nhật ký của nhóm, AI không chạy lại. Nhóm cần tự xem lại thay đổi trước khi nộp. [Nhật ký](IMPLEMENTATION_LOG.md)

## 2026-12-05 — Hỗ trợ phân công và hướng dẫn hồ sơ

Codex hỗ trợ soạn docs/PhanCong_NghiemThu_BaoCao_Video_KidSafe.docx từ phân chia của người dùng và đề DoAn01: nhiệm vụ 4 người, ca F1–F5/ảnh, khung báo cáo/M1–M6, kịch bản 6:30. Đã đọc lại OOXML gốc bằng shared-read, SHA-256 khớp ff806ec2b9c2b1ab5313f2c9ab8d4f6187bbd9b0793777407687a3ee14893078, đối chiếu REQUIREMENTS/audit/quyết định hiện hành. Kiểm DOCX mở lại được, 4 heading chính, 6 bảng và 50 ID F/P/M đủ; chưa kiểm render toàn bộ trang do công cụ bị giới hạn. Không tạo số đo, kết quả Windows/mạng, % đóng góp hoặc xác nhận giảng viên. Đã báo mâu thuẫn nhóm 3 theo đề với phương án 4 người; nhiệm vụ bổ sung là đề xuất. Con người cần thực hiện test, điền dữ liệu thật, rà báo cáo và tự đánh giá trước nộp.

**2026-12-06 · Rà soát mục 5–6 và bổ sung hạng mục thiếu.** Dùng Antigravity phối hợp `codex-planner` rà soát mục 5 (BB/NC) và mục 6 (M1–M6) theo bản trích `docs/sources/DOAN01_EXTRACT.txt`; triển khai xác thực mật khẩu phụ huynh khi gỡ cài đặt (`R-F4-05`), phân bổ offline nhóm ứng dụng nhiều máy (`R-F1-06`), chuyển băm mật khẩu sang Argon2id (`R-F5-01`) kèm nâng cấp hash `scrypt$` cũ, các bản vá bảo mật/audit `R-F5-02/04/05/06`, `R-F4-04`, `R-F3-04`, bộ kiểm thử DNS an toàn 50/20 (`R-F2-03/09`), tùy chọn khóa cổng 53 trên lab (`R-F2-07`), và đồng bộ `PRIVACY.md`, `THREATMODEL.md` (ASVS v4.0.3), bảng M2 (`REPORT_PLAN.md`). Đã kiểm chứng toàn bộ suite `pytest`; các phép đo và nghiệm thu Windows VM/báo cáo cuối giữ nguyên trạng thái chờ thực hiện.

**2026-12-04 · Ứng dụng từ VM và giảm giờ.** Codex đối chiếu DoAn01, sửa luồng chọn tên và SHA-256, tách bộ đếm ứng dụng khỏi truy vấn DNS và kiểm tra xác nhận giảm giờ. Đã kiểm qua pytest, Chrome và tài khoản thường trên VM với hồ sơ thử riêng. [Kết quả và giới hạn](IMPLEMENTATION_LOG.md)

**2026-12-04.** Codex đối chiếu đề Word theo SHA-256, lần theo phân bổ giờ máy cũ/mới và cảnh báo giữa service và tray, sửa luồng xin giờ, lịch ngày lễ và giao diện. Người dùng chọn ngày áp dụng mức 150 phút. Codex kiểm thử API, bộ đếm, cửa sổ Win32 với dữ liệu mẫu, web bằng Chrome và bộ cài. [Nhật ký và giới hạn](IMPLEMENTATION_LOG.md)

**Cập nhật 2026-12-03 · R-P02/P063.** Codex sửa nhịp định kỳ trong agent/runtime.py thành 60 giây theo đồng hồ monotonic và kiểm tra policy giữa hai nhịp. Ca kiểm thử trong tests/agent/test_child_app.py kiểm tra các mốc gửi khi xử lý mạng mất 4 giây. Độ trễ áp dụng policy thực tế (R-F4-02) còn chờ đo trên VM.

## 2026-12-03 · Phản hồi và lịch sử xin thêm giờ

Codex thực hiện luồng duyệt và từ chối, thông báo ở máy con, lịch sử nhiều ngày, kiểm thử và cập nhật hướng dẫn. Đã chạy pytest, kiểm tra thao tác phụ huynh trên Chrome và kiểm tra cửa sổ Win32 với dữ liệu mẫu. Đã đóng gói lại ứng dụng Windows. [Kết quả và phạm vi kiểm chứng](IMPLEMENTATION_LOG.md)

## D066 — 2026-12-01

Codex phân tích prompt Fernly người dùng cung cấp, đối chiếu DoAn01/R-A05/R-F3, viết stylesheet parent và chỉnh template/chart, dùng Taste/Emil/animate/review-animations để rà soát. Kiểm chứng tự động và ảnh bằng Chrome trên dữ liệu thử riêng; 77 pytest passed. Không thay skill/dependency, không phát sinh bằng chứng native giả. [Báo cáo](evidence/d066-parent-refresh/README.md).

## D065 — 2026-12-01: kiểm tra truy vết toàn bộ đề

Codex dùng skill đọc tài liệu Word, đọc OOXML nguồn chỉ để đối chiếu nội dung/hash, rà kiến trúc và các phần mã/test liên quan, lập báo cáo/JSON 66 yêu cầu với vị trí và giới hạn. Tự chạy 158 ca pytest đạt với dữ liệu tạm và quyền loopback ngoài sandbox sau lượt sandbox bị ngắt; không lấy kết quả protocol/mô phỏng làm số đo Windows. Cập nhật ARCHITECTURE, REQUIREMENTS, AGENTS và nhật ký theo yêu cầu phải cảnh báo ngay khi yêu cầu mới trái đề. Không tạo kết quả lab, báo cáo Word/PDF/video hoặc phân công/% đóng góp giả; các mục thiếu được ghi minh bạch. [Bằng chứng](evidence/d065-requirements-audit/README.md).

## D064 — 2026-12-01: đọc và chọn lọc hướng dẫn thiết kế

Codex đọc tài liệu skill người dùng gửi, đối chiếu GitHub và trạng thái bản cục bộ, viết DESIGN_SKILL_POLICY và bổ sung hướng dẫn ghi nhớ vào AGENTS. Chỉ chọn nguyên tắc phù hợp Jinja2/HTMX, style phụ huynh và app Windows của con; ghi rõ khác biệt giữa tham khảo văn bản và thực thi script. Kiểm tra liên kết nội bộ mới và hash skill/manifest không đổi. Không cài công cụ mới, nâng gói, bật hook, sửa UI hoặc tuyên bố repo bên ngoài không có mã độc.

## D057 — Kiểm tra và chuẩn bị gói phát hành

Codex dùng Taste/Emil để rà bố cục và thao tác, tái hiện và sửa race sidebar, làm rõ trạng thái báo cáo giải trí, cập nhật luồng cài trên web và hướng dẫn LAN. Đối chiếu tài liệu GitHub/Streamlit, chọn GitHub Pages cho tải bộ cài theo quyền tự quyết của người dùng. Build bộ cài bằng công cụ có sẵn, kiểm pytest, Chrome và cửa sổ native bằng dữ liệu thử. Không dùng dữ liệu thật để phát hành. [Bằng chứng](evidence/d057-download/README.md)

## D056 — Shader và kiểm tra toàn web

Codex tích hợp shader do người dùng cung cấp, viết WebGL lifecycle/fallback, chỉnh menu và phối hợp hai tác vụ phụ đọc mã để rà landing/dashboard. Một tác vụ phụ triển khai các lỗi dashboard/auth đã được xác nhận; Codex đọc lại và kiểm chứng bằng Chrome trên DB QA. Dùng Taste/Emil và các skill chuyển động phù hợp, kiểm tra ma trận 13 trang, shader lifecycle, bàn phím và auth fallback; chạy 54 test. Không sinh ảnh, cài thư viện, đổi DNS hay cài agent trên host. [Bằng chứng](evidence/d056-web-polish/README.md)

## D055 — Hiệu chỉnh theo ảnh mẫu

Codex nhận đính chính từ người dùng, thay cách hiểu viền chữ D054 bằng nền tối chuyển sắc, thêm heading và kiểm tra lại Chrome. Ảnh gốc, dependency và backend không đổi. [Bằng chứng](evidence/d055-gradient/README.md)

## D054 — Caption trắng trong ảnh

Codex sửa CSS vị trí/chữ và bỏ hàm đo caption không còn dùng; kiểm tra Chrome và xem ảnh desktop/mobile. Giữ nguyên bốn ảnh, không sinh tài nguyên hoặc thêm dependency. [Bằng chứng](evidence/d054-caption/README.md)

## D053 — Gallery gọn và ảnh rõ màu

Codex dùng Taste, Emil, animate và review-animations để sửa template/CSS/JS theo bốn ảnh phản hồi: giảm chữ và khoảng trắng, bỏ phủ tối ảnh, thêm pill chức năng, giữ một câu mô tả. Đo typography/khoảng cách/tương phản, kiểm tra chuyển động và khả năng truy cập bằng Chrome, dùng checker Taste. Không sinh/chỉnh ảnh hoặc thêm dependency. [Bằng chứng](evidence/d053-clear-gallery/README.md)

## D052 — Giới thiệu và gallery ảnh

Codex viết lại HTML/CSS/JS của phần Cách hoạt động từ yêu cầu và component tham khảo do người dùng dán, dùng Taste/Emil/animate và rà theo review-animations. Bốn ảnh do người dùng cung cấp được sao chép nguyên byte, không sinh hoặc chỉnh ảnh. Đo tương tác bằng Chrome CDP, chạy checker của Taste và kiểm thử download. Không thêm React/npm, không đổi backend hay bộ cài Windows. [Bằng chứng](evidence/d052-how-gallery/README.md)

## D051 — Căn bố cục và rà chữ

Codex dùng Taste/Emil, đo font và vị trí bằng Chrome, sửa HTML/CSS rồi kiểm tra ba trang ở tám kích thước, xem ảnh desktop/mobile. Giữ ảnh và hệ phông đã có, không sinh tài nguyên mới. [Bằng chứng](evidence/d051-auth-layout/README.md)

## D050 — Giao diện app Windows của con

Codex triển khai UI Win32 native, nối tray/service và API đọc theo thiết bị, thêm kiểm thử request/ownership/cache và sửa hướng dẫn theo lựa chọn app-only của người dùng. Dùng GDI/Pillow có sẵn, không sinh ảnh hay cài thư viện UI mới. Đã mở cửa sổ mẫu và thử lại với runtime đóng gói; ảnh bằng chứng dùng dữ liệu mẫu và chỉ chụp cửa sổ kiểm tra. [Bằng chứng](evidence/d050-child-native/README.md)

## D049 — Đăng ký phụ huynh và sửa luồng trang tải

Codex triển khai API/form đăng ký, migration tên mã hóa, sửa hướng dẫn và viết 5 câu FAQ theo yêu cầu. Dùng Taste/Emil cho giao diện, giữ ảnh hiện có; không tạo ảnh mới. Kiểm thử server, lưu tài khoản qua khởi động lại, phiên chưa đăng nhập/đăng xuất và thao tác Chrome trên dữ liệu QA. [Bằng chứng](evidence/d049-registration/README.md)

## D048 — Chuyển động dựa trên video người dùng

Codex trích khung hình video cục bộ, đối chiếu mẫu Linea, chỉnh CSS view timeline và viết JavaScript đo bố cục/quản lý dừng tin nhắn. Dùng Taste Skill, animate và Emil; rà sau sửa theo review-animations. Ảnh AI cũ được tái sử dụng, không sinh ảnh mới. [Kiểm chứng](evidence/d048-video-motion/README.md)

## D047 — Đánh giá giao diện và animation

Codex dùng các skill Taste/Emil và hai tác vụ phụ đọc mã để rà dashboard, trang tải, preview và tray. Codex kiểm tra lại các phát hiện bằng Chrome và loại hai giả thuyết không tái hiện. [Báo cáo](../plans/UI_ANIMATION_AUDIT_2026-11-07.md)

## D046 — Bộ skill Emil

Codex đọc các tệp được gửi, xác nhận nguồn bằng mã băm, tải tài liệu phụ trợ và cài 9 skill vào dự án. Quy tắc phối hợp với Taste Skill được ghi trong AGENTS. [Kiểm chứng](evidence/d046-emil-skills/README.md)

## D045 — Cài Taste Skill 2.5.0

Codex đọc tệp người dùng, đối chiếu mã băm với nguồn chính thức, cài bộ tài nguyên theo commit và kiểm tra script. Cấu hình áp dụng cho công việc giao diện toàn dự án được ghi trong AGENTS. [Kiểm chứng](evidence/d045-taste-skill/README.md)

## D044 — Hiệu ứng cuộn và luồng cài đặt

Codex đối chiếu nguồn Linea, dùng CSS view timeline để dựng hiệu ứng cho nội dung KidSafe và viết lời kết mới. Đã kiểm tra bằng Chrome và thử cấp tài khoản trong cơ sở dữ liệu riêng. [Kiểm chứng](evidence/d044-download-motion/README.md)

## D043 — Giao diện trang tải lấy cảm hứng từ Linea

Codex phân tích mẫu Linea, dựng lại bố cục bằng Jinja và CSS, tạo ảnh hero bằng ImageGen và kiểm tra trên Chrome. [Ảnh và prompt](evidence/d043-linea-download/README.md)

## D042 — Trang tải và bộ cài Windows

Codex đóng gói runtime Python bằng Inno Setup, tái dùng script đăng ký service/tray, viết cửa sổ ghép đôi và triển khai trang tải Jinja. Codex dùng design-taste-frontend với hướng One motif, minh họa hai nửa mã ghép bằng SVG và kiểm tra trên Chrome. Kiểm tra runtime dùng hồ sơ QA. Chưa nghiệm thu Windows sạch.

## Preview phụ huynh trên Streamlit

Codex đóng gói template và tài nguyên KidSafe có sẵn, viết luồng đăng nhập demo qua Streamlit Secrets, tạo dữ liệu minh họa và kiểm tra gói chỉ chứa các tệp preview. Tài khoản để chia sẻ do người deploy đặt.

Codex bổ sung gói tệp rời và chạy lại luồng trên Chrome để hỗ trợ tải tệp qua trình duyệt.

## D041 — Tinh chỉnh trang trẻ

Codex thêm thanh giải trí, vẽ mèo ngủ và hộp thư bằng SVG, phân loại biểu tượng nhật ký và kiểm tra bố cục trong Chrome với dữ liệu QA.

## D040 — Trang trẻ và xin thêm giờ

Codex chỉnh giao diện Jinja/CSS/JS, vẽ lại gấu bằng SVG và nối số phút xin thêm đến lệnh đã duyệt. Chọn 5/10/15 phút trong phạm vi một lượt cộng theo D017/D038. Kiểm thử trên hồ sơ QA với thiết bị giả lập.

## D039 — Nhật ký dễ đọc

Codex tạo hàm tóm tắt, API 10 mục và bố cục danh sách chung cho phụ huynh và trẻ. Kiểm chứng bằng Pytest và Chrome trên dữ liệu QA. Xem [bằng chứng](evidence/d039-audit/README.md).

## D038 — Thiết bị, Điều khiển nhanh và Báo cáo

Codex kiểm tra giao diện bằng design-taste-frontend và Chrome, triển khai đồng hồ ghép đôi, đặt lại mật khẩu, xuất CSV và mốc hết hạn mới. Quyết định mốc hết hạn do người dùng xác nhận. Kiểm thử Windows dùng bộ đếm và tiến trình giả lập. Xem [bằng chứng](evidence/d038-demo/README.md).

## D037 — Lọc website

Codex triển khai công tắc, danh sách thẻ và xử lý dán URL trong JS/CSS. Dùng thư viện hậu tố đã có để chuẩn hóa phía server, bổ sung kiểm thử hồi quy và kiểm tra bằng Chrome với hồ sơ QA riêng. Xem [bằng chứng](evidence/d037-web/README.md).

## D036 — Năm nhóm ứng dụng

Codex triển khai giao diện Jinja2/CSS/JS và băm tệp qua Web Crypto. Cập nhật mô hình policy, heartbeat và quy trình chặn của agent. Dùng design-taste-frontend kiểm tra bố cục, Chrome và Pytest kiểm tra hành vi. Tiến trình Windows dùng trong test là giả lập. Xem [kiểm chứng](evidence/d036-app-groups/README.md).

## D035 — Lịch tuần và hạn mức giải trí

Codex sửa giao diện và kiểm tra dữ liệu, tích hợp bộ đếm giải trí vào chặn ứng dụng có thông báo, bổ sung kiểm thử hồi quy. Dữ liệu trình duyệt và tiến trình trong test là giả lập. Kết quả và giới hạn tại `evidence/d035-time/README.md`.

## D034 — 2026-11-05: trang điều khiển và giải trí theo ứng dụng

Codex hỏi định nghĩa nhóm giải trí, ghi câu trả lời user rồi triển khai Jinja/HTMX/CSS local, policy/stats/aggregate heartbeat và bộ đếm foreground durable. SVG icon code-native, giữ palette/type Design-PH, không tạo ảnh/thêm dependency. Chọn default gợi ý60phút cho field mới là quyết định triển khai, không giả người dùng đã chốt một quota; giữ quota thường/cuối tuần.

108testduynhất đạt theo105core+3TLS,18browserchecks,66layoutchecks; đã xem33ảnh. Log fullsuite từng lỗi socketWindows được giữ/ghi rõ; test mạng chạy lại theo nhóm đạt. Backup/nạp lại/smoke hai profile có CA đạt; chỉ hồ sơ QA tổng hợp được tạo/xóa. Quỹ mới chỉ theo dõi, chưa tự chặn hoặc phân bổ offline theo nhóm; chưa nghiệm thu Windows native. Xem `evidence/d034-controls/README.md`.

## D033 — 2026-11-05: rà chữ và tinh chỉnh parent dashboard

Codex đọc yêu cầu đính kèm, giữ nguyên nguồn; dùng design-taste-frontend nhánh app screens và Design-PH để rà typography/layout. Sửa Jinja/CSS/JS, thêm báo cáo trạng thái pending/sent/ACK và hai test hành vi. Không thêm thư viện runtime, đổi stack, bịa quota giải trí hoặc giờ cao điểm. SVG icon được viết trực tiếp, không tạo ảnh bằng AI.

Chrome thật đo10trang×6width, đã xem30ảnh cuối; 15 tương tác browser, 46test backend và một ca TLS/WebSocket pin thật đạt. Dữ liệu QA tổng hợp/profiletạm; xóa chỉ trên hồ sơ thử. Không nghiệm thu Windows native. Bằng chứng và ngoại lệ skill: `evidence/parent-refinement-2026-11-05/README.md`.

## D032 — 2026-11-05: ảnh đính kèm ở login

Codex dùng trực tiếp ảnh người dùng cung cấp, copy byte-identical vào tài nguyên local, không dùng imagegen/không chỉnh nội dung ảnh. Điều chỉnh CSS để giữ tỷ lệ và cân cột, thêm dấu chấm H1. Chrome kiểm8viewport, lỗi/đúng đăng nhập và đăng xuất; đã xem ảnh desktop/mobile, evidence login-family-image. Không suy ra kiểm chứng agentWindows từ thay đổi UI.

## D031 — SVG code-native và giản lược login

Codex vẽ SVG trực tiếp trong HTML theo yêu cầu người dùng, không dùng imagegen hay ảnh bên ngoài; không chèn chữ/số hiển thị, metadata truy cập nằm ngoài SVG. Bỏ mô tả/slogan và nối H1; giữ chức năng đăng nhập. Chrome đo8viewport, kiểm màu/chiều cao/zero-text/overflow và thử login sai/đúng/logout; đã xem ảnh desktop/mobile trong docs/evidence/login-connection. Chưa có thay đổi hoặc phép đo mới đối với agent Windows.

## D030 — UI đăng nhập

Codex dùng design-taste-frontend nhánh app screens và yêu cầu typography cụ thể của người dùng để sửa login.html/login.css; không tạo ảnh AI hoặc đổi palette. Tự đo và chụp8viewport bằng Chrome, xem ảnhdesktop/mobile, thử đăng nhập sai/đúng/logout, kiểm hồi quy auth liên quan. Evidence trong docs/evidence/login-refinement. Không chạy lại toàn bộ bộ92test cho thay đổi riêng template/CSS; không suy ra tính đúng của agent từ kiểm tra UI.

## D028 — bản app hoàn thiện mã và UI

Codex tiếp tục hoàn thiện hai giao diện Jinja2/HTMX, service/tray/appmonitor/DNS/installer/rollback, childaccount/request và các trường hợp ACK/cleanup. Parent theme sáng từ Design-PH là lựa chọn kỹ thuật được ủy quyền, không đổi nguồn người dùng. Bản cuối kiểm92test đạt, Chrome19bước đạt và ảnh1440/768/390; xem docs/evidence/README. Cài lại47dependency vào venv mới/import thành công. SourceZIP có manifest và loại bí mật/runtime.

Đã sửa lỗi phát hiện bởi chạy thật: HTMX giữ bodydataset cũ, giờ cộng chưaACK và giờ ngoại lệ bị cộng sai vào remaining, HTTP410 contract sauxóa, retryrefreshcleanup dài ngày, policyallocation pending. Agent tựrà bổ sung pystrayOSiconACK, venvredirector peeridentity và native lockobserver. Rà soát độc lập ở cuối gặp giới hạn sử dụng, không coi toàn bộ thay đổi đã được reviewer độc lập kiểm hết. Không điền thành quả sinh viên hoặc phần trăm đóng góp.

Không có test service/ACL/DNS/lock thật trên máy trẻ và không có đủ phụ lục mạng/báo cáo/video. Các lời khẳng định đạt bên trên chỉ giới hạn đúng test/bằng chứng đã chạy.

## Triển khai bắt đầu 2026-11-04

Theo D027, Codex tạo backend, lõi agent/adapter Windows, script TLS/lab, schema/data mẫu và bộ kiểm thử. Sol High xử lý backend/agent, Astra Low rà soát các lỗi bảo mật/replay/quota; agent phụ gặp giới hạn sử dụng, phiên chính tiếp tục hoàn thiện và kiểm tra. Không có đóng góp sinh viên hoặc % đóng góp được tự điền.

Đã kiểm: 54 test đạt theo docs/evidence/pytest-2026-11-04.xml, gồm real TLS và DNS loopback; script backend thật khởi động và smoke auth đạt. Các lỗi được sửa có retention/idempotency, policy version, PSL, serialized writes, deletion ACK retry và suspend counting. Chưa kiểm Windows service/user thường/ACL/tray/DNS adapter hoặc toàn bộ hệ thống; không gọi đây là kiểm chứng sinh viên đã làm. Dataset 234 dòng/sáu nhóm vẫn provisional_manual, không phải chứng nhận an toàn website. Các phần dự kiến phía dưới cần đối chiếu lại khi tới nghiệm thu.

Trạng thái: nhật ký chuẩn bị, chưa phải khai báo đã hoàn thành phần mềm. Khi nộp phải cập nhật theo công cụ/phần việc và kiểm chứng thực tế. Không ghi kết quả tự kiểm của AI thành kiểm tra của thành viên nếu chưa xảy ra.

## Nhật ký hiện có

| Ngày | Công cụ | Phạm vi hỗ trợ | Đầu ra | Kiểm chứng đã làm | Giới hạn/cần người kiểm tra |
| --- | --- | --- | --- | --- | --- |
| Trước 2026-11-03, chưa rõ ngày | Gemini, chưa rõ phiên bản | Gợi ý quy trình 6 bước/prompt, mẫu privacy/threat model và brainstorming | Pasted text người dùng cung cấp, giữ tại sources/GEMINI_ORIGINAL.txt | Codex đối chiếu nội dung nhận được với đề gốc | Bản nhận được bị cắt T8; không có nguồn cho [cite: 1]; chưa có code/test |
| 2026-11-03 | Codex trong ứng dụng desktop, không ghi phiên bản model khi chưa có thông tin xác nhận | Đọc Word, phân tích gap, tạo hồ sơ chuẩn bị và hỏi ý tưởng | AGENTS/README và bộ Markdown trong docs | Đọc toàn văn OOXML gồm bảng; đối chiếu yêu cầu/hash/locator; kiểm 13 Markdown, liên kết nội bộ, 66 ID duy nhất và diff whitespace; bản Gemini lưu byte-identical | Chưa render Word được vì thiếu soffice; chưa kiểm chứng sản phẩm; người dùng còn rà soát |

## Vai trò con người

- Người dùng quyết định tên KidSafe, Jinja2 + HTMX; xác nhận nhóm 3 người, còn 5 tuần, Windows 11 và quyền admin.
- Các đề xuất chưa được trả lời vẫn là đề xuất, không phải quyết định nhóm.
- Đã chọn bổ sung: server LAN riêng với máy trẻ; sau 3 ngày offline giữ quota/lịch cuối; quota chung theo trẻ; nhắc nhẹ nhàng/lưu bài/xin giờ. Codex cập nhật hồ sơ và bổ sung kịch bản kiểm thử nhiều máy/offline; chưa có triển khai hay kết quả test. B006 được trả lời bổ sung tại đợt 6 bên dưới.
- Người dùng chốt B010/B011: chia trước ngân sách offline từng máy, đổi khi có mạng; mở khóa ngoài lịch 15 phút có audit rồi trở về lịch/quota. Codex đề xuất ledger/giao dịch ACK để tránh cấp trùng, bổ sung privacy/threat/test tương ứng. Chưa có code/test; B012 được trả lời tại đợt 6 là chủ động để trống phân công.
- Người dùng chốt B013/B009: bộ lệnh D017 (cộng quota chung/ngoại lệ tối đa 15 phút khi ngoài lịch hoặc quota hết/khóa hủy ngoại lệ, giữ app/domain rules); ưu tiên NC DoH/chống đổi DNS sau BB. Codex đồng bộ kế hoạch/thiết kế/kiểm chứng và ghi rõ quota/grant/ngoại lệ; chưa có code/test.
- Đợt 6: người dùng xác nhận chỉ có DoAn01, chọn phương án ân hạn trong quota để xin giảng viên xác nhận, yêu cầu để trống phân công. Codex ghi D019–D021, tạo danh sách câu hỏi giảng viên và hoàn thiện hồ sơ chuẩn bị bản 1 gồm 14 Markdown; không thay lời giảng viên, không điền đóng góp và không triển khai sản phẩm.
- Kiểm tra bàn giao bản 1: 14 Markdown/15 liên kết nội bộ hợp lệ, 66 ID yêu cầu và 21 ID quyết định không trùng; SHA-256 đề vẫn khớp, bản Gemini vẫn byte-identical; diff whitespace không lỗi. Đây là kiểm tra hồ sơ, không phải kiểm thử phần mềm.
- Bổ sung ảnh UI: Codex đọc năm ảnh chụp lớp/một screenshot Pinterest do người dùng cung cấp; lưu sáu ảnh nguyên bản, đối chiếu hash; dùng design-taste-frontend nhánh app screens để ghi UI_DESIGN_BRIEF. Ghi D022–D024, chuyển kế hoạch backend/mạng→G-UI→UI; palette cụ thể chỉ là gợi ý của AI. Không duyệt Pinterest trên web, không tạo mockup/asset/code hoặc chạy kiểm thử UI trong đợt này. Bộ hồ sơ tăng lên 16 Markdown/24 quyết định, ma trận vẫn 66 yêu cầu.
- D025: dùng skill-installer tải repo UI UX Pro Max do người dùng cung cấp ở commit cố định vào thư mục công cụ cục bộ, giữ LICENSE và nguồn; đọc script/skill, chạy sáu domain search bằng Python có sẵn. Codex kiểm độ khớp (loại kết quả radar cho thời gian, thu hẹp lại query), viết DESIGN_SKILL_REVIEW và cập nhật hồ sơ. Đây là đánh giá công cụ, không phải sinh UI, test KidSafe, đổi stack hoặc xác nhận đạt tiêu chuẩn. Bộ root/docs tăng lên 17 Markdown/25 quyết định, ma trận vẫn 66 yêu cầu.
- Ngày 2026-11-04, D026: người dùng chỉ định Design-PH.md cho bảng màu/style parent. Codex đọc toàn bộ file, ghi hash và điểm YAML nền tối/prose nền sáng; cập nhật hướng dẫn ghi nhớ/brief/kế hoạch, phân biệt parent với child-view. Không sửa nguồn, không coi các chỉ dẫn landing/WebGL trong tài liệu là lệnh triển khai. Bộ root/docs hiện có 18 Markdown kể cả file người dùng thêm, 26 quyết định; chưa có UI hoặc code sản phẩm.
- Thành viên phải kiểm lại yêu cầu, hiểu và tự giải thích giải pháp khi vấn đáp; không lấy phần AI tạo làm bằng chứng hiểu biết cá nhân.

## Nhật ký cần duy trì khi triển khai

| Ngày | Thành viên | Công cụ/phiên bản nếu biết | Yêu cầu/ID | File/phần được hỗ trợ | Con người sửa gì | Test/evidence thật | Kết luận/giới hạn |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Chưa có | — | — | — | — | — | Chưa chạy | Chưa triển khai |

Ghi cả code, test, thiết kế, nội dung báo cáo, biểu đồ và hỗ trợ sửa lỗi nếu có dùng AI. Không bịa citation hoặc số liệu. Nếu thông tin AI sai, ghi cách phát hiện và sửa khi có ảnh hưởng đến sản phẩm. Không gửi dữ liệu trẻ thật, mật khẩu, token hoặc khóa riêng vào prompt.

Bàn giao demo LAN 2026-11-20. Codex kiểm tra 158 test đạt, 31 thao tác trình duyệt đạt và smoke test cửa sổ native đạt với dữ liệu mẫu. Đối chiếu SHA-256 bộ cài. Bổ sung hướng dẫn docs/DEMO_HAI_MAY.md và sửa launcher hiển thị địa chỉ bind, đánh dấu dependency sau khi cài thành công. Nghiệm thu service, DNS và khóa máy trên máy con thật vẫn cần thực hiện.

2026-11-29: Codex hỗ trợ đọc lại DoAn01, giải thích kiến thức mạng và soạn nội dung trình bày/demo trong chat; đối chiếu source, yêu cầu, hồ sơ và chạy 158 test đạt (91.62s), evidence pytest-presentation-2026-11-29.xml. Không tạo số đo native, capture hoặc đóng góp thành viên; giới hạn nghiệm thu được ghi trong PROJECT_STATE.

## Bộ lọc website 1.2.0

Codex tách Mua sắm khỏi nhóm nội dung người lớn (R-F2-04/09), cập nhật policy, dashboard và agent 1.2.0. Hồ sơ cũ từng bật nhóm này giữ chặn mua sắm. Kiểm tra DNS qua resolver bằng miền minh họa chính thức của Cloudflare cho kết quả 0.0.0.0 với Families và IP công khai với DNS thường. Còn chờ nghiệm thu qua adapter Windows trong VM.

## 2026-12-06 — Soạn nội dung mục 4 kiến trúc trong chat

Đối chiếu R-A01–06/R-P01–05, bản trích DoAn01 P019–066 và quyết định D038/D050; đọc ARCHITECTURE, audit D065 và mã server/app.py, agent/runtime.py, sync.py, ipc.py. Mã hiện tại có heartbeat định kỳ 60 giây, kiểm policy giữa chu kỳ, IPC HTTP loopback có token/kiểm peer và mở khóa đến nửa đêm. Soạn nội dung 4.1–4.3 cùng sơ đồ thành phần/trình tự và gợi ý ảnh/bảng; chưa tạo BaoCao.docx hoặc sửa sản phẩm. Get-FileHash đề gốc thất bại do tệp đang được tiến trình khác sử dụng; dùng bản trích đã xác minh trước đó, không tuyên bố đã xác minh lại hash ngày này. Không chạy test/browser/native mới; độ trễ và service/DNS/ACL vẫn cần bằng chứng lab.

## 2026-12-06 — Hướng dẫn phần việc 4.1/4.3 và M1–M6

Theo yêu cầu người dùng, bỏ phần soạn lại 4.2; lập hướng dẫn trong chat phân biệt nội dung/sơ đồ với thực nghiệm, thao tác host/guest và bằng chứng cần lưu. Đối chiếu R-A/R-P, R-M1–M6 và R-F1-05; đọc README/ONE_PC_SETUP/CHILD_APP, enforcer.py/storage.py. Ngưỡng bước nhảy giờ trong mã >300s; log clock_discontinuity thuộc security_audit cục bộ. DoAn01 gốc vẫn bị khóa khi Get-FileHash; dùng bản trích đã xác minh, không báo đã xác minh hash mới. Tham khảo tài liệu chính thức Wireshark/Npcap, Microsoft Get-Counter và Oracle Guest Additions. Không chạy thực nghiệm, không thay host/guest hoặc tạo số đo. Hướng dẫn yêu cầu lưu baseline DNS trước khi cài, ≥30 mẫu từng điều kiện M4, phân biệt lỗi kết nối với chặn thành công và không coi snapshot VM rollback là thao tác trung tính với token/quota server.

## 2026-12-06 — Nội dung 4.1/4.3 và ảnh kiến trúc

Theo yêu cầu, soạn nội dung báo cáo trong chat, không viết lại 4.2. Đối chiếu R-A01–06/R-P01–05, mã server/app.py/schemas.py, agent/runtime.py/sync.py/service.py/storage.py/policy.py/dns_proxy.py và quyết định D038/D050. Phản ánh heartbeat định kỳ 60s, kiểm policy xen giữa, WebSocket sync_policy, IPC HTTP loopback, Ed25519, lệnh normal/unlock/add_time và cache/idempotency; không dùng tài liệu lịch sử thay mã. Tạo docs/report-assets/KidSafe_KienTrucTongThe.png (2000×1660), vẽ bằng Pillow từ nhãn/đường nối xác định, mở xem ảnh và kiểm bố cục. Đây là sơ đồ thành phần, không phải capture M1 hay bằng chứng nghiệm thu. Tệp gốc DoAn01 vẫn bị khóa khi Get-FileHash; dùng bản trích đã xác minh trước, chưa xác minh lại hash. Không chạy test sản phẩm hoặc nghiệm thu VM trong lượt này. Script tái tạo tạm: .tmp/draw_architecture_report.py.

## 2026-12-06 — Hoàn thiện bản thảo Chương 2

Tạo docs/Chuong_2_Kien_truc_va_thiet_ke_KidSafe.docx và bản sao chép Markdown cùng tên, kèm sơ đồ docs/report-assets/KidSafe_SoDo_Chuong2.png. Nội dung chỉ gồm 2.1 và 2.2 theo yêu cầu; đối chiếu R-A01–06, R-P01–05, mã server/agent và quyết định D038/D050. Khổ A4, lề trái 3 cm, phải 2 cm, trên/dưới 2,5 cm; tiêu đề Arial, thân Times New Roman; ba chú thích nguồn Word native. Word COM chỉ đọc xuất PDF tạm, kiểm cả 5 trang ảnh PNG, không còn trang rỗng hay bảng mồ côi; footnotes_report --require-footnotes đạt. Không chạy nghiệm thu VM/mạng mới. DoAn01 gốc tiếp tục bị ứng dụng khác khóa khi kiểm hash; dùng bản trích đã xác minh trước. Tệp .docx này là chương để ghép vào báo cáo, chưa phải BaoCao.docx 20–30 trang cuối.

2026-12-06: Codex xóa ba chú thích nguồn cuối trang theo yêu cầu khỏi Word và Google Docs Chương 2; kiểm tra cấu trúc Word và bản xuất PDF trực quan. Nội dung chính và số trang được giữ nguyên. Thay đổi chỉ thuộc định dạng báo cáo, không phải bằng chứng nghiệm thu sản phẩm.

2026-12-06: Codex soạn bản thảo phụ lục kỹ thuật M1–M6, bảng phương án chặn, biểu mẫu kết quả và hướng dẫn thực nghiệm trên VM; viết công cụ lấy mẫu DNS/CPU/RAM và probe DoT, kiểm cú pháp nhưng chưa có kết quả guest thật. Các ô số liệu/ảnh vẫn chờ nhóm thực nghiệm, không được xem như đã nghiệm thu.

## 2026-12-09 — Soạn và chỉnh phụ lục mạng từ minh chứng đã thu

Codex đối chiếu đề gốc/hash và R-M1–R-M6/R-F1-05; phân tích ảnh, tên tệp, diễn biến chat và CSV M4; cập nhật báo cáo Google Docs hiện có theo mẫu M1–M3, thêm 15 ảnh trích đúng từ nguồn và 5 bảng, danh mục 75 tệp và vai trò 24 ảnh M5/M6. Tính p50/p95 từ CSV, không tạo số đo policy còn thiếu. Đọc lại cấu trúc native, xuất Word/PDF và kiểm render; sửa bố cục bảng. Ghi rõ thiếu M1/M3/M4/M5, giới hạn đồng bộ sớm M6; không biến mô tả mã hoặc thử lab thành nghiệm thu Windows đầy đủ. Không chỉnh ảnh kết quả, không thay nội dung gốc của ảnh, không sửa DNS/thời gian/service/DB thật. Tệp truy vết: docs/RA_SOAT_MINH_CHUNG_M1_M6_2026-12-09.md; nguồn gốc ảnh giữ nguyên và SHA-256 được kiểm lại.

## 2026-12-09 — Bổ sung bảng 30 mẫu DNS thật vào M4

Theo yêu cầu người dùng, thêm Bảng 4.3 tại 4.4.1 trong Google Docs, chép trực tiếp 30 elapsed_ms của mỗi CSV M4-03-dns-no-agent.csv và M4-04-dns-agent.csv. Hai cột là hai bộ độc lập khác thời điểm, không phải đo ghép cặp; mỗi bộ 30/30 status=ok, rcode=0. Trung bình trực tiếp/agent: 44,574/5,631 ms; độ lệch chuẩn mẫu: 4,533/9,090 ms; p50: 43,242/3,428 ms; p95: 52,843/10,352 ms. Giữ mẫu agent đầu 52,668 ms. Không tạo số liệu giả lập, không dùng mẫu DNS thay policy latency; phần thiếu 30 cặp policy vẫn giữ ở 4.5/4.6. Đọc lại 93 ô khớp CSV, kiểm PDF render trang 15–16: bảng 30 lượt vừa một trang, bảng không bị cắt; native có 25 ảnh và 8 bảng, PDF mới 33 trang. SHA-256 DoAn01 gốc khớp, đối chiếu R-M4. Không nghiệm thu Windows mới và không thay cấu hình host/guest. Các bản PDF/Word đã xuất trước bổ sung này phản ánh phiên bản cũ; Google Docs là bản hiện hành.


## 2026-12-09 — Làm gọn cách dẫn nguồn trong báo cáo

Theo yêu cầu người dùng, bỏ tên CSV/ảnh/video, đường dẫn mã/DB và các ký hiệu nguồn [n] khỏi nội dung tab báo cáo Google Docs M1–M6. Viết lại các câu theo mục đích phép đo và kết quả để người đọc hiểu ngay; giữ bảng 30 lượt DNS, mọi số liệu và giới hạn policy/M1/M3/M5/M6. Danh mục tài liệu tham khảo được trình bày bằng tên tài liệu, không dùng số ngoặc vuông; tab Danh mục minh chứng giữ tên tệp phục vụ tra cứu. Đọc lại nội dung: không còn ký hiệu nguồn [n] hoặc tên tệp/đường dẫn nguồn trong phần báo cáo; 25 ảnh và 8 bảng được giữ. Xuất kiểm PDF 32 trang, kiểm phần M4 trên trang 14–15. SHA-256 đề gốc khớp; ID liên quan R-M1–R-M6/R-F1-05. Đây là biên tập tài liệu, không thay đổi số đo hoặc chạy nghiệm thu mới. Google Docs là bản hiện hành; các bản tải xuất trước không tự đồng bộ.


## 2026-12-09 — Vẽ lại và thay sơ đồ luồng DNS M1

Người dùng yêu cầu dùng Higgsfield để thay Hình 1.1 cho rõ hơn và đúng đề. SHA-256 DoAn01 gốc khớp FF806EC2B9C2B1AB5313F2C9AB8D4F6187BBD9B0793777407687A3EE14893078; đối chiếu P171/R-M1. Đã thử Higgsfield: xác thực thành công, tra model và báo giá GPT Image 2.6 SVG là 2 credit, nhưng generate_image trả Requires basic plan or higher, không nhận job ID hoặc kết quả. Đã thông báo hạn chế cho người dùng, không tuyên bố ảnh do Higgsfield tạo. Hoàn thành mục tiêu bằng bản vẽ vector được dựng cục bộ: docs/report-assets/m1-dns-flow/KidSafe_M1_Luong_DNS.svg và PNG 3200x2360; manifest ghi đúng phương pháp. Luồng chính có browser → Windows stub → agent DNS proxy → chuẩn hóa/tra policy; nhánh chặn tạo NXDOMAIN, RCODE=3 và trả cùng transaction ID qua proxy → stub → browser, không lên upstream; nhánh được phép giải thích cache/upstream và đường phản hồi. Dùng chữ Arial, ba màu phân biệt, mũi tên không giao chữ; kiểm trực quan và nới khung tránh chữ chạm viền. Thay đúng inline image đầu tiên trong Google Docs, giữ chú thích, tổng 25 ảnh/8 bảng. Kiểm PDF 32 trang, hình và chú thích nằm cùng trang 1; nội dung mục 1.2/1.3 giữ nguyên. Đây là sơ đồ giải thích, không thay capture Wireshark hoặc nghiệm thu R-M1; không chạy lại DNS/service hay sửa cấu hình sản phẩm.


## 2026-12-09 — Biên tập Chương 2 và phụ lục bằng hướng dẫn Humanizer

Người dùng yêu cầu cài humanizer.skill và biên tập Google Docs Chương 2 (1VnbncfZqk_gnrCGgonzw_IlHTg7ffto0__uk7Y-oJyM) cùng phụ lục M1–M6 (1ycdhNlGNhUs3KgxTvmpPiwrrg0Z59RnXcJLBIwsEdKM). Đã đối chiếu DoAn01 gốc, SHA-256 FF806EC2B9C2B1AB5313F2C9AB8D4F6187BBD9B0793777407687A3EE14893078 khớp; R-A01–06/R-P01–05/R-M1–M6/R-F1-05, D038/D050. Bản humanizer.skill có trên máy tại D:/Download là ZIP 14097 byte, SHA-256 8ca103d67ea1659655d9249b044c4da30f272a16189f1a295b211d8362f33de1, chỉ có SKILL.md/giấy phép; đọc đầy đủ hướng dẫn v4.0.0 trước khi dùng. Bản tải mới trong Library có cùng tên/kích thước nhưng chưa so được byte do bộ đọc không tạo được thư mục; không khẳng định đã xác minh hai bản giống hệt.

Cài cá nhân chưa hoàn tất: thao tác tạo thư mục cài bị Access denied; phương án checkout dự phòng không kết nối được host lưu skill. Không stage/push/validate hoặc tuyên bố cài thành công; không chép một bản vào scratch để gọi là đã cài. Đã thông báo hạn chế và tiếp tục phần biên tập độc lập bằng hướng dẫn đọc được từ bản cục bộ. Không chạy script trong gói skill hay cài dependency.

Lưu bản sao native trước khi sửa: Chương 2 https://docs.google.com/document/d/19a5XWMMF_EIpvrLiBkRykF5RNaajR_9jwokJJMH4m_E ; phụ lục https://docs.google.com/document/d/1cOUSMYWDflAyIX0W1p94zij1nX3rfyIauyDGt3SI-FI . Đọc toàn bộ hai tài liệu, gồm bảng và tab danh mục. Viết lại 25 đoạn Chương 2 (12 tiểu mục) và 63 đoạn phụ lục (M1–M6), bỏ lặp/câu phòng thủ, làm rõ chủ thể và quan hệ nguyên nhân. Giữ riêng ca user thường M3 với admin/SCM recovery M5; không thay số đo hay nâng mức nghiệm thu. Các số kỹ thuật, command/field/lời nhắn cần đối chiếu được giữ; tên tệp/ký hiệu nguồn đã bỏ theo yêu cầu trước không được đưa lại vào nội dung chính.

Kiểm đọc lại đủ 25/25 và 63/63 đoạn mới; so sánh nội dung tất cả bảng và ID ảnh trước/sau khớp: Chương 2 có 1 ảnh/2 bảng, phụ lục 25 ảnh/8 bảng. Kiểm PDF render toàn bộ 5 trang Chương 2 và 32 trang phụ lục. Thử chỉnh ngắt trước bảng Chương 2 tạo trang trắng đã được hoàn nguyên; bản cuối không có trang trắng, header bảng được lặp khi bảng qua trang. Sửa style đoạn mở đầu phụ lục về body text để không thành heading trong outline. Giữ bảng 30 mẫu DNS, số đo 3,48 giây, quota M6 và audit -10809.066; giữ các phần thiếu capture M1, ≥7 kỹ thuật M3, 30 cặp policy M4, phục hồi mạng/server M5 và giới hạn heartbeat M6. Không chạy nghiệm thu Windows/mạng mới hoặc sửa mã sản phẩm/cấu hình host. Google Docs là hai bản hiện hành; bản tải Word/PDF cũ không tự cập nhật.


## 2026-12-09 — Rà lại phần thiếu minh chứng theo đúng phạm vi M1–M6

Đọc lại Google Docs hiện hành và bộ tệp, đối chiếu DoAn01 gốc SHA-256 khớp, đặc biệt P171/P177/P180/P183/P186. Kết luận: M1 cần ảnh query/response Wireshark cùng ID (pcapng nên lưu kèm, không biến tệp raw thành điều kiện riêng do đề không nêu); M2 đủ nội dung; M3 chọn user Windows thường thứ hai rồi Safe Mode để có bảy nhóm không tính proxy lab thành proxy công cộng, không chọn boot USB; M4 chỉ còn 30 cặp mốc/thống kê policy, giữ CPU/RAM/DNS đã có; M5 cần hai thời gian phục hồi mạng/server, giữ ca service 3,48 giây; M6 đã có mô tả và ca lùi giờ/audit, trace riêng từng heartbeat là minh chứng bổ sung. Mốc 150 giây là lựa chọn script, không phải yêu cầu đề. Đã đính chính phần giới hạn và ô trạng thái M6 trong Google Docs, bổ sung rõ server_time nhận qua từng heartbeat theo agent/sync.py và runtime.py; không tạo kết quả thử mới.

Tạo docs/HuongDan_BoSung_MinhChung_HienTai.md, hướng dẫn lab vm-test/8448, tài khoản standard mới, đăng xuất hẳn user cũ, ghi cả service/tray/DNS và hai miền đối chứng; không cài lại/ghép đôi agent cho user mới để tránh che mất phạm vi thử. Safe Mode dùng khởi động một lần, mật khẩu Windows, không dùng Safe boot cố định hoặc boot host. M1 dùng loopback/Npcap, tách truy vấn browser khỏi nslookup đối chứng. M4/M5 dùng video cùng trục thời gian; giữ lỗi/timeout và giới hạn độ trễ quan sát log. Tra tài liệu chính thức Microsoft/Wireshark để đối chiếu UI và tham số. Không tạo user, đổi boot, sửa mạng hay chạy nghiệm thu trên host/guest trong lượt hướng dẫn. Ảnh mới vẫn chờ người dùng thực hiện và cung cấp.



## 2026-12-09 - Bổ sung minh chứng thực nghiệm M1

Đọc 11 tệp người dùng đã lưu tại D:\KidSafe-M1, sao chép nguyên trạng vào Ảnh minh chứng/KidSafe-M1 và kiểm tra SHA-256 từng tệp khớp. Đối chiếu DoAn01.docx gốc: SHA-256 FF806EC2B9C2B1AB5313F2C9AB8D4F6187BBD9B0793777407687A3EE14893078, yêu cầu R-M1. Kiểm tra nhị phân hai pcapng: mỗi tệp 4 gói UDP DNS. IPv4 127.0.0.1 có ID 0x0002/0x0003, IPv6 ::1 có A ID 0xff52 và AAAA ID 0x9c7e; cả bốn phản hồi giữ ID/cổng tương ứng, RCODE=3, Answer Count=0. Timestamp raw thuộc ngày 06/12 và 07/12 theo UTC+07; không gộp với ảnh bổ sung 09/12 có ID 0x6f52/0xc031. Chưa nhận raw của lượt 09/12. Không chạy lại nghiệm thu DNS/Windows hay đổi cấu hình host/VM.

Google Docs phụ lục được sửa tại chỗ: thêm Hình 1.2 rule chặn, Hình 1.3 DNS adapter, Hình 1.4 hai cặp query/response IPv6, Hình 1.5 ảnh bổ sung 09/12. Viết lại mục 1.3, thêm 1.4 và 1.5; sửa câu dẫn 1.1, tham chiếu đối chứng 3.1 và dòng M1 trong bảng tổng hợp để bỏ trạng thái thiếu capture đã lỗi thời. M1 có mô hình và ảnh bắt gói theo yêu cầu; không suy ra từ loopback rằng không có truy vấn upstream, mọi client đều bị cưỡng chế hoặc các lượt khác thời điểm có điều kiện giống nhau. Không dùng ảnh Edge policy để thay bằng chứng DNS; ảnh Firefox tải được Example Domain và lượt không có gói được giữ trong danh mục với vai trò rõ ràng.

Tab danh mục và CSV có 86 tệp: 70 ảnh, 6 CSV, 5 script, 1 video, 2 văn bản, 2 pcapng. Báo cáo có 29 ảnh/8 bảng; giữ 25 ID ảnh cũ và nội dung các bảng ngoài hai ô kết luận M1. Ảnh mới nhất mang đuôi PNG nhưng thực tế là WEBP; tạo bản PNG để nhúng, so sánh toàn bộ pixel RGBA khớp, giữ nguyên bản gốc. Manifest tại docs/report-assets/m1-evidence/manifest.json lưu nguồn/hash/role/raw packet fields. Đọc lại native, xuất PDF 35 trang và kiểm các trang M1: ảnh/chú thích cùng trang, chỉnh thụt lề ảnh và chuyển mục 1.4 sang đầu trang để không tách đoạn. Google Docs là bản hiện hành; bản Word/PDF đã giao ở các lượt trước chưa tự cập nhật.
