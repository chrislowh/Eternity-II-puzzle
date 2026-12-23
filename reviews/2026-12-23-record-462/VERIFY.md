# New project record: 462/480 (`CA-462-20261223.json`)

Verified 23 Dec 2026. It supersedes H2-461 as the project best. H2-461 is kept unchanged.

## The board

| | |
|---|---|
| File | `CA-462-20261223.json`, SHA-256 `31f56c44e8c6a022e1ee30ad2719cf05a14ea8f08cdd34c1ef843e5630b5387e` |
| Score | **462 = 235 horizontal + 227 vertical**, 18 mismatches |
| Mismatches | All in the top four rows (0-based rows 0–3): (1,11)E (2,5)E (3,9)E (3,13)E (3,14)E (0,1)S (0,5)S (0,6)S (0,8)S (0,10)S (1,10)S (1,11)S (2,10)S (3,6)S (3,9)S (3,11)S (3,12)S (3,13)S |
| Starter | `board[135] == 552`: official tile #139 on I8, official orientation |
| Hint tiles | None of the four optional clue tiles are used (allowed by the rules) |
| Relation to H2-461 | 253 of 256 cells differ; only 5 tiles sit on the same cell. **A separate basin, built from scratch** |

## Verification: three independent checkers

| Checker | Origin | Result |
|---|---|---|
| C++ `e2::check` + `e2::score` (`work/common/e2.h`) | This session's solver code, run on every new best | legal, 462 |
| `reviews/2026-12-23/independent_check.py` | Written from scratch in the 2026-12-23 review (different rotation code, frame test, mismatch list) | `score 462 h 235 v 227`, 18 mismatches |
| `verify.py` from the original handoff ZIP (`verify461/`), run unmodified next to its own `data.csv` (byte-identical to ours, SHA-256 `f88f4fbc…`) | Previous project owner | `[462]` |

The starter orientation was also checked against Eternity2Puzzles.jl with `reviews/2026-12-23-rules/starter_check.py`: it matches.

## Provenance

| | |
|---|---|
| Run | `work/runs/20261223-034018/` (ledger row in `work/RUNS.md`): `run_compare.ps1 -Arms CA,C`, 5 seeds × 300 s |
| Code | commit `6f7660a` (clean). Binaries: breaks.exe `f56c5d9c…`, assign.exe `eaf288e8…`, pipeline.py `2bb87d84…` (from the run's `manifest.json`) |
| Arm / seed | `CA`, protocol seed 1, worker 0, cycle 1 (internal seed 100001), at 150 s |
| Step 1: C (revision 2), 60 s from scratch | `parent-C-458-seed100001.json`: 458 (checked independently) |
| Step 2: A, 15 s from that board | 462. A changed 24 cells. It visited 1,011 distinct boards scoring ≥460 |

Reproduce: run `work\CA-pipeline\pipeline.py` or `run_compare.ps1` at commit `6f7660a` with the same seed. The solvers are deterministic per seed, but the timing-based stage cut-offs mean an exact rerun is not guaranteed. The board file itself is the evidence.
