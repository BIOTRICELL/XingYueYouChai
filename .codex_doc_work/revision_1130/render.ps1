$ErrorActionPreference = 'Stop'
$work = 'E:\unitywork\XingYueYouChai\.codex_doc_work\revision_1130'
$items = @(Get-Content -LiteralPath (Join-Path $work 'document_manifest.json') -Raw -Encoding UTF8 | ConvertFrom-Json)
$poppler = 'C:\Users\59689\.cache\codex-runtimes\codex-primary-runtime\dependencies\native\poppler\Library\bin\pdftoppm.exe'
$results = @()
foreach ($item in $items) {
    $qa = Join-Path $work ('render\ch{0:D2}' -f [int]$item.chapter)
    New-Item -ItemType Directory -Force -Path $qa | Out-Null
    $saved = Join-Path $qa 'pages.json'
    if (Test-Path -LiteralPath $saved) {
        $r = Get-Content -LiteralPath $saved -Raw -Encoding UTF8 | ConvertFrom-Json
        if (($r.Hash -eq $item.sha256) -and (@(Get-ChildItem -LiteralPath $qa -Filter 'page-*.png').Count -eq $r.Pages)) {
            $results += $r
            Write-Output "Already rendered chapter $($item.chapter)"
            continue
        }
    }
    $word = New-Object -ComObject Word.Application
    foreach ($oldImage in @(Get-ChildItem -LiteralPath $qa -Filter 'page-*.png')) {
        Remove-Item -LiteralPath $oldImage.FullName -Force
    }
    $word.Visible = $false
    $word.DisplayAlerts = 0
    $doc = $null
    try {
        $doc = $word.Documents.Open($item.new,$false,$true)
        $doc.Repaginate()
        $count = $doc.ComputeStatistics(2)
        $pdf = Join-Path $qa 'document.pdf'
        $doc.ExportAsFixedFormat($pdf,17,$false,0,0,1,1,0)
        $r = [pscustomobject]@{ Chapter=$item.chapter; Pages=$count; Pdf=$pdf; Hash=$item.sha256 }
        $results += $r
        Write-Output "Exported chapter $($item.chapter): $count pages"
    } finally {
        if ($null -ne $doc) { try { $doc.Close(0) } catch {} }
        try { $word.Quit() } catch {}
    }
    & $poppler -png -r 110 (Join-Path $qa 'document.pdf') (Join-Path $qa 'page')
    if ($LASTEXITCODE -ne 0) { throw "Rasterization failed: chapter $($item.chapter)" }
    $r | ConvertTo-Json | Set-Content -LiteralPath $saved -Encoding UTF8
    Write-Output "Rendered chapter $($item.chapter)"
}
$results | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $work 'render_results.json') -Encoding UTF8
Write-Output 'All chapters rendered.'



