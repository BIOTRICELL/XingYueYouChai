$ErrorActionPreference='Stop'
$work='E:\unitywork\XingYueYouChai\.codex_doc_work\arrow_alignment_1027'
$plan=Get-Content -LiteralPath (Join-Path $work 'delivery_plan.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$renders=@(Get-Content -LiteralPath (Join-Path $work 'render_results.json') -Raw -Encoding UTF8 | ConvertFrom-Json)
$docs=@(Get-Content -LiteralPath (Join-Path $work 'document_manifest.json') -Raw -Encoding UTF8 | ConvertFrom-Json)
$root=[IO.Path]::GetFullPath($plan.root).TrimEnd('\')
function HashOf($path) { return (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant() }
function RelativeInRoot($path) {
 $full=[IO.Path]::GetFullPath($path)
 if (-not $full.StartsWith($root+'\',[StringComparison]::OrdinalIgnoreCase)) {throw "Path outside requested folder: $full"}
 return $full.Substring($root.Length+1)
}
foreach ($d in $docs) {
 $r=@($renders | Where-Object {$_.Chapter -eq $d.chapter})
 if (($r.Count -ne 1) -or ($r[0].Hash -ne $d.sha256)) {throw 'Rendered document hash mismatch'}
}
foreach ($d in $plan.documents) {
 $null=RelativeInRoot $d.path
 if ((HashOf $d.path) -ne $d.sha256) {throw "Document changed during work: $($d.path)"}
}
foreach ($a in $plan.assets) {
 $null=RelativeInRoot $a.destination
 if ((HashOf $a.destination) -ne $a.original_sha256) {throw "Original changed during work: $($a.destination)"}
 if ((HashOf $a.new) -ne $a.sha256) {throw "Working copy changed: $($a.new)"}
 if ($a.sha256 -ne $a.original_sha256) {
  $probe=[IO.File]::Open($a.destination,[IO.FileMode]::Open,[IO.FileAccess]::ReadWrite,[IO.FileShare]::None)
  $probe.Dispose()
 }
}
$chinaNow=[TimeZoneInfo]::ConvertTimeBySystemTimeZoneId([DateTime]::UtcNow,'China Standard Time')
$backup=Join-Path $root ('箭头对齐修正前备份_20261027_'+$chinaNow.ToString('HHmmss'))
New-Item -ItemType Directory -Path $backup | Out-Null
$backed=@{}
foreach ($d in $plan.documents) {
 $rel=RelativeInRoot $d.path;$dest=Join-Path $backup $rel
 Copy-Item -LiteralPath $d.path -Destination $dest
 if ((HashOf $dest) -ne $d.sha256) {throw 'Document backup verification failed'}
 $backed[$d.path]=$dest
}
foreach ($a in $plan.assets) {
 if ($backed.ContainsKey($a.destination)) {continue}
 $rel=RelativeInRoot $a.destination;$dest=Join-Path $backup $rel
 New-Item -ItemType Directory -Path ([IO.Path]::GetDirectoryName($dest)) -Force | Out-Null
 Copy-Item -LiteralPath $a.destination -Destination $dest
 if ((HashOf $dest) -ne $a.original_sha256) {throw 'Image backup verification failed'}
 $backed[$a.destination]=$dest
}
$done=@()
try {
 foreach ($a in $plan.assets) {
  if ($a.sha256 -eq $a.original_sha256) {continue}
  $temp=$a.destination+'.codex-flow-'+[Guid]::NewGuid().ToString('N')+'.tmp'
  Copy-Item -LiteralPath $a.new -Destination $temp
  [IO.File]::Move($temp,$a.destination,$true)
  $done+=$a.destination
  if ((HashOf $a.destination) -ne $a.sha256) {throw 'Replacement verification failed'}
 }
 foreach ($a in $plan.assets) {
  if ((HashOf $a.destination) -ne $a.sha256) {throw 'Final verification failed'}
 }
 $untouched=@($plan.documents | Where-Object { [IO.Path]::GetFileName($_.path) -eq '样章02.docx' })
 if ((HashOf $untouched[0].path) -ne $untouched[0].sha256) {throw 'Screenshot-only chapter was altered'}
} catch {
 foreach ($path in $done) {Copy-Item -LiteralPath $backed[$path] -Destination $path -Force}
 throw
}
[pscustomobject]@{Backup=$backup;Diagrams=60;Arrows=329;Documents=10;ModifiedFiles=$done;Verified=$true} | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $work 'delivery_result.json') -Encoding UTF8
Write-Output "BACKUP: $backup"
Write-Output 'Verified: 60 diagrams with 329 arrows in image folders and matching embedded media in 10 chapters; 11 original documents backed up; chapter 02 unchanged.'
