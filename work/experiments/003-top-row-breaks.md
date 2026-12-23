# 003: Breaks confined to the top rows (first slice)

| | |
|---|---|
| Date | 2026-12-23 |
| Agent | Improver cycle (owner-requested evening run; the 03:00-22:00 time rule was waived for this cycle only) |
| Branch / commit | `auto/003-top-row-breaks` / `891f529` (not merged) |
| Status | **rejected** |
| Tokens | weekly plan 13% → 14% (from `autoloop/budget.jsonl`; the tool reports whole percents) |

## Hypothesis
Now that A cleans up the breaks C leaves, C could confine its breaks even more tightly to the last-filled top rows (Verhaard's slip-array idea). The rest of the board would then be break-free and of higher quality, and A would repair the top. Source: backlog item 2, moved up by the owner.

## What the champion already does
In Verhaard's scan order, rows 15-4 are positions 0-190 and the top four rows are positions 191-254. The champion's linear schedule allows no break before position 200, so **all of its breaks are already in rows 0-3**. The first slice therefore tested stricter confinement than that.

## Change
`C-breaks/breaks.cpp`: new option `--break-rows R` (default 15, no effect). With it, a placement may break contacts only at cells in rows 0..R, and cells below row R must match every placed neighbour. Code review (low): no important issues.

## Dev-seed sweep (C alone, 30 s, seeds 11-16, not a protocol run)

| C setting | best per seed | deepest position |
|---|---|---|
| champion (break-start 200, budget 30) | 456 456 456 457 457 457 | 255 (complete) |
| `--break-rows 2` | no complete board | 231-239 |
| `--break-rows 1` | no complete board | - |
| `--break-rows 2 --budget 36` / `--restart-nodes 5e6` / `--save-good 0` | no complete board | 227-240 |
| `--break-start 191` | 453 453 454 454 454 454 | 255 |
| `--break-start 195` | 455 455 456 456 456 457 | 255 |
| `--break-start 205` | 454 455 456 456 457 457 | 255 |
| `--break-start 210` | one board (452), the rest incomplete | 206-255 |
| `--break-start 220` | no complete board | 206-210 |
| `--slips verhaard --slip-scale 2` | no complete board | 250-252 |
| `--slips verhaard --slip-scale 2.5` | one board (450) | 251-255 |
| `--break-start 190 --budget 36` | 453 454 454 454 455 455 | 255 |

The break-free search reaches only about position 206-210 (its deepest exact position), so the champion's 200 sits right at the edge. Making row 3 exact blocks the search where Verhaard's order fills the top-right block (row 3, columns 12-15, around position 227-235): few tiles are left there, so exact fits run out. Starting breaks later, or using a scaled Verhaard array, gives fewer or no complete boards. Starting earlier, or a bigger budget, gives lower C scores.

## Race
The nearest variant that still completes boards, with breaks still confined to rows 0-3: `c_args "--break-start 205"` on the champion's binaries (`autoloop/challenger/003/challenger.json`). Smoke test: exit 0, best 458, `independent_check.py` agrees.

`autoloop/race.ps1` run `20261223-233651-race`, seeds 1017-1022, 600 s per seed, 6 at a time.

| arm | seeds | best scores | sum | basins ≥461 |
|---|---|---|---|---|
| champion | 1017-1022 | 461 461 460 460 461 460 | 2763 | 3 |
| challenger | 1017-1022 | 459 460 460 458 460 459 | 2756 | 0 |

Per basin (48 each): champion C mean 457.2, 12 C boards ≥458, 12 basins ≥460. Challenger C mean 456.1, 2 C boards ≥458, 5 basins ≥460. All best boards agree with the checker.

## Decision
**Rejected.** Sum 2756 against 2763, and adoption needs 2765. Not borderline, so no confirmation race.

**Observed:** with this C, confining breaks more tightly than the champion does makes C's boards worse, or stops it completing at all, and A can't make up for that. The C boards ≥458 that drive the 460+ results (see 001) became rare.

## Failures
None. Exit code 1 is the race script's normal "reject".

## Follow-ups (added to the backlog)
- A scan order built for top-row breaks: fill row 3 completely (left to right) before the rest of the top rows, and end on an interior block rather than the top-right corner, so a row-restricted break rule doesn't block at the top-right.
- Verhaard's other heuristics, which his slip array depends on (his own array, max 12, never completes here without them): fit-count look-ahead, and a "good piece" rule stronger than `--save-good`.
- Loosen C, not confine it: more break tries per position (`--break-tries 0`) or two-break placements earlier, accepting messier C boards in the top rows that A then cleans. This is the opposite direction to this card, and wasn't tested.
