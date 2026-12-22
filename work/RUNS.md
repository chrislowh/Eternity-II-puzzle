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
