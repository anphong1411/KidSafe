# KidSafe — Hướng dẫn cài đặt và sử dụng

KidSafe giúp phụ huynh đặt lịch và hạn mức dùng máy, quản lý ứng dụng và website, duyệt yêu cầu xin thêm giờ và xem hoạt động của con. **Máy quản lý** chạy máy chủ KidSafe và bảng điều khiển web. **Máy của con** chạy ứng dụng KidSafe trong khay hệ thống Windows, cạnh đồng hồ.

## Chọn cách dùng

- **Chỉ mở web trên máy này.** Tải mã nguồn và chuẩn bị Python theo bước 1–2. Sau đó chạy lệnh bên dưới trong PowerShell. Khi máy chủ đã chạy, nhập chứng chỉ của hồ sơ local theo hướng dẫn bên dưới, mở trang tải và bấm **Đăng nhập**. Bạn có thể tạo hồ sơ, chỉnh quy tắc và xem giao diện trước khi có máy của con.
- **Dùng với máy của con.** Chọn LAN ở bước 3A nếu có hai máy cùng mạng. Chọn Windows VM ở bước 3B nếu có một máy và VirtualBox. Tiếp tục bước 4–5 để ghép đôi.

```powershell
# PowerShell thứ nhất, dùng Python đã chọn ở bước 2
.\Start-KidSafe.ps1 -Python $kidSafePython -RuntimeDirectory '.runtime\web' -Port 8446
```

```powershell
# PowerShell thứ hai trong thư mục KidSafe, sau khi Uvicorn đã chạy
Import-Certificate -FilePath '.runtime\web\tls\ca.crt' -CertStoreLocation 'Cert:\CurrentUser\Root'
Start-Process 'https://localhost:8446/download'
```

Nếu cổng 8446 đã dùng bởi hồ sơ VM, mở trang tải của máy chủ đang chạy, hoặc chọn một cổng khác cho hồ sơ web và dùng URL launcher in ra. Đăng ký tài khoản phụ huynh trên web, hoặc đăng nhập demo bằng mật khẩu riêng của hồ sơ `.runtime\web\lab.json` theo cách đọc ở bước 4. Chỉ dùng máy chủ trong mạng tin cậy và ghép máy Windows của trẻ do bạn quản lý.

## 1. Tải KidSafe trên máy quản lý

1. Tải mã nguồn bằng **Code → Download ZIP**, rồi giải nén. [Kho mã nguồn KidSafe](https://github.com/anphong1411/KidSafe)
2. Trong File Explorer, mở thư mục vừa giải nén hoặc vừa clone. Khi thấy tệp **Start-KidSafe.ps1**, bấm vào thanh địa chỉ, gõ `powershell` rồi nhấn **Enter**. Chạy các lệnh trên máy quản lý từ thư mục này.

## 2. Chọn một cách cài Python trên máy quản lý

Cả hai cách đều dùng được với LAN và Windows VM. Máy của con dùng bộ cài KidSafe đã có sẵn Python và thư viện.

### Cách 1 — Dùng Python trên Windows

Chọn cách này nếu máy đã có **Python 3.11 trở lên, bản x64**, hoặc bạn muốn dùng chung Python cho nhiều dự án.

1. Nếu chưa có Python, tải **Windows installer (64-bit)** của Python 3.13. Trong trình cài đặt, tích **Add python.exe to PATH**, chọn **Install Now**, rồi mở lại PowerShell tại thư mục KidSafe. [Tải Python cho Windows](https://www.python.org/downloads/windows/)
2. Trong PowerShell, chọn Python của Windows và xem phiên bản.

   ```powershell
   $kidSafePython = 'python'
   & $kidSafePython --version
   ```

Khi thấy dòng phiên bản Python, tiếp tục bước 3 **trong cùng cửa sổ PowerShell**. Nếu lệnh mở Microsoft Store, cài Python theo mục 1 hoặc chọn cách 2.

### Cách 2 — Cài Python riêng trong thư mục KidSafe

Chọn cách này để đặt Python trong dự án và giữ nguyên PATH của Windows. Chạy cả khối trong PowerShell tại thư mục KidSafe. Lần đầu lệnh tải và giải nén **Python 3.13.17 x64** vào `.runtime\python`. [Tài liệu gói Python NuGet](https://docs.python.org/3.13/using/windows.html#the-nuget-org-packages)

```powershell
$pythonDir = '.runtime\python'
$kidSafePython = '.\.runtime\python\tools\python.exe'
if (-not (Test-Path -LiteralPath $kidSafePython)) {
    New-Item -ItemType Directory -Path $pythonDir -Force | Out-Null
    $archive = Join-Path $pythonDir 'python-3.13.17.zip'
    curl.exe -fL 'https://api.nuget.org/v3-flatcontainer/python/3.13.17/python.3.13.17.nupkg' -o $archive
    if ($LASTEXITCODE -ne 0) { throw 'Tai Python that bai. Kiem tra mang va chay lai.' }
    Expand-Archive -LiteralPath $archive -DestinationPath $pythonDir -Force -ErrorAction Stop
}
& $kidSafePython --version
```

Khi thấy `Python 3.13.17`, tiếp tục bước 3 **trong cùng cửa sổ PowerShell**.

**Thư viện KidSafe** được tự cài vào `.venv` khi bật máy chủ lần đầu. Chuẩn bị Internet cho lần cài đầu. Giữ thư mục KidSafe ở cùng vị trí để môi trường tiếp tục tìm được Python.

Nếu đã từng chạy KidSafe và muốn **đổi sang cách cài Python khác**, dừng máy chủ, chuyển `.venv` cũ vào `.runtime` làm bản dự phòng, rồi chạy bước 3 để tạo môi trường mới. Dùng lại thư mục dữ liệu `.runtime\lan` hoặc `.runtime\vm` để giữ tài khoản và hồ sơ.

## 3. Bật máy chủ và mở trang tải

Chọn **một** trong hai cách dưới đây. Mỗi cách có thư mục dữ liệu và cổng riêng. Giữ cửa sổ chạy máy chủ mở trong lúc dùng KidSafe.

### A. Hai máy trong mạng LAN

1. Kết nối hai máy vào cùng mạng gia đình. Trên máy quản lý, đặt mạng này thành **Private** trong **Settings → Network & internet**. Trong PowerShell, chạy `ipconfig` và tìm **IPv4 Address** của Wi-Fi hoặc Ethernet đang dùng.
2. Trong cửa sổ PowerShell đã chọn Python ở bước 2, chạy hai dòng sau. Khi được hỏi, nhập IPv4 vừa tìm. Đợi đến dòng **Uvicorn running**.

   ```powershell
   $serverIp = Read-Host 'Nhap IPv4 cua may quan ly'
   .\Start-KidSafe.ps1 -Python $kidSafePython -RuntimeDirectory '.runtime\lan' -CertificateHosts $serverIp -Bind $serverIp -Port 8444
   ```

3. Trên máy quản lý, mở thêm PowerShell bằng **Run as administrator**. Chạy khối sau một lần để máy của con có thể kết nối tới cổng 8444 qua mạng nội bộ.

   ```powershell
   if (-not (Get-NetFirewallRule -Name 'KidSafe-LAN-8444' -ErrorAction SilentlyContinue)) {
       New-NetFirewallRule -Name 'KidSafe-LAN-8444' -DisplayName 'KidSafe LAN 8444' -Direction Inbound -Action Allow -Protocol TCP -LocalPort 8444 -Profile Private -RemoteAddress LocalSubnet
   }
   ```

4. Mở PowerShell **thường** tại thư mục dự án bằng tài khoản Windows dùng trình duyệt. Chạy các dòng dưới để tin chứng chỉ do chính máy chủ vừa tạo và mở trang tải. Nhập cùng IPv4 như trên.

   ```powershell
   Import-Certificate -FilePath '.runtime\lan\tls\ca.crt' -CertStoreLocation 'Cert:\CurrentUser\Root'
   $serverIp = Read-Host 'Nhap lai IPv4 cua may quan ly'
   Start-Process "https://${serverIp}:8444/download"
   ```

### B. Một máy với Windows VM

1. Trong VirtualBox, chọn máy ảo Windows x64 dành cho con. Trên máy đã chuẩn bị cho dự án, tên VM là **KidSafe-Child01**. Nếu chưa có VM, làm theo [phần tạo máy ảo Windows](docs/ONE_PC_SETUP.md#b-tải-và-tạo-windows-máy-ảo). Dùng **NAT** cho card mạng thứ nhất và bật **Cable Connected**. Với VM mới, khi VM đã tắt hẳn, chạy dòng sau trên máy chính để VM tới được máy chủ qua `10.0.2.2`. Thay tên nếu bạn đặt tên VM khác.

   ```powershell
   & "$env:ProgramFiles\Oracle\VirtualBox\VBoxManage.exe" modifyvm 'KidSafe-Child01' --nat-localhostreachable1 on
   ```

2. Trên **máy chính**, dùng cửa sổ PowerShell đã chọn Python ở bước 2 để bật máy chủ. Nếu KidSafe đã chạy với cùng cấu hình này, dùng lại máy chủ đang chạy.

   ```powershell
   .\Start-KidSafe.ps1 -Python $kidSafePython -RuntimeDirectory '.runtime\vm' -CertificateHosts '10.0.2.2' -Bind '127.0.0.1' -Port 8446
   ```

3. Khi thấy **Uvicorn running**, mở PowerShell thứ hai tại cùng thư mục. Lần đầu, nhập CA của lab vào kho chứng chỉ của tài khoản đang dùng trình duyệt. Sau đó mở trang tải.

   ```powershell
   Import-Certificate -FilePath '.runtime\vm\tls\ca.crt' -CertStoreLocation 'Cert:\CurrentUser\Root'
   Start-Process 'https://localhost:8446/download'
   ```

## 4. Đăng nhập phụ huynh và lấy bộ cài

1. Trên **trang tải** đã mở ở bước 3, tải bộ cài Windows x64 rồi bấm **Đăng nhập** trên thanh menu. Bạn có thể chọn **Tạo tài khoản phụ huynh** để dùng tài khoản riêng, hoặc dùng **`parent@kidsafe.local`** để vào tài khoản demo. Mật khẩu demo được tạo riêng khi bật máy chủ lần đầu. Trong PowerShell ở thư mục dự án, chạy **một dòng** tương ứng với LAN hoặc VM.

   ```powershell
   # A. Hai máy trong LAN
   (Get-Content -Raw '.runtime\lan\lab.json' | ConvertFrom-Json).demo_password
   # B. Một máy với Windows VM
   (Get-Content -Raw '.runtime\vm\lab.json' | ConvertFrom-Json).demo_password
   ```

2. Bấm **Thêm hồ sơ**, nhập tên con. Trong **Thời gian & lịch**, chọn giờ được phép sử dụng và hạn mức phù hợp rồi lưu. Mở **Thiết bị & ghép đôi** của đúng hồ sơ và chọn **Tải tệp kết nối**.
3. Chuyển **KidSafe-Setup-x64.exe** và **KidSafe-ket-noi.kidsafe** sang máy của con. Với hai máy thật, có thể dùng USB. Với VirtualBox đã cài Guest Additions, đặt hai tệp trong một thư mục riêng trên máy chính, chia sẻ thư mục ở chế độ **Read-only** với tên `KidSafeTransfer`, rồi mở `\\VBOXSVR\KidSafeTransfer` trong VM và chép hai tệp về Downloads. Giữ thư mục `.runtime` trên máy quản lý vì chứa mật khẩu và khóa riêng.

## 5. Cài và ghép đôi ứng dụng của con

1. Trên **máy Windows của con** (hoặc **bên trong VM**), đăng nhập bằng tài khoản quản trị. Vào **Settings → Accounts → Other users**. Chuẩn bị một tài khoản cục bộ loại **Standard user** cho con. Nếu vừa tạo, đăng nhập tài khoản đó một lần, đăng xuất rồi quay lại tài khoản quản trị.
2. Chạy **KidSafe-Setup-x64.exe**, chấp thuận quyền quản trị và chọn **KidSafe-ket-noi.kidsafe**. Chọn đúng tài khoản Windows của con và đúng card mạng đang dùng, thường là Wi-Fi/Ethernet trên máy thật hoặc Ethernet trong VM.
3. Trên **web phụ huynh**, vào **Thiết bị & ghép đôi** của hồ sơ con, xác nhận đồng ý và tạo mã. Nhập **mã 8 ký tự** vào cửa sổ cài trên máy của con trong **10 phút**, rồi bấm **Cài và ghép đôi**.
4. Khi cài xong, đăng xuất quản trị và đăng nhập bằng tài khoản Windows của con. Bấm biểu tượng **KidSafe** ở khay hệ thống để mở **Hôm nay của em**. Con có thể nhập số phút muốn xin thêm và viết lời nhắn cho ba mẹ. Phụ huynh mở **Yêu cầu từ con** trên web, chọn lý do nếu muốn rồi bấm **Đồng ý** hoặc **Không đồng ý**. Máy con báo khi nhận phản hồi. Con có thể mở **Lịch sử xin giờ** để xem lại. [Cách dùng ứng dụng của con](docs/CHILD_APP.md)

## 6. Dừng, mở lại và gỡ cài đặt

- **Dừng máy chủ:** nhấn **Ctrl+C** trong cửa sổ PowerShell đang chạy server. Máy của con tiếp tục áp dụng lịch và phần giờ đã đồng bộ khi mất kết nối. Nếu dùng VM và đã dùng xong, tắt Windows bên trong VM bằng **Start → Power → Shut down**.
- **Mở lại.** Chạy lại lệnh tương ứng với hồ sơ web, LAN hoặc VM đã dùng. Mở trang `/download`, rồi bấm **Đăng nhập**. Trên máy của con, đăng nhập tài khoản Windows đã ghép.
- **Gỡ ứng dụng của con.** Khi thiết bị còn kết nối, vào **Thiết bị & ghép đôi**, chọn **Thu hồi** và chờ trạng thái máy xác nhận xóa dữ liệu. Sau đó đăng nhập quản trị trên máy của con, mở **Settings → Apps → Installed apps → KidSafe → Uninstall**. Bộ gỡ khôi phục cấu hình DNS của máy con. Nếu kết thúc hẳn cấu hình LAN, có thể gỡ quy tắc mạng bằng `Remove-NetFirewallRule -Name 'KidSafe-LAN-8444'` trong PowerShell quản trị trên máy chủ. [Hướng dẫn cài và gỡ trên Windows](docs/WINDOWS_SETUP.md)

## Khi gặp lỗi trong lúc cài

| Hiện tượng | Cách xử lý |
| --- | --- |
| PowerShell báo script bị chặn | Với ZIP của dự án, chọn **Properties → Unblock** nếu có rồi giải nén lại. Trong PowerShell đang dùng, chạy `Set-ExecutionPolicy -Scope Process RemoteSigned` và chạy lại launcher. |
| Trình duyệt cảnh báo chứng chỉ | Mở đúng URL mà launcher in ra và nhập CA từ đúng thư mục `.runtime\lan` hoặc `.runtime\vm` cho tài khoản Windows đang dùng trình duyệt. |
| Bộ cài báo không kết nối được máy chủ | Giữ máy chủ đang chạy. Với LAN, kiểm IPv4, mạng Private và quy tắc cổng 8444. Với VM, kiểm NAT và đường về `10.0.2.2:8446`. Tải lại tệp kết nối từ dashboard của đúng máy chủ. |
| Trang tải báo thiếu bộ cài Windows | Đặt `KidSafe-Setup-x64.exe` của bản phát hành vào thư mục `releases` trên máy chủ rồi tải lại trang. Nếu cần tự dựng bộ cài từ mã nguồn, xem [hướng dẫn đóng gói Windows](docs/WINDOWS_SETUP.md#tạo-lại-bộ-cài). |

## Dùng bảng điều khiển

| Mục | Bạn có thể làm gì |
| --- | --- |
| **Thời gian & lịch** | Đặt hạn mức ngày thường, cuối tuần và quỹ giải trí. Chọn nhiều ngày và một khoảng giờ, hoặc sửa từng ô 30 phút. Bấm **Lưu lịch sử dụng** để gửi lịch lên máy chủ. |
| **Ứng dụng** và **Lọc website** | Cấu hình nhóm ứng dụng, danh sách cho phép/chặn, danh mục website, tên miền riêng và SafeSearch. Bộ lọc nội dung không phù hợp và mua sắm cần agent tương thích với máy chủ. |
| **Yêu cầu từ con** | Duyệt hoặc từ chối lời xin thêm giờ. Xem máy đã xác nhận hay còn chờ. |
| **Thiết bị & ghép đôi** và **Điều khiển nhanh** | Tạo mã ghép, chia giờ cho từng máy, thu hồi thiết bị, khóa, mở khóa tạm thời hoặc cộng giờ. |
| **Báo cáo** | Xem thời lượng, ứng dụng và tên miền đã đồng bộ, tải CSV tuần. |
| **Cài đặt tài khoản → Minh bạch & dữ liệu** | Xem thay đổi, xóa hồ sơ và theo dõi các máy còn chờ xác nhận xóa. |

## Mã nguồn và bản phát hành

- Máy chủ và web chạy cùng nhau bằng FastAPI, SQLite và HTTPS. [Máy chủ](server/README.md) · [Giao diện web](dashboard/README.md)
- Bộ cài Windows x64 và tệp SHA-256 nằm trong `releases/`. Giữ dữ liệu chạy, tệp kết nối và khóa trong thư mục riêng của máy bạn. [Ứng dụng Windows](agent/README.md)
- GitHub Pages phục vụ trang tải tĩnh. Đăng nhập, cấu hình và ghép đôi dùng máy chủ KidSafe đang chạy. [Hướng dẫn GitHub Pages](docs/GITHUB_PAGES_DEPLOY.md)
