[CmdletBinding()]
param([string]$InstallDirectory="$env:ProgramFiles\KidSafe", [switch]$ChildLab, [switch]$BundledRuntime, [switch]$SkipParentAuth)
$ErrorActionPreference = 'Stop'
if (-not $ChildLab) { throw 'Explicit -ChildLab required on the authorized child machine.' }
$installRoot = [IO.Path]::GetFullPath($InstallDirectory)
$programFilesRoot = [IO.Path]::GetFullPath($env:ProgramFiles).TrimEnd('\') + '\'
if (-not $installRoot.StartsWith($programFilesRoot, [StringComparison]::OrdinalIgnoreCase)) { throw 'Unexpected installation target.' }
$configPath = Join-Path $env:ProgramData 'KidSafe\service\config.json'
$dnsSnapshot = Join-Path $env:ProgramData 'KidSafe\service\dns-before.json'
$browserSnapshot = Join-Path $env:ProgramData 'KidSafe\service\browser-policy-before.json'
$uninstallLog = Join-Path $env:TEMP 'KidSafe-uninstall.log'

try {
    $config = $null
    if (Test-Path -LiteralPath $configPath -PathType Leaf) {
        $config = Get-Content -LiteralPath $configPath -Raw -Encoding UTF8 | ConvertFrom-Json
        if ($config.tray_script -and ([IO.Path]::GetFullPath($config.tray_script) -ne (Join-Path $installRoot 'agent\tray.py'))) {
            throw 'Configured installation does not match requested directory.'
        }
    }

    if (-not $SkipParentAuth -and $config -and $config.device_id -and $config.server_url) {
        $authPython = if ($BundledRuntime) { Join-Path $installRoot 'runtime\python.exe' } else { Join-Path $installRoot '.venv\Scripts\python.exe' }
        if (-not (Test-Path -LiteralPath $authPython -PathType Leaf)) {
            throw 'Missing runtime to verify parent password before uninstall.'
        }
        Add-Type -AssemblyName System.Windows.Forms,System.Drawing
        [Windows.Forms.Application]::EnableVisualStyles()
        $needTotp = $false
        $errorText = ''
        $authorized = $false
        for ($attempt = 0; $attempt -lt 5 -and -not $authorized; $attempt++) {
            $form = [Windows.Forms.Form]::new()
            $form.Text = 'KidSafe · Xác nhận gỡ cài đặt'
            $form.Font = [Drawing.Font]::new('Segoe UI', 10)
            $form.ClientSize = [Drawing.Size]::new(420, $(if ($needTotp) { 265 } else { 205 }))
            $form.StartPosition = 'CenterScreen'
            $form.FormBorderStyle = 'FixedDialog'
            $form.MaximizeBox = $false
            $form.MinimizeBox = $false
            $form.Add_Shown({ $form.TopMost = $true; $form.Activate(); $form.TopMost = $false })

            $lbl = [Windows.Forms.Label]::new()
            $lbl.Text = 'Nhập mật khẩu tài khoản phụ huynh KidSafe để gỡ cài đặt trên máy này.'
            $lbl.SetBounds(20, 16, 380, 40)
            $form.Controls.Add($lbl)

            $errLbl = [Windows.Forms.Label]::new()
            $errLbl.Text = $errorText
            $errLbl.ForeColor = [Drawing.Color]::FromArgb(176, 42, 42)
            $errLbl.SetBounds(20, 56, 380, 22)
            $form.Controls.Add($errLbl)

            $pwBox = [Windows.Forms.TextBox]::new()
            $pwBox.UseSystemPasswordChar = $true
            $pwBox.SetBounds(20, 82, 380, 30)
            $form.Controls.Add($pwBox)

            $totpBox = $null
            if ($needTotp) {
                $tLbl = [Windows.Forms.Label]::new()
                $tLbl.Text = 'Mã xác thực 2 bước (6 chữ số):'
                $tLbl.SetBounds(20, 120, 380, 22)
                $form.Controls.Add($tLbl)
                $totpBox = [Windows.Forms.TextBox]::new()
                $totpBox.MaxLength = 6
                $totpBox.SetBounds(20, 144, 180, 30)
                $form.Controls.Add($totpBox)
            }

            $btnY = if ($needTotp) { 212 } else { 152 }
            $okBtn = [Windows.Forms.Button]::new()
            $okBtn.Text = 'Xác nhận gỡ'
            $okBtn.DialogResult = 'OK'
            $okBtn.SetBounds(196, $btnY, 112, 32)
            $cancelBtn = [Windows.Forms.Button]::new()
            $cancelBtn.Text = 'Hủy'
            $cancelBtn.DialogResult = 'Cancel'
            $cancelBtn.SetBounds(316, $btnY, 84, 32)
            $form.Controls.AddRange(@($okBtn, $cancelBtn))
            $form.AcceptButton = $okBtn
            $form.CancelButton = $cancelBtn

            try {
                if ($form.ShowDialog() -ne 'OK' -or -not $pwBox.Text) { break }
                $payload = @{ password = $pwBox.Text }
                if ($totpBox -and $totpBox.Text) { $payload.totp_code = $totpBox.Text.Trim() }
                $jsonPayload = $payload | ConvertTo-Json -Compress
            } finally {
                $form.Dispose()
            }

            Push-Location -LiteralPath $installRoot
            try {
                $jsonPayload | & $authPython -I -m agent.uninstall_auth --config $configPath --password-stdin
                $code = $LASTEXITCODE
            } finally {
                Pop-Location
            }
            if ($code -eq 0) {
                $authorized = $true
            } elseif ($code -eq 2) {
                $needTotp = $true
                $errorText = 'Tài khoản có bật 2FA. Nhập thêm mã 6 chữ số.'
            } elseif ($code -eq 3) {
                $errorText = 'Tài khoản đang tạm khóa 15 phút do nhập sai nhiều lần.'
            } else {
                $errorText = 'Mật khẩu hoặc mã xác thực chưa đúng.'
            }
        }
        if (-not $authorized) {
            throw 'Parent password verification failed or was cancelled.'
        }
    }

    foreach ($task in @('KidSafe visible tray', 'KidSafe service at child logon')) {
        if (Get-ScheduledTask -TaskName $task -ErrorAction SilentlyContinue) {
            Stop-ScheduledTask -TaskName $task -ErrorAction SilentlyContinue
            Unregister-ScheduledTask -TaskName $task -Confirm:$false
        }
    }

    $service = Get-Service KidSafe -ErrorAction SilentlyContinue
    if ($service) {
        if ($BundledRuntime) {
            Set-Service KidSafe -StartupType Disabled -ErrorAction SilentlyContinue
            if ($service.Status -ne 'Stopped') { Stop-Service KidSafe -Force -ErrorAction SilentlyContinue }
            $service.Refresh()
            if ($service.Status -ne 'Stopped') {
                $service.WaitForStatus('Stopped', [TimeSpan]::FromSeconds(40))
            }
        } else {
            Stop-Service KidSafe -Force -ErrorAction SilentlyContinue
        }
    }

    $runtimePrefix = ($installRoot.TrimEnd('\') + '\')
    Get-CimInstance Win32_Process -ErrorAction SilentlyContinue | Where-Object {
        ($_.ExecutablePath -and $_.ExecutablePath.StartsWith($runtimePrefix, [StringComparison]::OrdinalIgnoreCase)) -or
        ($_.CommandLine -and $_.CommandLine.IndexOf($installRoot, [StringComparison]::OrdinalIgnoreCase) -ge 0 -and $_.Name -match '^python')
    } | ForEach-Object {
        Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue
    }

    $dnsSnapPath = if ($config -and $config.dns_snapshot) { [string]$config.dns_snapshot } else { $dnsSnapshot }
    if (Test-Path -LiteralPath $dnsSnapPath -PathType Leaf) {
        $indicesArg = if ($config -and @($config.dns_interfaces).Count -gt 0) { (@($config.dns_interfaces) -join ',') } else { '1' }
        & (Join-Path $installRoot 'agent\scripts\Manage-LabDns.ps1') -Action Restore -Snapshot $dnsSnapPath -InterfaceIndices $indicesArg
    }

    $browserSnapPath = if ($config -and $config.browser_policy_snapshot) { [string]$config.browser_policy_snapshot } else { $browserSnapshot }
    if (($config -and $config.manage_browser_doh) -or (Test-Path -LiteralPath $browserSnapPath -PathType Leaf)) {
        & (Join-Path $installRoot 'agent\scripts\Manage-LabBrowserPolicy.ps1') -Action Restore -Snapshot $browserSnapPath -ChildLab
    }

    if ($BundledRuntime) {
        if ($service) {
            & sc.exe delete KidSafe | Out-Null
            if ($LASTEXITCODE -and $LASTEXITCODE -ne 1072 -and (Get-Service KidSafe -ErrorAction SilentlyContinue)) {
                throw "Service removal failed ($LASTEXITCODE)."
            }
        }
        & (Join-Path $PSScriptRoot 'Remove-BundledData.ps1')
        Get-ChildItem -LiteralPath $installRoot -Directory -Recurse -Filter '__pycache__' -ErrorAction SilentlyContinue |
            Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
        return
    }

    $agentPython = Join-Path $installRoot '.venv\Scripts\python.exe'
    Push-Location -LiteralPath $installRoot
    try { & $agentPython -m agent.service remove; if ($LASTEXITCODE) { throw 'Service removal failed.' } } finally { Pop-Location }
    # Keep source/environment and protected service metadata for explicit review/recovery.
    # No recursive delete is performed by this uninstaller.
    Write-Host 'Service/tasks removed and original DNS restored. Protected installation and ProgramData are retained for review. Remove the device in the parent dashboard to revoke server tokens and request cache deletion before uninstalling when possible.'
} catch {
    "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') Uninstall error: $($_.Exception.Message)" | Out-File -FilePath $uninstallLog -Encoding utf8 -Append
    throw
}
