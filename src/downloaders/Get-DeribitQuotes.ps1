# Downloads Deribit call quotes from CoinAPI for the hour before 08:00 UTC expiry.
# Run in the PowerShell window where $token is already loaded:
#   .\Get-DeribitQuotes.ps1 -Plan "$env:USERPROFILE\Downloads\plan.csv"
# plan.csv has two columns, one row per option:
#   date,strike
#   2026-11-13,68000
#   2026-11-13,70000
param(
  [string]$Plan   = "$env:USERPROFILE\Downloads\plan.csv",
  [string]$OutDir = "$env:USERPROFILE\Downloads\coinapi"
)

if (-not $token) { throw 'Load $token first.' }
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
$limit = 100000   # CoinAPI maximum; one hour of one option should be far below this
$summary = @()

foreach ($row in Import-Csv $Plan) {
  $d     = [datetime]::ParseExact($row.date, 'yyyy-MM-dd', $null)
  $sym   = "DERIBIT_OPT_BTC_BTC_$($d.ToString('yyMMdd'))_$($row.strike)_C"
  $start = $d.ToString('yyyy-MM-dd') + 'T07:00:00Z'
  $end   = $d.ToString('yyyy-MM-dd') + 'T08:00:00Z'
  $file  = Join-Path $OutDir "$($row.date)_$($row.strike).json"
  $uri   = "https://rest.coinapi.io/v1/quotes/$sym/history?time_start=$start&time_end=$end&limit=$limit"

  $status = 'ok'
  if (-not (Test-Path $file)) {
    for ($try = 1; $try -le 4; $try++) {
      try {
        Invoke-WebRequest -UseBasicParsing -Uri $uri -Headers @{'X-CoinAPI-Key' = $token} -OutFile $file -TimeoutSec 60 -ErrorAction Stop
        $status = 'ok'; break
      } catch {
        $code = $null
        if ($_.Exception.Response) { $code = [int]$_.Exception.Response.StatusCode }
        $status = "error_$code"
        if (Test-Path $file) { Remove-Item $file }   # never keep a partial or error file
        if ($code -eq 429 -or $null -eq $code) { Start-Sleep -Seconds (5 * $try) } else { break }
      }
    }
    Start-Sleep -Milliseconds 700
  }

  $n = 0; $asks = 0; $bids = 0
  if ($status -eq 'ok' -and (Test-Path $file)) {
    $q    = @(Get-Content $file -Raw | ConvertFrom-Json)
    $n    = $q.Count
    $asks = @($q | Where-Object { $_.ask_price -gt 0 -and $_.ask_size -gt 0 }).Count
    $bids = @($q | Where-Object { $_.bid_price -gt 0 -and $_.bid_size -gt 0 }).Count
    if ($n -ge $limit) { $status = 'hit_limit_paginate' }
    elseif ($n -eq 0)  { $status = 'ok_empty' }
  }
  $summary += [pscustomobject]@{ date=$row.date; strike=$row.strike; symbol=$sym; status=$status; updates=$n; with_ask=$asks; with_bid=$bids }
  Write-Host "$($row.date) $($row.strike): $status, $n updates, $bids with bid, $asks with ask"
}

$summary | Export-Csv (Join-Path $OutDir 'summary.csv') -NoTypeInformation
Write-Host "Done. Attach summary.csv and the .json files in $OutDir"
