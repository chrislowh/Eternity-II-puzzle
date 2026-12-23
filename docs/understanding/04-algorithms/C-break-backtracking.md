# Solver C: backtracking with a scheduled break budget

Code: `work/C-breaks/breaks.cpp` (revision 2).

## Idea in plain words
Fill the board cell by cell in a fixed scan order, choosing tiles that match everything already placed, and backtrack when stuck. Near the end exact matching becomes impossible, so the search may accept a limited number of mismatches ("breaks"), **only late**, following a schedule. Each time it completes a board it tightens the budget, then it restarts with new random orderings.

## Pseudo-code
```
order ← scan order (default "verhaard")
allowed(depth) ← break schedule (linear from break-start to 256, total = budget)
dfs(depth, breaks_used):
    cell ← order[depth]
    for each candidate (tile, rotation) fitting the placed neighbours, in random order:
        m ← mismatches it creates          # −1 if illegal: used tile, held-back good tile, frame-join mismatch
        if breaks_used + m ≤ allowed(depth): place; dfs(depth+1, breaks_used+m); undo
    on completing depth 256: record board; budget ← (its mismatches − 1); rescale schedule
restart after `restart-nodes` nodes with new random orderings
```

## Why it works
Exact matching early keeps almost all joins correct. Late breaks let the search finish, where the remaining tiles no longer fit perfectly. Tightening the budget after each complete board pushes it towards better completions (02 §2.6). Rescaling the *whole* schedule on each find was the biggest single improvement: without it, tight budgets fell off a cliff and found no boards (05-difficulties).

## Cost and speed
Millions of nodes per second. A restart is capped at 5·10^7 nodes.

## Parameters (defaults, rev 2)
`--budget 30 --break-start 200 --restart-nodes 5e7 --stuck-only 1 --break-tries 3 --two-break-from 220 --frame-breaks 0 --save-good 20 --save-until 120 --order verhaard --slips linear --slip-scale 1`
- `frame-breaks 0`: never mismatch a join between two frame tiles (Verhaard's rule).
- `save-good 20 / save-until 120`: hold back 20 "good" tiles from the first 120 placements so that some flexible tiles remain for the end (Verhaard's heuristic).
- `stuck-only 1`: only try break placements when no exact fit exists.

## Results
| Version | Run | Best per seed (300 s) |
|---|---|---|
| rev 1 | `20261223-025126` | 456–458 |
| rev 2 | `20261223-032313` | 459 458 459 459 457 |
| rev 2 | `20261223-034018` | 459 458 459 459 457 |

## Failure modes
- Gets stuck at 457–459 alone. The last few points need non-local rearrangement, which A supplies.
- Frame-first or rows-first orders do worse (435–437 for frame-first).

## Literature
Verhaard's 467 write-up (late slips, at most 12 by depth 240, no frame-join breaks, tuned scan order, good-piece heuristic). Eternity2Puzzles.jl docs.
