# 5. Difficulties, dead ends and negative results

Negative results are kept on purpose: they show where *not* to search.

| # | What we tried | What happened | Why (best understanding) | Evidence |
|---|---|---|---|---|
| 1 | Deepening the search around H2-461 with ≤3-tile moves (previous owner) | 15.47M boards indexed, zero ≥ 462 | Closed basin; a 4+ point barrier (floor-457 certificate) | [Proved/Observed] REVIEW.md §2 |
| 2 | A from H2-461 | 461 in 5/5 seeds, never 462 | The plateau is wide (2,316 boards ≥ 460) but closed under A's moves | [Observed] `20261223-025126` |
| 3 | SA from random | 423–428 | Single-tile moves can't make coordinated changes | [Observed] `-025126` |
| 4 | C rev 1 with early breaks | No complete boards | Breaks spent early leave no flexibility for the end | [Observed] dev runs, commit `eb3e116` |
| 5 | C with frame-first order | 435–437 | Ending on interior cells with a fixed frame overconstrains the last rows; Verhaard also advises against leaving the frame for last | [Observed] dev runs; [Literature] |
| 6 | C with tight budgets (fixed schedule) | Fell off a cliff: no boards at all | Budget too small for the schedule shape; **fixed by rescaling the whole schedule on each find** | [Observed] C rev 2 tuning, commit `cbfff69` |
| 7 | C's frame-join rule, first version | Large slowdown | It scanned full candidate lists; fixed by skipping break passes on frame joins | [Observed] commit `cbfff69` |
| 8 | A from the same C board, 5 seeds | All reached the same 460 board | Exact polishing is nearly deterministic per basin | [Observed] `-032313` |
| 9 | Measuring time with the wall clock | Run `-034018` paused by **Windows Modern Standby** at ~264 s; every process reported ~430 s elapsed | The PC went into standby during the run (System log, Kernel-Power 506/507, 03:44:42–03:47:27). Both arms were affected equally. Fixed: hunts and races now keep the PC awake, and races are rejected if a run overruns its limit | [Observed] run manifest + Windows event log |
