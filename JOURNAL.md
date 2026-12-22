# Research journal

## 2026-12-23

**Proved / verified**
- H2-461 independently re-verified: legal, 461 (236 H + 225 V), 19 mismatches, starter at index 135 = 552. `data.csv` consistent with the official inventory (4/56/196 tiles, 5 + 17 colours, all counts even). ZIP hashes all matched.

**Observed**
- 15.47M indexed boards in the H521 run produced no score above 461. This suggests the current basin is a dead end for small moves.
- The published best partial scores are 467 (Verhaard, 2008) and 470. The project is 6–9 points behind them.

**Proposed (awaiting approval)**
- Backtracking with a mismatch budget; exact assignment over non-adjacent cells (Schaus & Deville); exact region re-solve. Bounded 5-minute comparison against annealing. See `reviews/2026-12-23/REVIEW.md`.

**Open check**
- Confirm the starter-cell label: the handoff says "I8"; index 135 needs checking against the official clue sheet.

**Housekeeping**
- Project made its own git repository. Handoffs moved unchanged into `archive/`. Review moved to `reviews/2026-12-23/`.

## 2026-12-23 (later): solvers A and C built in `work/`

**Built** (C++, Rtools g++; see `work/README.md`)
- A: exact-assignment VLNS from a board file (Hungarian over up to ~96 non-adjacent same-type cells, random tie-breaks, ILS kicks).
- C: row-major backtracking with a scheduled break budget, from scratch.
- SA baseline (swaps + turns, from random or from a board), and `run_compare.ps1` for the 4-arm × 5-seed × 300 s protocol with independent re-check of every best board.

**Observed** (smoke runs of ≤10 s only, not the protocol)
- A from H2-461: stays at 461 in 10 s (~9k steps/s, 80 distinct ≥460 boards). No 462.
- C from scratch: 453–456 in 10 s across seeds and settings. Row order beat frame-first (435–437). Breaks need to be late: start 200 completes boards, 180 is worse (444), 215 found none.
- SA from random: 414 in 10 s.
- All smoke boards pass `independent_check.py` with matching scores.

**Proposed (awaiting owner run)**
- Run `work/run_compare.ps1` (≈100 CPU-min, ≈13 min wall). C's defaults were tuned on seeds 1–3, so its protocol results on those seeds are not clean holdout.

## 2026-12-23 (later): starter check closed; rules primer

**Proved / verified**
- Starter convention settled: rows are lettered A–P from the top and columns numbered 1–16, so I8 = row 9, column 8 = index 135. The official orientation of tile #139 becomes code 552 in our conventions. H2-461 is starter-legal. Evidence: Eternity2Puzzles.jl (commit 951e3b3) matches our `data.csv` tile-for-tile, and Verhaard's coordinate system agrees. Reproduce with `reviews/2026-12-23-rules/starter_check.py`.
- H2-461 contains none of the four optional clue-puzzle hint tiles (N3, C14, N14, C3). That is allowed by the rules.

**Not done**
- The archived official booklet was not read: the fetch tool was blocked and the browser action was refused. The conclusion rests on two agreeing secondary sources.

**Observed (literature)**
- Verhaard's 467 solver allows breaks only late (1 by depth 193, rising to 12 by depth 240), never breaks frame–frame edges, and tunes the scan order to the target score. These are concrete next changes for solver C.

Primer for new owners: `reviews/2026-12-23-rules/RULES.md`.
