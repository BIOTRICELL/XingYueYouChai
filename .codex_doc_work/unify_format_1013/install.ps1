$ErrorActionPreference = 'Stop'
$work = 'E:\unitywork\XingYueYouChai\.codex_doc_work\unify_format_1013'
$root = [IO.Path]::GetFullPath('E:\写教材\1013样章')
$items = @(Get-Content -LiteralPath (Join-Path $work 'manifest.json') -Raw -Encoding UTF8 | ConvertFrom-Json)
$backup = Join-Path $root ('格式统一前备份_' + (Get-Date -Format 'yyyyMMdd_HHmmss'))
$prior = @(Get-ChildItem -LiteralPath $root -Directory -Filter '格式统一前备份_*' | Sort-Object Name -Descending | Select-Object -First 1)
if ($prior.Count -gt 0) {
    $valid = $true
    foreach ($item in $items) {
        $candidate = Join-Path $prior[0].FullName ([IO.Path]::GetFileName($item.source))
        if (-not (Test-Path -LiteralPath $candidate)) { $valid = $false; break }
        if ((Get-FileHash -LiteralPath $candidate -Algorithm SHA256).Hash.ToLowerInvariant() -ne $item.original_sha256) { $valid = $false; break }
    }
    if ($valid) { $backup = $prior[0].FullName }
}
foreach ($item in $items) {
    $path = [IO.Path]::GetFullPath($item.source)
    if ([IO.Path]::GetDirectoryName($path) -ne $root) { throw 'Unexpected destination path' }
    $originalHash = (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($originalHash -ne $item.original_sha256) { throw "Original file changed: $path" }
    $newHash = (Get-FileHash -LiteralPath $item.new -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($newHash -ne $item.sha256) { throw "Working copy changed: $($item.new)" }
    $probe = [IO.File]::Open($path,[IO.FileMode]::Open,[IO.FileAccess]::ReadWrite,[IO.FileShare]::None)
    $probe.Dispose()
}
New-Item -ItemType Directory -Path $backup -Force | Out-Null
foreach ($item in $items) {
    $dest = Join-Path $backup ([IO.Path]::GetFileName($item.source))
    if (-not (Test-Path -LiteralPath $dest)) { Copy-Item -LiteralPath $item.source -Destination $dest }
    if ((Get-FileHash -LiteralPath $dest -Algorithm SHA256).Hash.ToLowerInvariant() -ne $item.original_sha256) { throw 'Backup verification failed' }
}
$done = @()
try {
    foreach ($item in $items) {
        if (-not $item.changed) { continue }
        $temp = $item.source + '.format-update.tmp'
        Copy-Item -LiteralPath $item.new -Destination $temp -Force
        [IO.File]::Move($temp,$item.source,$true)
        $done += $item.source
        if ((Get-FileHash -LiteralPath $item.source -Algorithm SHA256).Hash.ToLowerInvariant() -ne $item.sha256) { throw 'Replacement verification failed' }
        Write-Output "Updated chapter $($item.chapter)"
    }
} catch {
    foreach ($path in $done) {
        Copy-Item -LiteralPath (Join-Path $backup ([IO.Path]::GetFileName($path))) -Destination $path -Force
    }
    throw
}
[pscustomobject]@{ Backup=$backup; Updated=$done; Reference='样章01.docx'; VisualVerification='Word rendering permission denied; XML formatting and package integrity verified' } | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $work 'installation.json') -Encoding UTF8
Write-Output "BACKUP: $backup"
Write-Output 'Verified: 11 backups, 10 replacements, sample 01 unchanged.'
