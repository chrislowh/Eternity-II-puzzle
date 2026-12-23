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

## 2026-12-23 (later): first comparison run (`work/runs/20261223-025126/`)

**Observed** (4 arms × 5 seeds × 300 s; every best board re-checked by `independent_check.py`, all agree)
- No 462 in any arm.
- A from H2-461: 461 in every seed. It visited 390–594 distinct boards scoring ≥460 per run (2,316 in total), against 10 for low-temperature SA from the same start. A moves across the 460/461 plateau far more widely, but never climbed above it.
- C from scratch: 456–458 (median 457, best 458 at 67 s). No run reached 460. Seeds 1–3 were also used for tuning.
- SA from random: 423–428. Best scores still came late (200–240 s), so this baseline is untuned and probably under-converged.

**Proposed**
- C: Verhaard-style changes (no frame–frame breaks, finish the last rows column by column, save "good" tiles for late). A: start from C's 457–458 boards, i.e. a different basin, and not only from H2-461.

## 2026-12-23 (later): solver C revision 2

**Built**
- C now uses Verhaard's scan order, forbids frame–frame breaks, holds back 20 flexible tiles until position 120, and rescales the whole break schedule after each find. These are the new defaults. The old behaviour is still available through options.

**Observed** (30 s runs on dev seeds 11–22 only; protocol seeds 1–5 untouched)
- Old defaults: 443–447. New defaults: 456–459 on seeds 19–22. 30 s now matches what 300 s gave before (456–458).
- Rescaling the schedule after each find was the biggest single gain (452–453 → 455–457). Budgets of 20 or below, and Verhaard's 12-break array, found no complete board in 30 s.
- A **459** from scratch (seed 22, 26 s) passes `independent_check.py`. Saved as `work/C-breaks/boards/C-459-seed22-20261223.json`. It is not a record, but it is a second basin near the record.

**Proposed**
- Re-run the protocol with the new C. Run A from the 459 board.

## 2026-12-23 (later): protocol run of C rev 2 and A from 459 (`work/runs/20261223-032313/`)

**Observed** (5 seeds × 300 s; every best board passes `independent_check.py` with a matching score)
- No 462. No run beat 461.
- C rev 2 from scratch: 459, 458, 459, 459, 457 (median 459), against 456–458 (median 457) for C rev 1 on the same seeds. No run reached 460.
- A from the C-459 board: 460 almost immediately (t ≈ 0 s), then stuck. All 5 seeds produced the same first 460 board, and each run saw only 7–24 distinct ≥460 boards, against 390–594 per run from H2-461. The new basin is a small plateau at 460.
- The 460 is saved as `work/A-assign/boards/A-460-from-C459-20261223.json`. It is a second, independent 460 basin, built from scratch, not derived from H2.

**Interpretation (proposed)**
- C and A combine well. C builds a new basin at 457–459 and A adds one or two points straight away. A pipeline that feeds many C boards into A in a loop may reach 461+ in several independent basins. That is the natural next experiment.

## 2026-12-23 (later): C→A loop built

**Built**
- `work/CA-pipeline/pipeline.py`: each worker repeats C (fresh seed, default 60 s), then A (default 15 s) from C's best board. Each cycle is an independent basin. Also available as arm `CA` in `run_compare.ps1` (one worker, equal time with the other arms).

**Observed** (smoke runs only)
- 28 s, 2 workers, C 10 s / A 3 s: 4 cycles. A added +1, 0, +2 and 0 points to C's boards. Best 459.
- The CA arm runs end to end through `run_compare.ps1` and its board passes `independent_check.py`.
- Found `work/runs/20261223-024958/`: a full protocol run not started by this session, overlapping the one that was. Its results match (A 461, C ≤458, SA ≤428, no candidates). Left untouched.

**Proposed (awaiting owner run)**
- CA against C at equal time (`.\run_compare.ps1 -Arms CA,C`), then a longer multi-worker CA run counting independent 460/461 basins.

## 2026-12-23 (later): run logging

**Built**
- `run_compare.ps1` now writes `runs/<stamp>/manifest.json`: git commit, uncommitted code files, SHA-256 of each binary used, the exact command line per arm and seed, and an optional `-Note`.
- `collect.py` adds or replaces one row per run in the git-tracked ledger `work/RUNS.md`. `-NoLedger` skips this for smoke tests.
- Backfilled the three existing runs with manifests marked `inferred` (`~eb3e116`, `~eb3e116`, `~cbfff69`). Their `summary.md` files were unchanged byte for byte by re-collecting. A 4 s smoke run checked the full path, and was then removed together with its ledger row.

## 2026-12-23 (later): **462**, new project record

**Proved / verified**
- `reviews/2026-12-23-record-462/CA-462-20261223.json` scores **462** (235 H + 227 V, 18 mismatches) and is legal with the official starter. Three independent checkers agree: C++ `e2::check`, `independent_check.py`, and the original handoff `verify.py` (`[462]`). Details and hashes are in `VERIFY.md`.
- It is a separate basin from H2-461: 253 of 256 cells differ. It was built from scratch.

**Observed** (run `20261223-034018`, commit `6f7660a`, CA against C at 5 × 300 s)
- CA: 462, 459, 461, 458, 459 (median 459). Two of five seeds reached 460+, and one of them reached 461 in its own basin. C alone: 459, 458, 459, 459, 457, with none reaching 460.
- A's gain per C board ranged from 0 to +4 (mean about +1.6 over 14 cycles). The 462 came from A turning a 458 into a 462 by changing 24 cells. That is far outside the ≤3-tile moves of the earlier floor-457 certificate.
- One 300 s worker produced 4 independent basins. More workers or more time means more chances.

**Interpretation**
- The bottleneck was search geometry, not scarcity, as the review predicted. Building fresh basins and polishing each one exactly beat deep searches around a single board.

## 2026-12-23 (afternoon): run 034018 was paused by standby; phase 0 of the autoloop

**Observed**
- Run `20261223-034018` (CA vs C) was paused by **Windows Modern Standby** from 03:44:42 to 03:47:27 (System log, Kernel-Power 506/507). That was ~264 s into a 300 s run, so every process reports ~430 s elapsed. Both arms were paused together, so the comparison stays fair at ~264 s of compute each. The 462 was found at 150 s, before the pause, so the record is unaffected.
- Fix: `work/autoloop/hunt.ps1` and `race.ps1` now keep the PC awake while they run (`keepawake.ps1`, SetThreadExecutionState). `race_decide.py` rejects races where a run overran its time limit.

**Built (phase 0 of `work/AUTOLOOP_PLAN.md`)**
- `work/CHAMPION.md`, `work/experiments/` (template, card 000, backlog), `work/autoloop/` (state, budget log, frozen champion, hunt, race, candidate scanner, agent prompts), and `docs/understanding/` chapters 00–07.

## 2026-12-23 (evening): daytime hunt and three rejected cycles

**Observed**
- Daytime hunt `work/runs/20261223-140014-hunt` (14:00–19:00, 6 cores, champion CA pipeline): 1,434 rounds. A's best per round: 462 ×10, 461 ×59, 460 ×181, 459 ×421. No 463 (`scan_candidates.py`: 2,874 boards scanned). The first 462 (`best-HUNT-A-w5c1-seed100405001.json`, 232 H + 230 V) differs from the record 462 in 251 cells. The other nine were not compared with each other. All six workers produced at least one 462.
- Three Improver cycles, all **rejected**. The champion is unchanged.

| Card | Idea | Champion sum | Challenger sum | Race |
|---|---|---:|---:|---|
| [001](work/experiments/001-c30-a15.md) | C 30 s / A 15 s time split | 2764 | 2761 | `20261223-140654-race` |
| [002](work/experiments/002-region-resolve.md) | Exact region re-solve after A (proposal B, first slice) | 2759 | 2759 | `20261223-194418-race` |
| [003](work/experiments/003-top-row-breaks.md) | C breaks confined to the top rows (`--break-rows`, breaks from scan position 205) | 2763 | 2756 | `20261223-233651-race` |

- 002: the exact window search only finishes up to 4×4. 5×5 and larger never finished within 10–20M nodes. On 36 boards, 5 s more of plain A improved 11 boards (+17), against 2 (+2) for 4×4 region moves. So **A has not converged at 15 s**.
- 003: the champion already puts all its breaks in rows 0–3 (no breaks before scan position 200). Every stricter setting made C worse or stopped it finishing boards.
- The owner moved region re-solve and top-row breaks to the top of the backlog before cycles 002 and 003 (`d6876bf`).

**Proposed**
- The method plateaus at 462: about one 462 per 30 minutes on 6 cores, and nothing higher. More hunting time alone is unlikely to give 463.
- The cheapest lead is a longer A stage (backlog item 11), from 002's finding. Bigger leads: a stronger exact solver for 5×5–7×7 windows (item 9), and region moves inside A (item 10).
- Rule change: from now on, every cycle the owner starts by hand writes its own JOURNAL entry (`work/autoloop/prompts/improver.md`, step 7.5). These three cycles ran outside the night schedule, so none of them wrote one.

## 2026-12-24 (owner-requested cycle 004)

**Proved** (by the protocol, narrowly)
- A longer A stage is the new champion: C 60 s + A 30 s ([card 004](work/experiments/004-a30.md)). Two 6-seed races gave +1 each (`20261224-004109-race`, 2764 vs 2763; `20261224-010204-race`, 2765 vs 2764). Pooled, that is 5529 vs 5527, exactly the +2 margin.

**Observed**
- The challenger polished 72 basins against the champion's 96 and got the same number of 460+ results (22 each), plus one more 461 (8 vs 7). Mean A gain rose from +1.33 to +1.60.
- Dev check on 30 C boards: A for 15/25/35 s gives 2/6/8 boards ≥460.
- Two more 462s (seeds 1029 and 1034, the same boards in both arms) differ from the record in 253-254 cells. Still no 463.

**Proposed**
- The adoption is within seed noise. The 03:30 hunt now runs `a_time 30`, so its per-round rates are a free extra check against the 14:00-19:00 hunt (10 × 462 in 1,434 rounds).
- Next: an A stage of 40-45 s, or longer A only on C boards ≥458 (backlog item 15).
