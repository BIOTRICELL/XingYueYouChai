$ErrorActionPreference = 'Stop'
$qaDir = 'E:\unitywork\XingYueYouChai\.codex_doc_work\outline_audit\catalog_render_word'
New-Item -ItemType Directory -Force -Path $qaDir | Out-Null
$docPath = 'E:\unitywork\XingYueYouChai\.codex_doc_work\outline_audit\catalog_updated.docx'
$pdfPath = Join-Path $qaDir 'catalog.pdf'
$wordApp = New-Object -ComObject Word.Application
$wordApp.Visible = $false
$wordApp.DisplayAlerts = 0
try {
    $wordDoc = $wordApp.Documents.Open($docPath, $false, $true)
    $wordDoc.Repaginate()
    Write-Output "Pages: $($wordDoc.ComputeStatistics(2))"
    $wordDoc.ExportAsFixedFormat($pdfPath,17)
    $wordDoc.Close(0)
} finally {
    try { $wordApp.Quit() } catch {}
}
& 'C:\Users\59689\.cache\codex-runtimes\codex-primary-runtime\dependencies\native\poppler\Library\bin\pdftoppm.exe' -png -r 140 $pdfPath (Join-Path $qaDir 'page')
Write-Output "QA rendered to: $qaDir"
