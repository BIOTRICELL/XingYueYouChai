param([int[]]$Chapters=@(2,3,4))
$ErrorActionPreference='Stop'
$items=@(Get-Content -LiteralPath (Join-Path $PSScriptRoot 'document_manifest.json') -Raw -Encoding UTF8 | ConvertFrom-Json)
$items=@($items | Where-Object {$_.chapter -in $Chapters})
$renders=@(Get-Content -LiteralPath (Join-Path $PSScriptRoot 'render_results.json') -Raw -Encoding UTF8 | ConvertFrom-Json)
function Hash($p) { (Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant() }
$backup=Join-Path $PSScriptRoot 'originals'
New-Item -ItemType Directory -Path $backup -Force | Out-Null
foreach($i in $items) {
 if ((Hash $i.source) -ne $i.original -or (Hash $i.new) -ne $i.sha256) { throw "Source or staged file changed: $($i.source)" }
 if (@($renders | Where-Object {$_.Chapter -eq $i.chapter -and $_.Hash -eq $i.sha256}).Count -ne 1) { throw 'Render mismatch' }
 $probe=[IO.File]::Open($i.source,'Open','ReadWrite','None');$probe.Dispose()
 Copy-Item -LiteralPath $i.source -Destination $backup
 if ((Hash (Join-Path $backup ([IO.Path]::GetFileName($i.source)))) -ne $i.original) {throw 'Backup mismatch'}
}
$done=@()
try {
 foreach($i in $items) {
  $tmp=$i.source+'.'+[Guid]::NewGuid().ToString('N')+'.tmp'
  Copy-Item -LiteralPath $i.new -Destination $tmp
  [IO.File]::Move($tmp,$i.source,$true)
  $done+=$i
  if ((Hash $i.source) -ne $i.sha256) {throw 'Installed file mismatch'}
  Write-Output "Updated $($i.source)"
 }
} catch {
 foreach($i in $done) {Copy-Item -LiteralPath (Join-Path $backup ([IO.Path]::GetFileName($i.source))) -Destination $i.source -Force}
 throw
}

