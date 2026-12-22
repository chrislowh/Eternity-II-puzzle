# Independent review of the Eternity II project — 23 Dec 2026

Read-only review. No evidence, checkpoint or binary was modified. No compute run beyond seconds-long checks. The RAR archives (now in `archive/2026-12-23-handoff-send-second/`) were **not** extracted (2.1 GB); this review is based on the curated ZIP.

Separating **proved**, **observed** and **proposed** as the handoff asks.

## 1. Proved / independently verified here

- `best-H2-461.json` checked with a checker written from scratch (`independent_check.py`, different rotation code, frame test, explicit mismatch list), plus the original `verify.py` (Python 3.13: `[461]`).
  - Uses all 256 tiles exactly once, frame-legal, `board[135] == 552` (tile ID 138 zero-based = physical #139, rotation 0).
  - **461 = 236 horizontal + 225 vertical.** 19 mismatches, concentrated in rows 11–14 (zero-based), cols 5–6 and 11. Two others are at (2,6)S and (3,6)S.
- `data.csv` is consistent with the official inventory: 4 corners, 56 edges and 196 interior tiles. There are 5 frame colours and 17 interior colours, and every colour count is even.
- All 44 ZIP hashes in `SHA256SUMS.txt` matched.

**Small documentation issue to close.** The handoff calls index 135 "row 9, column 8 (I8)". Literally, I8 is column 9, row 8, which would be index 120 (top-origin) or 136 (bottom-origin). Index 135 is what many solvers use for the centre clue, and the board's frame orientation is self-consistent. Still, confirm once against the official clue sheet that the starter cell *and its rotation* match. If the convention were mirrored, the record would not be a starter-legal official board. This is a check, not a claimed error.

## 2. Critical evaluation of earlier conclusions

| Claim | Verdict |
|---|---|
| Floor-458 small-move closure from H2-461 contains no ≥462, so improvement by ≤3-tile moves must pass ≤457 | **Logically valid** given the enumeration and certificates (not recomputed here). Practical value is small. It constrains only path-following search with ≤3-tile moves from one basin. It says nothing about larger coordinated moves, other basins or constructive search. The handoff states this correctly. Later work nonetheless kept investing in exactly that neighbourhood. |
| "Two sacrifices necessary and sufficient" H2→461 | Valid under the stated move set. |
| GPU 1.20× end-to-end | Plausible and honestly caveated. A 1.2× gain on a search with no observed improvement since 461 does not change the outlook. |
| 15.47M indexed boards, 134,946 new endpoints ≥458, **zero ≥462** | Strongest piece of evidence in the project. Read it as **empirical evidence that the H2 basin and its neighbourhood are a dead end** for this move set, not as a capacity problem. Growing the index to 24M is unlikely to change the outcome. |
| "Frozen-neighbour gain estimates fail because moved neighbours interact" (`scaling/`) | Correct diagnosis. There is an **exact** remedy the project never used (§4A). |

**Key observation the project never confronts.** The published best partial score for this puzzle is **467/480** (Verhaard, prize-winning, 2008), and a later documented best of **470/480** exists. **461 is 6–9 points behind the state of the art.** None of the reports cite these figures or the methods behind them. The project is therefore not near a frontier where 462 is hard in absolute terms. It is stuck in a basin that a different method family escapes routinely.

## 3. Counting argument (crude, relative only) — `score_count_estimate.py`

Model: random frame-legal boards (~10^557 with the starter fixed), joins treated as independent with colour-frequency match probabilities. Interior joins match ≈ 0.057; frame joins ≈ 0.19.

| Score | log10 expected number of boards |
|---|---:|
| 461 | 46.6 |
| 462 | 44.1 |
| 467 | 30.9 |
| 470 | 22.6 |
| 480 | −9.4 (model known to be poor here; refined literature estimates are positive) |

Interpretation, robust to the crude model: each extra point is about 300× rarer near 461, yet boards at 462–470 are still astronomically numerous. **The obstacle is search geometry, not scarcity.** A local barrier of 4+ points around one board is the expected situation on such a landscape. The fix is a method that does not walk short paths from one board.

## 4. Overlooked approaches (proposals, untested here)

**A. Exact assignment over many tiles at once (Schaus & Deville VLNS).** Choose a set S of cells with no two adjacent, e.g. one checkerboard colour, split by type (interior / frame / corner). Lift their tiles out. The score contribution of placing tile t at hole h with its best rotation then depends only on *fixed* neighbours. The joint optimum over all |S|! placements is therefore an assignment problem, solved exactly by the Hungarian algorithm in O(|S|^3) (|S| up to ~100, milliseconds). This is the exact fix for the interaction failure in `scaling/`. It moves up to ~100 tiles per step, far outside the certified ≤3-tile barrier. Literature: 458 from scratch quickly. The value here is as a new move type from the 460/461 archive, plus a perturbation (random independent set, remove k mismatched regions).

**B. Exact region re-solve (LNS).** Remove a connected region (5×5 to 7×7, or a 20–40-cell snake covering mismatches) and re-solve it optimally given the fixed boundary. Use DFS with matching-based bounds, or MILP/max-clique as in Salassa et al. 2017. This directly serves the research goal: which resources must move together? The answer is measured by region shape and size versus success rate. The current 4–8-tile probe with a 4,096-node cutoff is far too small.

**C. Constructive backtracking with a mismatch ("break") schedule.** This is the method family behind the 467-level results. Fill in a fixed scan order with exact matching up to depth d. Then permit at most b mismatches, with a schedule of *where and when* breaks are allowed, preferring late placements and frame or low-frequency colour pairs. Restart with randomised tile and colour orderings. The exact stacks here already reach 207–208 perfectly matched tiles. Allowing ~10–15 late breaks is the natural bridge to 465+. Of the three, this has the best evidence of reaching 462–470.

**D. Pause scaling the graph index.** Hold the scheduler and capacity work (H.5.x) until A–C have had a fair bounded test. The current scheduler diagnosis is real but second-order.

Suggested bounded protocol for owner approval. Implement A and C as a separate version, leaving H521 untouched. Run each for 5-minute foreground runs, 5 seeds, against the existing annealing baseline at equal wall time. Start A from the 461 archive and C from scratch. Record best score, distinct boards ≥460 and time-to-460. Proceed to longer runs only if one arm beats the baseline.

## 5. What remains open

Whether 457 suffices from H2-461. Whether the starter convention matches the official clue (§1). Whether any method here generalises beyond this puzzle; untested, one puzzle family.

Sources: [Wikipedia – Eternity II](https://en.wikipedia.org/wiki/Eternity_II_puzzle) (467, Verhaard) · [Eternity2Puzzles.jl docs](https://jwortmann.github.io/Eternity2Puzzles.jl/theory) (470 cited) · [Schaus & Deville, CP+VLNS](https://webperso.info.ucl.ac.be/~yde/Papers/JFPC2008_Eternity_en.pdf) · [Salassa et al., MILP & Max-Clique](https://arxiv.org/pdf/1709.00252)
