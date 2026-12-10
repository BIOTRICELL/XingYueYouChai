$ErrorActionPreference = 'Stop'
$workDir = 'E:\unitywork\XingYueYouChai\.codex_doc_work\outline_audit'
$validation = Get-Content -LiteralPath (Join-Path $workDir 'catalog_update_validation.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$originalPath = 'E:\写教材\1006改_AI+Unity游戏设计开发实战_目录.docx'
if ($validation.source -cne $originalPath) { throw 'Unexpected destination.' }
if ((Get-FileHash -LiteralPath $originalPath -Algorithm SHA256).Hash -ine $validation.source_sha256) {
    throw 'Original file changed after preparation.'
}
if ((Get-FileHash -LiteralPath $validation.output -Algorithm SHA256).Hash -ine $validation.output_sha256) {
    throw 'Prepared output changed after validation.'
}
$backupPath = Join-Path (Split-Path -Parent $originalPath) ('1006改_AI+Unity游戏设计开发实战_目录_修改前备份_' + (Get-Date -Format 'yyyyMMdd_HHmmss') + '.docx')
Copy-Item -LiteralPath $originalPath -Destination $backupPath
if ((Get-FileHash -LiteralPath $backupPath -Algorithm SHA256).Hash -ine $validation.source_sha256) {
    throw 'Backup verification failed.'
}
Copy-Item -LiteralPath $validation.output -Destination $originalPath -Force
if ((Get-FileHash -LiteralPath $originalPath -Algorithm SHA256).Hash -ine $validation.output_sha256) {
    throw 'Final copy verification failed.'
}
$result = [pscustomobject]@{ Updated=$originalPath; Backup=$backupPath; Projects=11; Tasks=34; Subsections=101; ExtensionExercises=11; RenderedPages=10; BackupVerified=$true; OutputVerified=$true }
$result | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $workDir 'catalog_delivery_result.json') -Encoding UTF8
$result | Format-List
