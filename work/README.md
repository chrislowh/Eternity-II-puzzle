# work/: new solver versions

Separate from the original H521 installation, which is untouched. Implements proposals A and C
from `reviews/2026-12-23/REVIEW.md` §4, plus an annealing baseline for equal-time comparison.

| Folder | Solver | Starts from |
|---|---|---|
| `A-assign/` | **A**: exact-assignment VLNS. Lifts out up to ~96 non-adjacent tiles of one type and re-places them optimally (Hungarian algorithm, ties broken at random), with iterated-local-search kicks near mismatches | a board file (default H2-461) |
| `C-breaks/` | **C**: backtracking in Louis Verhaard's scan order. No mismatches before position 200, then a linearly rising "break" budget that is rescaled after each find. Frame-to-frame contacts never break, and 20 flexible tiles are held back until position 120. Random restarts | scratch |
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

### C, revision 2 (23 Dec 2026, after the first protocol run)

The first protocol run (`run_compare.ps1`, 5 × 300 s) gave the old C 456–458. Revision 2 adds four things from
Verhaard's 467 solver and the Eternity2Puzzles.jl notes:
- his scan order, so the search does not end on a frame row;
- no breaks between frame tiles;
- holding back flexible tiles until later;
- rescaling the whole break schedule after each find.

It was tuned only on dev seeds 11–22, so protocol seeds 1–5 stay clean.

| Setting (30 s runs) | Seeds | Best scores |
|---|---|---|
| Old defaults (rows, budget 48, frame breaks allowed) | 11–15 | 443–447 |
| Verhaard order, budget 30, before rescaling | 13–18 | 452–453 |
| + rescaling on each find | 16–18 | 455–457 |
| + hold back 20 flexible tiles (**new default**) | 19–22 | 456, 457, 457, **459** |
| Row order with rescaling, for reference | 19–22 | 454–455 |

The 459 (seed 22, 26 s; 21 mismatches, all in the top four rows) passes `independent_check.py` and is
kept as `C-breaks/boards/C-459-seed22-20261223.json`. It is a different basin from H2-461 and a candidate start
for A. Verhaard's own slip array (max 12 breaks) found no complete board in 30 s without his
heuristics, and neither did budgets of 20 or below.
