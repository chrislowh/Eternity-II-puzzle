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
