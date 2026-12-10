$ErrorActionPreference='Stop'
$root='E:\写教材\1130样章'
$items=@(Get-Content -LiteralPath (Join-Path $PSScriptRoot 'document_manifest.json') -Raw -Encoding UTF8 | ConvertFrom-Json)
$rendered=@(Get-Content -LiteralPath (Join-Path $PSScriptRoot 'render_results.json') -Raw -Encoding UTF8 | ConvertFrom-Json)
function Hash($p) { (Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant() }
if ($items.Count -ne 11 -or $rendered.Count -ne 11) { throw 'Expected eleven chapters' }
New-Item -ItemType Directory -Path $root -Force | Out-Null
foreach($i in $items) {
 if ((Hash $i.source) -ne $i.original -or (Hash $i.new) -ne $i.sha256) { throw 'File changed during editing' }
 if (@($rendered | Where-Object {$_.Chapter -eq $i.chapter -and $_.Hash -eq $i.sha256}).Count -ne 1) { throw 'Render mismatch' }
 $dest=Join-Path $root ([IO.Path]::GetFileName($i.source))
 if (Test-Path -LiteralPath $dest) { throw "Destination already exists: $dest" }
}
foreach($i in $items) {
 $dest=Join-Path $root ([IO.Path]::GetFileName($i.source))
 [IO.File]::Copy($i.new,$dest,$false)
 if ((Hash $dest) -ne $i.sha256) { throw 'Published copy mismatch' }
 if ((Hash $i.source) -ne $i.original) { throw 'Source changed' }
 Write-Output $dest
}

