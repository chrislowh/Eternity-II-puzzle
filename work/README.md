# work/: new solver versions

Separate from the original H521 installation, which is untouched. Implements proposals A and C
from `reviews/2026-12-23/REVIEW.md` §4, plus an annealing baseline for equal-time comparison.

| Folder | Solver | Starts from |
|---|---|---|
| `A-assign/` | **A**: exact-assignment VLNS. Lifts out up to ~96 non-adjacent tiles of one type and re-places them optimally (Hungarian algorithm, ties broken at random), with iterated-local-search kicks near mismatches | a board file (default H2-461) |
| `C-breaks/` | **C**: row-major backtracking. No mismatches before scan position 200, then a linearly rising "break" budget; tightens to beat each complete board it finds; random restarts | scratch |
| `SA-baseline/` | Simulated annealing (swaps + turns), one geometric cooling run over the time limit | random board or a board file |
| `common/` | `e2.h` (puzzle, scoring, legality check, board I/O, run recorder), `collect.py` (summary + independent re-check) | |

All three use the same conventions as `independent_check.py` (code = 4·tile + clockwise turns, N/E/S/W,
starter `board[135] == 552`), self-check every new best board in C++, and write it as
`best-<arm>-seed<N>.json`. `collect.py` re-checks each one with `reviews/2026-12-23/independent_check.py`
(the second checker), so a record needs no extra tooling to pass both.

## Build

Needs only the Rtools g++ already on this machine (`C:\RBuildTools\4.3`). Binaries go to `*/bin/` (git-ignored).

```powershell
.\build.ps1
```

## Run the comparison protocol (owner starts this)

Four arms (A and SA461 from H2-461; C and SA from scratch) × 5 seeds × 300 s, 8 at a time:
about 100 CPU-minutes and ~13 minutes wall time. Results go to `runs/<stamp>/` (git-ignored),
with `summary.md` at the end. Any board ≥462 is flagged as a candidate record.

```powershell
.\run_compare.ps1
```

```powershell
.\run_compare.ps1 -Seconds 2 -Seeds 1
```

The second line is a 2-second smoke run. Single solver runs, from `work/`:

```powershell
.\A-assign\bin\assign.exe --time 60 --seed 1 --out runs
```

Options are listed in the header comment of each `.cpp`.

## Smoke-test results, 23 Dec 2026 (seconds-long runs, not the protocol)

| Arm | Time | Best | Notes |
|---|---:|---:|---|
| A from 461 | 10 s | 461 | ~9k assignment steps/s; 80 distinct ≥460 boards visited; no 462 |
| C from scratch | 10 s | 453–456 | over 8 seeds/settings; ~20M nodes/s |
| SA from random | 10 s | 414 | |

C settings were chosen from these quick runs (seed 1–3 only). Frame-first order reached only 435–437 and
breaks from position 180 reached 444, so the defaults are row order, break start 200, budget 48. These
are dev seeds. Use different seeds, or treat the protocol seeds as tuning data, when judging C.
