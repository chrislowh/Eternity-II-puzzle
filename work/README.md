# work/: new solver versions

Separate from the original H521 installation, which is untouched. Implements proposals A and C
from `reviews/2026-12-23/REVIEW.md` §4, plus an annealing baseline for equal-time comparison.

| Folder | Solver | Starts from |
|---|---|---|
| `A-assign/` | **A**: exact-assignment VLNS. Lifts out up to ~96 non-adjacent tiles of one type and re-places them optimally (Hungarian algorithm, ties broken at random), with iterated-local-search kicks near mismatches | a board file (default H2-461) |
| `C-breaks/` | **C**: backtracking in Louis Verhaard's scan order. No mismatches before position 200, then a linearly rising "break" budget that is rescaled after each find. Frame-to-frame contacts never break, and 20 flexible tiles are held back until position 120. Random restarts | scratch |
| `CA-pipeline/` | **C→A loop** (`pipeline.py`, Python stdlib). Each worker repeats: C for 60 s on a fresh seed, then A for 15 s from C's best. Every cycle is a new, independent basin | scratch |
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

C→A loop on its own, for example 8 workers for 10 minutes. That is long compute, so the owner starts it:

```powershell
py -3.13 CA-pipeline\pipeline.py --time 600 --workers 8 --seed 1 --out runs\ca
```

It writes every board, a per-cycle log `cycles-CA-s<seed>.jsonl`, and a final JSON line. That line counts
cycles, basins reaching 460 and 461, and A's gain per cycle. In `run_compare.ps1` it is arm `CA` (one worker,
so it is equal-time with the other arms):

```powershell
.\run_compare.ps1 -Arms CA,C
```

## How runs are logged

| Where | What | In git? | Written by |
|---|---|---|---|
| `runs/<stamp>/` | Everything about one run: `manifest.json` (git commit, uncommitted code files, SHA-256 of each binary, exact command line per arm and seed, note), `summary.md` (per-seed table, independent re-check, ≥462 flags), `results.jsonl`, per-run `.log` improvement timelines, every best board, CA `cycles-*.jsonl` | no (kept on disk) | `run_compare.ps1` + `common/collect.py` |
| [`RUNS.md`](RUNS.md) | Ledger: one row per run (code version, binary hashes, best and median per arm, candidates, checker result, note) | **yes** | `common/collect.py`, automatically |
| [`../JOURNAL.md`](../JOURNAL.md) | Interpretation: proved / observed / proposed | yes | by hand |
| git history | Code changes | yes | commits |

Label a run with `-Note "..."`. Use `-NoLedger` for smoke tests. Commit before a real run, so that its
ledger row shows a clean commit and not `+wip`. To rebuild a row, run `py -3.13 common\collect.py runs\<stamp>`.

## Watching runs: the viewer (`viewer/`)

    py -3.13 work\viewer\viewer.py              (opens http://127.0.0.1:8765 in your browser)
    py -3.13 work\viewer\viewer.py --port 9000 --no-browser

A small local web page, Python standard library only, read-only, listening on this PC only (127.0.0.1). It shows:
- every run in `runs/`, with the live one marked; that view refreshes every 5 s;
- a score-over-time chart, per-stream tables (each hunt worker or race seed), a score histogram, the top boards and the race decision;
- any board drawn with its edge colours, mismatched joins in red and the starter cell I8 marked; "follow live best" jumps to each new best board;
- a compare mode that outlines the cells where two boards differ;
- record boards from `../reviews/` and hunt candidates from `autoloop/candidates/`.

The solvers save a board once per round, so the view updates round by round (about every 75 s for the CA pipeline), not move by move. Its scores are for display; a record still needs the two independent checkers. `.claude/launch.json` lets the Claude app's browser pane start it as "viewer".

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

## The overnight improvement loop (`autoloop/`)

Plan and decisions: [AUTOLOOP_PLAN.md](AUTOLOOP_PLAN.md). Where things stand: [CHAMPION.md](CHAMPION.md). Ideas and results: [experiments/](experiments/).

| File | What it does |
|---|---|
| `autoloop/champion/champion.json` + `bin/` | The frozen current champion. The binaries are git-ignored; rebuild them from the recorded commit if missing |
| `autoloop/hunt.ps1` | Token-free hunt with the champion until a set time (default 07:00, 6 workers). Keeps the PC awake, logs to `RUNS.md`, scans every board and verifies anything ≥ 463 with all three checkers |
| `autoloop/race.ps1` | Champion against a challenger JSON, 6 fresh seeds × 600 s, then `race_decide.py` (adopt if the sum of bests is ≥ 2 higher). Never merges by itself |
| `autoloop/scan_candidates.py` | Rechecks the boards of a run; confirmed ≥ 463 boards go to `autoloop/candidates/` and `CANDIDATES_FOUND.md` |
| `autoloop/state.json`, `budget.jsonl` | Seed and experiment counters, token caps (25% until 2026-12-29 09:00, then 5%), per-cycle token log |
| `autoloop/prompts/*.md` | Self-contained instructions for the Improver (nightly), Scout (weekly), Scribe and Analyst |

**Register the nightly hunt (owner, once).** Run in PowerShell; no admin needed. It starts at 03:30, after the Claude improvement cycles, and stops at 07:00:

```powershell
$act = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument '-NoProfile -ExecutionPolicy Bypass -File "C:\Users\chris\OneDrive - King''s College London\Desktop\claude\Eternity II Project\work\autoloop\hunt.ps1" -Until 07:00 -Workers 6'
$trg = New-ScheduledTaskTrigger -Daily -At 03:30
$set = New-ScheduledTaskSettingsSet -WakeToRun -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit (New-TimeSpan -Hours 4)
Register-ScheduledTask -TaskName 'E2 nightly hunt' -Action $act -Trigger $trg -Settings $set
```

Remove it with `Unregister-ScheduledTask -TaskName 'E2 nightly hunt'`. Test it by hand with `.\autoloop\hunt.ps1 -Until <time 2 minutes from now> -Workers 2 -Note test`.

**Keep the PC awake.** Run `20261223-034018` was paused by Windows Modern Standby. The scripts now hold the PC awake while they run, but the PC must be awake when a job *starts*. Plug it in overnight, leave the lid open, and leave the Claude app open for the improvement cycles.
