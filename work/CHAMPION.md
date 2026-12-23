# Champion and records

*Where we are. The improvement loop updates this page on every adoption or record; the owner may edit it too.*

## Current champion

| | |
|---|---|
| Method | C→A pipeline (`CA-pipeline/pipeline.py`): C rev 2 for 60 s from scratch, then A for **30 s** from C's best board, repeated |
| Config | `autoloop/champion/champion.json` (frozen binaries in `autoloop/champion/bin/`, rebuilt from the commit below if missing) |
| Code | commit `6f7660a` |
| Since | 2026-12-24, experiment `004-a30` (A stage 15 s → 30 s; binaries unchanged) |

## Records

| Score | Board | Date | Method | Verified by |
|---|---|---|---|---|
| **462** | `reviews/2026-12-23-record-462/CA-462-20261223.json` | 2026-12-23 | C→A pipeline, run `20261223-034018` | C++ check, `independent_check.py`, handoff `verify.py` |
| 461 | `reviews/2026-12-23/best-H2-461.json` (H2-461) | before 2026-12-23 | previous owner's H521 engine | `independent_check.py`, handoff `verify.py` |

## Adoption history

| Date | Experiment | Change | Effect (race) |
|---|---|---|---|
| 2026-12-23 | 000 | C→A pipeline replaces C alone | best 462 vs 459; 2/5 seeds reached 460+ vs 0/5 |
| 2026-12-24 | [004](experiments/004-a30.md) | A stage 15 s → 30 s (`a_time 30`) | marginal: +1 and +1 over two 6-seed races (5529 vs 5527 pooled, exactly the +2 margin); basins ≥461 8 vs 7 |
