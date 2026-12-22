# Bounded comparison protocol from reviews/2026-12-23/REVIEW.md, section 4:
# each arm runs for -Seconds per seed, at equal wall time, then every best board is checked by
# reviews/2026-12-23/independent_check.py and summarised in runs/<stamp>/summary.md.
#
# Arms:
#   A      exact-assignment VLNS, from H2-461
#   SA461  annealing baseline, from H2-461 (low temperature)
#   C      backtracking with breaks, from scratch
#   SA     annealing baseline, from a random board
#   A459   exact-assignment VLNS, from C's 459 board (C-breaks/boards/C-459-seed22-20261223.json)
#   CA     C -> A pipeline (CA-pipeline/pipeline.py), one worker: C 60 s, then A 15 s, repeated
#
# Default: 4 arms x 5 seeds x 300 s = 100 CPU-minutes, 8 at a time, ~13 minutes wall time.
# Example (2-second smoke run):  .\run_compare.ps1 -Seconds 2 -Seeds 1 -NoLedger
# Every run writes runs/<stamp>/manifest.json (git commit, uncommitted files, binary hashes, exact
# command lines) and adds a row to the git-tracked ledger work/RUNS.md. -Note labels the run there;
# -NoLedger skips the ledger (for smoke tests).
param(
    [int]$Seconds = 300,
    [int[]]$Seeds = @(1, 2, 3, 4, 5),
    [int]$Parallel = 8,
    [string[]]$Arms = @('A', 'SA461', 'C', 'SA'),
    [string]$Note = '',
    [switch]$NoLedger
)
$ErrorActionPreference = 'Stop'
$work = $PSScriptRoot
$root = Split-Path $work
$data = Join-Path $root 'reviews\2026-12-23\data.csv'
$start461 = Join-Path $root 'reviews\2026-12-23\best-H2-461.json'
$start459 = Join-Path $work 'C-breaks\boards\C-459-seed22-20261223.json'

$exe = @{
    A     = Join-Path $work 'A-assign\bin\assign.exe'
    C     = Join-Path $work 'C-breaks\bin\breaks.exe'
    SA    = Join-Path $work 'SA-baseline\bin\anneal.exe'
    SA461 = Join-Path $work 'SA-baseline\bin\anneal.exe'
    A459  = Join-Path $work 'A-assign\bin\assign.exe'
    CA    = (Get-Command py).Source
}
$pipeline = Join-Path $work 'CA-pipeline\pipeline.py'
foreach ($a in $Arms) { if (-not (Test-Path $exe[$a])) { throw "missing $($exe[$a]); run .\build.ps1 first" } }

$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$out = Join-Path $work "runs\$stamp"
New-Item -ItemType Directory -Force $out | Out-Null
Write-Host "Output: $out"

function Get-ArmArgs([string]$arm, [int]$seed) {
    $common = @('--data', "`"$data`"", '--time', $Seconds, '--seed', $seed, '--out', "`"$out`"")
    switch ($arm) {
        'A'     { return @('--start', "`"$start461`"") + $common }
        'C'     { return $common }
        'SA'    { return @('--start', 'random') + $common }
        'A459'  { return @('--start', "`"$start459`"", '--name', 'A459') + $common }
        'CA'    { return @('-3.13', '-I', "`"$pipeline`"", '--name', 'CA') + $common }
        'SA461' { return @('--start', "`"$start461`"", '--name', 'SA461', '--t0', '0.5') + $common }
    }
}

$queue = foreach ($s in $Seeds) { foreach ($a in $Arms) { [pscustomobject]@{ Arm = $a; Seed = $s } } }

# Manifest: which code and settings produced this run (read by collect.py for the RUNS.md ledger).
$commit = (& git -C $root rev-parse --short HEAD 2>$null)
$dirty = @(& git -C $root status --porcelain 2>$null | Where-Object { $_ -notmatch '^\?\? work/runs/' -and $_ -notmatch '\.md"?$' })
$hashes = [ordered]@{}
$usedFiles = @($Arms | ForEach-Object { if ($_ -eq 'CA') { $pipeline; $exe['A']; $exe['C'] } else { $exe[$_] } }) | Sort-Object -Unique
foreach ($f in $usedFiles) {
    if (Test-Path $f) { $hashes[(Resolve-Path $f).Path.Replace("$root\", '')] = (Get-FileHash $f -Algorithm SHA256).Hash.ToLower() }
}
$manifest = [ordered]@{
    run          = $stamp
    started      = (Get-Date).ToString('yyyy-MM-ddTHH:mm:ss')
    commit       = $commit
    uncommitted  = $dirty
    seconds      = $Seconds
    seeds        = $Seeds
    arms         = $Arms
    parallel     = $Parallel
    cores        = [Environment]::ProcessorCount
    note         = $Note
    sha256       = $hashes
    jobs         = @($queue | ForEach-Object { [ordered]@{ arm = $_.Arm; seed = $_.Seed; exe = $exe[$_.Arm]; args = ((Get-ArmArgs $_.Arm $_.Seed) -join ' ') } })
}
$manifest | ConvertTo-Json -Depth 5 | Set-Content -Encoding utf8 (Join-Path $out 'manifest.json')
if ($dirty.Count) { Write-Warning "Uncommitted changes recorded in manifest.json: $($dirty -join '; ')" }

$running = @()
foreach ($job in $queue) {
    while (@($running | Where-Object { -not $_.Proc.HasExited }).Count -ge $Parallel) { Start-Sleep -Milliseconds 500 }
    $name = "$($job.Arm)-seed$($job.Seed)"
    $p = Start-Process -FilePath $exe[$job.Arm] -ArgumentList (Get-ArmArgs $job.Arm $job.Seed) -NoNewWindow -PassThru `
        -RedirectStandardOutput (Join-Path $out "$name.json") -RedirectStandardError (Join-Path $out "$name.log")
    $null = $p.Handle  # Windows PowerShell 5.1 only records ExitCode if the handle was opened
    $running += [pscustomobject]@{ Name = $name; Proc = $p }
    Write-Host "started $name"
}
foreach ($r in $running) { $r.Proc.WaitForExit() }
$failed = @($running | Where-Object { $_.Proc.ExitCode -ne 0 })
foreach ($f in $failed) { Write-Warning "$($f.Name) exited with code $($f.Proc.ExitCode); see its .log" }

Get-ChildItem $out -Filter '*-seed*.json' | Where-Object { $_.Extension -eq '.json' -and $_.Name -notlike 'best-*' } |
    ForEach-Object { Get-Content $_.FullName } | Set-Content -Encoding utf8 (Join-Path $out 'results.jsonl')
$collectArgs = @((Join-Path $work 'common\collect.py'), $out)
if ($NoLedger) { $collectArgs += '--no-ledger' }
& py -3.13 @collectArgs
