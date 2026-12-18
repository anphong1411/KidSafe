# Mô hình mối đe dọa và checklist kiểm chứng

Trạng thái 2026-12-18: nhóm đã nghiệm thu F1–F5 trên VM Windows 11 ngày 06–07/12 (`IMPLEMENTATION_LOG.md`). Cột “phần còn cần có” của bảng STRIDE giữ nguyên yêu cầu kiểm chứng ban đầu; kết quả lab ghi ở bảng ASVS và nhật ký. **Checklist dưới đây là tự rà soát, không phải chứng nhận ASVS; chưa thử Windows 10.** Phạm vi gồm web, server, LAN, service/tray/IPC và cache.

Đã kiểm bằng test: Argon2id, 5 lần sai/15 phút, cookie/CSRF/logout, ownership và child-view chỉ đọc, enroll một lần, refresh rotation/binding, Ed25519 tamper, AES-GCM nonce/tag, schema bảy trường/chín type và miền tối thiểu, retry không đếm trùng nhưng giữ event trùng nội dung hợp lệ, lệnh/sequence, một quỹ ngoại lệ theo trẻ, khóa phải ACK trước cấp ngoại lệ máy khác, ngân sách không thu hồi quyền offline, trả/chuyển có ACK hiệu lực ngày sau, xóa/ACK retry và refresh cleanup máy offline dài ngày. HTML cả tám view được thử auth/IDOR/escape. Source ZIP được thử loại secrets/runtime và xác minh manifest. Xem `server/README.md`, `API_CONTRACT.md`, `tests/server/`.

AES-GCM thực áp dụng tên trẻ/tên máy, audit IP/old/new và consent IP; không tuyên bố mã hóa cả DB. Credential device/session chỉ lưu verifier; agent giữ credentials DPAPI. Hash refresh hết hạn được giữ chỉ cho cleanup đến ACK để còn xóa máy offline lâu ngày; không cấp lại quyền thường. Security audit lệch giờ ở agent chỉ có drift/mốc thời gian, retention 90 ngày; không thêm activity type thứ mười. ACL/tray/SCM, kill/reboot, DNS thật, bypass và độ trễ cần test lab riêng; test API không chứng minh những mục này.

## Tài sản và giả định

Tài sản: thời gian/quota chính xác, policy nguyên vẹn, dữ liệu trẻ, phiên parent, token/khóa, quyền đồng ý/xóa/xem, khả năng nhìn thấy agent và phục hồi cấu hình mạng. Giả định đề: trẻ dùng Windows user thường; local admin, Safe Mode và boot USB là đường vòng phải phân tích, không giả định phần mềm bất khả xâm phạm.

## Bảng STRIDE

| ID | Nhóm | Kịch bản | Biện pháp trong mã/thiết kế | Kiểm chứng và phần còn cần có |
| --- | --- | --- | --- | --- |
| T01 | S Giả mạo | Máy khác gửi event bằng device_id đoán được | Token ràng device/child, kiểm ownership, TLS | Sai device/token bị từ chối; không ghi event |
| T02 | T Sửa đổi | Trẻ sửa cache policy hoặc replay version cũ | ACL + Ed25519, version và chống rollback | Tamper có test; ACL/user thường và recovery cần lab |
| T03 | R Chối bỏ | Parent phủ nhận đã khóa/đổi lịch | Audit actor/time/IP/old/new, giao dịch cùng thay đổi | Parent và trẻ xem đúng bản ghi, không lộ secret |
| T04 | I Lộ dữ liệu | Đánh cắp DB hoặc nghe lén kết nối | TLS/pinning; AES-GCM trường nhạy cảm, key tách dữ liệu; hash secret | Sai pin thất bại; ciphertext/tag/nonce và ACL được kiểm |
| T05 | D Từ chối dịch vụ | Spam batch hoặc queue offline đầy | Rate limit/batch cap/queue cap/backoff và quy tắc overflow đã chốt | Tải bất thường không làm sập; loss nếu có được ghi rõ |
| T06 | E Nâng quyền | User thường ghi config/ra lệnh LocalSystem qua IPC | ACL ProgramData/pipe hoặc localhost token; validate command | User không ghi được; client IPC giả bị từ chối |
| T07 | T Trẻ là người tấn công | Lùi đồng hồ 3 giờ để tăng quota | Monotonic + đối chiếu server heartbeat + log | Quota không tăng, log đúng loại; M6 |
| T08 | I/E Lạm dụng stalkerware | Người lớn cài bí mật để theo dõi người lớn khác | Không chế độ ẩn, consent enrollment, tray hiện, mất khả năng hiện thì tự dừng; phạm vi hợp pháp trong tài liệu | Cài/chạy không có tray không thể âm thầm thu; không cờ ẩn |
| T09 | E/I IDOR | Parent A đổi child_id để xem/sửa trẻ của B | Ownership ngay trong truy vấn và mọi reports/audit/command/delete | Cross-family tests cho đọc/ghi/xóa/WebSocket |
| T10 | S/T Web giả | CSRF thay lịch, đánh cắp/giữ phiên sau logout | CSRF mọi ghi, cookie an toàn, session 12h/revoke; escape nội dung UI | POST thiếu CSRF bị từ chối; logout hủy; chuỗi HTML không chạy |
| T11 | T Replay lệnh | Gửi lại “cộng 15 phút” nhiều lần hoặc event retry | Command ID/expiry/ACK và idempotency bền vững | Chỉ cộng/đếm một lần khi retry/crash/reconnect |
| T12 | I/R Xóa không hết | Agent offline upload dữ liệu cũ sau khi xóa | Deletion marker/generation, ưu tiên lệnh xóa, ACK, trạng thái pending | Reconnect không làm dữ liệu con xuất hiện lại |
| T13 | S/I Ghép trái phép | Đoán mã ghép hoặc reuse mã đã dùng | Mã 8 ký tự/10 phút, rate limit IP, một lần dùng bằng giao dịch SQLite | Reuse/binding có test; độ bền vận hành/rate tải thật cần lab |
| T14 | D/T Né DNS | Đổi DNS, DoH/DoT, VPN, IP trực tiếp | Ghi giới hạn; biện pháp NC chọn theo lab; M3 thử thực tế | Không khẳng định chặn tuyệt đối; ghi từng đường vòng |
| T15 | D Vòng đời | Kill service/tray; SCM restart tạo vòng chạy không icon | Recovery phối hợp handshake tray, trạng thái dừng an toàn và restore DNS | Kill/boot/logoff thử thật, đo phục hồi, không chạy ẩn |
| T16 | T Gian lận quota nhiều máy | Hai máy offline cùng dùng toàn bộ quota của một trẻ, hoặc reconnect làm reset/cấp trùng ngân sách | Chia recurring allocation; giảm donor lưu bền vững rồi ACK, recipient chỉ tăng sau ACK; hiệu lực ngày sau, giữ phần ngày hiện tại. Revoke/offline không tự thu hồi quyền | Có test API tổng phần chia/ACK trùng/transfer chồng/không cấp lại hôm nay; hai máy Windows offline/reboot/crash cần đo thật |
| T17 | T Replay ngoại lệ lịch | Gửi lại Mở khóa để hồi sinh grant đã bị Khóa ngay hủy hoặc vượt qua mốc nửa đêm (D038) | Command ID/thời hạn `until_midnight`/ordering bền vững, không tạo hạn mới khi replay; D017/D038 giữ app/domain rules và audit | Retry/reboot/reconnect không gia hạn sau nửa đêm; lệnh cũ không hủy hiệu lực Khóa ngay; nhiều máy không nhân grant |

## Checklist rà soát theo hướng OWASP ASVS v4.0.3

Tham chiếu OWASP ASVS v4.0.3 (Level 1 + các mục Level 2 liên quan đến lưu trữ/pinning/integrity của đồ án). Trạng thái ghi trung thực theo bằng chứng hiện có; các mục Windows/VM chưa chạy thật giữ trạng thái chờ nghiệm thu lab.

| ASVS ID | Yêu cầu kiểm soát | Vị trí trong KidSafe | Trạng thái & bằng chứng |
| --- | --- | --- | --- |
| V2.1.1 / V2.1.5 | Mật khẩu tối thiểu 10 ký tự, cho phép mật khẩu dài, không cắt ngắn | `server/schemas.py` (`Register`, `ChangePasswordInput`), `server/security.py` | **Đạt (automated)**: `tests/server/test_backend.py` |
| V2.2.1 / V2.2.2 | Khóa tạm sau 5 lần sai + rate limit IP cho đăng nhập và xác thực gỡ máy | `server/app.py` (`login`, `protect`, `uninstall_authorize`) | **Đạt (automated)**: `test_backend.py`, `test_security_and_uninstall.py` |
| V2.4.1 / V2.4.3 | Lưu mật khẩu bằng thuật toán kháng brute-force có salt riêng (**Argon2id** qua `argon2-cffi`, tương thích ngược nâng cấp hash `scrypt$` cũ khi đăng nhập) | `server/security.py` (`password_hash`, `password_verify`, `password_needs_rehash`) | **Đạt (automated)**: `test_backend.py`, `test_security_and_uninstall.py` |
| V2.8.1 / V2.8.4 | Xác thực hai yếu tố TOTP (tùy chọn điểm cộng) chống replay step | `server/security.py` (`totp_verify`), `server/app.py` | **Đạt (automated)**: `test_security_and_uninstall.py` |
| V3.2.1 / V3.4.1–3.4.5 | Phiên sinh token ngẫu nhiên, cookie `HttpOnly`, `Secure`, `SameSite=Lax`, hạn 12h, logout thu hồi DB | `server/app.py` (`login`, `logout`, `account`), `server/models.py:Session` | **Đạt (automated)**: `test_backend.py` |
| V3.5.1 / V3.5.3 | Token thiết bị (access 15m + refresh 30d) lưu SHA-256 hash, ràng `device_id`, thu hồi ngay | `server/app.py` (`tokens`, `refresh`, `device_auth`, `revoke_device`) | **Đạt (automated)**: `test_backend.py`, `test_security_and_uninstall.py` |
| V4.1.1 / V4.2.1 | Phân quyền `parent`, `child-view`, `admin`; kiểm tra sở hữu ngay trong truy vấn SQL chống IDOR | `server/app.py` (`owned`, `parent`, `decline_request`, `reports`, `audits`) | **Đạt (automated)**: `test_backend.py`, `test_security_and_uninstall.py` |
| V4.2.2 | Chống CSRF cho mọi thao tác ghi và tạo phiên (cookie + header `X-CSRF-Token` + `Origin`/`Sec-Fetch-Site`) | `server/app.py` (`account`, `register`, `_check_preauth_csrf`), `dashboard/routes.py` | **Đạt (automated)**: `test_backend.py`, `test_registration.py`, `test_security_and_uninstall.py` |
| V5.1.1 / V5.3.4 | Validate schema chặt (`extra="forbid"`), SQLAlchemy/parameterized SQL, Jinja2 autoescape | `server/schemas.py`, `server/app.py`, `dashboard/templates/` | **Đạt (automated)**: `test_backend.py` |
| V6.2.1 / V6.2.4 | Mã hóa trường nhạy cảm AES-GCM (nonce ngẫu nhiên 12B, tag xác thực), khóa từ env/DPAPI | `server/security.py:Crypto`, `server/config.py`, `agent/windows.py` | **Đạt (automated)** phía server; **Đạt (VM 07/12, nhóm ghi nhận ở F5)** DPAPI dưới `LocalSystem` |
| V7.1.1 / V7.1.2 | Không ghi mật khẩu/token/secret vào log, audit hoặc gói nguồn phát hành | `server/app.py`, `agent/runtime.py`, `scripts/package_release.py` | **Đạt (automated)**: `test_package.py`, `test_audit_summary.py` |
| V8.3.1 / V8.3.4 | Lưu giữ tối đa 90 ngày, xóa đồng bộ server + agent cache có ACK, chống tải lại dữ liệu cũ | `server/app.py` (`retention`, `delete_child`), `agent/storage.py` | **Đạt (automated)**; **Đạt (VM 07/12, F3-04)**: ngắt mạng thì chờ xác nhận, nối lại thì xóa xong |
| V9.1.1 / V9.2.1 | TLS ≥1.2, agent ghim chứng chỉ SHA-256 (certificate pinning) cho cả HTTPS và WebSocket | `scripts/run_server.py`, `agent/transport.py:PinnedHTTPS`, `agent/sync.py` | **Đạt socket TLS (automated)**: `test_tls_integration.py` |
| V10.3.2 | Toàn vẹn chính sách và lệnh bằng chữ ký Ed25519 + version/chống rollback | `server/security.py`, `agent/policy.py`, `agent/enforcer.py` | **Đạt (automated)**: `test_agent.py` |
| V14.2 / Windows | Tài khoản trẻ là standard user; ACL `ProgramData` chỉ `SYSTEM`/`Administrators` ghi; không chế độ ẩn | `agent/scripts/Install-ChildLab.ps1`, `agent/windows.py`, `agent/tray.py` | **Đạt (VM 07/12, F5-07/F5-09)**: user thường bị từ chối ghi, tắt tray thì service dừng và trả DNS; chưa thử Windows 10 |

Mẫu evidence: `ID → file/chức năng → lệnh/kịch bản → ngày/môi trường → kết quả → ảnh/log → giới hạn`. Trước nộp, chuyển từng biện pháp từ “dự kiến” sang kết quả đã chứng minh hoặc lỗi chưa đạt.
