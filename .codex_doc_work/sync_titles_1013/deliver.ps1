$ErrorActionPreference = 'Stop'
$work = 'E:\unitywork\XingYueYouChai\.codex_doc_work\sync_titles_1013'
$root = 'E:\写教材\1013样章'
$items = @(Get-Content -LiteralPath (Join-Path $work 'manifest.json') -Raw -Encoding UTF8 | ConvertFrom-Json)
$renders = @(Get-Content -LiteralPath (Join-Path $work 'render_results.json') -Raw -Encoding UTF8 | ConvertFrom-Json)
if ($items.Count -ne 11 -or $renders.Count -ne 11) { throw 'Incomplete preparation or rendering.' }
foreach ($item in $items) {
    $expected = Join-Path $root ('样章{0:D2}.docx' -f [int]$item.chapter)
    if ($item.source -cne $expected) { throw 'Unexpected target.' }
    if ((Get-FileHash -LiteralPath $item.source -Algorithm SHA256).Hash -ine $item.source_sha256) {
        throw "Original changed: $($item.name)"
    }
    if ((Get-FileHash -LiteralPath $item.new -Algorithm SHA256).Hash -ine $item.new_sha256) {
        throw "Prepared output changed: $($item.name)"
    }
}
$backupDir = Join-Path $root ('标题修改前备份_' + (Get-Date -Format 'yyyyMMdd_HHmmss'))
New-Item -ItemType Directory -Path $backupDir | Out-Null
foreach ($item in $items) {
    $backup = Join-Path $backupDir $item.name
    Copy-Item -LiteralPath $item.source -Destination $backup
    if ((Get-FileHash -LiteralPath $backup -Algorithm SHA256).Hash -ine $item.source_sha256) {
        throw "Backup mismatch: $($item.name)"
    }
}
foreach ($item in $items) {
    Copy-Item -LiteralPath $item.new -Destination $item.source -Force
    if ((Get-FileHash -LiteralPath $item.source -Algorithm SHA256).Hash -ine $item.new_sha256) {
        throw "Final verification failed: $($item.name)"
    }
}
$result = [pscustomobject]@{ Directory=$root; VerifiedDocuments=11; ChangedDocuments=@($items | Where-Object { $_.changes -gt 0 }).Count; Tasks=34; Sections=101; Backup=$backupDir; RenderedPages=($renders | Measure-Object -Property Pages -Sum).Sum }
$result | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $work 'delivery_result.json') -Encoding UTF8
$result | Format-List
