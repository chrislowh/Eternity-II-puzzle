# Run ledger

Written automatically by `work/common/collect.py` at the end of every `run_compare.ps1` run, one row per
run folder under `work/runs/`; that folder holds the full detail (`summary.md`, `manifest.json`, boards, logs).
Do not edit rows by hand; write interpretation in `JOURNAL.md` instead.

- **code**: git commit when the run started; `+wip` means uncommitted changes (listed in `manifest.json`).
  `~` marks a code version inferred after the fact for runs made before manifests existed.
- **bins**: first 8 hex digits of the SHA-256 of each solver binary or script used.
- **checker**: every best board re-scored by `reviews/2026-12-23/independent_check.py`.

| run | started | code | bins | runs | per arm: best (median) | >=462 | checker | note |
|---|---|---|---|---|---|---|---|---|
| 20261223-024958 | 2026-12-23 02:49:58 | ~eb3e116 | - | 4 arms x 5 seeds x 300 s | A 461 (461); C 458 (457); SA 428 (427); SA461 461 (461) | none | all agree | backfilled 2026-12-23: not started by this session; began 14 s before commit eb3e116, whose source it ran (C rev 1) |
| 20261223-025126 | 2026-12-23 02:51:26 | ~eb3e116 | - | 4 arms x 5 seeds x 300 s | A 461 (461); C 458 (457); SA 428 (424); SA461 461 (461) | none | all agree | backfilled 2026-12-23: first protocol run, C rev 1 |
| 20261223-032313 | 2026-12-23 03:23:13 | ~cbfff69 | - | 2 arms x 5 seeds x 300 s | A459 460 (460); C 459 (459) | none | all agree | backfilled 2026-12-23: C rev 2 + A from C-459; source committed unchanged in cbfff69 at 03:29:44 |
| 20261223-034018 | 2026-12-23 03:40:18 | 6f7660a | assign.exe eaf288e8, pipeline.py 2bb87d84, breaks.exe f56c5d9c | 2 arms x 5 seeds x 300 s | C 459 (459); CA 462 (459) | best-CA-A-w0c1-seed100001.json | all agree | CA pipeline (C 60 s + A 15 s cycles) vs C rev 2, equal time; PC entered Modern Standby at ~264 s (03:44:42-03:47:27), so both arms got ~264 s of compute, not 300 |
| 20261223-140654-race | 2026-12-23 14:06:54 | 00e7d13+wip | breaks.exe f56c5d9c, assign.exe eaf288e8, pipeline.py 7bac3380, breaks.exe f56c5d9c, assign.exe eaf288e8, pipeline.py 7bac3380 | 2 arms x 6 seeds x 600 s | CHAL 462 (460); CHAMP 462 (460.5) | best-CHAL-A-w0c2-seed100800002.json, best-CHAMP-A-w0c5-seed100700005.json, best-CHAMP-A-w0c2-seed100800002.json | all agree | race: 001: C 30 s / A 15 s time split |
| 20261223-140014-hunt | 2026-12-23 14:00:14 | 2563735+wip | breaks.exe f56c5d9c, assign.exe eaf288e8, pipeline.py 7bac3380 | 1 arms x 1 seeds x 17986 s | HUNT 462 (462) | best-HUNT-A-w5c1-seed100405001.json | all agree | ad hoc daytime hunt, owner-approved 14:00-19:00 (champion: CA pipeline, C rev 2 60 s + A 15 s, commit 6f7660a) |
| 20261223-194418-race | 2026-12-23 19:44:18 | e4fea3a+wip | breaks.exe f56c5d9c, assign.exe eaf288e8, pipeline.py 7bac3380, breaks.exe f56c5d9c, assign.exe 864c719f, pipeline.py 7bac3380 | 2 arms x 6 seeds x 600 s | CHAL 460 (460); CHAMP 460 (460) | none | all agree | race: 002: region re-solve after A |
| 20261223-233651-race | 2026-12-23 23:36:52 | 891f529+wip | breaks.exe f56c5d9c, assign.exe eaf288e8, pipeline.py 7bac3380, breaks.exe f56c5d9c, assign.exe eaf288e8, pipeline.py 7bac3380 | 2 arms x 6 seeds x 600 s | CHAL 460 (459.5); CHAMP 461 (460.5) | none | all agree | race: 003: breaks from scan position 205 |
| 20261224-004109-race | 2026-12-24 00:41:09 | 4887b0d+wip | breaks.exe f56c5d9c, assign.exe eaf288e8, pipeline.py 7bac3380, breaks.exe f56c5d9c, assign.exe eaf288e8, pipeline.py 7bac3380 | 2 arms x 6 seeds x 600 s | CHAL 461 (461); CHAMP 461 (460.5) | none | all agree | race: 004: longer A stage (a_time 30) |
| 20261224-010204-race | 2026-12-24 01:02:04 | 4887b0d+wip | breaks.exe f56c5d9c, assign.exe eaf288e8, pipeline.py 7bac3380, breaks.exe f56c5d9c, assign.exe eaf288e8, pipeline.py 7bac3380 | 2 arms x 6 seeds x 600 s | CHAL 462 (460.5); CHAMP 462 (460.5) | best-CHAL-A-w0c4-seed102900004.json, best-CHAL-A-w0c4-seed103400004.json, best-CHAMP-A-w0c4-seed102900004.json, best-CHAMP-A-w0c4-seed103400004.json | all agree | race: 004: longer A stage (a_time 30), confirmation race |
