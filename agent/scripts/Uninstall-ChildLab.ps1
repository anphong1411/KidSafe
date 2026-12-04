[CmdletBinding()]
param([string]$InstallDirectory="$env:ProgramFiles\KidSafe", [switch]$ChildLab, [switch]$BundledRuntime)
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
