[CmdletBinding()]
param(
    [Parameter(Mandatory)][ValidateSet('Apply', 'Restore')][string]$Action,
    [Parameter(Mandatory)][string]$Snapshot,
    [Parameter(Mandatory)][string]$InterfaceIndices,
    [switch]$SkipIPv6,
    [switch]$LockFirewallPort53,
    [string]$ServiceProgram = ''
)
$ErrorActionPreference = 'Stop'
$snapshotPath = [IO.Path]::GetFullPath($Snapshot)
$indices = @($InterfaceIndices.Split(',') | ForEach-Object { [int]$_ })
if ($indices.Count -eq 0 -or @($indices | Where-Object { $_ -le 0 }).Count) { throw 'Explicit positive child-lab adapter indices required.' }

if ($Action -eq 'Apply') {
    if (Test-Path -LiteralPath $snapshotPath) { throw 'Unrestored DNS snapshot exists; restore it first.' }
    $adapters = @($indices | ForEach-Object { Get-NetAdapter -InterfaceIndex $_ -ErrorAction Stop })
    $entries = @()
    foreach ($adapter in $adapters) {
        $adapterGuid = [guid]$adapter.InterfaceGuid
        $v6Binding = try { Get-NetAdapterBinding -Name $adapter.Name -ComponentID 'ms_tcpip6' -ErrorAction SilentlyContinue } catch { $null }
        $families = if ($v6Binding -and -not $v6Binding.Enabled) { @('IPv4') } else { @('IPv4', 'IPv6') }
        foreach ($family in $families) {
            $setting = Get-DnsClientServerAddress -InterfaceIndex $adapter.ifIndex -AddressFamily $family -ErrorAction SilentlyContinue
            if (-not $setting) { continue }
            $registryFamily = if ($family -eq 'IPv4') { 'Tcpip' } else { 'Tcpip6' }
            $registryPath = "Registry::HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Services\$registryFamily\Parameters\Interfaces\$($adapterGuid.ToString('B'))"
            $nameServer = (Get-ItemProperty -LiteralPath $registryPath -Name NameServer -ErrorAction SilentlyContinue).NameServer
            $entries += [pscustomobject]@{ InterfaceGuid=$adapter.InterfaceGuid.ToString(); InterfaceIndex=$adapter.ifIndex; AddressFamily=$family; Static=(-not [string]::IsNullOrWhiteSpace($nameServer)); Servers=@($setting.ServerAddresses) }
        }
    }
    # Persist before the first mutation so kill/restart can restore safely.
    [IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($snapshotPath)) | Out-Null
    $temporaryPath = $snapshotPath + '.new'
    [IO.File]::WriteAllText($temporaryPath, (@{Version=1; Adapters=$entries; LockPort53=$LockFirewallPort53.IsPresent} | ConvertTo-Json -Depth 6), [Text.UTF8Encoding]::new($false))
    Move-Item -LiteralPath $temporaryPath -Destination $snapshotPath
    try {
        foreach ($entry in $entries) {
            $setting = Get-DnsClientServerAddress -InterfaceIndex $entry.InterfaceIndex -AddressFamily $entry.AddressFamily
            $loopback = if ($entry.AddressFamily -eq 'IPv4') { '127.0.0.1' } else { '::1' }
            $setting | Set-DnsClientServerAddress -ServerAddresses @($loopback) -ErrorAction Stop
        }
        if ($LockFirewallPort53) {
            foreach ($proto in @('UDP', 'TCP')) {
                $ruleName = "KidSafe Block Outbound DNS $proto"
                Get-NetFirewallRule -DisplayName $ruleName -ErrorAction SilentlyContinue | Remove-FirewallRule -ErrorAction SilentlyContinue
                New-NetFirewallRule -DisplayName $ruleName -Direction Outbound -Action Block -Protocol $proto -RemotePort 53 -RemoteAddress Any -ErrorAction Stop | Out-Null
            }
            if ($ServiceProgram) {
                foreach ($proto in @('UDP', 'TCP')) {
                    $allowName = "KidSafe Allow Service DNS $proto"
                    Get-NetFirewallRule -DisplayName $allowName -ErrorAction SilentlyContinue | Remove-FirewallRule -ErrorAction SilentlyContinue
                    New-NetFirewallRule -DisplayName $allowName -Direction Outbound -Action Allow -Protocol $proto -RemotePort 53 -Program $ServiceProgram -ErrorAction Stop | Out-Null
                }
            }
        }
        Clear-DnsClientCache
    } catch {
        & $PSCommandPath -Action Restore -Snapshot $snapshotPath -InterfaceIndices $InterfaceIndices
        throw
    }
} elseif (Test-Path -LiteralPath $snapshotPath) {
    $saved = Get-Content -LiteralPath $snapshotPath -Raw | ConvertFrom-Json
    if ($saved.Version -ne 1) { throw 'Unrecognized DNS snapshot.' }
    foreach ($entry in $saved.Adapters) {
        # GUID protects against a recycled interface index targeting another adapter.
        $adapter = Get-NetAdapter | Where-Object { [guid]$_.InterfaceGuid -eq [guid]$entry.InterfaceGuid }
        if (-not $adapter) { throw "Adapter missing: $($entry.InterfaceGuid). Snapshot kept for recovery." }
        $setting = Get-DnsClientServerAddress -InterfaceIndex $adapter.ifIndex -AddressFamily $entry.AddressFamily
        if ($entry.Static -and @($entry.Servers).Count -gt 0) {
            $setting | Set-DnsClientServerAddress -ServerAddresses @($entry.Servers) -ErrorAction Stop
        } else {
            $setting | Set-DnsClientServerAddress -ResetServerAddresses -ErrorAction Stop
        }
    }
    foreach ($ruleName in @('KidSafe Block Outbound DNS UDP', 'KidSafe Block Outbound DNS TCP', 'KidSafe Allow Service DNS UDP', 'KidSafe Allow Service DNS TCP')) {
        Get-NetFirewallRule -DisplayName $ruleName -ErrorAction SilentlyContinue | Remove-NetFirewallRule -ErrorAction SilentlyContinue
    }
    Clear-DnsClientCache
    Remove-Item -LiteralPath $snapshotPath
}
