# 3. The search landscape: what we measured

Run ids refer to `work/RUNS.md` and the folders under `work/runs/`.

## 3.1 One deep basin vs many shallow ones
- **The old 461 basin is a dead end for small moves.** The previous owner indexed **15.47M boards** around H2-461 and found 134,946 new endpoints ≥ 458, but **zero ≥ 462**. [Observed by the previous owner; reviewed in `reviews/2026-12-23/REVIEW.md` §2] With the floor-457 certificate (02 §2.4), this means improving H2-461 requires leaving its basin.
- **Solver A circles the H2 plateau.** Started from H2-461, A reached 461 in all 5 seeds and visited **2,316 distinct boards ≥ 460**, but never 462. [Observed: run `20261223-025126`] The plateau is wide but closed under A's moves.
- **The 462 came from a new basin.** `CA-462-20261223.json` differs from H2-461 in **253 of 256 cells**. [Proved: comparison in `reviews/2026-12-23-record-462/VERIFY.md`]

## 3.2 Fresh basins are cheap and polishable
- C rev 2 builds a complete board at **457–459** from scratch in under 60 s. [Observed: runs `20261223-032313` and `-034018`]
- Applied for 15 s to such a board, A adds **0 to +4 points** (mean about +1.6 over 14 cycles). The +4 (458 → 462) changed 24 cells and visited 1,011 distinct boards ≥ 460 on the way. [Observed: run `-034018`, CA seed 1]
- Started from the *same* C board (459) on 5 different seeds, A reached the **same 460 board** every time. [Observed: run `-032313`] Polishing is nearly deterministic per basin, so diversity has to come from building new basins, not from re-polishing.

## 3.3 Where the mismatches sit
- On C's boards, mismatches cluster in the **last rows filled** by its scan order, as intended by the late break schedule. [Observed]
- The 462's 18 mismatches are all in the **top four rows** (0-based rows 0–3). [Proved: VERIFY.md] H2-461's 19 were concentrated in rows 11–14. [Proved: REVIEW.md §1] Different methods leave their damage in different, compact places. Compact damage is what an exact region re-solve (backlog item 5) targets.

## 3.4 Noise between seeds
At 300 s, best scores for one method vary by about **±1–2 points between seeds** (e.g. C rev 2: 457–459; CA: 458–462). [Observed: run `-034018`] This is why races use 6 fresh seeds and a +2 margin on the sum. The Analyst agent tracks whether that margin is right.
