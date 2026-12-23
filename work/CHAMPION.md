# Champion and records

*Where we are. The improvement loop updates this page on every adoption or record; the owner may edit it too.*

## Current champion

| | |
|---|---|
| Method | C→A pipeline (`CA-pipeline/pipeline.py`): C rev 2 for 60 s from scratch, then A for 15 s from C's best board, repeated |
| Config | `autoloop/champion/champion.json` (frozen binaries in `autoloop/champion/bin/`, rebuilt from the commit below if missing) |
| Code | commit `6f7660a` |
| Since | 2026-12-23, experiment `000-ca-pipeline` |

## Records

| Score | Board | Date | Method | Verified by |
|---|---|---|---|---|
| **462** | `reviews/2026-12-23-record-462/CA-462-20261223.json` | 2026-12-23 | C→A pipeline, run `20261223-034018` | C++ check, `independent_check.py`, handoff `verify.py` |
| 461 | `reviews/2026-12-23/best-H2-461.json` (H2-461) | before 2026-12-23 | previous owner's H521 engine | `independent_check.py`, handoff `verify.py` |

## Adoption history

| Date | Experiment | Change | Effect (race) |
|---|---|---|---|
| 2026-12-23 | 000 | C→A pipeline replaces C alone | best 462 vs 459; 2/5 seeds reached 460+ vs 0/5 |
