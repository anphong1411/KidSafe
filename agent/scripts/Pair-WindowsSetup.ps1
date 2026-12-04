# Launched from the installed, administrator-owned Program Files directory.
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms,System.Drawing
[Windows.Forms.Application]::EnableVisualStyles()

$form = [Windows.Forms.Form]::new()
$form.Text = 'KidSafe · Kết nối thiết bị'
$form.Font = [Drawing.Font]::new('Segoe UI', 10)
$form.BackColor = [Drawing.Color]::FromArgb(245, 248, 246)
$form.ClientSize = [Drawing.Size]::new(538, 444)
$form.StartPosition = 'CenterScreen'
$form.FormBorderStyle = 'FixedDialog'
$form.MaximizeBox = $false
$form.Add_Shown({
    $form.TopMost = $true
    $form.Activate()
    $form.TopMost = $false
})

function Add-Label([string]$Text, [int]$Y, [int]$Height = 25) {
    $label = [Windows.Forms.Label]::new()
    $label.Text = $Text
    $label.SetBounds(24, $Y, 490, $Height)
    $form.Controls.Add($label)
}
function Add-Input([Windows.Forms.Control]$Control, [int]$Y, [int]$Width = 490) {
    $Control.SetBounds(24, $Y, $Width, 32)
    $form.Controls.Add($Control)
    return $Control
}

function Get-DesktopDownloads {
    $sessionId = [Diagnostics.Process]::GetCurrentProcess().SessionId
    $shell = Get-CimInstance Win32_Process -Filter "Name='explorer.exe' AND SessionId=$sessionId" -ErrorAction SilentlyContinue |
        Select-Object -First 1
    if ($shell) {
        $owner = Invoke-CimMethod -InputObject $shell -MethodName GetOwnerSid -ErrorAction SilentlyContinue
        if ($owner.Sid) {
            $profile = Get-ItemPropertyValue -LiteralPath "HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\ProfileList\$($owner.Sid)" -Name ProfileImagePath -ErrorAction SilentlyContinue
            if ($profile) {
                $profile = [Environment]::ExpandEnvironmentVariables($profile)
                $folders = "Registry::HKEY_USERS\$($owner.Sid)\Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders"
                $folderKey = Get-Item -LiteralPath $folders -ErrorAction SilentlyContinue
                $downloads = if ($folderKey) {
                    $folderKey.GetValue('{374DE290-123F-4565-9164-39C4925E467B}', $null, 'DoNotExpandEnvironmentNames')
                }
                if ($downloads) {
                    $downloads = $downloads -ireplace '%USERPROFILE%', $profile.Replace('$', '$$')
                    $downloads = [Environment]::ExpandEnvironmentVariables($downloads)
                    if (Test-Path -LiteralPath $downloads -PathType Container) { return $downloads }
                }
                $downloads = Join-Path $profile 'Downloads'
                if (Test-Path -LiteralPath $downloads -PathType Container) { return $downloads }
            }
        }
    }
    return (Join-Path $env:USERPROFILE 'Downloads')
}

$banner = [Windows.Forms.Panel]::new()
$banner.SetBounds(0, 0, 538, 58)
$banner.BackColor = [Drawing.Color]::FromArgb(36, 107, 89)
$brandTitle = [Windows.Forms.Label]::new()
$brandTitle.Text = 'KidSafe'
$brandTitle.Font = [Drawing.Font]::new('Segoe UI', 14, [Drawing.FontStyle]::Bold)
$brandTitle.ForeColor = [Drawing.Color]::White
$brandTitle.SetBounds(24, 6, 490, 26)
$brandSub = [Windows.Forms.Label]::new()
$brandSub.Text = 'Kết nối thiết bị Windows với không gian quản lý của gia đình'
$brandSub.Font = [Drawing.Font]::new('Segoe UI', 9)
$brandSub.ForeColor = [Drawing.Color]::FromArgb(224, 240, 232)
$brandSub.SetBounds(24, 32, 490, 20)
$banner.Controls.AddRange(@($brandTitle, $brandSub))
$form.Controls.Add($banner)

Add-Label 'Chỉ cài trên máy của con. Chuẩn bị tệp kết nối và mã 8 ký tự (hạn 10 phút) từ dashboard KidSafe.' 70 40
Add-Label 'Tệp kết nối KidSafe (có thể dán đường dẫn)' 116
$profileBox = Add-Input ([Windows.Forms.TextBox]::new()) 141 365
$browse = [Windows.Forms.Button]::new()
$browse.Text = 'Chọn tệp…'
$browse.SetBounds(400, 140, 114, 30)
$form.Controls.Add($browse)
$browse.Add_Click({
    $picker = [Windows.Forms.OpenFileDialog]::new()
    try {
        $picker.Filter = 'Tệp kết nối KidSafe (*.kidsafe)|*.kidsafe'
        $picker.InitialDirectory = Get-DesktopDownloads
        $picker.RestoreDirectory = $true
        if ($picker.ShowDialog($form) -eq 'OK') { $profileBox.Text = $picker.FileName }
    } finally { $picker.Dispose() }
})

Add-Label 'Mã ghép đôi (8 ký tự viết liền)' 183
$code = Add-Input ([Windows.Forms.TextBox]::new()) 208 365
$code.MaxLength = 12
$code.CharacterCasing = 'Upper'
$pasteCode = [Windows.Forms.Button]::new()
$pasteCode.Text = 'Dán mã'
$pasteCode.SetBounds(400, 207, 114, 30)
$form.Controls.Add($pasteCode)
$pasteCode.Add_Click({
    $clip = [Windows.Forms.Clipboard]::GetText()
    if ($clip) {
        $cleaned = ($clip -replace '[\s-]+', '').ToUpperInvariant()
        if ($cleaned.Length -gt 8) { $cleaned = $cleaned.Substring(0, 8) }
        $code.Text = $cleaned
    }
})

Add-Label 'Tài khoản Windows thường của con' 249
$users = Add-Input ([Windows.Forms.ComboBox]::new()) 274
$users.DropDownStyle = 'DropDownList'
function Get-AdminSids {
    try {
        return @(Get-LocalGroupMember -SID 'S-1-5-32-544' -ErrorAction Stop | ForEach-Object { $_.SID.Value })
    } catch {
        $groupName = ([Security.Principal.SecurityIdentifier]::new('S-1-5-32-544')).Translate([Security.Principal.NTAccount]).Value.Split('\')[-1]
        return @(([ADSI]"WinNT://$env:COMPUTERNAME/$groupName,group").Invoke('Members') | ForEach-Object {
            $bytes = $_.GetType().InvokeMember('objectSid', 'GetProperty', $null, $_, $null)
            ([Security.Principal.SecurityIdentifier]::new([byte[]]$bytes, 0)).Value
        })
    }
}
function Update-ChildUsers {
    $selected = $users.SelectedItem
    $users.Items.Clear()
    $admins = Get-AdminSids
    foreach ($user in (Get-LocalUser | Where-Object { $_.Enabled -and $_.SID.Value -notin $admins -and $_.SID.Value -notmatch '-50[0-4]$' })) {
        [void]$users.Items.Add($user.Name)
    }
    if ($selected -and $users.Items.Contains($selected)) { $users.SelectedItem = $selected }
    elseif ($users.Items.Count -eq 1) { $users.SelectedIndex = 0 }
}
Update-ChildUsers
$users.Add_DropDown({ Update-ChildUsers })

Add-Label 'Kết nối mạng để áp dụng lọc web' 310
$adapters = Add-Input ([Windows.Forms.ComboBox]::new()) 335
$adapters.DropDownStyle = 'DropDownList'
$adapters.DisplayMember = 'Label'
function Update-Adapters {
    $selectedIndex = if ($adapters.SelectedItem) { $adapters.SelectedItem.ifIndex } else { $null }
    $adapters.Items.Clear()
    foreach ($adapter in (Get-NetAdapter | Where-Object Status -eq 'Up')) {
        $item = [pscustomobject]@{
            Label = "$($adapter.Name) ($($adapter.InterfaceDescription))"
            ifIndex = $adapter.ifIndex
        }
        $pos = $adapters.Items.Add($item)
        if ($null -ne $selectedIndex -and $item.ifIndex -eq $selectedIndex) { $adapters.SelectedIndex = $pos }
    }
    if ($adapters.SelectedIndex -lt 0 -and $adapters.Items.Count -eq 1) { $adapters.SelectedIndex = 0 }
}
Update-Adapters
$adapters.Add_DropDown({ Update-Adapters })

$statusLabel = [Windows.Forms.Label]::new()
$statusLabel.SetBounds(24, 392, 320, 24)
$form.Controls.Add($statusLabel)

$submit = [Windows.Forms.Button]::new()
$submit.Text = 'Cài và ghép đôi'
$submit.SetBounds(354, 387, 160, 34)
$form.Controls.Add($submit)
$form.AcceptButton = $submit
$script:installing = $false
$script:ps = $null
$script:handle = $null
$script:pollTimer = $null
$form.Add_FormClosing({
    param($sender, $e)
    if ($script:installing) { $e.Cancel = $true }
})
$submit.Add_Click({
    if ($script:installing) { return }
    try {
        $cleanCode = ($code.Text -replace '[\s-]+', '').ToUpperInvariant()
        if ($users.Items.Count -eq 0) { throw 'Hãy tạo tài khoản Windows loại Standard user cho con trước khi cài.' }
        if (-not $profileBox.Text -or $cleanCode -notmatch '^[A-Z2-9]{8}$' -or
            $users.SelectedIndex -lt 0 -or $adapters.SelectedIndex -lt 0) {
            throw 'Chọn tệp kết nối, tài khoản con và mạng. Nhập đủ 8 ký tự của mã ghép đôi.'
        }
        $profilePath = $profileBox.Text.Trim().Trim('"')
        $profile = Get-Item -LiteralPath $profilePath -ErrorAction SilentlyContinue
        if (-not $profile -or $profile.PSIsContainer -or $profile.Extension -ne '.kidsafe') {
            throw 'Hãy chọn tệp có đuôi .kidsafe trong Downloads của máy này.'
        }
        if ($profile.Length -gt 16384) { throw 'Tệp kết nối không hợp lệ.' }
        try {
            $connection = Get-Content -Raw -LiteralPath $profile.FullName -Encoding UTF8 | ConvertFrom-Json
        } catch {
            throw 'Không đọc được tệp kết nối. Hãy tải lại tệp .kidsafe từ trang Thiết bị & ghép đôi.'
        }
        if ($connection.format -ne 'kidsafe-pairing-v1' -or $connection.ca_pem -notmatch '^-----BEGIN CERTIFICATE-----' -or
            $connection.certificate_pin -notmatch '^[a-fA-F0-9]{64}$' -or
            $connection.signing_public_key -notmatch '^[A-Za-z0-9+/]{43}=$') {
            throw 'Hãy dùng tệp kết nối tải từ dashboard KidSafe của gia đình.'
        }
        $script:installing = $true
        $form.UseWaitCursor = $true
        $submit.Enabled = $false
        $browse.Enabled = $false
        $statusLabel.Text = 'Đang cài đặt và kết nối máy chủ…'

        $root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
        $script:ps = [PowerShell]::Create()
        [void]$script:ps.AddScript({
            param($scriptPath, $rootDir, $serverUrl, $caPem, $pin, $signingKey, $enrollCode, $childUser, $ifIndex)
            & $scriptPath -ChildLab -BundledRuntime -InstallDirectory $rootDir `
                -Python (Join-Path $rootDir 'runtime\python.exe') -ServerUrl $serverUrl -CaPem $caPem `
                -CertificatePin $pin -SigningPublicKey $signingKey `
                -EnrollmentCode $enrollCode -ChildUser $childUser -InterfaceIndices $ifIndex -DisableBrowserDoh
        })
        foreach ($arg in @(
            (Join-Path $PSScriptRoot 'Install-ChildLab.ps1'),
            $root,
            $connection.server_url,
            $connection.ca_pem,
            $connection.certificate_pin,
            $connection.signing_public_key,
            $cleanCode,
            "$env:COMPUTERNAME\$($users.SelectedItem)",
            [int]$adapters.SelectedItem.ifIndex
        )) {
            [void]$script:ps.AddArgument($arg)
        }
        $script:handle = $script:ps.BeginInvoke()

        $script:pollTimer = [Windows.Forms.Timer]::new()
        $script:pollTimer.Interval = 100
        $script:pollTimer.Add_Tick({
            if (-not $script:handle.IsCompleted) { return }
            $script:pollTimer.Stop()
            $script:pollTimer.Dispose()
            $script:pollTimer = $null
            $errorText = $null
            try {
                [void]$script:ps.EndInvoke($script:handle)
                if ($script:ps.HadErrors -and $script:ps.Streams.Error.Count -gt 0) {
                    $errorText = $script:ps.Streams.Error[0].Exception.Message
                }
            } catch {
                $ex = $_.Exception
                while ($ex.InnerException) { $ex = $ex.InnerException }
                $errorText = $ex.Message
            } finally {
                $script:ps.Dispose()
                $script:ps = $null
                $script:handle = $null
                $script:installing = $false
                $form.UseWaitCursor = $false
                $submit.Enabled = $true
                $browse.Enabled = $true
                $statusLabel.Text = ''
            }
            if ($errorText) {
                [void][Windows.Forms.MessageBox]::Show($form, $errorText, 'KidSafe')
                return
            }
            [void][Windows.Forms.MessageBox]::Show($form, 'Đã kết nối thành công.', 'KidSafe')
            $form.DialogResult = 'OK'
            $form.Close()
        })
        $script:pollTimer.Start()
    } catch {
        $script:installing = $false
        $form.UseWaitCursor = $false
        $submit.Enabled = $true
        $browse.Enabled = $true
        $statusLabel.Text = ''
        [void][Windows.Forms.MessageBox]::Show($form, $_.Exception.Message, 'KidSafe')
    }
})

try { $result = $form.ShowDialog() } finally { $form.Dispose() }
if ($result -ne 'OK') { exit 1 }
