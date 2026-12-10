$ErrorActionPreference = 'Stop'
$workDir = 'E:\unitywork\XingYueYouChai\.codex_doc_work\restyle_05_11'
$rootDir = 'E:\写教材\1007样章'
$items = @(Get-Content -LiteralPath (Join-Path $workDir 'manifest.json') -Raw -Encoding UTF8 | ConvertFrom-Json)
$preserved = @(Get-Content -LiteralPath (Join-Path $workDir 'preserved.json') -Raw -Encoding UTF8 | ConvertFrom-Json)
if ($items.Count -ne 44) { throw 'Expected 44 images.' }
if ($preserved.Count -ne 8) { throw 'Expected 8 preserved screenshots.' }
$batchName = '批次_' + (Get-Date -Format 'yyyyMMdd_HHmmss')
$backupPaths = @{}
# Verify every source before starting delivery, so stale output cannot replace user edits.
foreach ($item in $items) {
    $chapter = [int]($item.id.Split('-')[0])
    if ($chapter -lt 5 -or $chapter -gt 11) { throw 'Unexpected chapter.' }
    $targetDir = Join-Path $rootDir ('样章{0:D2}-图' -f $chapter)
    $targetPath = Join-Path $targetDir $item.name
    if ($targetPath -cne $item.source) { throw 'Unexpected target path.' }
    if ((Get-FileHash -LiteralPath $targetPath -Algorithm SHA256).Hash -ine $item.original_sha256) {
        throw "Original changed since rendering: $targetPath"
    }
    if ((Get-FileHash -LiteralPath $item.new -Algorithm SHA256).Hash -ine $item.new_sha256) {
        throw "New image changed: $($item.new)"
    }
}
foreach ($item in $items) {
    $targetDir = Split-Path -Parent $item.source
    $backupDir = Join-Path $targetDir '修改前备份'
    New-Item -ItemType Directory -Force -Path $backupDir | Out-Null
    $backupPath = Join-Path $backupDir $item.name
    if (Test-Path -LiteralPath $backupPath) {
        if ((Get-FileHash -LiteralPath $backupPath -Algorithm SHA256).Hash -ine $item.original_sha256) {
            $batchDir = Join-Path $backupDir $batchName
            New-Item -ItemType Directory -Force -Path $batchDir | Out-Null
            $backupPath = Join-Path $batchDir $item.name
            Copy-Item -LiteralPath $item.source -Destination $backupPath
        }
    } else {
        Copy-Item -LiteralPath $item.source -Destination $backupPath
    }
    if ((Get-FileHash -LiteralPath $backupPath -Algorithm SHA256).Hash -ine $item.original_sha256) {
        throw "Backup mismatch: $backupPath"
    }
    $backupPaths[$item.id] = $backupPath
}
foreach ($item in $items) {
    Copy-Item -LiteralPath $item.new -Destination $item.source -Force
    if ((Get-FileHash -LiteralPath $item.source -Algorithm SHA256).Hash -ine $item.new_sha256) {
        throw "Delivery mismatch: $($item.source)"
    }
}
foreach ($item in $preserved) {
    if ((Get-FileHash -LiteralPath $item.path -Algorithm SHA256).Hash -ine $item.sha256) {
        throw "Preserved screenshot changed: $($item.path)"
    }
}
$summary = [pscustomobject]@{ Replaced=44; VerifiedBackups=$backupPaths.Count; PreservedScreenshots=8; Root=$rootDir; BackupFolder='修改前备份' }
$summary | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $workDir 'delivery_result.json') -Encoding UTF8
$summary | Format-List
$items | Group-Object { [int]($_.id.Split('-')[0]) } | Sort-Object { [int]$_.Name } | Select-Object @{Name='Chapter';Expression={$_.Name}},Count | Format-Table
