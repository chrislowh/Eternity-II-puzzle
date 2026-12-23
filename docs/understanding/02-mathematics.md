# 2. Mathematics: size, hardness and the shape of the score

*Depth: intuitive, with the key formulas. Proofs are cited, not reproduced.*

## 2.1 Search-space size [Literature + Proved]
With the frame forced and the starter fixed, a legal board chooses:
- an arrangement of the 4 corner tiles over the 4 corners (4!) and of the 56 edge tiles over the 56 edge cells (56!), each in its single legal orientation;
- an arrangement of the 195 free interior tiles over the 195 free interior cells (195!), each with 4 rotations (4^195).

$$N = 4!\cdot 56!\cdot 195!\cdot 4^{195} \approx 1.1\times 10^{557}$$

(Computed: log10 N = 557.05. Without the starter it would be 4!·56!·196!·4^196 ≈ 10^560.) Exhaustive search is impossible. Brendan Owen estimated a full backtracking search at about **2 × 10^47** steps. [Literature: RULES.md §5]

## 2.2 How many solutions? [Literature]
Treat each join as matching independently with probability $p$, set by colour frequencies. The expected number of perfect boards is then

$$E[\#\text{solutions}] \approx N \cdot \prod_{\text{joins}} p_j \approx 10^{557}\cdot (0.057)^{420}\cdot(0.19)^{60}$$

Naive variants of this land near **1** (between 0.02 and 16). Owen's refined model, which accounts for tile-level structure, gives about **14,700**. The designers aimed for a puzzle with very few solutions. Either way, *a solution is a needle*.

## 2.3 High partial scores are plentiful [Literature + Conjecture]
The same independence model gives the expected number of boards with exactly *s* matches, as a binomial-like tail (`reviews/2026-12-23/score_count_estimate.py`):

| score | log10 expected boards |
|---|---:|
| 461 | 46.6 |
| 462 | 44.1 |
| 467 | 30.9 |
| 470 | 22.6 |

Two lessons, robust to the crudeness of the model:
1. **Each extra point near 461 is about 300× rarer.** So progress per point gets harder geometrically.
2. **Boards at 462–470 still number 10^20–10^44.** The obstacle is not that good boards are scarce. It is that a search cannot *walk* to them. [Conjecture, consistent with all our observations: 03-landscape.md]

## 2.4 Why the score landscape is rugged
- **Moves are coupled.** Moving one tile changes up to 4 joins of that tile and up to 4 joins at its destination. A useful rearrangement usually needs several tiles to move together. Single-tile moves almost always lose points.
- **Local barriers.** Around the old 461 board (H2-461), every path of moves involving at most 3 tiles at a time must dip to **≤ 457** before it can reach anything ≥ 462. [Proved under that move set: the handoff's floor-458 closure certificate, reviewed in `REVIEW.md` §2] A barrier of 4+ points is exactly what the counting model predicts on such a landscape.

## 2.5 The key trick behind solver A: exact assignment [Proved]
Choose a set $S$ of cells, **no two adjacent**, all of the same type (interior, edge or corner). Lift their tiles out. Every join of a hole in $S$ is now with a *fixed* neighbour outside $S$. So the score of putting tile $t$ in hole $h$, with its best rotation, is a number $w(t,h)$ that **doesn't depend on where the other lifted tiles go**. The best way to put the tiles back is therefore a **linear assignment problem**:

$$\max_{\pi} \sum_{h\in S} w(\pi(h), h)$$

The Hungarian algorithm solves it *exactly* in $O(|S|^3)$. With $|S|$ up to ~96, one step considers about $96! \approx 10^{150}$ combinations at once. That is the large coordinated move that small-move searches lack. [Literature: Schaus & Deville, CP + VLNS for Eternity II]

## 2.6 Why constructive search with breaks works (solver C) [Literature + Observed]
A backtracking search that places tiles in scan order and demands exact matches runs out of options near the end, where the remaining tiles are "whatever is left". Allowing a budget of mismatches **late** (none early, a few in the last rows) lets the search complete a board while keeping almost all joins exact. Verhaard's 467 used at most 12 mismatches, all allowed only after depth 193, and never on joins between frame tiles. [Literature] Our solver C follows the same idea (04-algorithms/C-break-backtracking.md).

## 2.7 Complexity [Literature]
Edge-matching puzzles are NP-complete in general (Demaine & Demaine 2007). That gives no route to a fast exact method, and it is why every practical approach is heuristic.
