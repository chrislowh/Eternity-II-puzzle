# Builds the three solvers with the Rtools g++ (no other compiler is installed).
# Output: work/<solver>/bin/*.exe (git-ignored).
$ErrorActionPreference = 'Stop'
$gcc = 'C:\RBuildTools\4.3\x86_64-w64-mingw32.static.posix\bin'
if (-not (Test-Path "$gcc\g++.exe")) { throw "g++ not found under $gcc" }
$env:PATH = "$gcc;C:\RBuildTools\4.3\usr\bin;$env:PATH"
$work = $PSScriptRoot
$targets = @(
    @{ src = 'A-assign\assign.cpp';     exe = 'A-assign\bin\assign.exe' },
    @{ src = 'C-breaks\breaks.cpp';     exe = 'C-breaks\bin\breaks.exe' },
    @{ src = 'SA-baseline\anneal.cpp';  exe = 'SA-baseline\bin\anneal.exe' }
)
foreach ($t in $targets) {
    $src = Join-Path $work $t.src
    $exe = Join-Path $work $t.exe
    New-Item -ItemType Directory -Force (Split-Path $exe) | Out-Null
    & g++ -std=c++17 -O3 -march=native -static -Wall -Wextra -o $exe $src
    if ($LASTEXITCODE -ne 0) { throw "build failed: $($t.src)" }
    Write-Host "built $($t.exe)"
}
