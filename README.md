# Eternity II Project

Goal: a legal, independently verified **462/480** on the official 16×16 Eternity II puzzle (starter tile #139 fixed, `board[135] == 552`), then 480. Current record: **462** (`reviews/2026-12-23-record-462/CA-462-20261223.json`, 18 mismatches, found 23 Dec 2026 by the C→A pipeline in `work/`). Previous record: 461 (`H2-461`).

## Layout

| Folder | Contents | Rule |
|---|---|---|
| `archive/` | Handoffs exactly as received, one folder per delivery, dated | **Never edit.** `.rar` files are kept on disk but not in git |
| `reviews/` | Dated independent reviews, with the checker scripts and inputs they used | Add new dated folders; don't rewrite old ones |
| `work/` | New solver versions, separate from the original H521 installation | Each approach gets its own subfolder |
| `JOURNAL.md` | Dated research log: proved / observed / proposed kept apart | Append only |

## Verify the record

```powershell
cd reviews/2026-12-23
py -3.13 independent_check.py data.csv best-H2-461.json
```

Expected: `score 461 h 236 v 225`, 19 mismatches. For the 462 record:

```powershell
cd reviews/2026-12-23
py -3.13 independent_check.py data.csv ../2026-12-23-record-462/CA-462-20261223.json
```

Expected: `score 462 h 235 v 227`, 18 mismatches. Details are in `reviews/2026-12-23-record-462/VERIFY.md`.

## Operating rules

- Preserve all evidence, checkpoints and binaries; develop improvements in a separate version (`work/`).
- No intensive, unattended or overnight computation without the owner's approval. Short bounded foreground runs only.
- A record counts only when the full board passes two independent checkers and is saved under a new name.
