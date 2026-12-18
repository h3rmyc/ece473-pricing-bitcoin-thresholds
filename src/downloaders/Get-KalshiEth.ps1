# Downloads Kalshi 1-minute candlesticks and market metadata for each ticker in a plan CSV.
# Plan columns: date,ladder,threshold,ticker,start_ts,end_ts. Historical endpoint first, live endpoint as fallback.
param([string]$Plan="$env:USERPROFILE\Downloads\kalshi_eth_plan_A.csv",[string]$OutDir="$env:USERPROFILE\Downloads\kalshi_eth_A")
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
$base='https://api.elections.kalshi.com/trade-api/v2'
function Fetch($uri,$file){for($t=1;$t -le 4;$t++){try{Invoke-WebRequest -UseBasicParsing -Uri $uri -OutFile $file -TimeoutSec 60 -ErrorAction Stop;return 'ok'}catch{$c=$null;if($_.Exception.Response){$c=[int]$_.Exception.Response.StatusCode};if(Test-Path $file){Remove-Item $file};if($c -eq 404){return 'err404'};Start-Sleep -Seconds (3*$t)}};return 'err'}
$log=@()
foreach($r in Import-Csv $Plan){$tk=$r.ticker;$cf=Join-Path $OutDir "$tk.candles.json";$mf=Join-Path $OutDir "$tk.market.json";$q="start_ts=$($r.start_ts)&end_ts=$($r.end_ts)&period_interval=1";$cs='skip';$ms='skip'
 if(-not(Test-Path $cf)){$cs=Fetch "$base/historical/markets/$tk/candlesticks?$q" $cf;if($cs -eq 'err404'){$cs=Fetch "$base/series/KXETHD/markets/$tk/candlesticks?$q" $cf};Start-Sleep -Milliseconds 150}
 if(-not(Test-Path $mf)){$ms=Fetch "$base/historical/markets/$tk" $mf;if($ms -eq 'err404'){$ms=Fetch "$base/markets/$tk" $mf};Start-Sleep -Milliseconds 150}
 $log+=[pscustomobject]@{date=$r.date;ladder=$r.ladder;ticker=$tk;candles=$cs;market=$ms}}
$log|Export-Csv (Join-Path $OutDir 'log.csv') -NoTypeInformation
