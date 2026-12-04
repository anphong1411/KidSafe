# Remove only the known files after the service stops and DNS is restored.
$dataRoot = Join-Path $env:ProgramData 'KidSafe'
if (-not (Test-Path -LiteralPath $dataRoot)) { return }
foreach ($snap in @('service\dns-before.json', 'service\browser-policy-before.json')) {
    if (Test-Path -LiteralPath (Join-Path $dataRoot $snap)) {
        throw "Unrestored snapshot remains: $snap"
    }
}
foreach ($name in @(
        'service\ca.crt', 'service\config.json', 'service\config.new', 'service\config.backup',
        'service\setup-ready', 'service\service.log', 'service\cache.db', 'service\cache.db-wal',
        'service\cache.db-shm', 'service\cache.db-journal', 'service\dns-before.json.new',
        'service\browser-policy-before.json.new', 'tray\config.json')) {
    $item = Get-Item -LiteralPath (Join-Path $dataRoot $name) -Force -ErrorAction SilentlyContinue
    if ($item) { $item.Delete() }
}
foreach ($sub in @('service', 'tray')) {
    $subPath = Join-Path $dataRoot $sub
    if (Test-Path -LiteralPath $subPath) {
        Get-ChildItem -LiteralPath $subPath -Force -ErrorAction SilentlyContinue | Remove-Item -Recurse -Force -ErrorAction Stop
    }
}
foreach ($dirName in @('service', 'tray', '')) {
    $dir = Get-Item -LiteralPath (Join-Path $dataRoot $dirName) -Force -ErrorAction SilentlyContinue
    if ($dir) { $dir.Delete() }
}
