# Nhận và chạy KidSafe từ Git

Kho bàn giao có mã FastAPI, giao diện Jinja2/HTMX và ảnh đi kèm, mã app Windows, bộ cài x64 cùng SHA-256, dependency khóa phiên bản và bộ kiểm thử. Mỗi máy phát triển tạo database, chứng chỉ và tài khoản demo riêng khi chạy lần đầu. Giao diện và chức năng giống bản trong kho. Dữ liệu gia đình của máy cũ nằm trong hồ sơ riêng của máy đó.

## Chạy web và thử trên một máy

1. Lần đầu, dùng `git clone https://github.com/anphong1411/KidSafe.git` rồi `cd KidSafe`. Nhánh mặc định là `codex/kidsafe-handoff`. Nếu được gửi tệp Git thay cho URL, dùng `git clone -b codex/kidsafe-handoff .\KidSafe-handoff.bundle KidSafe`. Các lần cập nhật từ GitHub, dùng `git pull` trong thư mục kho.
2. Máy chạy web cần Git, Python 3.12 x64 và kết nối để cài thư viện lần đầu. Mở PowerShell tại thư mục chứa `Start-KidSafe.ps1`.

```powershell
python --version
.\Start-KidSafe.ps1 -Port 8446
```

Launcher tạo `.venv` và hồ sơ riêng `.runtime` rồi khởi động HTTPS. Giữ PowerShell này mở. Chạy lại cùng lệnh để giữ dữ liệu. Dùng `Ctrl+C` để dừng.

3. Mở PowerShell thứ hai tại cùng thư mục. Tin CA do chính lần chạy này sinh ra bằng tài khoản Windows đang dùng trình duyệt, rồi mở trang tải.

```powershell
Import-Certificate -FilePath '.runtime\tls\ca.crt' -CertStoreLocation 'Cert:\CurrentUser\Root'
Start-Process 'https://localhost:8446/download'
```

4. Từ trang tải bấm **Đăng nhập**. Chọn **Tạo tài khoản phụ huynh** để dùng tài khoản riêng. Nếu muốn dùng tài khoản demo đã tạo sẵn, xem thông tin đăng nhập tại Terminal của máy mình:

```powershell
$demo = Get-Content -Raw -LiteralPath '.runtime\lab.json' | ConvertFrom-Json
$demo.demo_username
$demo.demo_password
```

Sau khi đăng nhập, thêm một hồ sơ thử để mở các thao tác cấu hình. Tài khoản phụ huynh có quyền quản lý các hồ sơ do tài khoản đó tạo. Người được cấp quyền ghi trên repo có thể sửa code và chạy bản local riêng. Nếu máy cũ đã dùng `.runtime\vm`, tiếp tục chạy profile cũ theo [hướng dẫn một máy](ONE_PC_SETUP.md) để dùng lại dữ liệu.

## Kiểm tra bản nhận được

Giữ máy chủ cổng 8446 chạy, rồi dùng cửa sổ PowerShell thứ hai:

```powershell
.\.venv\Scripts\python.exe -m scripts.check_lab --port 8446 --check-installer
.\.venv\Scripts\python.exe -m pytest --basetemp=.tmp/pytest-handoff
```

Lệnh đầu kiểm tra HTTPS, trang tải, đăng nhập, quyền xem dashboard và so SHA-256 của tệp tải xuống. Pytest kiểm tra web, backend, giao thức kết nối và logic agent với thiết bị mô phỏng hoặc loopback. Có thể tự duyệt tám trang của phụ huynh trong trình duyệt. Các script QA trình duyệt dùng tài nguyên từ bộ kỹ năng cài riêng của người phát triển. Ảnh và nhật ký QA lịch sử có thể được lưu tại workspace gốc. [Bằng chứng bàn giao](evidence/git-handoff/README.md)

## Ghép đôi với máy con thật

1. Bật cấu hình LAN trên máy phụ huynh theo [hướng dẫn hai máy](DEMO_HAI_MAY.md). Địa chỉ LAN của máy phụ huynh phải mở được từ máy con và khớp chứng chỉ. Mở trang `/download` trước rồi bấm **Đăng nhập**.
2. Tải `KidSafe-Setup-x64.exe` và tệp `KidSafe-ket-noi.kidsafe` của máy chủ LAN. Trên dashboard chọn hồ sơ đúng rồi tạo mã ghép đôi 8 ký tự có hiệu lực 10 phút.
3. Chạy bộ cài với quyền quản trị trên máy con, chọn tài khoản Windows thường dành cho trẻ và nhập mã. Bộ cài đã kèm Python. Khi đăng nhập Windows bằng tài khoản của trẻ, mở KidSafe từ Start hoặc khay hệ thống rồi kiểm tra máy hiện kết nối trên dashboard và thử gửi một yêu cầu thêm giờ.

Máy con dùng địa chỉ LAN, vì `localhost` trên máy con trỏ về chính nó. Bộ cài chưa ký Authenticode. Đối chiếu SHA-256 từ kho trước khi chạy, và dành thao tác cài/gỡ, khóa máy và DNS cho máy con được phép thử. [Chi tiết cài đặt](WINDOWS_SETUP.md)

## Chia sẻ trong nhóm

Đẩy nhánh bàn giao lên repo của nhóm khi đã có URL và tài khoản có quyền. Cấp quyền ghi trên repo cho bạn cùng nhóm nếu cần cộng tác trực tiếp. Hai người có thể chạy bản local song song, mỗi máy dùng tài khoản và database riêng. Giữ thư mục `.runtime`, `.venv`, thiết lập công cụ cục bộ, khóa, mã ghép đôi và dữ liệu gia đình trên máy của mình.

Nếu kho cục bộ chưa có `origin`, thêm địa chỉ repo nhóm rồi đẩy nhánh:

```powershell
$repoUrl = Read-Host 'Nhap URL repo cua nhom'
git remote add origin $repoUrl
git push -u origin codex/kidsafe-handoff
```
