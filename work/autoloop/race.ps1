# Race the champion against a challenger at equal time on fresh seeds, then decide.
#
# The challenger is described by a JSON file in the same format as champion/champion.json
# (breaks, assign, pipeline, c_time, a_time, c_args, a_args; paths relative to work/).
# Seeds come from autoloop/state.json (next_seed), so no seed is reused.
# Output: runs/<stamp>-race (manifest.json, summary.md, decision.md/json) + a RUNS.md row.
# Exit code: 0 adopt, 1 reject, 3 invalid (see race_decide.py). The script never merges or
# changes the champion itself; the Improver cycle does that after an "adopt".
#
# Example: .\race.ps1 -Challenger challenger\challenger.json -Note "001: c-time 30"
param(
    [Parameter(Mandatory)] [string]$Challenger,
    [int]$Seeds = 6,
    [int]$Seconds = 600,
    [int]$Parallel = 6,
    [string]$Note = ''
)
$ErrorActionPreference = 'Stop'
$auto = $PSScriptRoot
$work = Split-Path $auto
$root = Split-Path $work
$champion = Join-Path $auto 'champion\champion.json'
$Challenger = (Resolve-Path $Challenger).Path
$statePath = Join-Path $auto 'state.json'

$state = Get-Content $statePath -Raw | ConvertFrom-Json
$seedList = @($state.next_seed .. ($state.next_seed + $Seeds - 1))
$state.next_seed = [int]$state.next_seed + $Seeds
$state | ConvertTo-Json -Depth 5 | Set-Content -Encoding utf8 $statePath

$cfgs = @{ CHAMP = $champion; CHAL = $Challenger }
$hashes = [ordered]@{}
foreach ($arm in 'CHAMP', 'CHAL') {
    $c = Get-Content $cfgs[$arm] -Raw | ConvertFrom-Json
    foreach ($f in @($c.breaks, $c.assign, $c.pipeline)) {
        $full = Join-Path $work $f
        if (-not (Test-Path $full)) { throw "$arm file missing: $f" }
        $hashes["$arm $f"] = (Get-FileHash $full -Algorithm SHA256).Hash.ToLower()
    }
}
$stamp = (Get-Date -Format 'yyyyMMdd-HHmmss') + '-race'
$out = Join-Path $work "runs\$stamp"
New-Item -ItemType Directory -Force $out | Out-Null
$py = (Get-Command py).Source
function Get-Args([string]$arm, [int]$seed) {
    $pipeline = Join-Path $work ((Get-Content $cfgs[$arm] -Raw | ConvertFrom-Json).pipeline)
    @('-3.13', '-I', "`"$pipeline`"", '--config', "`"$($cfgs[$arm])`"", '--workers', 1, '--time', $Seconds,
      '--seed', $seed, '--name', $arm, '--out', "`"$out`"")
}
$queue = foreach ($s in $seedList) { foreach ($arm in 'CHAMP', 'CHAL') { [pscustomobject]@{ Arm = $arm; Seed = $s } } }
[ordered]@{
    run         = $stamp
    started     = (Get-Date).ToString('yyyy-MM-ddTHH:mm:ss')
    commit      = (& git -C $root rev-parse --short HEAD 2>$null)
    branch      = (& git -C $root rev-parse --abbrev-ref HEAD 2>$null)
    uncommitted = @(& git -C $root status --porcelain 2>$null | Where-Object { $_ -notmatch '^\?\? work/runs/' -and $_ -notmatch '\.md"?$' })
    seconds     = $Seconds
    seeds       = $seedList
    arms        = @('CHAMP', 'CHAL')
    parallel    = $Parallel
    champion    = (Get-Content $champion -Raw | ConvertFrom-Json)
    challenger  = (Get-Content $Challenger -Raw | ConvertFrom-Json)
    sha256      = $hashes
    note        = "race: $Note"
    jobs        = @($queue | ForEach-Object { [ordered]@{ arm = $_.Arm; seed = $_.Seed; exe = $py; args = ((Get-Args $_.Arm $_.Seed) -join ' ') } })
} | ConvertTo-Json -Depth 6 | Set-Content -Encoding utf8 (Join-Path $out 'manifest.json')

. (Join-Path $auto 'keepawake.ps1')
Enable-KeepAwake
Write-Host "Race: $Seeds seeds x $Seconds s, $Parallel at a time -> $out"
$running = @()
foreach ($job in $queue) {
    while (@($running | Where-Object { -not $_.Proc.HasExited }).Count -ge $Parallel) { Start-Sleep -Milliseconds 500 }
    $name = "$($job.Arm)-seed$($job.Seed)"
    $p = Start-Process -FilePath $py -ArgumentList (Get-Args $job.Arm $job.Seed) -NoNewWindow -PassThru `
        -RedirectStandardOutput (Join-Path $out "$name.json") -RedirectStandardError (Join-Path $out "$name.log")
    $null = $p.Handle
    $running += [pscustomobject]@{ Name = $name; Proc = $p }
}
foreach ($r in $running) { $r.Proc.WaitForExit() }
Disable-KeepAwake
Get-ChildItem $out -Filter '*-seed*.json' | Where-Object { $_.Extension -eq '.json' -and $_.Name -notlike 'best-*' } |
    ForEach-Object { Get-Content $_.FullName } | Set-Content -Encoding utf8 (Join-Path $out 'results.jsonl')
& py -3.13 -I (Join-Path $work 'common\collect.py') $out | Out-Null
& py -3.13 -I (Join-Path $auto 'scan_candidates.py') $out | Out-Null
& py -3.13 -I (Join-Path $auto 'race_decide.py') $out
exit $LASTEXITCODE
