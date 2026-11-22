$outFile = Join-Path $PSScriptRoot '..\results\resource-samples.csv'
$rows = [System.Collections.Generic.List[object]]::new()
while ($true) {
  $conn = Get-NetTCPConnection -LocalPort 3000 -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1
  if ($conn) {
    $p = Get-Process -Id $conn.OwningProcess -ErrorAction SilentlyContinue
    if ($p) {
      $rows.Add([pscustomobject]@{ timestamp=(Get-Date).ToString('o'); pid=$p.Id; cpu_seconds=[math]::Round($p.CPU,2); working_set_mb=[math]::Round($p.WorkingSet64/1MB,2); private_mb=[math]::Round($p.PrivateMemorySize64/1MB,2) })
      $rows | Export-Csv -Path $outFile -NoTypeInformation -Encoding utf8
    }
  }
  Start-Sleep -Seconds 1
}
