# Kết quả chạy kiểm thử

| Tệp | Nội dung |
| --- | --- |
| `pytest-2026-12-18-1.png` … | Ảnh kết xuất từ log bên dưới, để xem nhanh. Không phải ảnh chụp màn hình Terminal. |
| `pytest-2026-12-18.txt` | Log gốc của `python -m pytest tests -v` |
| `pytest-2026-12-18.xml` | JUnit của cùng lượt chạy (tên máy đã thay bằng `dev-machine`) |

Kết quả: **199 passed, 0 failed, 0 skipped**, Windows 11, Python 3.12.14. Trong đó có 115 ca máy chủ, 73 ca agent, 11 ca TLS/tích hợp và hồ sơ lab.

Ghi chú: `test_request_and_approval_use_fast_path_between_heartbeats` đôi khi vượt ngưỡng 5 giây khi duyệt giờ ngay lúc kết nối vừa khởi động (1/24 lần khi chạy 6 lượt song song; một lượt đầy đủ trước đó cũng trượt ca này). Chưa tìm ra nguyên nhân chính xác.

Chạy lại:

```powershell
.\.venv\Scripts\python.exe -m pytest tests -v --basetemp=.tmp/pytest-nop-bai
```

Đây là kiểm thử tự động. Phần khóa máy, DNS và gỡ cài đặt thật trên Windows do nhóm nghiệm thu riêng trên VM.
