# Simulated annealing baseline

Code: `work/SA-baseline/anneal.cpp`. A deliberately simple reference point.

## Idea
Random swaps and turns, accepted by the Metropolis rule at a temperature that cools geometrically from `t0` to `t1`.

## Parameters
`--t0 1.2 --t1 0.08 --cycle <time limit> --start random|file`

## Results
| Start | Run | Best per seed (300 s) |
|---|---|---|
| random | `20261223-025126` | 423–428 |
| H2-461 (t0 0.5) | `20261223-025126` | 461 (no improvement) |

## Takeaway
Single-tile moves with random acceptance are far from competitive (≈ 30 points below C from scratch). This shows how much the structure of A and C matters.
