$ErrorActionPreference = 'Stop'
$work = 'E:\unitywork\XingYueYouChai\.codex_doc_work\sync_titles_1013'
$items = @(Get-Content -LiteralPath (Join-Path $work 'manifest.json') -Raw -Encoding UTF8 | ConvertFrom-Json)
$changes = @(Get-Content -LiteralPath (Join-Path $work 'changes.json') -Raw -Encoding UTF8 | ConvertFrom-Json)
$poppler = 'C:\Users\59689\.cache\codex-runtimes\codex-primary-runtime\dependencies\native\poppler\Library\bin\pdftoppm.exe'
$results = @()
    foreach ($item in $items) {
        $qa = Join-Path $work ('render\ch{0:D2}' -f [int]$item.chapter)
        New-Item -ItemType Directory -Force -Path $qa | Out-Null
        $savedPages = Join-Path $qa 'pages.json'
        if (Test-Path -LiteralPath $savedPages) {
            $saved = Get-Content -LiteralPath $savedPages -Raw -Encoding UTF8 | ConvertFrom-Json
            $images = @(Get-ChildItem -LiteralPath $qa -Filter 'page-*.png')
            if ($images.Count -eq $saved.Pages) {
                $results += $saved
                Write-Output "Already rendered chapter $($item.chapter)"
                continue
            }
        }
        $word = New-Object -ComObject Word.Application
        $word.Visible = $false
        $word.DisplayAlerts = 0
        $doc = $null
        try {
            $doc = $word.Documents.Open($item.new,$false,$true)
            $doc.Repaginate()
            $count = $doc.ComputeStatistics(2)
            $pdf = Join-Path $qa 'document.pdf'
            $doc.ExportAsFixedFormat($pdf,17)
            $pageMap = @()
            $chapterChanges = @($changes | Where-Object { $_.chapter -eq $item.chapter })
            foreach ($change in $chapterChanges.changes) {
                if (-not $change.after) { continue }
                $range = $doc.Content.Duplicate
                $range.Find.ClearFormatting()
                $range.Find.Text = $change.after
                $range.Find.Forward = $true
                $range.Find.Wrap = 0
                if ($range.Find.Execute()) {
                    $pageMap += [pscustomobject]@{ Kind=$change.kind; Text=$change.after; Page=$range.Information(3) }
                }
            }
            $result = [pscustomobject]@{ Chapter=$item.chapter; Pages=$count; Pdf=$pdf; Headings=$pageMap }
            $results += $result
            $result | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $qa 'pages.json') -Encoding UTF8
            Write-Output "Exported chapter $($item.chapter): $count pages"
        } finally {
            if ($null -ne $doc) { try { $doc.Close(0) } catch {} }
            try { $word.Quit() } catch {}
        }
        & $poppler -png -r 100 (Join-Path $qa 'document.pdf') (Join-Path $qa 'page')
        if ($LASTEXITCODE -ne 0) { throw "Rasterization failed: chapter $($item.chapter)" }
        Write-Output "Rendered chapter $($item.chapter)"
    }
$results | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $work 'render_results.json') -Encoding UTF8
Write-Output 'All chapters rendered.'
