# 000: C→A pipeline (baseline champion)

| | |
|---|---|
| Date | 2026-12-23 |
| Agent | owner + Claude (interactive session) |
| Branch / commit | `main` / `6f7660a` |
| Status | **adopted (first champion)** |
| Tokens | not tracked (pre-loop) |

## Hypothesis
Solver C builds fresh, independent basins at 457–459. Solver A's exact re-placement adds 1–4 points to such boards. Cycling C→A should produce many independent chances at ≥462, which a deep search around one board (H2-461) had not.

## Change
`work/CA-pipeline/pipeline.py`: each worker repeats C for 60 s on a fresh seed, then A for 15 s from C's best board.

## Race
Run `20261223-034018` (see `work/RUNS.md`), 5 seeds × 300 s, against C alone.

| arm | seeds | best scores | median | reached 460 |
|---|---|---|---|---|
| C rev 2 | 1–5 | 459 458 459 459 457 | 459 | 0 |
| CA | 1–5 | **462** 459 461 458 459 | 459 | 2 |

## Decision
Adopted. It produced the project record **462** (`reviews/2026-12-23-record-462/`).

## Follow-ups
Tune the C/A time split; polish only good C boards; several A passes per basin (backlog items 1–3).
