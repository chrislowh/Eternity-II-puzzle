# Solver A: very large neighbourhood search by exact assignment

Code: `work/A-assign/assign.cpp`.

## Idea in plain words
Take a good board. Lift out up to ~96 tiles from cells that don't touch each other, all of one type. Then put them back in the **best possible arrangement**, computed exactly. Repeat with a different set of cells. When nothing improves for a while, "kick" the board with a few random swaps and turns near mismatches, and continue.

## Pseudo-code
```
board ← start board
loop until time is up:
    type ← interior (76%) | edge (22%) | corner (2%)
    k ← random in [kmin, kmax]
    S ← k random pairwise non-adjacent cells of that type, biased towards cells with mismatches
    w(t, h) ← best gain of tile t in hole h over its rotations (neighbours outside S are fixed)
    π ← Hungarian(−(1024·w + small random noise))        # exact, random tie-break
    apply π; if score is a new best: record it (self-checked)
    if no improvement for `stall` steps: kick (≈6 swaps/turns near mismatches)
    accept the new base board if score ≥ best − `accept`
```

## Why it works
See 02-mathematics §2.5. Non-adjacent holes make the placements independent given the fixed surroundings, so the optimum over all k! placements is an assignment problem, solved exactly in O(k³). The small random noise breaks ties among equal-score placements, which lets A *drift* across plateaus of equal score instead of getting stuck.

## Cost and speed
One step is O(k²) to build w (×4 rotations) plus O(k³) for the Hungarian algorithm. With k ≤ 96 that is well under a millisecond, so thousands of steps per second.

## Parameters (defaults)
`--kmax 96 --kmin 8 --stall 300 --accept 2 --kick 6 --threshold 460`. The type split (76/22/2) is fixed in code.

## Results
| Start | Run | Result |
|---|---|---|
| H2-461 | `20261223-025126` | 461 in 5/5 seeds; 2,316 distinct ≥ 460; no 462 |
| C board 459 | `20261223-032313` | 460 in 5/5 seeds, the same board each time |
| fresh C boards (inside CA) | `20261223-034018` | +0 to +4 per board; **458 → 462** |

## Failure modes
- Can't move two *adjacent* tiles in one step, and can't mix types. Coordinated changes need several steps.
- Converges to the same local optimum from the same start (3.2), so it has no diversity of its own.

## Literature
Schaus & Deville, "Hybridization of CP and VLNS for Eternity II" (JFPC 2008).
