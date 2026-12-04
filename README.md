# KidSafe — Hướng dẫn cài đặt và sử dụng

KidSafe giúp phụ huynh đặt lịch và hạn mức dùng máy, quản lý ứng dụng và website, giao nhiệm vụ thưởng giờ, duyệt yêu cầu xin thêm giờ và xem hoạt động của con. **Máy quản lý** chạy máy chủ KidSafe và bảng điều khiển web. **Máy của con** chạy ứng dụng KidSafe trong khay hệ thống Windows, cạnh đồng hồ.

> **Nguyên tắc minh bạch:** KidSafe không chạy ẩn — biểu tượng khay hệ thống luôn hiển thị trên máy của con để trẻ biết quy tắc đang áp dụng và tự xem thời gian còn lại, nhật ký thay đổi và xin thêm giờ.

| Bạn có thiết bị nào? | Chọn cách kết nối ở bước 3 |
| --- | --- |
| Hai máy Windows cùng Wi-Fi hoặc mạng dây | **LAN (3A)**. Một máy chạy máy chủ, máy còn lại dành cho con. |
| Một máy tính có VirtualBox | **Windows VM (3B)**. Máy chính chạy máy chủ, máy ảo đóng vai máy của con. |

## Tóm tắt các tính năng web

- **Trang tải (`/download`)**: tải bộ cài Windows x64 và xem hướng dẫn 3 bước.
- **Đăng ký / Đăng nhập (`/register`, `/login`)**: tài khoản phụ huynh (mật khẩu từ 10 ký tự, hỗ trợ bật xác thực 2 bước TOTP).
- **Bảng điều khiển phụ huynh (`/app/overview`, `time`, `apps`, `web`, `requests`, `devices`, `quick-control`, `reports`, `privacy`)**:
  - Đặt hạn mức ngày thường / cuối tuần / ngày lễ, lịch tuần 7×48 (bước 30 phút) và bật nhắc nghỉ mắt **20-20-20**.
  - Phân 5 nhóm ứng dụng (đối chiếu tên + SHA-256 tính ngay trên trình duyệt), lọc 7 danh mục website + SafeSearch + **Áp dụng mặc định 6–11 tuổi** + tra cứu 235 tên miền mẫu.
  - Duyệt/từ chối lời xin thêm giờ kèm lý do, giao **Nhiệm vụ & Thưởng giờ**, điều khiển nhanh (Khóa máy ngay, Mở khóa tạm thời, Cộng giờ, Tạm nghỉ 2 giờ).
  - Xem biểu đồ **7 ngày & 4 tuần**, top ứng dụng/tên miền dùng nhiều và bị chặn, xuất **CSV** hoặc **In / Lưu PDF**, và xem **Nhật ký kiểm toán chi tiết** (ai, lúc nào, IP, giá trị cũ/mới).
- **Trang minh bạch cho con (`/child`)**: hiển thị tiêu đề KidSafe, số phút còn lại, nhiệm vụ được giao, lịch sử xin giờ, gợi ý nghỉ mắt 20-20-20 và 10 thay đổi gần nhất.

## 1. Tải KidSafe trên máy quản lý

1. Tải mã nguồn bằng **Code → Download ZIP**, rồi giải nén. Nếu dùng Git, chạy `git clone https://github.com/anphong1411/KidSafe.git`. [Kho mã nguồn KidSafe](https://github.com/anphong1411/KidSafe)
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

### B. Một máy với Windows VM (hoặc chạy thử web cục bộ)

1. Nếu dùng VirtualBox: chọn máy ảo Windows x64 dành cho con (mặc định trong hướng dẫn là **KidSafe-Child01**; xem [phần tạo máy ảo Windows](docs/ONE_PC_SETUP.md#b-tải-và-tạo-windows-máy-ảo)). Dùng **NAT** cho card mạng thứ nhất, bật **Cable Connected** và chạy dòng sau khi VM đã tắt hẳn để VM tới được máy chủ qua `10.0.2.2`:

   ```powershell
   & "$env:ProgramFiles\Oracle\VirtualBox\VBoxManage.exe" modifyvm 'KidSafe-Child01' --nat-localhostreachable1 on
   ```

   *(Nếu chỉ muốn mở web phụ huynh để xem thử trên máy hiện tại, bạn có thể bỏ qua bước VirtualBox này và đi thẳng tới bước 2.)*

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

1. Trên **trang tải** đã mở ở bước 3, tải bộ cài Windows x64 rồi bấm **Đăng nhập** trên thanh menu. Bạn có thể chọn **Tạo tài khoản phụ huynh** để dùng tài khoản riêng, hoặc dùng **`parent@kidsafe.local`** để vào tài khoản demo. Mật khẩu demo được tạo riêng khi bật máy chủ lần đầu. Trong PowerShell ở thư mục dự án, chạy **một dòng** tương ứng với LAN hoặc VM:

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
4. Khi cài xong, đăng xuất quản trị và đăng nhập bằng tài khoản Windows của con. Bấm biểu tượng **KidSafe** ở khay hệ thống để mở **KidSafe · Hôm nay của em**. Con có thể nhập số phút muốn xin thêm và viết lời nhắn cho ba mẹ. Phụ huynh mở **Yêu cầu từ con** trên web, chọn lý do nếu muốn rồi bấm **Đồng ý** hoặc **Không đồng ý**. Máy con báo khi nhận phản hồi. Con có thể mở **Lịch sử xin giờ** để xem lại. [Cách dùng ứng dụng của con](docs/CHILD_APP.md)

## 6. Bảo mật tài khoản phụ huynh (2FA & Đổi mật khẩu)

Trong menu tài khoản ở góc dưới thanh bên trái trên web phụ huynh, bấm biểu tượng bánh răng → **Bảo mật tài khoản & 2FA** để:
- **Đổi mật khẩu phụ huynh** (tự động đăng xuất các phiên đăng nhập khác).
- **Bật/tắt xác thực 2 bước (TOTP)** bằng mã QR với Google Authenticator hoặc Microsoft Authenticator.

## 7. Dừng, mở lại và gỡ cài đặt

- **Dừng máy chủ:** nhấn **Ctrl+C** trong cửa sổ PowerShell đang chạy server. Máy của con tiếp tục áp dụng lịch và phần giờ đã đồng bộ khi mất kết nối. Nếu dùng VM và đã dùng xong, tắt Windows bên trong VM bằng **Start → Power → Shut down**.
- **Mở lại:** mở PowerShell tại thư mục KidSafe. Chạy lại khối lệnh 3A (cho 2 máy) hoặc 3B (cho 1 máy) ở bước 3, sau đó mở trang `/download` rồi bấm **Đăng nhập**. Trên máy của con, đăng nhập tài khoản Windows đã ghép.
- **Gỡ ứng dụng của con:** khi thiết bị còn online, thu hồi đúng thiết bị trên web phụ huynh. Sau đó đăng nhập quản trị trên máy của con, mở **Settings → Apps → Installed apps → KidSafe → Uninstall**. Bộ gỡ khôi phục cấu hình DNS của máy con. Nếu kết thúc hẳn cấu hình LAN, có thể gỡ riêng quy tắc mạng đã tạo bằng `Remove-NetFirewallRule -Name 'KidSafe-LAN-8444'` trong PowerShell quản trị trên máy chủ. [Hướng dẫn cài và gỡ trên Windows](docs/WINDOWS_SETUP.md)

## Khi gặp lỗi trong lúc cài

| Hiện tượng | Cách xử lý |
| --- | --- |
| PowerShell báo script bị chặn | Với ZIP của dự án, chọn **Properties → Unblock** nếu có rồi giải nén lại. Trong PowerShell đang dùng, chạy `Set-ExecutionPolicy -Scope Process RemoteSigned` và chạy lại launcher. |
| Trình duyệt cảnh báo chứng chỉ | Mở đúng URL mà launcher in ra và nhập CA từ đúng thư mục `.runtime\lan` hoặc `.runtime\vm` cho tài khoản Windows đang dùng trình duyệt. |
| Bộ cài báo không kết nối được máy chủ | Giữ máy chủ đang chạy. Với LAN, kiểm IPv4, mạng Private và quy tắc cổng 8444. Với VM, kiểm NAT và đường về `10.0.2.2:8446`. Tải lại tệp kết nối từ dashboard của đúng máy chủ. |
| Trang tải báo thiếu bộ cài Windows | Đặt `KidSafe-Setup-x64.exe` của bản phát hành vào thư mục `releases` trên máy chủ rồi tải lại trang. Nếu cần tự dựng bộ cài từ mã nguồn, xem [hướng dẫn đóng gói Windows](docs/WINDOWS_SETUP.md#tạo-lại-bộ-cài). |

## Một số tính năng nổi bật của web app

Ngoài các bước cài đặt ở trên, trang web quản lý của KidSafe giúp phụ huynh đồng hành cùng con dễ dàng hơn qua các tính năng sau:

- **Chia quỹ giờ & nhắc nghỉ mắt 20-20-20**: Ba mẹ có thể đặt riêng thời gian dùng máy cho ngày thường, cuối tuần, ngày lễ và phần giờ **Giải trí mỗi ngày**. Khi con dùng hết giờ giải trí, trò chơi và video sẽ tự khóa, nhưng con vẫn tiếp tục học tập được trong phần giờ còn lại. Lịch trong tuần chia gọn theo từng khung 30 phút để bấm chọn nhanh, kèm tùy chọn **nhắc nghỉ mắt 20-20-20** (cứ 20 phút nhắc con nhìn xa 20 giây) giúp bảo vệ mắt cho trẻ nhỏ.
- **Quản lý ứng dụng theo từng nhóm**: Phân loại phần mềm thành 5 nhóm rõ ràng (**Học tập**, **Trò chơi**, **Xem video & Giải trí**, **Mạng xã hội & Trình duyệt**, và **Chặn hoàn toàn**). Khi thêm ứng dụng, phụ huynh có thể chọn thẳng tệp `.exe` trên máy để KidSafe nhận diện đúng phần mềm đó, tránh trường hợp đổi tên tệp để dùng lén.
- **Bộ lọc website an toàn**: Cho phép bật hoặc tắt riêng từng nhóm trang web như **Mua sắm**, **Mạng xã hội**, **Trò chơi** hay **Nội dung người lớn** (hồ sơ mới tạo sẽ tự động bật lọc nội dung người lớn và tắt chặn mua sắm). Ngoài ra, ba mẹ có thể bật tìm kiếm an toàn (**SafeSearch**), tự thêm các địa chỉ web muốn chặn riêng, bấm **Áp dụng mặc định 6–11 tuổi** để thiết lập nhanh cho trẻ nhỏ, hoặc tìm thử trong 235 trang web mẫu có sẵn.
- **Nhiệm vụ thưởng giờ, xin thêm giờ & điều khiển tức thì**: Con có thể gửi lời nhắn xin thêm giờ ngay trên máy của mình để ba mẹ bấm đồng ý hoặc từ chối kèm lời nhắn giải thích. Phụ huynh cũng có thể giao **Nhiệm vụ & Thưởng giờ** (hoàn thành bài tập hoặc việc nhà để được cộng thêm phút), hoặc dùng bảng **Điều khiển nhanh** để **Khóa máy ngay**, **Mở khóa tạm thời** trong ngày, **Cộng thêm giờ**, hay bật **Tạm nghỉ 2 giờ**.
- **Báo cáo trực quan & minh bạch với con**: Xem biểu đồ thời gian dùng máy trong **7 ngày** và **4 tuần**, biết được những ứng dụng và trang web con vào nhiều nhất hoặc bị chặn nhiều nhất, đồng thời lưu về bảng tính hoặc in thành **PDF**. Mọi thay đổi quy tắc đều được ghi lại rõ ràng để cả phụ huynh và con (qua mục **Xem báo cáo của con**) đều có thể theo dõi minh bạch.
- **Quản lý nhiều máy & bảo vệ tài khoản phụ huynh**: Hỗ trợ ghép nhiều máy tính cho cùng một hồ sơ con, tự chia trước phần giờ dùng khi máy mất mạng, gỡ/thu hồi máy từ xa, đổi mật khẩu và bật **xác thực 2 bước bằng mã QR** trên điện thoại.
