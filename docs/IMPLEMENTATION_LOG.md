# Nhật ký triển khai thực tế

## Quay demo KidSafe

### Bản hiện hành (`KidSafe-Demo-2026-12-29.mp4`)

Theo yêu cầu quay lại video thực tế (hai màn hình song song, không skip đoạn ghép đôi, không dùng terminal cho chặn web/app, bổ sung xuất báo cáo CSV, thao tác tự nhiên như người dùng, không phụ đề/thuyết minh), đã dựng bản mới trên lab cô lập (`https://localhost:8446`, hồ sơ `Sanh Khoa`, máy ảo Windows 11 `KidSafe-Child01` tài khoản `User`, bộ cài `1.3.1`, Google Chrome thật và hai ứng dụng GUI `game.exe` / `study.exe`).

- **Tệp bàn giao trên Google Drive `DEMO-MMT`:** `KidSafe-Demo-2026-12-29.mp4` — ID `1_46w2ofzZ0AJlDX6CZC9TwcAbByCKOr2`, [mở trên Drive](https://drive.google.com/file/d/1_46w2ofzZ0AJlDX6CZC9TwcAbByCKOr2/view?usp=drivesdk).
- **Thông số kỹ thuật:** H.264 (`avc1`), `2560×720` (trái `1280×720` web phụ huynh, phải `1280×720` VM Windows 11), `30 fps`, thời lượng **`05:16.60`**, **`10,946,401` byte (`10.44 MB`)**, `+faststart`, không âm thanh và không phụ đề.
- **SHA-256:** `A164B480C26A871E1893A236B569F5D59284B65BAA8C6678C2E793727B235139`.
- **Trình tự cảnh đã cắt ghép liền mạch:**
  1. Trang tải `/download`, cuộn giới thiệu, đăng nhập `/login`, tổng quan phụ huynh.
  2. Tạo hồ sơ `Sanh Khoa`, tải tệp `.kidsafe`, tạo mã ghép đôi, mở `Downloads`, chạy `KidSafe-Setup-x64.exe` `1.3.1` (UAC, giấy phép, cài đặt) cho tới khi cửa sổ `KidSafe · Kết nối thiết bị` mở.
  3. Tạo mã `QCHHX76W`, nhập đầy đủ đường dẫn `.kidsafe` và mã `QCHHX76W` trực tiếp trên cửa sổ ghép đôi, bấm `Cài và ghép đôi`, hiện `"Đã kết nối thành công."` và `"Thiết bị KIRIGAYA đã ghép đôi thành công."`
  4. Đổi hạn mức ngày thường `120 → 100`, tắt ô lịch hiện tại khiến Windows khóa trực tiếp, bật lại lịch và mở khóa.
  5. Chặn `game.exe` theo SHA-256: `KidSafe · Đã chặn game.exe` hiện trực tiếp trong khi `study.exe` (Character Map) vẫn mở.
  6. Google Chrome thật trên VM mở `www.lego.com` (`This page is blocked`), `coursera.org` (mở bình thường), và `google.com/safesearch` (SafeSearch bị khóa bật song song với công tắc `Bật SafeSearch` bên web phụ huynh).
  7. Trẻ gửi yêu cầu xin thêm 10 phút; phụ huynh bấm `Cộng +15 phút`, `Khóa máy ngay` (Windows khóa trực tiếp) và `Mở khóa` (hiện banner mở máy tạm thời đến hết hôm nay).
  8. Trẻ gửi yêu cầu `"Em muon doc not tai lieu a"`, phụ huynh phản hồi `"Ok con doc xong roi nghi nhe"` và bấm `Đồng ý +10 phút` (app Windows tăng trực tiếp `145 → 155 phút` kèm thông báo toast); mở **Báo cáo** (7 ngày, 4 tuần, thống kê chặn), bấm **`Xuất CSV`** tải `Bao-cao-Sanh-Khoa.csv` (`870` byte) và mở xem trước bảng + nội dung CSV gốc ngay trên màn hình phụ huynh; mở nhật ký **`Hoạt động & Thay đổi`**, duyệt tab app Windows của con và kết thúc ở Tổng quan.
- **Kiểm chứng:** Giải mã toàn bộ tệp bằng ffmpeg (`-v error -f null -`) không lỗi; kiểm tra trực quan khung hình của từng cảnh (gồm quay lại cảnh 6 sạch hoàn toàn không còn hộp lỗi `C:\Program`) và 8 khung hình trải suốt tệp ghép cuối. Đã chuyển `KidSafe-Sanh-Khoa.mp4` (`1_QSxuc0UFVcUtjrbBzm4vYSJaaC820BR`) và thư mục `11 canh raw` (`1aCposfRQhETiDh1Bi8hHLUFuwdwizGvN`) vào thùng rác Drive; xác minh `DEMO-MMT` chỉ còn `KidSafe-Demo-2026-12-29.mp4`. Đã tắt server demo `8446` và xóa toàn bộ tệp tạm `.tmp/`.
- **Giới hạn:** Video không có âm thanh/phụ đề theo yêu cầu lượt này (lưu ý nếu đối chiếu R-D08 cần thuyết minh/phụ đề thì nhóm bổ sung sau). Bản ghép lưu tạm tại `.tmp/` đã xóa sau khi tải lên Drive; bản chuẩn nằm trên Drive. Máy ảo `KidSafe-Child01` giữ nguyên trạng thái đã cài lab `1.3.1` sau khi quay.

### Lưu trữ lượt quay đầu (`KidSafe-Sanh-Khoa.mp4`, đã chuyển vào thùng rác Drive)

Bản cũ (đã thay thế bởi `KidSafe-Demo-2026-12-29.mp4`): web phụ huynh ở bên trái, Windows của con ở bên phải. Hai luồng dùng chung đồng hồ trên máy chủ. Con trỏ trong bản dựng đi theo tọa độ thao tác. Các cảnh được sắp theo chức năng nên đồng hồ hệ thống có thể nhảy giữa các cảnh. Dùng tên Sanh Khoa cho hồ sơ và tên hiển thị của thiết bị trong dữ liệu thử. Bộ cài tự lấy tên Windows, nên sau khi ghép đã đặt lại tên hiển thị qua lớp dữ liệu của máy chủ lab. Tên hệ điều hành không đổi.

Ngày 29/12/2026, dùng `scripts/run_server.py`, `scripts/seed_lab.py`, web phụ huynh và máy ảo Windows 11 KidSafe-Child01. Đã kiểm tra bản DoAn01 trong Downloads khớp SHA-256 ở REQUIREMENTS. Bản quay gắn với R-D08, R-F1-04, R-F2-02, các nhóm F1–F5 và M1, M4. Ghi trực tiếp từ Chromium và màn hình VirtualBox. Máy ảo dùng tài khoản thường, bộ cài 1.3.1 và hồ sơ thử. Gỡ cài đặt bằng trình gỡ có xác thực phụ huynh sau khi quay.

| Bắt đầu | Cảnh và lưu ý cho lời đọc |
| --- | --- |
| 00:00 | Trang tải, đăng nhập và ứng dụng của con. |
| 00:20 | Tệp kết nối, xác nhận ghép đôi và thiết bị. Lược phần nhập mã và mật khẩu. |
| 00:55 | Lưu hạn mức, tắt ô lịch hiện tại và quan sát máy khóa. |
| 01:35 | Cảnh báo 10, 5 và 1 phút, sau đó khóa. Giảm quỹ giữa các trích đoạn để đi đến từng mốc. Không dùng thời lượng video để đo khoảng cách giữa các cảnh báo. |
| 02:20 | So khớp mã băm, đóng game.exe và hiện giải thích. Đối chiếu www.lego.com trước và sau khi chặn miền cha, rồi xem kết quả DNS của SafeSearch. |
| 03:05 | Duyệt yêu cầu 10 phút, quỹ tăng từ 96 lên 106 phút. Cộng nhanh 15 phút lên 121 phút, khóa và mở khóa từ xa rồi trở về lịch thường. |
| 03:55 | Báo cáo ngày, tuần, lượt chặn, nhật ký từ hai phía và thao tác xuất CSV. |
| 04:35 | Ngắt mạng VM lúc 15:16:03, gửi yêu cầu 15 phút lúc 15:16:15, nối lại lúc 15:16:19. Khi làm mới lúc 15:16:33, web đã hiện đúng lời nhắn. |
| 05:10 | Xem lại báo cáo ngày 28/12 về lùi đồng hồ, lưu và xóa dữ liệu. Mở phần Minh bạch & dữ liệu trên web. Không đổi giờ hoặc xóa hồ sơ trong lượt quay mới. |
| 05:40 | Đối chiếu kết quả pytest trước bản vá F5-04, ảnh Wireshark và số liệu DNS đã có. Máy ảo hiển thị kiểm tra dịch vụ đang chạy và truy vấn trực tiếp tới proxy. example.org bị chặn qua ::1 và coursera.org trả về IP qua 127.0.0.1. |
| 06:15 | Lịch sử xin giờ, đồng hồ và trang tải. Kết thúc lúc 06:30. |

Đã giải mã 11.700 khung hình của bản ghép H.264 2560 × 960, 30 fps. Một luồng hình, không âm thanh hay phụ đề theo yêu cầu. Máy ảo ghi ở 1024 × 768 và web ở 1120 × 840. Đã đối chiếu SHA-256 của cả 12 tệp trên Drive với bản cục bộ và chuyển 12 video cũ vào thùng rác Drive. SHA-256 bản ghép `02bb6499abdd7e9c51f4cfccb2af2368901d130c43d1f3082d883a1a936606ca`. Chưa có bản nộp kèm lời đọc.

## 29/12/2026 · Đối chiếu kịch bản trước khi quay

Đã sửa [kịch bản 11 cảnh](DEMO_REVIEW_2026-12-29.md) trong Google Docs và kho mã sau khi đối chiếu DoAn01 P061–066, P074–161, P165–186 và P220–222, các nhóm R-A, R-P, R-F1–F5, R-M1–M6, R-D08 và báo cáo thực nghiệm. Bản đề trong Downloads khớp SHA-256 của ma trận. Kịch bản tách cảnh ngoài lịch, hết quỹ và khóa từ xa, làm rõ phút lưu bài, hai lớp lọc web và giới hạn của số đo chính sách.

Kiểm tra sau khi lưu cho thấy các mốc nối tiếp từ 00:00 đến 06:30, tổng 390 giây. Phần phân công, khung báo cáo và các liên kết đến tiêu đề cũ được giữ nguyên. Ba trang cuối của bản PDF xuất từ Google Docs chứa đủ 11 cảnh. Chưa quay hoặc kiểm chứng video thành phẩm. Đợt này dùng số liệu đã có, không chạy lại VM. Khi dọn cache cục bộ, đã đối chiếu SHA-256 của 115 tệp minh chứng trước và sau, tất cả đều khớp.

## 28/12/2026 · Kiểm thử và đối chiếu minh chứng F1–F5

Đối chiếu mục 5 với [ma trận yêu cầu](REQUIREMENTS.md) và quyết định D038, D050, D065. Đường dẫn cũ trên ổ D không có trên máy này. Bản DoAn01.docx do người dùng cung cấp trong Downloads có SHA-256 `FF806EC2B9C2B1AB5313F2C9AB8D4F6187BBD9B0793777407687A3EE14893078`, khớp bản trích. VirtualBox KidSafe-Child01 chạy Windows 11 Pro x64 build 26300, User thường, dịch vụ LocalSystem, KidSafe 1.3.1, HTTPS qua NAT cổng 8446. Giờ dưới ảnh tính theo máy chủ UTC+7. Thời gian sự kiện trong JSON có thể ở UTC. So độ trễ trên cùng đồng hồ đơn điệu.

| Phạm vi và vị trí mã | Bằng chứng ngày 28/12 | Kết quả và giới hạn |
| --- | --- | --- |
| R-F1-01–04 · `agent/enforcer.py`, `agent/tray.py` | `F1-01_measurements.json`, `F1-02_measurements.json`, `F1-03_measurements.json`, `F1-04_warnings.json` | Ca 180 giây có 59,648 giây từ nhắc cuối tới sự kiện khóa. Ca dài ghi 600, 300, 60. Ngoài lịch, LogonUI xuất hiện trong 1,6102 giây. Đồng hồ phần mềm 3.600,859 giây, bộ đếm 1.155 → 4.755. Phiên khóa 310 giây đứng ở 4.840 từ lần nhận locked. Thiếu mẫu t+60–80 khi màn hình tắt. Không thao tác 435 giây, idle giữ 5.143 từ t+315 đến t+435. Lượt gián đoạn lưu riêng. |
| R-F1-05–07 · `agent/storage.py`, `agent/apps.py`, `server/app.py` | `F1-05_admin.txt`, `F1-06_groups.json`, `F1-07_task.json` | Lùi 3 giờ có clock_discontinuity, thời gian đã dùng không giảm. Games 120 giây, study 56 giây. Lệnh thưởng 300 giây có ACK, quỹ 135 → 140 phút. Dòng nhắc chờ duyệt chưa đổi cùng thẻ nhiệm vụ. |
| R-F2-01–09 · `agent/apps.py`, `agent/dns_proxy.py`, `agent/browser_rules.py` | `F2-01_hash_test.txt`, `dns_actual_vm.csv`, `F2-04_social_6-11.csv`, ảnh Chrome | Notepad đổi tên chạy được khi có MUI và bị chặn theo quy tắc băm. 100 truy vấn, gồm bộ 50 với 30/30 chặn, 0/20 chặn nhầm giáo dục. 36/36 tên con NXDOMAIN. Preset mặc định chặn age_inappropriate (1/235 mục), 24 miền social có cờ false, 8/8 mẫu social có IP. Chrome có URLBlocklist và DoH off. User bị từ chối đổi DNS. Admin đổi được IPv4, truy vấn mặc định qua ::1 vẫn chặn. Không kết luận chặn được mọi truy vấn trực tiếp. Chưa có lọc đường dẫn hoặc WFP. |
| R-F3-01–07 · `server/app.py`, `agent/child_window.py`, `agent/runtime.py`, `agent/storage.py` | `F3-01_events.txt`, `F3-04_measurements.json`, `F3-06_reports.csv` và JSON cùng tên | Mẫu 582 sự kiện có 7 cột, 7/9 loại xuất hiện, 0 loại lạ. Bản xuất 17:01:16 có 3.795 giây, 64 lượt chặn theo API, CSV khớp JSON đủ 22 dòng. Ngắt mạng VM thật, xóa hồ sơ thử riêng, nối lại, cache SQLite của tiến trình thử được dọn, complete chuyển false → true. Dữ liệu 91 ngày tuổi dùng để thử tác vụ lưu giữ. Nhắc nghỉ mắt mới xác nhận đếm ngược khi bấm trên web. |
| R-F4-01–06 · `server/app.py`, `agent/sync.py`, `agent/policy.py` | `F4-02_policy_dns.json`, `F4-02_commands.json`, `F4-04_audit.json`, `F4-05_uninstall.txt`, `F4-06_pause.json` | Ba danh tính thiết bị trên một VM, hai hồ sơ. Chính sách miền 1,1071 giây. ACK cộng, khóa, mở lần lượt 0,6417 / 0,0774 / 2,0689 giây. Windows khóa trong 2,7768 giây. Chính sách sai chữ ký và phiên bản cũ bị từ chối. Audit có actor, IP, thời điểm, cũ và mới. Gỡ hợp lệ có device_uninstall, khôi phục DNS. Tạm nghỉ 7.200 giây có audit nhưng DNS vẫn chặn sau hơn 65 giây. |
| R-F5-01–10 · `server/security.py`, `server/app.py`, `agent/windows.py`, `agent/runtime.py` | `F5-01_06_roles.txt`, `F5-02_10_https.txt`, `F5-09_tray.txt`, [mô hình đe dọa](THREATMODEL.md) | TestClient trong VM kiểm tra parent, child-view, admin và khóa tạm thời. Kết nối TLS 1.3, sai pin bị từ chối. Sau ACK xóa, refresh vẫn trả 200, đọc policy với token mới trả 401. DPAPI hai chiều ở User, chỉ xác nhận có mục bảo vệ trong cache LocalSystem. Sau khi mất tray quan sát DNS phục hồi tại 8,317 giây, dịch vụ dừng tại 15,714 giây. TOTP hợp lệ 200, dùng lại 401. Bảng 17 STRIDE và 15 mục tham chiếu ASVS là tự đối chiếu. |

Hai lượt pytest ban đầu đều có 198 kiểm thử qua và 1 cảnh báo thư viện (VM `226,48s`, máy chủ `136,40s`). Lượt chạy lại trên máy chủ lúc `18:33` để chụp ảnh minh chứng mục `/tests` (`F5_pytest_host.png`, `pytest_host_2026-12-28_rerun.txt`, exit code `0`) đạt **`198 passed, 1 warning in 116,95s (0:01:56)`** (`StarletteDeprecationWarning` từ `fastapi/testclient.py`). Kết quả tự động không thay thế ca đo trực tiếp. Chưa nghiệm thu Windows 10, nhiều VM đồng thời, đủ 90 ngày theo lịch thực hay mọi cấu hình mạng.

Đã dựng lại và cập nhật tại chỗ cả 5 Google Docs (`F1`–`F5`, giữ nguyên ID/URL) theo bố cục báo cáo học thuật đồng nhất (bỏ header `KIDSAFE / PHỤ TRÁCH VĨNH`, phông Arial, header/footer tối giản `Trang X / Y`, bảng tổng hợp chuẩn, đánh số `Hình 1..N`, link Drive trực tiếp, mục **Kết luận và giới hạn kiểm chứng** đồng kiểu ở cuối mỗi báo cáo), chèn ảnh `F5_pytest_host.png` (`1vm3xlTdc7wf3Hcd2fttm6o6TeHkCfegN`) và bảng 3 lượt `pytest` vào `F5`.

**Bổ sung vá lỗi `F5-04` và xác minh lại `F5-05` (28/12/2026 tối):**
- **`R-F5-04` (`server/app.py`, `tests/server/test_backend.py`):** Bỏ `and not device.deleted_ack` trong `POST /api/device/refresh` (dòng 953) và xóa toàn bộ `refresh` token của thiết bị ngay khi ACK `delete_data` (vẫn giữ `access` token ngắn hạn cũ cho thử lại `/ack` chống mất phản hồi mạng). Chạy `pytest tests/server/test_backend.py tests/server/test_security_and_uninstall.py tests/server/test_device_child_view.py tests/test_tls_integration.py` → **`72 passed, 1 warning in 97.04s`**. Kiểm chứng TLS ghim chứng chỉ thực tế (`F5-04_fixed_verify.txt` `1iwGys6E5wZC43dhiibWcWA1C8NJHgyMN`, ảnh mới `F5-04_tokens.png` `1LjOt48olgyIzB8Q64eqglI4Ly5ig6jul`): `refresh_after_delete_ack: 401`, `policy_after_delete_ack: 401`, `remaining_refresh_tokens_in_db: 0`, `duplicate_ack_retry: 200 (duplicate=True)`.
- **`R-F5-05` (`server/security.py`, `server/config.py`, `agent/windows.py`):** Xác minh đầy đủ cả 3 yêu cầu mục `P153` (`F5-05_crypto_verify.txt` `1kHwR6dX66xzcQqnRvNh4pMTFkKX4BKPG`, ảnh `F5-05_crypto.png` `18wwra7bOmIk9Rp0wf1xlzRX11iRKdbED`): AES-256-GCM nonce ngẫu nhiên 12B & `InvalidTag` khi sửa ciphertext; khóa `KIDSAFE_ENCRYPTION_KEY`/`KIDSAFE_SIGNING_SEED` bắt buộc đọc từ env (thiếu biến gây `KeyError`, không hardcode); DPAPI hai chiều qua `protect_secret`/`unprotect_secret` dưới `User` (48B → 322B) và mục `credentials_dpapi` có mặt trong cache `LocalSystem`; token thiết bị chỉ lưu băm SHA-256 dài 64 ký tự hex. *Giới hạn ghi rõ:* chưa chạy giải mã DPAPI hai chiều trực tiếp dưới `NT AUTHORITY\SYSTEM` vì token `guestcontrol` chịu lọc UAC.
- Các nhãn `Đạt...` trên cả 5 Google Docs được chuẩn hóa thành `Đạt` (`F5` nay `10/10` `Đạt`); giữ nguyên `F2-08: Chưa triển khai`, `F3-07: Một phần`, `F4-06: Chưa đạt tạm dừng toàn bộ`. Không tuyên bố “đạt 100%” không điều kiện.

Bộ cục bộ `M:/VirtualMachines/KidSafe-evidence-2026-12-28/` đã cập nhật đủ 5 cặp Word/PDF (`F1` 17 trang, `F2` 15 trang, `F3` 13 trang, `F4` 12 trang, `F5` 16 trang) kèm ảnh và log mới. Đã dọn `.tmp/recheck`, `.tmp/pytest-dec28-1549`, `.tmp/pdfcheck`, `.tmp/build_reports.py`, `.runtime/retest28`, `.pytest_cache` và `M:/VirtualMachines/KidSafe-evidence-2026-12-06` (~`1,2 GB`), đưa 5 tệp đo cũ `2026-12-07` trên Drive vào thùng rác.

## 2026-12-18 · Rà soát bài nộp trên bản git `0731c20`, giữ nguyên mã app

Đã đối chiếu `DoAn01.docx` (SHA-256 khớp `ff806ec2…3078`), mục 8 và các ID `R-F4-05`, `R-D02`, `R-D04`, `R-D09`, `R-F5-01`. Theo quyết định của người dùng, mã máy chủ, dashboard, agent và bộ cài `65d8a34c…` giữ đúng bản git.

- **Dữ liệu mẫu (`R-D02`):** `scripts.seed_lab --sample-data`, tùy chọn, ghi nhãn mẫu, chạy lại không nhân đôi.
- **`scripts/check_lab.py`:** bổ sung CSRF đăng nhập (trước đó báo 403), đã chạy đạt trên máy chủ HTTPS cục bộ, gồm SHA-256 của bộ cài tải về.
- **Ca TLS chập chờn:** test dùng `localhost` nên mỗi kết nối mất thêm khoảng 2 giây thử IPv6. Đổi sang `127.0.0.1`, giữ nguyên ngưỡng.
- **Tài liệu:** sửa chỗ còn ghi scrypt, 45 test, 5/10/15 phút; ghi đúng quy trình gỡ và giới hạn của tạm nghỉ 2 giờ, nhắc nghỉ mắt.
- **Hai ca test khác** (từ chối IPC sai token, từ chối CA lạ) chập chờn do Windows ngắt kết nối loopback; sửa phần dựng test, giữ nguyên điều kiện kiểm tra.
- **Kiểm chứng:** `199 passed`, kết quả ở [tests/results](../tests/results/README.md).

Giới hạn đã biết của bản này:

- Thu hồi thiết bị hoặc xóa hồ sơ trên web trước khi gỡ làm bộ gỡ không xác nhận được mật khẩu. Tài liệu hướng dẫn gỡ trực tiếp trên máy con.
- Máy chủ gửi phản hồi trước khi DB commit xong. Đã tái hiện khi cố ý làm chậm commit 0,5 giây, chưa thấy gây lỗi khi dùng thường.
- `test_request_and_approval_use_fast_path_between_heartbeats` đôi khi vượt ngưỡng 5 giây khi duyệt giờ ngay lúc kết nối vừa khởi động (1/24 lần khi chạy 6 lượt song song; một lượt đầy đủ trước đó cũng trượt ca này). Chưa tìm ra nguyên nhân chính xác.
- Tạm nghỉ 2 giờ và nhắc nghỉ mắt (CTT) chưa có tác dụng trong app máy con.
- Tray báo hết giờ cả khi đang chờ kiểm tra đồng hồ; service có thể khởi động lại khi giờ máy chủ chậm hơn 300 giây; `-LockFirewallPort53` gọi sai tên lệnh.
- Chưa chạy lại trên VM hoặc cài trên Windows sạch trong lượt này.

## 2026-12-07 · Tái kiểm thử F1–F5 sạch không cửa sổ nhiễu (gồm bài đo 60 phút thật `F1-03`) & đồng bộ Drive

- **Mục tiêu & chuẩn hóa ảnh minh chứng:** Chụp lại toàn bộ minh chứng `F1`–`F5` trên VM `KidSafe-Child01` (`kirigaya\user` + service `LocalSystem`, `KidSafe-Setup-x64.exe` `65d8a34c...`, host `https://127.0.0.1:8446`) sau khi tắt Sticky Keys (`EaseOfAccessDialog.exe`), dùng mouse-nudge không tạo cửa sổ trợ năng, ẩn toàn bộ cửa sổ không liên quan, xóa các bản Google Doc trùng và tệp rác cũ.
- **Bộ kiểm thử tự động:** `.venv\Scripts\python.exe -m pytest tests -v --basetemp=.tmp/pytest-clean-verify` -> **`198 passed, 1 warning in 124.95s` (`0 failed, 0 skipped`)** (`pytest_full_verify.txt`).
- **F1 (Thời gian):** `F1-01` (quỹ `3p2s / 29p` -> cảnh báo `0p51s / 29p` -> khóa ở `t+191.9s`), `F1-02` (khóa ngoài lịch `7x48`, phục hồi `Còn 599p40s / 629p`), `F1-03` (bấm giờ 60 phút thật `02:10:50 -> 03:24:37+07:00`: Active `3599s` trên `hb_span=3601s`, **`drift=-2s`**, `Win+L` `300s` `+0s`, Idle `420s` dừng cộng ở `5941s` sau chuyển `idle`), `F1-04` (`Thời gian & lịch`), `F1-05` (`User` bị từ chối `Set-Date`; Admin lùi `-3h` về `03:52:28` kích hoạt **`locked_LogonUI=True`** tại `3:52`, phục hồi `06:52:37`), `F1-06` (`game.exe` tắt ở `t+123.0s`, `study.exe` vẫn chạy), `F1-07` (`Còn 597p32s / 629p -> 602p24s / 634p` `[Đã thưởng]`).
- **F2 (Ứng dụng & Web):** `F2-01/02` (`game.exe` bị chặn có hộp thoại `"KidSafe · Đã chặn game.exe"` và kết thúc, `study.exe` an toàn), `F2-03` (`dns_actual_vm.csv`: `30/30` chặn tập 50, `0/20` dương tính giả giáo dục), `F2-04` (`235` miền danh mục, `preset-6-11` `200` `safesearch=True, ['age_inappropriate']`), `F2-05` (`forcesafesearch.google.com`, `strict.bing.com`, `restrict.youtube.com` + Chrome Bing SafeSearch), `F2-06` (`5/5` DoH `NXDOMAIN=True` + Chrome chặn `blocked-demo.example`), `F2-07` (**Đạt** trên `User` thường bị từ chối `Set-DnsClientServerAddress`; **giới hạn ghi nhận trung thực** dưới quyền Admin ở lần cài mặc định không khóa cổng 53: truy vấn trực tiếp `8.8.8.8` đi qua), `F2-08` (CTT chưa triển khai), `F2-09` (chỉ dùng miền an toàn/RFC 2606).
- **F3 (Minh bạch & Báo cáo):** `F3-01` (7 cột `events`, `full_url_hits=0`, URL `https://www.example.org/kiem-tra?mau=1` chỉ lưu `example.org`), `F3-02/03` (Overview, Reports `2026-12-07`: `6212s` bình thường, `10s` ngoại lệ, `explorer.exe 1162s`, `game.exe 130s`, `chrome.exe 32s`, `study.exe 9s`, `WindowsTerminal.exe 6s`; không còn `EaseOfAccessDialog.exe`; app native và `/child` khớp nhau), `F3-04` (ngắt mạng VM `setlinkstate1 off` -> `complete: False`, bật lại `setlinkstate1 on` -> `complete: True`, `events_left=0`), `F3-05` (`PRIVACY.md` + `/app/privacy`), `F3-06` (`F3-03_reports.csv` `826 bytes` + xin/từ chối `+10p`), `F3-07` (`toggle_eye_break` audit & `/child` 20-20-20; ghi nhận trung thực app tray chưa tự bật popup mỗi 20 phút).
- **F4 (Từ xa & Gỡ cài đặt):** `F4-01` (`1:2:3` qua API `[201, 201]` / `[201, 201, 201]`), `F4-02` (`add_time` ACK `0.424s`, `lock` ACK `1.259s` / UI `4.171s`, `unlock` ACK `0.222s` + `F4-02_parent_quick_control.png`), `F4-03` (Ed25519 `verify_envelope` từ chối tamper `InvalidSignature`), `F4-04` (audit Parent/Child khớp), `F4-05` (`unins000.exe` trên `Be Kiem Thu F4-05`: nhập sai báo `"Mật khẩu hoặc mã xác thực chưa đúng."`, nhập đúng gỡ sạch `Service=Removed`, tasks `None`, DNS `[192.168.1.254]` và ghi audit `device_uninstall`), `F4-06` (`parent_pause` 2h + audit).
- **F5 (Bảo mật):** `F5-01..10` đạt qua HTTPS `8446` và `AdminTests-Report.txt` (9-char `422`, Argon2id/lockout trong pytest; cookie `HttpOnly; Max-Age=43200; SameSite=lax; Secure` + headers + Origin `403`; `Tls13/Aes256` + pin sai log `Server certificate pin mismatch`; refresh `200`/replay `401`/revoke `401`; `LocalSystem` + DPAPI/AES-GCM; IDOR `404`/unauth `401`/device token `401`; `User` denied & `ProgramData\KidSafe\service` ACL SYSTEM/Admins; 17 STRIDE + ASVS; kill tray `PID 8704` trả DNS `[192.168.1.254]` & `Service=Stopped` tại `10.2s`; TOTP UI + pytest).
- **Google Drive & dọn dẹp:** Cập nhật lại 5 Google Docs chính (`F1`–`F5`) kèm ảnh nhúng sạch, cập nhật in-place toàn bộ ảnh/CSV/JSON/TXT trong các thư mục `F1`–`F5` + `M:\VirtualMachines\KidSafe-evidence-2026-12-06`, xóa các bản Doc trùng và tệp rác `tmp-img-*` / `vm-*.png`.

## 2026-12-06 (Tối) · Thực nghiệm nghiệm thu F1–F5 trên Windows 11 VM & tải lên Google Drive

- **Phạm vi & môi trường:** Máy chủ `https://127.0.0.1:8446` + VM VirtualBox `KidSafe-Child01` (Windows 11 Build 26300, `User` thường `kirigaya\user` + service `LocalSystem`, cài mới Google Chrome và `KidSafe-Setup-x64.exe` bản `9e3a096`).
- **Bộ kiểm thử tự động:** `.venv\Scripts\python.exe -m pytest tests -v --basetemp=.tmp/pytest-f1-f5-verify` -> **`198 passed, 0 failed, 0 skipped` (`119.85s`)**.
- **F1 (Thời gian):** `F1-01` (hạn mức 3p: cảnh báo 60s tại `14:18:13.380Z`, khóa `191.67s` sau tại `14:19:13.142Z`), `F1-02` (mốc `21:00` khóa lúc `21:00:00.087`, độ trễ `0.087s`), `F1-03` (pha 60p Active `3660s / 3660s` sai số `0s`; pha `Win+L` `240s` `+0s`; pha Idle >5p dừng cộng từ `t+330s`), `F1-04` (`weekday=36000s`, `weekend=43200s`), `F1-05` (`User` bị từ chối `Set-Date`; Admin lùi -3h ghi `locked/clock_uncertain` lúc `16:16:17.428Z` và `16:17:32.723Z`), `F1-06` (`game.exe` 120s dừng ở `t+132.95s`, `study.exe` vẫn chạy; API 2 thiết bị chống overcommit `409`), `F1-07` (2 nhiệm vụ thưởng `+5p` lên `605 -> 610 phút`).
- **F2 (Ứng dụng & Web):** `F2-01/02` (đổi tên `charmap.exe -> game.exe` kèm `.mui` bị phát hiện qua SHA-256, hiện hộp thoại giải thích và đóng tiến trình; lưu ý hành vi Windows 11 `AppExecutionAlias` với `notepad.exe`/`calc.exe`), `F2-03` (`30/30` chặn tập 50, `0/20` dương tính giả giáo dục, `www.example.org` NXDOMAIN), `F2-04` (`235` miền danh mục, preset 6–11 `safesearch=True, ['age_inappropriate']`), `F2-05` (`forcesafesearch.google.com`, `strict.bing.com`, `restrict.youtube.com` + Chrome Bing SafeSearch), `F2-06` (5/5 endpoint DoH NXDOMAIN + Chrome chặn `blocked-demo.example`), `F2-07` (**Đạt** với `User` thường bị từ chối đổi `8.8.8.8`; **Chưa đạt tự khôi phục ≤30s** khi Admin đổi trực tiếp lúc service đang chạy do `dns_configuration('Apply')` chỉ gọi lúc khởi động service), `F2-08` (CTT chưa triển khai), `F2-09` (chỉ dùng miền an toàn/RFC 2606).
- **F3 (Minh bạch & Báo cáo):** `F3-01` (bảng `events` đúng 7 cột, `0` URL đầy đủ trong DB, truy cập `https://www.example.org/kiem-tra?mau=1` chỉ lưu `example.org`), `F3-02/03` (Overview, Reports 7 ngày, app native Windows và web `/child` khớp nhau), `F3-04` (xóa khi VM offline -> `complete: False`, bật lại mạng VM -> `complete: True`, `events_left=0`, `deleted_ack=1`), `F3-05` (`PRIVACY.md` + `/app/privacy`), `F3-06` (`reports.csv` `934B` + xin/từ chối thêm giờ), `F3-07` (`eye_break` API/audit và thẻ web `/child` 20-20-20 hoạt động; app tray chưa bật popup tự động mỗi 20 phút).
- **F4 (Từ xa & Gỡ cài đặt):** `F4-01` (`1:2:3` đa trẻ/thiết bị), `F4-02` (`add_time` `0.522s`, `lock` ACK `1.102s` / màn hình khóa `4.786s`, `unlock` `0.278s`), `F4-03` (Ed25519 từ chối tamper `InvalidSignature`), `F4-04` (audit Parent/Child khớp), `F4-05` (`unins000.exe` nhập sai mật khẩu báo lỗi `"Mật khẩu hoặc mã xác thực chưa đúng."`, nhập đúng gỡ sạch `svc=False, dns4=[192.168.1.254]` và ghi audit `device_uninstall`), `F4-06` (`parent_pause` 2h `7200s` + audit).
- **F5 (Bảo mật):** `F5-01..10` đều đạt qua HTTPS `8446` và VM (`$argon2id$`, 9-char `422`, 5 sai khóa 15p `423`, rate-limit `429`, CSRF/Origin `403`, logout `401`, `Tls13/Aes256` + wrong pin `SSLError`, access 15m/refresh rotation/revoke `401`, AES-GCM `enc:` + `LocalSystem`, IDOR `404` & `child-view` `403`, `ProgramData` ACL, 17 STRIDE + 15 ASVS, kill tray trả DNS `5.2s` + reboot phục hồi, TOTP setup/chống replay).
- **Google Drive:** Đã tạo 5 Google Docs (`F1`–`F5`) kèm ảnh nhúng và tải lên các tệp PNG/CSV/JSON/TXT vào thư mục `Minh chứng thực nghiệm`.

## 2026-12-06 · Rà soát mục 5–6 bằng Codex và bổ sung phần thiếu

- Đối chiếu mục 5 (BB & NC) và mục 6 (M1–M6) qua `codex-planner` trên bản trích `docs/sources/DOAN01_EXTRACT.txt` (do ổ `D:` không khả dụng trên máy này).
- **R-F4-05 (NC):** Thêm API `POST /api/device/uninstall-authorize` (`server/app.py`, `server/schemas.py`, `server/audit_summary.py`), helper `agent/uninstall_auth.py`, lưu `device_id` vào `config.json` trong `agent/runtime.py`, và gọi xác thực mật khẩu phụ huynh (kèm TOTP nếu bật) trong `agent/scripts/Uninstall-ChildLab.ps1` trước khi dừng dịch vụ/khôi phục DNS.
- **R-F1-06 (NC):** Chia trước hạn mức offline cho quỹ giải trí (`allocation.entertainment_sec`) và nhóm ứng dụng custom (`allocation.group_sec`) trong `server/app.py:policy_for` và kiểm `device_cap` trong `agent/entertainment.py`, `agent/app_groups.py`, `agent/runtime.py`.
- **R-F5-02/04/05/06, R-F4-04, R-F3-04 (BB):** Bổ sung bảo vệ CSRF/Origin trước đăng nhập (`/api/auth/login`, `/api/auth/login/totp`, `GET /login`, `dashboard/static/auth.js`); tách nhánh `heartbeat` của thiết bị đã thu hồi để không ghi đè `usage`; mã hóa AES-GCM `TimeDecision.reason` tại DB; kiểm tra sở hữu `Device` ngay trong truy vấn SQL ở `decline_request`; bổ sung giá trị `old` ở `revoke_device`/`command`; dọn `ChildTask` quá 90 ngày trong `retention()` và đồng bộ nhãn nút `"Xóa toàn bộ dữ liệu của con tôi"`.
- **R-F2-03/07/09 & Tài liệu:** Tạo bộ kiểm thử DNS an toàn `docs/data/dns_test_corpus.csv` (60 miền công khai, ánh xạ rõ tập 50/20) kèm test tự động `tests/agent/test_dns_corpus.py`; bổ sung tùy chọn `-LockFirewallPort53` vào `agent/scripts/Manage-LabDns.ps1`; cập nhật `docs/PRIVACY.md`, `docs/THREATMODEL.md` (OWASP ASVS v4.0.3 + T17 D038) và bảng so sánh M2 trong `docs/REPORT_PLAN.md`.
- **R-F5-01 (BB):** Chuyển `password_hash()` trong `server/security.py` sang **Argon2id** qua `argon2-cffi==25.1.0` (đã có trong `requirements.lock`), giữ `password_verify()` tương thích ngược với hash `scrypt$` cũ và tự động nâng cấp lên `$argon2id$` khi đăng nhập/xác thực gỡ máy (`server/app.py`).
- **Giới hạn:** Nghiệm thu Windows VM thật (user thường, ACL/DPAPI LocalSystem, đo 1 giờ, DNS ngoài proxy, bypass M3, M1 capture, M4 ≥30 mẫu, M5, M6 lùi 3 giờ) và các sản phẩm nộp cuối (`BaoCao.docx`, `BaoCaoKyThuatMang.pdf`, `demo/video.mp4`) vẫn chưa hoàn tất trên máy này.

## 2026-12-04 · Lưu nhóm ứng dụng trong ngày thay máy

R-F1-01, R-F2-01, R-F4-02 và R-F4-04. Codex tái hiện HTTP 409 khi máy cũ giữ phần giờ của ngày hiện tại và máy mới đã có phần chia từ ngày kế tiếp. `server/app.py` chỉ kiểm phần giờ đã giữ khi giảm hạn mức hoặc đổi múi giờ. Lưu nhóm chỉ cập nhật quy tắc và audit, giữ nguyên phần chia. `dashboard/static/app.js` nhắc thêm ứng dụng đang chọn vào nhóm trước khi lưu. Ca hồi quy kiểm chính sách đã ký gửi máy mới và việc giảm hạn mức thật vẫn bị từ chối. Toàn bộ 108 ca máy chủ đạt. Máy chủ 8446 đã khởi động lại, trang tải trả 200 qua HTTPS và VM kết nối lại WebSocket.

## 2026-12-04 · Rà ứng dụng từ VM và giảm giờ

- R-F1-03/06, R-F2-03, R-F3-01/02. Đối chiếu P081, P089–P091 và P127–P128. Bộ đếm nhóm dùng thời gian ứng dụng ở phía trước đang hoạt động. DNS được dùng riêng cho lọc và lượt truy vấn. Xem `agent/apps.py`, `agent/runtime.py` và `agent/entertainment.py`. Tổng đã ghi trước đây có thể vẫn chứa phần thời gian được suy ra từ DNS.
- R-F2-01, R-F5-06. `agent/runtime.py`, `server/app.py` và `dashboard/static/app.js` cho phụ huynh chọn tên và SHA-256 từ máy con. Chrome lưu quy tắc từ thiết bị mô phỏng mà không cần chép tệp. Tiến trình kiểm tra chạy bằng tài khoản thường trong VM đã băm `notepad.exe` thật, nhận chính sách đã ký và xác nhận tên đổi vẫn khớp theo mã băm. Ca này chỉ kiểm đối chiếu và không kết thúc tiến trình.
- R-F1-01/06, R-F4-02/04, R-P04. `agent/enforcer.py`, `agent/app_groups.py` và `server/app.py` giới hạn giảm theo phần giờ còn lại trong ngày. Giảm riêng Trò chơi áp dụng trên máy được chọn. Ca VM qua HTTPS ghim chứng chỉ kiểm lệnh ký, giảm 60 giây Trò chơi, chống lặp lệnh và gửi ACK. Chrome hiển thị số giây thực tế trong ca mô phỏng.
- Codex chạy 187 ca pytest thành công, kiểm tra luồng Chrome ở 390 px và dựng lại bộ cài với SHA-256 khớp. Người dùng xác nhận UAC và Codex cập nhật agent service của hồ sơ VM đang dùng tại chỗ, giữ ghép đôi. Đã kiểm heartbeat hỗ trợ giảm giờ và mã SHA-256 mới từ Notepad trên hồ sơ đang dùng. Lệnh giảm 60 giây đã kiểm với hồ sơ thử riêng. Chưa đo độ trễ bắt buộc hay kiểm nhiều agent thật.


## 2026-12-04 · Hạn mức và app Windows 1.3.0

Đối chiếu bản Word trong Downloads của người dùng, SHA-256 khớp REQUIREMENTS.md. R-F1-01/04/06, R-F3-01/02/03/04, D015/D020/D050. Lịch nghỉ, cấp phần giờ và ghi nhận trả giờ ở server/app.py, server/schemas.py và agent/enforcer.py. Ghi chú xin giờ dùng bảng riêng, gắn cùng lô khi offline ở agent/storage.py và agent/sync.py. Cửa sổ, cảnh báo và duyệt trên web ở agent/child_window.py, agent/runtime.py, agent/tray.py và dashboard/static/app.js.

168 ca pytest đạt. Đã thử cửa sổ Win32 ở kích thước nhỏ, các tab, gửi lời nhắn bằng dữ liệu mẫu và trạng thái mất kết nối. Chrome trên máy chủ thử biệt lập đã lưu ngày lễ, hiển thị lời nhắn tiếng Việt và duyệt đúng 23 phút. Build Inno Setup 1.3.0 và xác minh SHA-256 tệp tải qua HTTPS cổng 8446. Máy chủ thử dùng API mới. Server có sẵn trên cổng 8446 cần khởi động lại để nạp API. Chưa thử thông báo và khóa thật trên tài khoản Windows thường sau khi cài bản mới.

**Cập nhật 2026-12-03 · R-P02/P063.** Codex sửa nhịp định kỳ trong agent/runtime.py thành 60 giây theo đồng hồ monotonic và kiểm tra policy giữa hai nhịp. Ca kiểm thử trong tests/agent/test_child_app.py kiểm tra các mốc gửi khi xử lý mạng mất 4 giây. Độ trễ áp dụng policy thực tế (R-F4-02) còn chờ đo trên VM.

## 2026-12-03 · Xử lý và xem lại lời xin thêm giờ

Đối chiếu R-F3-01/03/04/05 và R-F4-04. `server/app.py` lưu quyết định theo thiết bị và lời xin, xử lý gửi lại và ghi audit. `dashboard/static/app.js` cho chọn kết quả và lý do. `agent/runtime.py`, `agent/tray.py` và `agent/child_window.py` đồng bộ, ghi nhận thông báo và hiển thị lịch sử. Cập nhật trình tạo chứng chỉ lab với định danh khóa CA và khóa cấp chứng chỉ để Python 3.13 xác thực TLS. Cấu hình TLS cũ cần dùng chứng chỉ tương thích khi ghép với bộ cài mới.

Đạt 160 ca pytest. Trên Chrome với hồ sơ và dữ liệu thử riêng, mỗi nút phản hồi gửi đúng lý do đến API thiết bị và giảm số lời xin đang chờ. Kiểm tra cửa sổ Win32 bằng dữ liệu mẫu đã mở được tab lịch sử và đọc lý do từ chối. Bộ cài x64 1.1.0 đã dựng và kiểm SHA-256. Hiển thị thông báo Windows và áp dụng giờ trên máy con đã cài service còn chờ nghiệm thu trong VM.

## D066 — 2026-12-01: parent workspace refresh

Theo prompt Fernly đính kèm, sửa parent.html, thêm parent.css và cập nhật overview chart trong app.js. R-A05/R-F3-02/04/06; source hash DoAn01 không đổi. Giữ stack, quyền và tám mục. 66 lượt responsive, 31 browser interaction, contrast/focus/reduced-motion đạt; 77 pytest passed. [Chi tiết](evidence/d066-parent-refresh/README.md).

## D065 — 2026-12-01: rà kiến trúc và toàn bộ yêu cầu

Đối chiếu toàn bộ 66 ID trong REQUIREMENTS với DoAn01 gốc, source hash/bản trích, server/agent/dashboard/test/tài liệu và sản phẩm nộp. Lập REQUIREMENTS_AUDIT_2026-12-01 cùng JSON kiểm kê/ma trận, bổ sung kiến trúc hiện hành và quy tắc chống làm ngược đề vào AGENTS. Phát hiện sai khác heartbeat 30s so với 60s, scrypt qua hashlib thay thư viện passlib ghi trong đề, default taxonomy không thống nhất và tài liệu chưa đồng bộ D038/D050; ghi rõ thay vì tự sửa hành vi. Lượt sandbox có lỗi socket/bị kẹt đã ngắt, probe loopback 2/2 và full suite ngoài sandbox **158 passed/93,18s**. Không thay mã sản phẩm, cấu hình host, dependency hoặc nguồn Word. Không gọi là nghiệm thu service/DNS/benchmark/báo cáo/video. [Bằng chứng](evidence/d065-requirements-audit/README.md).

## D064 — 2026-12-01: bổ sung nguyên tắc skill phù hợp dự án

Đối chiếu R-A05, R-F3-02/03, D025/D026/D045/D046/D050. Codex đọc bản Taste 2.5.1, nguồn upstream và tài liệu UI UX Pro Max; ghi hướng dẫn vận dụng ở DESIGN_SKILL_POLICY và AGENTS theo yêu cầu chỉ dùng phần an toàn/phù hợp. Không thực thi installer/hook/script từ nguồn mới hoặc thay mã sản phẩm. Kiểm tra các liên kết nội bộ mới và SHA-256 bản Taste đã cài cùng requirements.in/lock không đổi. Kiểm tra tài liệu không thay audit bảo mật repo bên ngoài hay kiểm thử giao diện.

## D063 — Giữ nút tài khoản và bỏ bước nhập địa chỉ trên Pages

Đối chiếu R-A05. Người dùng làm rõ cần giữ hai nút và mở thẳng trang tương ứng. Codex giữ liên kết trực tiếp, rút gọn mô tả bước 2 và tạo lại gói cập nhật giao diện. [Kiểm chứng](evidence/d063-direct-pages/pages-check.json)

## D062 — Bỏ bước nhập địa chỉ trước khi đăng ký hoặc đăng nhập

Đối chiếu R-A05 và R-F5-02. Codex bỏ hộp thoại khỏi trang tải và nối các nút trực tiếp với máy chủ KidSafe. Kiểm Chrome đi từ bản Pages đến cả hai biểu mẫu HTTPS, sáu bố cục, tải bộ cài và hiệu ứng. Kiểm cấu hình đóng gói địa chỉ LAN và từ chối URL không đúng định dạng. [Kiểm chứng](evidence/d062-direct-account/pages-check.json)

## D061 — Thêm Tạo tài khoản ở bước 2 trên GitHub Pages

Đối chiếu R-A05 và R-F5-02. Codex bổ sung nút Tạo tài khoản cạnh Đăng nhập, dùng kiểu nút sẵn có và điều hướng từ cùng hộp thoại HTTPS đến `/register` hoặc `/login`. Kiểm trên Chrome sáu kích thước, chuyển đến cả hai biểu mẫu của server thử và tải bộ cài. Đã dựng lại gói Pages. [Kiểm chứng](evidence/d061-pages-account-buttons/pages-check.json)

## D060 — Nối trang tải GitHub Pages với trang đăng nhập KidSafe

Đối chiếu R-A05 và R-F5-02. Codex khôi phục điểm vào đăng nhập công khai, dùng hộp thoại có nhãn và trả focus khi đóng. Kiểm Chrome sáu kích thước, menu mobile, URL sai, điều hướng đến trang đăng nhập thật của máy chủ thử và tải bộ cài. Trang công khai chỉ nhập địa chỉ máy chủ. [Kiểm chứng](evidence/d060-pages-login/pages-check.json)

## D059 — Sửa trang GitHub Pages hiện logo phóng to

Đối chiếu R-A05. Codex xác nhận trang công khai trả HTML 200 nhưng CSS, JavaScript và shader trả 404 vì thư mục `static` vắng trong repo. Gói Pages chuyển sang các tệp cùng cấp và có chế độ `--web-only` cho repo đã có bộ cài. Kiểm trên đường dẫn con bằng Chrome, giữ đường dẫn của FastAPI và bộ cài hiện tại. [Kiểm chứng](evidence/d059-pages-upload/pages-check.json)

## D058 — Bỏ nút Bật chuyển động nền

Đối chiếu R-A05. Codex bỏ nút và trạng thái tạm dừng riêng của shader theo yêu cầu. Kiểm tra Chrome trang local và gói GitHub Pages ở sáu kích thước, xác minh tùy chọn Giảm chuyển động dừng shader và SHA-256 bộ cài tải xuống khớp. [Kết quả](evidence/d058-remove-motion-button/pages-check.json)

## D057 — 2026-11-09: phát hành bộ cài và rà lại trước demo

Đối chiếu R-A05, R-P01–03, R-F3-02/03, R-F5-03/07/09. Tạo bản GitHub Pages từ template trang tải hiện có, giữ URL tương đối cho đường dẫn con, xây lại bộ cài từ dependency khóa và tách dữ liệu riêng khỏi gói upload. Làm rõ luồng cài/ghép bằng tài khoản Windows thường. Sửa race sidebar khi viewport đổi sang mobile, trạng thái quỹ giải trí thiếu đồng bộ và traceback launcher Windows khi trình duyệt ngắt kết nối tải. [Kiểm chứng và giới hạn](evidence/d057-download/README.md)

## D056 — 2026-11-07: nền shader và hoàn thiện tương tác web

Đối chiếu R-A05, R-F4-02, R-F5-01/06; giữ D050 parent-web/child-Windows và style D026. Trích nguyên chương trình GLSL/packed uniforms từ tệp người dùng, dựng bốn canvas WebGL1 và scheduler chung; lớp màu giữ chữ đọc được. Chuẩn hóa font/touch target menu, thêm menu compact đủ liên kết và quản lý focus ở breakpoint. Khảo sát read-only theo improve-animations tìm lại hai lỗi D047, sau đó triển khai theo yêu cầu sửa trực tiếp: bảo vệ focus khi polling, sidebar inert/keyboard/resize/HTMX, method POST cho auth và copy native-child. Chrome 78 bố cục và các ca tương tác đạt; 54 test đạt. Checker tổng quát/hiệu năng và ngoại lệ được khai báo riêng. [Bằng chứng](evidence/d056-web-polish/README.md)

## D055 — 2026-11-07: sửa theo ảnh đính chính

Đối chiếu R-A05. Bỏ text-stroke của D054; thêm scrim chuyển sắc ở đáy ảnh, đặt nhãn/caption trên lớp scrim và khôi phục heading gallery. Giữ lượng chữ ngắn, không khôi phục slogan/CTA đã bỏ. Chrome kiểm tra năm kích thước, hover, dialog và reduced motion đạt; đã xem desktop/mobile. [Kết quả](evidence/d055-gradient/README.md)

## D054 — 2026-11-07: đặt lại mô tả trong ảnh

Đối chiếu R-A05; sửa CSS đặt caption bên trong ảnh với chữ trắng/viền đen theo yêu cầu, bỏ mã dành chiều cao caption bên dưới của D053. Kiểm tra năm viewport, hover, dialog, reduced motion và JavaScript; không thay backend/tài nguyên ảnh. [Kết quả](evidence/d054-caption/README.md)

## D053 — 2026-11-07: làm gọn Cách hoạt động

Đối chiếu R-A05. Theo ảnh/yêu cầu mới, bỏ overlay ảnh và chữ thừa, chuyển mô tả ra dưới ảnh, giữ nhãn pill có tương phản tối thiểu 10,57:1 trên nền ảnh trắng. Tăng H2 từ nhãn nhỏ thành tiêu đề 48,96px ở 1440, giảm phần ba dòng còn 36px, đo khoảng cách đến ảnh 30,23px. Giữ reveal theo dòng, FLIP và dialog, ổn định chiều cao caption khi hover, rút pin xuống 160px. Tám viewport/tương tác đạt, hai test download đạt; checker Taste tổng quát có ngoại lệ được khai báo. [Bằng chứng](evidence/d053-clear-gallery/README.md)

## D052 — 2026-11-07: gallery cho phần Cách hoạt động

Đối chiếu R-A05; nội dung giới thiệu bám R-F1, R-F2, R-F3 và D050. Dùng Taste/Emil/animate; ánh xạ component React tham khảo sang Jinja2, CSS view timeline, FLIP/WAAPI và native dialog. Sao chép nguyên byte bốn ảnh theo thứ tự đính kèm. Kiểm tra tám kích thước, hover nhanh, bàn phím/focus, cảm ứng, reduced motion và no-JS; hai test tải Windows đạt. Kiểm tra Taste tổng quát và giới hạn được ghi riêng, không tuyên bố tất cả bộ kiểm tra đều xanh. [Kết quả](evidence/d052-how-gallery/README.md)

## D051 — 2026-11-07: bố cục và typography auth/landing

Đối chiếu R-A05. Dùng Taste/Emil, kiểm phông thực tế qua Chrome, xác nhận lệch tiêu đề do căn giữa hai chiều cao nội dung khác nhau. Bỏ hai dòng dưới auth, căn đầu hai cột và tăng nhãn/subtitle. Đo 24 bố cục và các mốc cuộn thay vì suy đoán qua ảnh. [Kết quả](evidence/d051-auth-layout/README.md)

## D050 — 2026-11-07: cửa sổ app cho trẻ

Đối chiếu R-A01/03, R-F1-04, R-F3-01/03/04, R-F4-04 và R-F5-06/09. Thêm native Win32/Pillow UI trong PID tray, read-only device child-view API, trạng thái IPC cục bộ và request phút chính xác, bền vững qua queue. Giữ xác thực peer/visible lease hiện hành; không chạy service trên host. Sửa luồng parent/cài app, giữ web-child cho báo cáo/legacy. Gỡ phụ thuộc MFC của UI, bổ sung websockets vào bundle, chạy kiểm tra UI từ runtime đóng gói và tạo bộ cài1.0.1. [Bằng chứng và giới hạn](evidence/d050-child-native/README.md)

## D049 — 2026-11-07: tạo tài khoản trên web

Đối chiếu R-A05, R-F5-01/02/05/06 và R-P01. Thêm đăng ký parent công khai với CSRF trước đăng nhập, kiểm tra đầu vào/username trùng và rate limit riêng; mã hóa tên, băm mật khẩu, migration giữ dữ liệu cũ. Thay hướng dẫn trang tải/FAQ và bỏ nút dừng theo yêu cầu trực tiếp. Đã sao lưu nhất quán SQLite, cập nhật server 8446 bằng cùng cấu hình/khóa, kiểm tra thông tin xác thực cũ không đổi. Toàn bộ 93 test server và luồng Chrome QA đạt. [Bằng chứng](evidence/d049-registration/README.md)

## D048 — 2026-11-07: khớp chuyển động với video tham chiếu

Đối chiếu R-A05, R-P01, R-F5-01/02/06, R-D09. Đọc video người dùng bằng Chrome cục bộ, chỉnh template/CSS và thêm script đo timeline/điều khiển dừng vòng lặp. Kiểm tra chuyển động bằng ma trận thực trước/sau cuộn, 7 viewport, reduced motion, thao tác chạm và các link công khai; 2 test download đạt. [Bằng chứng và giới hạn](evidence/d048-video-motion/README.md)

## D047 — 2026-11-07: rà giao diện và chuyển động

Đối chiếu R-A05, R-F3-02/03, R-F4-02/04. Kiểm tra bố cục và tương tác bằng Chrome trên hồ sơ QA, rà animation CSS/JS và phạm vi preview/tray. Ghi ba phát hiện đã xác nhận và các giả thuyết đã loại trong [báo cáo](../plans/UI_ANIMATION_AUDIT_2026-11-07.md).

## D046 — 2026-11-07: cài bộ skill Emil

Đối chiếu cả 9 tệp với nguồn chính thức ở commit cố định, cài nguyên vẹn SKILL.md và tài liệu được tham chiếu. Kiểm tra mã băm, tên skill duy nhất và liên kết Markdown tương đối. Ghi hướng dẫn chọn skill phù hợp trong AGENTS. [Kiểm chứng](evidence/d046-emil-skills/README.md)

## D045 — 2026-11-07: cài skill và cấu hình hướng dẫn dự án

Tệp Taste-SKILL.md khớp SHA-256 với bản chính thức 2.5.0. Cài bộ tài nguyên ở commit cố định vào `.agents/skills/design-taste-frontend`, lưu bản v2 và giữ helper tương thích QA. Cập nhật hướng dẫn mặc định ở AGENTS. [Kiểm chứng](evidence/d045-taste-skill/README.md)

## D044 — 2026-11-07: hội thoại, hiệu ứng cuộn và luồng bắt đầu

Đối chiếu R-A05, R-P01, R-F5-01/02/06 và R-D09. Dùng CSS view timeline và sticky trong Jinja, hỗ trợ giảm chuyển động. Tài khoản phụ huynh vẫn do người quản trị máy chủ cấp. Lệnh `server.seed --config` dùng đúng cấu hình máy chủ. Bộ cài chờ tệp kết nối và mã ghép ở bước cuối. Xem [kiểm chứng](evidence/d044-download-motion/README.md).

## D043 — 2026-11-07: làm mới giao diện trang tải Windows

Đối chiếu R-A05, R-P01 và R-D09. Dựng giao diện Jinja/CSS theo tham chiếu Linea. Dùng disclosure HTML cho hướng dẫn và FAQ, hỗ trợ giảm chuyển động. Kiểm tra tải đúng EXE và xem trước ở sáu kích thước bằng Chrome. Xem [kiểm chứng](evidence/d043-linea-download/README.md).

## D042 — 2026-11-07: trang tải và bộ cài Windows

Đối chiếu R-A01/02/03/04/06, R-P01, R-F5-07 và R-D09. Gói Windows x64 dùng runtime Python cô lập, thư viện đã khóa và quy trình service/tray hiện có. Wizard kiểm tra TLS trước khi ghép, giữ trạng thái chưa kích hoạt trong lần chạy service để ghép đôi. Thêm route tải file và xuất tệp kết nối có phân quyền. Xem [kiểm chứng](evidence/d042-windows-setup/README.md).

## 2026-11-05 — Đóng gói preview Streamlit

Đối chiếu R-F3-02, R-D03 và phạm vi R-F5-01/02. Tái dùng template, bố cục và bộ dựng trang phụ huynh. Bản preview dùng tài khoản demo riêng và nguồn dữ liệu chỉ đọc. ZIP độc lập được kiểm tra trên Chrome với hai kích thước màn hình. Xem [kiểm chứng](evidence/streamlit-preview/README.md).

Thêm tùy chọn `--flat` và đọc trực tiếp từ `dashboard-assets.zip` để tải tệp bằng hộp chọn tệp GitHub. Kiểm tra ZIP và luồng Chrome từ bản giải nén đạt.

## D041 — 2026-11-05: tinh chỉnh trang trẻ

Đối chiếu R-F1-06, R-F3-03/05 và R-F4-04. Dùng bộ đếm giải trí hiện có và suy biểu tượng nhật ký từ thay đổi cài đặt. Cập nhật thẻ giờ, nút xin thêm và hai trạng thái trống. Xem [kiểm chứng](evidence/d041-child-polish/README.md).

## D040 — 2026-11-05: màn hình minh bạch cho trẻ

Đối chiếu R-F1-01/02, R-F3-01/02/03/05 và R-F4-02/03/04. Giữ dữ liệu thời gian, hoạt động và nhật ký. Thêm gửi/duyệt số phút đã chọn, phân biệt chờ xác nhận và đã nhận lệnh. Xem [kiểm chứng](evidence/d040-child/README.md).

## D039 — 2026-11-05: nhật ký phụ huynh và trẻ

Đối chiếu R-F3-03/05 và R-F4-04. So sánh hai bản cài đặt để mô tả đúng phần thay đổi. Hộp thoại và trang trẻ dùng chung danh sách 10 mục. API tóm tắt giữ phạm vi hồ sơ. Bản ghi kiểm toán tiếp tục được lưu theo chính sách hiện có. Xem [kiểm chứng](evidence/d039-audit/README.md).

## D038 — 2026-11-05: tinh chỉnh demo

Đối chiếu R-P01, R-F3-06, R-F4-02/03/04 và R-F5-01/02. Thêm đếm ngược mã ghép, đặt mật khẩu mới có hủy phiên và audit, CSV có phân quyền và bảo vệ giá trị công thức bảng tính. Lệnh mở khóa ký mốc hết hạn tuyệt đối đến nửa đêm theo lựa chọn của người dùng. Xem [bằng chứng](evidence/d038-demo/README.md).

## D037 — 2026-11-05: thiết kế lại Lọc website

Đối chiếu R-F2-03/04/05, R-F3-01, R-F4-02/03/04. Thay checkbox/textarea bằng công tắc và thẻ. Thêm thao tác cập nhật từng quy tắc với kiểm tra quyền, CSRF, version và audit. Dùng hostname từ trình duyệt và Public Suffix List cục bộ để chuẩn hóa. Kiểm thử DNS loopback, không thay DNS hệ điều hành. Xem [bằng chứng](evidence/d037-web/README.md).

## D036 — 2026-11-05: cấu hình và áp dụng nhóm ứng dụng

Đối chiếu R-F1-01/03/06, R-F2-01/02, R-F3-01/04/05, R-F4-02/03/04. Thêm policy nhóm có kiểm tra đầu vào, nâng version/audit, bộ đếm nhóm và giới hạn theo khung giờ. Cửa sổ giải thích phải hiển thị trước khi đóng tiến trình. Kiểm thử dùng thiết bị và tiến trình giả lập. Xem [kiểm chứng và phạm vi](evidence/d036-app-groups/README.md).

## D035 — Lịch tuần và thực thi hạn mức giải trí

R-F1-01/03/06, R-F2-01, R-F3-01/03, R-F4-02/04. Kiểm tra quỹ giải trí ở form và API, nâng policy cũ có audit, gắn kiểm tra hết quỹ vào AppMonitor và giữ xác nhận hiển thị trước khi đóng tiến trình. Tách bản nháp lịch và hạn mức, căn thước giờ chung với lưới và hiển thị tổng ngày/cảnh báo. Kết quả và giới hạn đồng bộ trong `evidence/d035-time/README.md`.

## D034 — 2026-11-05: tách điều khiển, cấu hình và đếm giải trí

Đối chiếu R-F1-01/03/06, R-F3-01/02/03/04, R-F4-02/04, D017. Người dùng chọn nhóm ứng dụng do parent xác định, không tính toàn bộ thời gian máy. Thêm route/template icon/CSS Grid, renderer quick-control/tools/quota ba cột/group form, signed policy defaults/version migration/audit, stats hiệu lực và report aggregate. Agent monitor callback nối EntertainmentCounter; idle/locked/stall không cộng, state giữ qua reboot, ngăn ghi sau deletion_generation.

105core đạt46.14s và nhóm3TLS+1corelặp đạt40.37s =108testduynhất. Giữ bằng chứng hai fullsuite từng lỗi socket Windows; không skip/nới tiêu chí mạng. 18browserchecks,66layoutchecks và inspector4trang×3width đều đạt; đã xem33ảnh cuối và trạng thái số liệu/Online/empty. Chưa chạy native agent hoặc xác minh tự chặn theo quỹ giải trí; phần này chưa được triển khai/không coi NC đầy đủ.

Backup runtime SQLite riêng trước nạp lại đúng server8443/8446, smokeTLS có CA/login/read/logout đạt; không thay DNS/service/truststore hoặc hồ sơ thật ngoài migration additive được audit. Bằng chứng/lệnh/giới hạn: `docs/evidence/d034-controls/README.md`.

## D033 — 2026-11-05: typography và dashboard phụ huynh

Đối chiếu R-F3-02/03/04, R-F4-02/04, R-F5-02/06, D017; ghi R-F1-06 là NC chưa có budget giải trí. Đã đọc và lưu nguyên file tinh chỉnh, áp dụng style nguồn Design-PH thay cho việc đổi stack. Sửa parent.html/app.css/app.js/login.css; reports thêm trạng thái request và đếm pending/tổng tuần đúng phạm vi. Chỉ dữ liệu thử riêng được tạo/xóa trong browser QA.

Trước: 4/60 tổ hợp tràn trang, 1058 lần xuất hiện text dưới14px. Sau: 0/60, 0; KPI bằng chiều cao, heading dashboard≤2dòng, không JSexception. Đã xem 30 screenshot cuối cùng và ảnh menu/dialog. 46 backend tests đạt35.57s; thêm một ca WebSocket TLS pin thật và chạy lại hai test report đạt11.61s; 15 browser interaction checks đạt. Inspector app0finding với hai ngoại lệ theo yêu cầu; source lint0FAIL/11WARN có lý do trong evidence.

Lệnh và chứng cứ chi tiết: `docs/evidence/parent-refinement-2026-11-05/README.md`, XML và JSON kèm theo. Đã nạp lại đúng hai serverdemo8443/VM8446, kiểm TLS có CA/login/read/logout đều đạt, giữ database. Dừng server thử riêng8447 sau QA. Không đụng enforcement/DNS/truststore, không gọi đây là nghiệm thu Windows hoặc sourceZIP phát hành mới.

## D032 — 2026-11-05: ảnh login do người dùng gửi

Copy PNG gốc vào static/images/login-family.png, thay SVG ở login.html, thêm dấu chấm cuối H1. CSS ảnh420px desktop/320px mobile, tự giữ tỷ lệ và cân giữa hai cột. Chrome kiểm8viewport, ảnh tải đúng1024×572, không tràn/méo; xem ảnh1440/390; login sai/đúng/logout PASS, khôngJSexception. Không chỉnh bitmap, không thay auth. Evidence login-family-image; dựng lại sourceZIP và bản transfer cho hướng dẫnVM.

## D031 — login ít chữ và minh họa đồng hành

Sửa login.html/login.css: xóa mô tả/slogan/khốiK, H1 một câu có dấu phẩy; SVG geometric không chữ/số, đúng ba màu, desktop150px/mobile140px. Giữ form/auth. Đo8viewport bằng Chrome và kiểm cấu trúc SVG, nội dung bỏ, màu/chiều cao, overflow, tâm hai cột; thử login sai/đúng/logout đều PASS, không JSexception. Xem ảnh1440/390 và lưu results.json trong docs/evidence/login-connection. Không viết unit test mô phỏng CSS; không chạy lại bộ agent cho chỉnh nội dung/minh họa.

## D030 — tinh chỉnh tỷ lệ chữ/layout trang login

Thêm CSS riêng cho login và sắp lại markup figure/slogan/label; giữ màu và luồng auth. Đo Chromium8viewports đạt: desktop hai cột cùng tâm, không tràn ngang, input46px, scale theo yêu cầu. Xem ảnh1440/390; thử login sai/đúng/logout thành công, không exceptionJS. Dùng server8446 đã chạy sẵn sau khi lần khởi động thử báo trùngcổng; không dừng server người dùng. Rà thiết kế khôngFAIL; WARN h1/eyebrow là ngoại lệ theo yêu cầu trực tiếp. Kiểm cookie/CSRF/logout và HTMLredirect riêng; không viết unit test chỉ để kiểm CSS.

## Hướng dẫn một máy cho người mới — D029

Người dùng chỉ có một máy vật lý. Đã kiểm tra các vị trí cài VirtualBox thông dụng chưa thấy và chưa tìm thấy ISO/VM ở thư mục download đã kiểm. Lưu ONE_PC_SETUP với chặng web trước, WindowsVM/NAT sau; không đổi yêu cầu agent/service/user thường. Xác minh bằng tài liệu Oracle NAT10.0.2.2 và localhostreachable; WindowsISO đánh giá từ Microsoft.

Đã tạo profile `.runtime/vm` và chạy launcher loopback8446, CA-verified TLS/login/logout PASS; dừng server sau kiểm tra để người dùng khởi động bằng cửa sổ của mình. Xuất CA/public key và chuẩn bị thư mục transfer chỉ chứa nguồnZIP và dữ liệu công khai. Không cài VirtualBox, không sửa firewall/truststore/DNS của host và không chạy enforcement. Các bướcVM/agent vẫn chưa được thực hiện, không gọi hướng dẫn là bằng chứng nghiệm thu.

## Hướng dẫn hai máy

Đã bổ sung docs/TWO_PC_SETUP.md theo yêu cầu người dùng. Phát hiện launcher trước đó không thể cấp certIP cho profilelocalhost đã có; thêm RuntimeDirectory, seed/export --config và kiểm hostkhớp trướcchạy. Kiểm5test profiles/TLS đạt2.36s, StartPS parseđạt. Chạy launcher profiletạm riêng qua CA-verifiedTLS8445 và login/logout đúngprofile đạt; dừng saukiểmtra. Không thực hiện mởfirewall, importCA trust hoặc càiagent/đổiDNS trênhost. Gói nguồn dựnglại để máyB nhậncùngbảnscriptmới.

## Đợt hoàn thiện app theo D028

Kết quả chốt:92test passed75.46s; Chrome19checks passed, ảnh1440/768/390, inspectorapp khôngfinding. Gói nguồn đã giải nén vào thư mục mới và45test backend/HTML/package chạy đạt34.42s bằng venv mới. Phát hiện/sửa thiếu thư mục tạm khi kiểm gói; không thay dữ liệu production. File nguồnDesign-PH giữ nguyênSHA256. Archive cuối và manifest kiểm bằng scripts.verify_release; runtime/privatekeys không nằm trong gói.

Người dùng yêu cầu làm xong app rồi mới dừng. Đã tiếp tục dựng UI khi thiếu lab, giữ G-UI là cổng nghiệm thu. Các ghi chú chưa dựng UI/chưa nối runtime ở đợt trước bên dưới là lịch sử.

- Parent8 trang + login và child-view Jinja2/HTMX nối API, layout desktop/tablet/mobile. Theme sáng theo Design-PH, ghi UI_IMPLEMENTATION. HTMX local2.0.4 kèm MIT, CSP không unsafe-inline/eval, menu/keyboard/focus, zero/error/pending/offline và phân quyền thật.
- API thêm tài khoản trẻ, childrequest idempotent, commandACK list, deletionstatus, rotationCSRF, reports normal/exception và giờ cộng chỉ sau ACK; pendinggrant hiển thị riêng. Audit IP/old/new và consentIP AES-GCM, migration từ build ban đầu; giữ refresh verifier cleanup-only cho máy offline dài ngày đến ACK.
- Agent appmonitor scoped child, foreground appdurations bỏ idle/khóa, giải thích qua cửa sổ Windows rồi ACK trước terminate; service/tray/peerPID/user/session kiểm tra, iconOS acknowledgment. DNS UDP/TCP IPv4/IPv6, snapshot/restore và installer/uninstaller/SCM recovery. Clock drift audit riêng90day, không tạo eventtype thứ10; atomicusage/command/ACK và deletionfence.
- Lỗi HTMX dùng body dataset cũ sau đổi trang đã sửa và browser regression đạt. Lỗi hiển thị giờ cộng/ngoại lệ đã tách. Đợt test toàn bộ90pass; kết quả cuối sau chốt mọi thay đổi nằm pytest-app-complete.xml. Luồng TLS WS thật nhận lệnh và chữ ký đạt; chỉ là localhost protocol, không giả thành Windows locklatency.
- Chrome14 bước qua login/createchild/forms/HTMX/childaccount/request/403; ảnh1440/768/390 đã chụp và xem. Inspector app không có FAIL; tăng chữ mobile theo tinytextWARN. Eyebrow child/login giữ vì giọng sản phẩm; enum unlock bị lint marketingWARN là nhận diện nhầm mã giao thức.
- Cài47dependency từ lock vào venv mới trong .tmp, import backend/agent đạt; không coi là test Windows sạch≤15 phút. Có Start-KidSafe.ps1 và public CA/key export; source ZIP có manifestSHA256, loại runtime/khóa/privateconfig/dependencies.

Phạm vi chưa kiểm thực: máy trẻ user thường, SCM/ACL/Tray/native dialog/DNS adapter/rollback/bypass/benchmark. Chưa có captureWireshark, báo cáoWord/PDF hoặc video nộp cuối. Không báo hoàn tất các mục này bằng test mô phỏng.

## 2026-11-04 — Bắt đầu theo quyền người dùng

Người dùng yêu cầu bắt đầu toàn bộ kế hoạch, tự quyết chi tiết và kiểm tra/sửa lỗi sau từng phần, không cần hỏi thêm khi họ vắng mặt. Điều này mở cổng triển khai D005; các giả định giảng viên chưa xác nhận vẫn giữ nguyên.

- D027: bắt đầu triển khai; quyết định kỹ thuật chưa chốt do Codex lựa chọn và ghi rõ, không giả danh quyết định giảng viên.
- Điều phối Sol High cho backend/agent; Astra Low rà soát độc lập theo trao đổi ngay trước lệnh bắt đầu. Không thay model của phiên chính.
- Python mặc định WindowsApps không chạy. Dùng Python 3.12.14 được đóng gói sẵn để tạo `.venv`; ensurepip lỗi, khắc phục bằng uv pip vào đúng venv.
- Đã resolve và cài 45 dependency từ PyPI, phiên bản lưu trong `requirements.lock`. Không cài toàn cục.
- Các thử nghiệm tự động chỉ dùng dữ liệu tạm/loopback; chưa có máy trẻ hoặc VM đã được xác minh. Không thay DNS/khóa máy làm việc hiện tại.
- UI vẫn chờ G-UI; không đánh dấu đủ nghiệm thu chỉ từ unit test.

Nguồn kỹ thuật kiểm tra: [FastAPI HTTPS](https://fastapi.tiangolo.com/deployment/https/), [SQLite foreign keys](https://sqlite.org/foreignkeys.html), [SQLite WAL](https://sqlite.org/wal.html).

## Kết quả và điểm tiếp tục

- Dependency cuối hiện có 47 gói khóa trong requirements.lock; bổ sung tzdata cho Windows, dnslib để phân tích gói DNS độc lập.
- Backend đã có auth scrypt/session/CSRF/ownership, enroll/refresh, Ed25519 policy, command/ACK/WebSocket, quota allocation/transfer, event 7 trường/idempotency, retention/xóa và reports/audit. Đã sửa policy cùng version đổi nội dung, giao dịch ghi serialize, PSL offline, sự kiện payload giống nhau vẫn được giữ và revoke cleanup.
- Agent có cache SQLite/DPAPI adapter, monotonic enforcer, app SHA256, DNS TCP/UDP, SafeSearch/hạn chế HTTPS hints, sync TLS pin/WS, tray IPC mặc định từ chối peer chưa xác minh, runtime/service entry. Đã sửa retention replay, suspend charging, clock/reboot override, deletion heartbeat/fetch/upload và cleanup ACK retry.
- Kết quả cuối đợt: **54 test đạt**, log XML ở docs/evidence. Khởi động backend qua scripts.run_server và smoke scripts.check_lab đạt; server đã dừng sau kiểm tra. Không có Windows trust/DNS/firewall/service host bị đổi.
- Các agent phụ gặp giới hạn sử dụng giữa đợt; agent chính tiếp tục sửa/nối code và chạy kiểm thử. Không coi rà soát độc lập là chứng nhận an toàn toàn bộ code.
- G-UI chưa đạt: chưa có máy trẻ/VM được xác minh, không có Wireshark; runtime/service và peer verification chưa được thử thực dưới user thường. App monitor + cửa sổ giải thích/start-stop reports chưa nối đủ. Chưa có bộ cài hoàn chỉnh, DNS snapshot/rollback hoặc SCM recovery được thử. Không chuyển sang dashboard để vượt cổng người dùng đã chốt.
- Cần tiếp tục: hoàn thiện các điểm runtime phía trên, bổ sung regression tests; sau đó nghiệm thu Windows lab cho S5–S7 và G-UI rồi S4/S8. M1/M3/M4/M5/M6, báo cáo và video còn thiếu bằng chứng thật; D019/D020/D021 vẫn chờ như trước.

Bàn giao demo LAN 2026-11-20. Codex kiểm tra 158 test đạt, 31 thao tác trình duyệt đạt và smoke test cửa sổ native đạt với dữ liệu mẫu. Đối chiếu SHA-256 bộ cài. Bổ sung hướng dẫn docs/DEMO_HAI_MAY.md và sửa launcher hiển thị địa chỉ bind, đánh dấu dependency sau khi cài thành công. Nghiệm thu service, DNS và khóa máy trên máy con thật vẫn cần thực hiện.

## Rà soát phục vụ trình bày nhóm — 2026-11-29

Đối chiếu DoAn01 gốc: SHA-256 khớp REQUIREMENTS.md. Phạm vi R-A01–06, R-P01–05, F1–F5, R-M1–M6, R-D01–09. Chạy lại toàn bộ tests: 158 passed, 1 cảnh báo Starlette/httpx, 91.62 giây. Bằng chứng: docs/evidence/pytest-presentation-2026-11-29.xml. Lệnh: .venv/Scripts/python.exe -m pytest tests -q --basetemp=.tmp/pytest-presentation-20261129-loopback --junitxml=.tmp/presentation-20261129-loopback-tests.xml. Lượt sandbox đầu gặp socket timeout và bị dừng; lượt toàn bộ ngoài sandbox với localhost đạt. Không thay DNS, service, firewall hoặc khóa host.

Có 234 dòng phân loại thuộc 6 nhóm, vẫn provisional_manual; không thay phép thử 50 miền/20 giáo dục. Chưa thấy docs/BaoCao.docx, docs/BaoCaoKyThuatMang.pdf, demo/video.mp4 tại các đường dẫn nộp. Chưa có bằng chứng mới về Windows child-lab, M1 capture, M3 bypass, M4 30 mẫu, M5 phục hồi hoặc M6 đo thời gian thực. Không kết luận đồ án đã đủ nghiệm thu.

Cần đồng bộ tài liệu cũ: README, ONE_PC_SETUP, REPORT_PLAN còn nhắc mở khóa 15 phút; quy tắc hiện tại D038 và code server/app.py là tới nửa đêm theo múi giờ hồ sơ hoặc Khóa ngay. D050 dùng native tray cho trẻ, không bắt buộc tài khoản web trẻ. Rà soát này không sửa mã sản phẩm hoặc giao diện, không chạy lại browser/native; bằng chứng UI 31 thao tác và native smoke là từ bàn giao 2026-11-20.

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

## 2026-12-06 — Bỏ chú thích chân trang Chương 2

Theo yêu cầu người dùng, xóa cả ba dấu tham chiếu, chữ chú thích nguồn và đường phân cách chân trang khỏi bản Word và bản Google Docs đã tải lên; giữ nguyên nội dung chính, sơ đồ, bảng và số trang. Đối chiếu lại SHA-256 DoAn01 gốc: `ff806ec2b9c2b1ab5313f2c9ab8d4f6187bbd9b0793777407687a3ee14893078`, khớp `docs/REQUIREMENTS.md` và bản trích. Kiểm OOXML bản Word: ZIP hợp lệ, không còn `footnotes.xml` hoặc `footnoteReference`; xuất PDF 5 trang và xem cả 5 trang. Xuất PDF bản Google Docs và xem 3 trang từng có chú thích: không còn chữ nhỏ hoặc gạch phân cách. Không chạy nghiệm thu Windows/mạng trong thay đổi định dạng này.

## 2026-12-06 — Bản thảo phụ lục M1–M6 và hướng dẫn lấy bằng chứng

Soạn `docs/BaoCaoKyThuatMang_M1-M6_BanThao.md` và `docs/HuongDan_ThucNghiem_M1-M6.md` theo R-M1–R-M6/R-D06, mã DNS/enforcer/runtime/service và cấu hình lab một máy. Vẽ sơ đồ luồng DNS ở `docs/report-assets/KidSafe_M1_LuongDNS.png`; đã mở xem bố cục, đây là hình cơ chế chứ không phải ảnh bắt gói. Để trống mọi kết quả chưa đo; M3 yêu cầu ≥7/9 ca thật, M4 ≥30 mẫu mỗi điều kiện, M1 lưu `.pcapng`, M5 ba lỗi, M6 lùi giờ ba tiếng trong guest. Thêm ba công cụ thu mẫu/thử DoT trong `scripts/`; đã kiểm cú pháp Python/PowerShell và CLI help, **chưa chạy các phép đo trên guest**. Đọc VirtualBox: `KidSafe-Child01` Windows 11 4 GB/3 CPU/NAT hiện tắt; Wireshark chưa được xác nhận. Trong lượt này đề gốc DoAn01 bị ứng dụng khác giữ mở, nên đối chiếu bản trích có SHA-256 đã xác minh và `docs/REQUIREMENTS.md`, không tuyên bố đã kiểm lại file gốc. `BaoCaoKyThuatMang.pdf` vẫn chưa tạo vì thiếu bằng chứng thật.

## 2026-12-09 — Hướng dẫn M6 với đường khôi phục giờ

Đối chiếu lại DoAn01 gốc: SHA-256 ff806ec2b9c2b1ab5313f2c9ab8d4f6187bbd9b0793777407687a3ee14893078 khớp REQUIREMENTS; phạm vi R-F1-05/R-M6/R-P02. Codex đọc enforcer/runtime/storage và hướng dẫn M6 hiện hành: lệch >300 giây có thể gây clock_uncertain và khóa phiên, heartbeat định kỳ 60 giây; không bảo đảm không xuất hiện màn hình đăng nhập. Hướng dẫn giữ phiên user trẻ, nâng quyền PowerShell trong phiên để lùi giờ và dùng Stopwatch khôi phục sau 150 giây, kiểm mật khẩu trước thử, giữ UTC+7, lưu đủ bốn mốc và kiểm audit. Guest Additions có thể tự đồng bộ làm gián đoạn phép thử; phải ghi đúng thời gian lệch thực. Chỉ soạn hướng dẫn trong chat; không chạy Set-Date, không chỉnh host/guest/service/DNS và chưa có kết quả M6 mới. Cần nhận ảnh/số đo/audit thực trước khi kết luận đạt.

## 2026-12-09 — Chẩn đoán local không truy cập được

Đối chiếu SHA-256 DoAn01 gốc khớp REQUIREMENTS; phạm vi R-A05, vận hành HTTPS và môi trường M6/D029. Chrome trên host mở /download ở localhost:8446 và trả ERR_CONNECTION_REFUSED. Socket từ môi trường Codex bị WinError 10013; thử scripts.run_server dùng cấu hình VM hiện có bị treo tại asyncio Selector socketpair (traceback faulthandler), các phiên foreground thử nghiệm đã dừng. Chưa khôi phục máy chủ thành công; không quy lỗi này cho đổi giờ guest. Kiểm tra đọc SQLite: .runtime có 4 hồ sơ/4 thiết bị, .runtime/vm có 1 hồ sơ/0 thiết bị; cần chọn lại cấu hình theo cổng URL cũ, không chuyển profile làm thay dữ liệu ghép đôi. Không sửa mã, DNS, giờ, firewall, chứng chỉ hoặc tạo lại tài khoản/khóa; chưa có nghiệm thu M6 mới. Hướng dẫn người dùng bật launcher ngoài môi trường bị hạn chế và giữ cửa sổ server mở.

## 2026-12-09 — Xác định đúng cấu hình vm-test/8448 từ ảnh người dùng

Ảnh PowerShell cho thấy PSSecurityException: running scripts is disabled; trước đó người dùng đã nhập CA .runtime/vm-test và mở localhost:8448/download. Hướng dẫn cũ của Codex về vm/8446 hoặc mặc định/8443 không đúng phiên lab này. Đọc cấu hình vm-test (không xuất bí mật): có SAN/allowed_hosts localhost,127.0.0.1,10.0.2.2; SQLite có 1 hồ sơ/1 thiết bị. Đề gốc SHA-256 vẫn khớp; phạm vi R-A05/R-M6 và D029. Sửa hướng dẫn chạy trực tiếp .venv/Scripts/python.exe -m scripts.run_server --config .runtime/vm-test/lab.json --host 127.0.0.1 --port 8448; không cần đổi execution policy hoặc chạy lại init/seed. Môi trường Codex đã có bằng chứng chặn socket trong lượt trước, nên chưa tuyên bố server chạy lại; chờ Uvicorn running và truy cập /download từ máy người dùng. Không chỉnh mã, DB thủ công, DNS, giờ hoặc chứng chỉ.

## 2026-12-09 — Chẩn đoán mật khẩu demo vm-test không khớp

Đối chiếu DoAn01 SHA-256 khớp, phạm vi R-F5-01/02. Codex dùng password_verify trên dữ liệu chỉ đọc: tài khoản parent@kidsafe.local của vm-test tồn tại nhưng mật khẩu demo trong lab.json không khớp hash đang lưu; 3 lần sai, chưa khóa, 2FA tắt. Mật khẩu file khởi tạo không bảo đảm là mật khẩu hiện hành; seed_lab chỉ thêm khi chưa có tài khoản, không ghi đè mật khẩu đã tồn tại. Việc trước đó gửi mật khẩu khởi tạo chưa đối chiếu DB là thiếu sót. Không xuất hash, không đặt lại mật khẩu, không xóa phiên hay sửa bộ đếm; hỏi người dùng có muốn đặt lại thông tin đăng nhập trước khi thay đổi. Chưa kiểm đăng nhập HTTP do socket môi trường bị hạn chế; không suy diễn ngày hay người đã đổi mật khẩu.

## 2026-12-09 — Khôi phục mật khẩu phụ huynh vm-test theo đồng ý người dùng

Người dùng đồng ý đặt lại parent@kidsafe.local. Đối chiếu SHA-256 DoAn01 khớp REQUIREMENTS, R-F5-01/02. Codex sao lưu nhất quán SQLite bằng backup API và sao lưu cấu hình trong thư mục riêng bị gitignore của vm-test; sinh mật khẩu ngẫu nhiên mới, lưu scrypt, xóa bộ đếm sai/locked_until, hủy 1 phiên đăng nhập cũ và cập nhật demo_password trong cấu hình để không gửi nhầm mật khẩu khởi tạo nữa. Kiểm password_verify trên hash đọc lại đạt; fail=0, không khóa, 2FA vốn tắt được giữ; số hồ sơ/thiết bị vẫn 1/1. Không ghi mật khẩu/hash vào tài liệu hoặc mã nguồn, không đổi khóa mã hóa/chữ ký hay cấu hình agent. Chưa xác minh đăng nhập HTTP/trình duyệt vì môi trường socket bị hạn chế; hướng dẫn người dùng mở /download cổng 8448, vào Đăng nhập và dùng mật khẩu mới. Chưa có kết quả M6 mới.

## 2026-12-09 — Tiếp nhận ảnh M6 từ người dùng, còn thiếu audit

Ảnh người dùng gửi trong chat ghi baseline quota 60 phút 10 giây/122 phút lúc khoảng 11:41; PowerShell Set-Date in 08:44:02 sau lùi 3 giờ, quota ảnh lúc đó 57 phút 58 giây; ảnh tiếp theo quota 56 phút 52 giây, Get-Date 11:45:49; ảnh cuối có dòng Da khoi phuc gio lúc 11:46:32.4964126+07:00 và quota 55 phút 31 giây, tổng vẫn 122 phút. Đây là quan sát từ ảnh, chưa phải đọc DB/trace guest. Giờ đã hiển thị trở lại trước khi finally chạy: có dấu hiệu tự đồng bộ sớm, chưa chứng minh giữ độ lệch đủ hai heartbeat. Chưa kết luận M6/R-F1-05 đạt; hướng dẫn truy vấn chỉ đọc security_audit(category=clock_discontinuity) trong C:/ProgramData/KidSafe/service/cache.db bằng runtime của guest, chỉ xuất mốc/category/drift, không đọc token/config bí mật. Chưa thực thi truy vấn trên guest hoặc thay đổi sản phẩm. DoAn01 gốc SHA-256 vẫn khớp REQUIREMENTS.

## 2026-12-09 — Sửa lệnh đọc audit M6 bị thiếu uri=True

Ảnh guest xác nhận cache.db, WAL/SHM và database trong cấu hình cùng đường dẫn C:/ProgramData/KidSafe/service/cache.db; quota ảnh 47 phút 24 giây. Lệnh Codex gửi trước dùng sqlite3.connect(p.as_uri() + '?mode=ro') nhưng thiếu uri=True, gây unable to open database file; đây là lỗi hướng dẫn, không phải bằng chứng log vắng hoặc ACL hỏng. Sửa thành sqlite3.connect(..., uri=True). Kiểm bằng SQLite tạm: truy vấn SELECT thành công, thao tác ghi bị từ chối do read-only; lần đầu fixture cleanup gặp file handle chưa đóng, đã sửa đóng kết nối tường minh và lượt kiểm cuối đạt. Đây chỉ là xác minh lệnh, chưa đọc được audit thực từ guest và chưa kết luận M6 đạt. Không sửa ACL, agent, DB thật hoặc chạy lại lùi giờ. SHA-256 đề gốc tiếp tục khớp REQUIREMENTS, R-F1-05/R-M6.

## 2026-12-09 — Bằng chứng ảnh cho ca lùi giờ M6/R-F1-05

Ảnh người dùng gửi sau khi sửa uri=True cho thấy truy vấn security_audit thành công. Bản ghi mới nhất: 2026-12-09T11:44:11.906435+07:00, category clock_discontinuity, details drift_sec=-10809.066. Mốc phù hợp lượt Set-Date in 08:44:02 ngày 09/12/2026, gần thời gian host 11:44. Quota trước thử 60:10/122 phút; sau chỉnh 57:58; sau khôi phục ở 11:46:32 là 55:31; ảnh đọc log khoảng 12:03 còn 42:13, tổng 122 phút. Các ảnh hỗ trợ ca thử cụ thể: không quan sát quota tăng và sai lệch khoảng âm 3 giờ được ghi nhận; giờ được khôi phục, tray hiển thị lại. Có thể ghi ca lùi 3 giờ đạt theo ảnh người dùng cung cấp. Không coi là đọc DB guest trực tiếp từ Codex hoặc bằng chứng nghiệm thu toàn sản phẩm. Giới hạn: giờ đã hiển thị trở lại trước finally nên không khẳng định giữ lệch suốt 150 giây; chưa đo riêng từng heartbeat, không suy rộng Windows 10/nhiều máy. Cần giữ bộ ảnh và khi bàn giao có thể bổ sung trích audit thô; không cần thử lại chỉ vì lỗi truy vấn cũ. Đối chiếu DoAn01 gốc hash khớp REQUIREMENTS; P088 yêu cầu lùi 3 giờ quota không tăng và sự kiện bị ghi nhận; P186 mô tả monotonic/đối chiếu heartbeat/ngưỡng, cơ chế mã đã đọc tại enforcer.py/runtime.py/storage.py. Codex chỉ tổng hợp bằng chứng có trong chat, không tạo số đo mới.

## 2026-12-09 — Tổng hợp và cập nhật Google Docs M1–M6

Đối chiếu DoAn01 gốc, SHA-256 FF806EC2B9C2B1AB5313F2C9AB8D4F6187BBD9B0793777407687A3EE14893078 khớp; ID R-M1–R-M6/R-F1-05. Đọc lại ảnh M4–M6 theo nội dung và diễn biến chat, tính CSV M4, giữ ảnh gốc. Cập nhật Google Docs 1ycdhNlGNhUs3KgxTvmpPiwrrg0Z59RnXcJLBIwsEdKM tại chỗ, thêm 15 ảnh thật, tổng 25 ảnh/7 bảng; tab danh mục có 75 tệp và phân tích riêng 24 ảnh M5/M6. Kiểm đủ 75 SHA-256; xuất DOCX/PDF 32 trang và kiểm render, sửa thụt đầu dòng bảng/header. Bản lưu native trước sửa: 1BM89eCAZpfjQxp8R07zlpMgFcHQj4itE2rXbmM7lFPg. Xem docs/RA_SOAT_MINH_CHUNG_M1_M6_2026-12-09.md và DanhMuc_MinhChung_M1-M6.csv. M1 thiếu capture; M3 chưa đủ 7 và được người dùng để sau; M4 thiếu 30 cặp policy; M5 thiếu số đo phục hồi mạng/server. M6 có ảnh hỗ trợ R-F1-05, không suy rộng mọi heartbeat/Windows. Không chạy test sản phẩm hoặc sửa cấu hình host/guest trong công việc tài liệu.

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
