# 002: Region re-solve after A (first slice of proposal B)

| | |
|---|---|
| Date | 2026-12-23 |
| Agent | Improver cycle (owner-requested evening run; the 03:00-22:00 time rule was waived for this cycle only) |
| Branch / commit | `auto/002-region-resolve` / `e4fea3a` (not merged) |
| Status | **rejected** |
| Tokens | weekly plan 13% → 13% (from `autoloop/budget.jsonl`; the tool reports whole percents) |

## Hypothesis
A's Hungarian moves only re-place non-adjacent cells, so an A board can still be improvable by re-arranging a block of touching cells. Taking the board A ends with, freeing a k×k window around a cluster of mismatches and re-solving it exactly with everything outside fixed should sometimes find a better block. Source: backlog item 1 (review 2026-12-23 §4B), moved to the top by the owner.

## Change
`A-assign/assign.cpp` only. New `struct Region` and options (all off by default, so `assign` behaves as before with `--rtime 0`):
- `--rtime R`: the last R seconds of the run (capped at half of `--time`) go to region moves on the run's best board. `--rmin S` skips that phase (the run then ends early) when the best board is below S.
- A move picks k in `[--rkmin, --rkmax]` (defaults 4 and 5, k at most 7), then a k×k window weighted by (mismatched joins touching it)². It frees the window's tiles (the starter cell stays fixed) and re-places them by depth-first branch and bound. Cells are placed in rings from the outside in, candidates cheapest first, and bitsets index candidates by side colour. Two lower bounds prune: the per-cell minimum mismatch against known neighbours (capped at 2), and the colour-supply deficit. The search is capped at `--rnodes` nodes (default 10⁶) and by the run's deadline. It keeps the best arrangement found, which is never worse than the original. `--rdrift 1` also accepts a different equal-score arrangement (off in the race).
- The summary JSON gains `a_best`, `r_ran`, `r_windows`, `r_improved`, `r_drifted`, `r_exhausted` and `r_nodes`. The pipeline doesn't keep them yet.

Challenger (`autoloop/challenger/002/challenger.json`): champion C binary, new A binary, `c_time 60`, `a_time 20`, `a_args "--rtime 5 --rmin 459 --rkmin 4 --rkmax 5 --rnodes 1000000"`. So A gets the same 15 s as the champion, then 5 s of region moves when A's board is ≥459. Otherwise the A run ends at 15 s, as in the champion.

Code review (low): no important issues.

## Measurements before the race (scratch, not a protocol run)
- Search speed on the 462 record board: 3×3 windows are always exhaustive (~400 nodes, ~10k windows/s). 4×4 windows are exhaustive in about 23 of 25 cases (~1M nodes, ~0.3 s). **5×5 and larger never finished** inside 10-20M nodes, even with both lower bounds. So "exact" holds only up to 4×4 here; 5×5 is a truncated search.
- No region move improved the record 462 at any k from 3 to 7.
- On 36 A-polished boards from race 001 (456-462), 5 more seconds of each variant gave:

| variant | boards improved | total gain |
|---|---:|---:|
| region 4×4, exact | 2 | +2 |
| region 4-5, 10⁶ nodes | 1 | +1 |
| plain A restarted for 5 s | 11 | +17 |

A third quick sweep (3×3/4×4 on 60 boards) improved 1 of 60. A's local optima are already almost 4×4-optimal, and spending the same time on more A does far better.

## Smoke test
Build had zero warnings. Pipeline smoke (20 s, `--c-time 8 --a-time 4 --seed 7`): exit 0, best 458, `independent_check.py` agrees (458). Region moves were also run directly on the record board and on 60+ A boards; every new best passed the `Recorder`'s legality and score check.

## Race
`autoloop/race.ps1` run `20261223-194418-race`, seeds 1011-1016, 600 s per seed, 6 at a time (no hunt running).

| arm | seeds | best scores | sum | basins ≥461 |
|---|---|---|---|---|
| champion | 1011-1016 | 460 460 460 459 460 460 | 2759 | 0 |
| challenger | 1011-1016 | 460 460 460 459 460 460 | 2759 | 0 |

All best boards match the checker. Per basin: champion 48 basins, 48 polished, 23 ≥459, 8 ≥460, total A gain +52. Challenger 48 basins, 43 polished (its longer cycle left the last basin of some seeds unpolished), 21 ≥459, 7 ≥460, gain +47. Both arms share C seeds, so most basins are the same C board. No basin of the challenger went above its champion twin, so the region phase converted no 459/460 into a higher score.

## Decision
**Rejected.** The sums were equal (2759 vs 2759), and adoption needs +2. Not borderline, so no confirmation race.

**Observed:** an exact 4×4 re-solve (and a truncated 5×5 one) almost never improves an A board, and 5 s of extra A beats it by about 10×. Exact re-solve of 5×5-7×7 windows, as the review proposed, needs a much stronger search than plain branch and bound with these bounds.

## Failures
None. Exit code 1 is the race script's normal "reject".

## Follow-ups (added to the backlog)
- Longer A stage: plain A restarted on the best board gained +17 on 36 boards in 5 s, so A isn't converged at 15 s (overlaps item 3's 90/20 split).
- A stronger exact solver for 5×5-7×7 windows (e.g. colour-pair matching bounds, a DLX/SAT formulation with a mismatch budget, or CP-SAT outside this toolchain). Only worth it if it can prove 6×6 windows optimal in well under a second.
- Region moves interleaved inside A (on A's stalls, followed by more A), with `--rdrift 1` so equal re-arrangements open new A moves.
- Have the pipeline record A's extra summary fields (`r_improved` etc.), so a race shows how often the region phase acts. This is a tool change, which needs the owner.
