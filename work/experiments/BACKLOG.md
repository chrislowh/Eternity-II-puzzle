# Backlog

Ranked: the Improver takes the **top open item** each cycle. The owner may reorder, edit or strike items at any time (`~~struck~~` = do not try). The loop may append items marked *(proposed by loop)* or *(source: scout/analyst)*, but never reorders or strikes owner items.

| # | Idea | Source | Status |
|---|---|---|---|
| 1 | Proposal B: exact re-solve of a 5×5–7×7 region around mismatches, as a polishing move | review 2026-12-23 §4B | open (moved to the top by the owner, 2026-12-23) |
| 2 | Breaks confined to the top rows (Verhaard 470-style slip arrays), now that A cleans up | Eternity2Puzzles.jl notes | open (moved to the top by the owner, 2026-12-23) |
| 3 | C/A time split in the pipeline: try 30/15, 90/20, and polishing only C boards ≥457 | 000 follow-up |open: 30/15 rejected ([001](001-c30-a15.md)); 90/20 and the ≥457 filter remain |
| 4 | Tune A on fresh C boards: `--kmax`, `--kick`, `--stall`, `--accept` | 000 follow-up | open |
| 5 | Several A passes per basin, or A restarts from the best board of a cycle | 000 follow-up | open |
| 6 | Verhaard-style restart rules in C (abort a restart that hasn't reached depth D within N nodes) | Verhaard write-up | open |
| 7 | C and A in one process (no disk round-trip; tighter loop) | plan §5 | open |
| 8 | Polish only C boards ≥458 (001: 45% of them reach 460+, against 2% of boards ≤457); give the saved time to C or to a longer A stage *(proposed by loop)* | 001 follow-up | open |
