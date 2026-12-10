$ErrorActionPreference = 'Stop'
$sourceDir = 'E:\unitywork\XingYueYouChai\.codex_doc_work\ch4_restyle\output'
$targetDir = 'E:\写教材\1007样章\样章04-图'
$backupDir = Join-Path $targetDir ('修改前备份_' + (Get-Date -Format 'yyyyMMdd_HHmmss'))
$newFiles = @(Get-ChildItem -LiteralPath $sourceDir -Filter '图4-*.png' -File)
if ($newFiles.Count -ne 14) { throw 'Expected 14 new figures.' }
New-Item -ItemType Directory -Path $backupDir | Out-Null
foreach ($imageFile in $newFiles) {
    $oldPath = Join-Path $targetDir $imageFile.Name
    if (Test-Path -LiteralPath $oldPath) {
        Copy-Item -LiteralPath $oldPath -Destination (Join-Path $backupDir $imageFile.Name)
    }
}
foreach ($imageFile in $newFiles) {
    $targetPath = Join-Path $targetDir $imageFile.Name
    Copy-Item -LiteralPath $imageFile.FullName -Destination $targetPath -Force
    $sourceHash = (Get-FileHash -LiteralPath $imageFile.FullName -Algorithm SHA256).Hash
    $targetHash = (Get-FileHash -LiteralPath $targetPath -Algorithm SHA256).Hash
    if ($sourceHash -ne $targetHash) { throw "Copy mismatch: $($imageFile.Name)" }
}
Write-Output "Saved and verified: $($newFiles.Count) images"
Write-Output "Destination: $targetDir"
Write-Output "Backup: $backupDir"
