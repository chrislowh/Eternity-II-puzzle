# C→A pipeline (champion since 2026-12-23)

Code: `work/CA-pipeline/pipeline.py`. Settings: `work/autoloop/champion/champion.json`.

## Idea in plain words
Alternate the two strengths: C builds a **fresh basin** (a new 457–459 board from scratch), then A **polishes it exactly**. Repeat with a new seed. Each cycle is an independent lottery ticket for a high score.

## Pseudo-code
```
for cycle = 0, 1, 2, … until time is up:
    c_board ← C(seed = seed·100000 + worker·1000 + cycle, time = c_time)
    a_board ← A(start = c_board, same seed, time = a_time)
    record the best; log the cycle (C score, A score, distinct ≥460)
```

## Why it works
03-landscape §3.1–3.2: the old basin was closed, A converges per basin, and C produces new basins cheaply. So diversity comes from C and the last points come from A.

## Parameters
`c_time 60`, `a_time 15` (seconds); `--workers` runs independent workers in parallel.

## Results
| Run | Arm | Best per seed (300 s) |
|---|---|---|
| `20261223-034018` | CA | **462** 459 461 458 459 |
| `20261223-034018` | C alone | 459 458 459 459 457 |

## Failure modes and next steps
About 4 cycles per 300 s worker. Time split and selective polishing haven't been tuned yet (backlog items 1–3).
