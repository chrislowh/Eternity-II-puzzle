# Token-free overnight hunt: runs the current champion (autoloop/champion/champion.json) with
# -Workers parallel C->A workers until -Until (local time), then logs and verifies the results.
#
#   - output folder runs/<stamp>-hunt with manifest.json, the pipeline summary, every board
#   - ledger row in work/RUNS.md (via common/collect.py; independent re-check of the best board)
#   - every board is scanned; any >= 463 is checked by the handoff verify.py as well, copied to
#     autoloop/candidates/ and listed in autoloop/CANDIDATES_FOUND.md (autoloop/scan_candidates.py)
#
# Registered once by the owner in Windows Task Scheduler (see AUTOLOOP_PLAN.md and README).
# Example (manual 60-second test):  .\hunt.ps1 -Until (Get-Date).AddSeconds(60).ToString('HH:mm:ss') -Workers 2 -Note test
param(
    [string]$Until = '07:00',
    [int]$Workers = 6,
    [string]$Note = 'nightly hunt',
    [int]$MinCandidate = 463
)
$ErrorActionPreference = 'Stop'
$auto = $PSScriptRoot
$work = Split-Path $auto
$root = Split-Path $work
$champion = Join-Path $auto 'champion\champion.json'
$statePath = Join-Path $auto 'state.json'

# time budget: until the next occurrence of -Until
$now = Get-Date
$end = $now.Date.Add([TimeSpan]::Parse($Until))
if ($end -le $now) { $end = $end.AddDays(1) }
$seconds = [int]($end - $now).TotalSeconds
if ($seconds -lt 30) { throw "less than 30 s until $Until" }

# fresh seed from the shared counter
$state = Get-Content $statePath -Raw | ConvertFrom-Json
$seed = [int]$state.next_seed
$state.next_seed = $seed + 1
$state | ConvertTo-Json -Depth 5 | Set-Content -Encoding utf8 $statePath

$cfg = Get-Content $champion -Raw | ConvertFrom-Json
foreach ($f in @($cfg.breaks, $cfg.assign)) {
    if (-not (Test-Path (Join-Path $work $f))) { throw "champion binary missing: $f (rebuild from commit $($cfg.commit))" }
}
$stamp = (Get-Date -Format 'yyyyMMdd-HHmmss') + '-hunt'
$out = Join-Path $work "runs\$stamp"
New-Item -ItemType Directory -Force $out | Out-Null

$py = (Get-Command py).Source
$pipeline = Join-Path $work $cfg.pipeline
$pyArgs = @('-3.13', '-I', "`"$pipeline`"", '--config', "`"$champion`"", '--workers', $Workers, '--time', $seconds,
            '--seed', $seed, '--name', 'HUNT', '--out', "`"$out`"")
$hashes = [ordered]@{}
foreach ($f in @($cfg.breaks, $cfg.assign, $cfg.pipeline)) {
    $hashes[$f] = (Get-FileHash (Join-Path $work $f) -Algorithm SHA256).Hash.ToLower()
}
[ordered]@{
    run         = $stamp
    started     = $now.ToString('yyyy-MM-ddTHH:mm:ss')
    commit      = (& git -C $root rev-parse --short HEAD 2>$null)
    uncommitted = @(& git -C $root status --porcelain 2>$null | Where-Object { $_ -notmatch '^\?\? work/runs/' -and $_ -notmatch '\.md"?$' })
    seconds     = $seconds
    seeds       = @($seed)
    arms        = @('HUNT')
    workers     = $Workers
    champion    = $cfg
    sha256      = $hashes
    note        = "$Note (champion: $($cfg.label), commit $($cfg.commit))"
    jobs        = @([ordered]@{ arm = 'HUNT'; seed = $seed; exe = $py; args = ($pyArgs -join ' ') })
} | ConvertTo-Json -Depth 6 | Set-Content -Encoding utf8 (Join-Path $out 'manifest.json')

. (Join-Path $auto 'keepawake.ps1')
Enable-KeepAwake
Write-Host "Hunt: $Workers workers, $seconds s until $($end.ToString('HH:mm')), seed $seed -> $out"
$p = Start-Process -FilePath $py -ArgumentList $pyArgs -NoNewWindow -PassThru -Wait `
    -RedirectStandardOutput (Join-Path $out "HUNT-seed$seed.json") -RedirectStandardError (Join-Path $out "HUNT-seed$seed.log")
Disable-KeepAwake
Get-Content (Join-Path $out "HUNT-seed$seed.json") | Set-Content -Encoding utf8 (Join-Path $out 'results.jsonl')
& py -3.13 -I (Join-Path $work 'common\collect.py') $out | Out-Null
& py -3.13 -I (Join-Path $auto 'scan_candidates.py') $out --min $MinCandidate
if ($LASTEXITCODE -eq 2) { Write-Host 'CANDIDATE FOUND: see autoloop\CANDIDATES_FOUND.md' }
