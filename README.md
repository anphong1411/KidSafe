# Chạy KidSafe trên một máy tính

Bạn dùng Windows trên **máy chính** để mở web phụ huynh. Cửa sổ **máy ảo Windows** đóng vai máy của con. Bộ cài ứng dụng của con chỉ chạy bên trong máy ảo.

## 1. Bật máy chủ trên máy chính

Mở thư mục chứa `Start-KidSafe.ps1` trong File Explorer (trên máy này là `M:\KidSafe`). Bấm vào thanh địa chỉ, gõ `powershell` rồi nhấn Enter. Trong cửa sổ vừa mở, chạy:

```powershell
.\Start-KidSafe.ps1 -RuntimeDirectory '.runtime\vm' -CertificateHosts '10.0.2.2' -Bind '127.0.0.1' -Port 8446
```

Giữ cửa sổ này mở. Khi thấy dòng **Uvicorn running**, chuyển sang bước 2. Nếu đã có cửa sổ KidSafe đang chạy trên cổng 8446 với cùng cấu hình, dùng luôn cửa sổ đó.

Trên máy mới, cần Python 3.11 trở lên bản Windows x64 và Internet cho lần chạy đầu. Nếu PowerShell báo chặn script, sau khi xác nhận đúng mã nguồn KidSafe, chạy `Set-ExecutionPolicy -Scope Process RemoteSigned` trong cửa sổ đó rồi chạy lại lệnh trên.

## 2. Mở web phụ huynh trên máy chính

Mở thêm **một cửa sổ PowerShell** tại cùng thư mục. Lần đầu, chạy lệnh dưới để trình duyệt tin chứng chỉ do KidSafe vừa tạo trên máy của bạn. Nếu Windows hỏi xác nhận, chọn **Yes**.

```powershell
Import-Certificate -FilePath '.runtime\vm\tls\ca.crt' -CertStoreLocation 'Cert:\CurrentUser\Root'
```

1. Mở **[trang tải KidSafe](https://localhost:8446/download)**. Lần cài đầu, tải bộ cài Windows x64 và giữ tệp để chuyển vào máy ảo.
2. Bấm **Đăng nhập** trên thanh menu. Tài khoản demo là **`parent@kidsafe.local`**. Để xem mật khẩu của riêng máy này, chạy dòng sau trong cửa sổ PowerShell thứ hai:

   ```powershell
   (Get-Content -Raw '.runtime\vm\lab.json' | ConvertFrom-Json).demo_password
   ```

3. Sau khi đăng nhập, chọn **Thêm hồ sơ** để tạo hồ sơ con. Mở hồ sơ đó, vào **Thiết bị & ghép đôi → Tải tệp kết nối**. Bạn sẽ có hai tệp cho bước 3: `KidSafe-Setup-x64.exe` và `KidSafe-ket-noi.kidsafe`.

## 3. Cài ứng dụng của con trong máy ảo — chỉ làm lần đầu

1. Trên máy chính, mở **VirtualBox**. Chọn máy ảo có sẵn **KidSafe-Child01**. Nếu đang chuẩn bị từ đầu trên một máy khác, làm theo [phần B của hướng dẫn tạo máy ảo](docs/ONE_PC_SETUP.md#b-tải-và-tạo-windows-máy-ảo).
2. Đặt **hai tệp vừa tải** vào một thư mục riêng trên máy chính. Trong VirtualBox, chọn **Settings → Shared Folders** của VM, thêm thư mục đó với tên `KidSafeTransfer` và bật **Read-only**. Giữ thư mục `.runtime` trên máy chính vì có mật khẩu và khóa riêng.
3. Bấm **Start** để mở VM. Đăng nhập Windows bên trong VM bằng tài khoản quản trị. Nếu chưa có tài khoản con, vào **Settings → Accounts → Other users**, tạo tài khoản Windows cục bộ và chọn loại **Standard user**.
4. Trong File Explorer **bên trong VM**, mở `\\VBOXSVR\KidSafeTransfer` rồi chép hai tệp vào Downloads của VM. Thư mục chia sẻ cần VirtualBox Guest Additions. Nếu chưa cài, chọn **Devices → Insert Guest Additions CD image**, mở đĩa trong VM, chạy `VBoxWindowsAdditions.exe` rồi khởi động lại VM.
5. Trong VM, chạy **KidSafe-Setup-x64.exe** và chấp thuận quyền quản trị. Chọn tệp `KidSafe-ket-noi.kidsafe`, tài khoản Windows thường của con và card **Ethernet** đang dùng trong VM. Tệp kết nối của cấu hình này đưa VM về máy chủ tại `https://10.0.2.2:8446`.
6. Trở lại **web phụ huynh trên máy chính**, mở **Thiết bị & ghép đôi** của đúng hồ sơ, xác nhận đồng ý và tạo mã. Nhập mã **8 ký tự** vào cửa sổ cài trong VM trong vòng **10 phút**, rồi bấm **Cài và ghép đôi**.
7. Khi cài xong, đăng xuất quản trị **trong VM** và đăng nhập bằng tài khoản Windows của con. Bấm biểu tượng KidSafe ở khay hệ thống, cạnh đồng hồ, để mở **Hôm nay của em**. Từ đây phụ huynh dùng web, còn con dùng cửa sổ KidSafe trong VM.

## 4. Dừng và mở lại

**Khi dùng xong**, chọn **Start → Power → Shut down** bên trong VM. Sau đó nhấn **Ctrl+C** ở cửa sổ PowerShell đang chạy máy chủ.

**Lần sau**, chạy lại lệnh ở bước 1, mở [trang tải](https://localhost:8446/download) rồi bấm **Đăng nhập** trên menu. Bật **KidSafe-Child01** và đăng nhập Windows bằng tài khoản con. Dùng lại thư mục `.runtime\vm` và máy ảo đã ghép để giữ tài khoản, hồ sơ và thiết bị.
