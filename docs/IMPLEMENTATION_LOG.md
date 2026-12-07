# Nhật ký triển khai thực tế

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
