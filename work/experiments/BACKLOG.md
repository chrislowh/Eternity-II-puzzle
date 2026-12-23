# Backlog

Ranked: the Improver takes the **top open item** each cycle. The owner may reorder, edit or strike items at any time (`~~struck~~` = do not try). The loop may append items marked *(proposed by loop)* or *(source: scout/analyst)*, but never reorders or strikes owner items.

| # | Idea | Source | Status |
|---|---|---|---|
| 1 | Proposal B: exact re-solve of a 5×5–7×7 region around mismatches, as a polishing move | review 2026-12-23 §4B | rejected ([002](002-region-resolve.md)): first slice, 4x4 exact / 5x5 truncated re-solve after A, no gain; remainder is items 9-11 |
| 2 | Breaks confined to the top rows (Verhaard 470-style slip arrays), now that A cleans up | Eternity2Puzzles.jl notes | rejected ([003](003-top-row-breaks.md)): stricter confinement than the champion's (breaks already only in rows 0-3) gives worse or no C boards; remainder is items 12-14 |
| 3 | C/A time split in the pipeline: try 30/15, 90/20, and polishing only C boards ≥457 | 000 follow-up |open: 30/15 rejected ([001](001-c30-a15.md)); 60/30 adopted ([004](004-a30.md), overlaps item 11); 90/20 (now 90/30?) and the ≥457 filter remain |
| 4 | Tune A on fresh C boards: `--kmax`, `--kick`, `--stall`, `--accept` | 000 follow-up | open |
| 5 | Several A passes per basin, or A restarts from the best board of a cycle | 000 follow-up | open |
| 6 | Verhaard-style restart rules in C (abort a restart that hasn't reached depth D within N nodes) | Verhaard write-up | open |
| 7 | C and A in one process (no disk round-trip; tighter loop) | plan §5 | open |
| 8 | Polish only C boards ≥458 (001: 45% of them reach 460+, against 2% of boards ≤457); give the saved time to C or to a longer A stage *(proposed by loop)* | 001 follow-up | open |
| 9 | Stronger exact region solver for 5x5-7x7 windows (colour-pair bounds, DLX/SAT with a mismatch budget); plain branch and bound never finishes 5x5 in 10^7 nodes *(proposed by loop)* | 002 follow-up | open |
| 10 | Region moves interleaved inside A on stalls, with `--rdrift 1` (equal-score re-arrangements), followed by more A *(proposed by loop)* | 002 follow-up | open |
| 11 | Longer A stage: plain A restarted for 5 s on 15 s A boards improved 11 of 36 (+17), so A isn't converged at 15 s *(proposed by loop)* | 002 follow-up | adopted ([004](004-a30.md)): A 30 s, marginal (+2 over 12 seeds); overlaps item 3 |
| 12 | Scan order for top-row breaks: fill row 3 fully before the rest of the top rows and end on an interior block, so a row-restricted break rule (`--break-rows`) doesn't block at the top-right block *(proposed by loop)* | 003 follow-up | open |
| 13 | Verhaard's look-ahead heuristics in C (fit-count look-ahead, stronger good-piece rule), which his slip array needs *(proposed by loop)* | 003 follow-up | open |
| 14 | Loosen C's break rules in the top rows (`--break-tries 0`, two-break placements earlier) and let A clean up *(proposed by loop)* | 003 follow-up | open |
| 15 | A stage of 40-45 s, or 30 s for C boards ≥458 only and none below (combines items 8 and 11) *(proposed by loop)* | 004 follow-up | open |
