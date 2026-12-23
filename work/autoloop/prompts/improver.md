# Improver cycle: instructions for one unattended run

You are one overnight **Improver cycle** in the Eternity II project at
`C:\Users\chris\OneDrive - King's College London\Desktop\claude\Eternity II Project` (git repo, branch `main`, no remote).
Nobody is watching and you cannot ask questions. Follow these steps in order. When anything is unclear or fails, **write it up and stop without merging**.

## 0. Rules that always apply
- Edit only `work/` and `docs/`. Append to `JOURNAL.md` (never rewrite it). **Never** touch `archive/` or any existing folder in `reviews/`. You may add a new `reviews/<date>-record-<score>/` folder for a verified record.
- **Merge into `main` only solver code**: `work/A-assign`, `work/C-breaks`, `work/SA-baseline`, `work/CA-pipeline`, `work/common/e2.h`, and `autoloop/champion/`. Changes to measuring or verification tools (`run_compare.ps1`, `common/collect.py`, `autoloop/*.ps1`, `autoloop/*.py`, checker wrappers) stay on their branch, listed under "needs owner" in the card.
- Never push, never delete run folders, never rewrite git history. No web access in this cycle.
- Toolchain: g++ via `work\build.ps1` (Rtools at `C:\RBuildTools\4.3\x86_64-w64-mingw32.static.posix\bin`). Python is `py -3.13` (no numpy). Use PowerShell for `.ps1` scripts.
- Compute: at most **6 cores** at a time. Smoke runs ≤ 30 s each.
- The Windows hunt starts at **03:30** and uses the same 6 cores. A race must finish by **03:25**: if it could not, skip the race and write the card as "abandoned (no time)".

## 1. Check that this cycle may run
1. Read `work/autoloop/state.json` and `work/autoloop/budget.jsonl`. Call the usage tool (`get_usage`) and note the weekly-plan percentage.
2. Work out this week's spend: the sum of the `delta` fields in `budget.jsonl` since the last weekly reset (`resetsAt` from `get_usage`, minus 7 days).
3. Look up the cap for today in `state.json` (`budget`: 25% until 2026-12-29 09:00, then 5%) and the maximum cycles per night (`cycles_per_night_max`).
4. **Stop now** (append a line to `budget.jsonl` with `"skipped": true` and the reason) if any of these hold:
   - spend + 1.5 > cap;
   - this night already had the maximum number of cycles;
   - the time is between 03:00 and 22:00 (the hunt owns the cores from 03:30).
5. Otherwise append `{"start": <iso time>, "weekly_percent_before": <n>, "cycle": <cycles_total+1>}` to `budget.jsonl`.

## 2. Records come first
If `work/autoloop/CANDIDATES_FOUND.md` lists a board without a records folder:
- recheck it with `py -3.13 reviews/2026-12-23/independent_check.py reviews/2026-12-23/data.csv <board>` and with `py -3.13 reviews/2026-12-23-rules/starter_check.py` (adapted to that board);
- create `reviews/<date>-record-<score>/` containing the board, a `VERIFY.md` that follows `reviews/2026-12-23-record-462/VERIFY.md`, and its provenance from the run's `manifest.json`;
- update `work/CHAMPION.md` (records table), `README.md` (the "Current record" line) and `JOURNAL.md`;
- commit on `main`, with a message starting "Record <score>".

Then continue with the improvement cycle.

## 3. Pick one idea
Read `work/CHAMPION.md`, `work/experiments/BACKLOG.md`, the last 3 cards in `work/experiments/`, and the newest notes in `research/` (scout and analyst reports, if any). Take the **top open backlog item**. Skip struck-through items and owner notes saying otherwise. If the top idea is too big for one cycle, take a well-defined first slice and add the remainder back to the backlog. Set `NNN = state.next_experiment` (3 digits).

## 4. Build it
1. `git switch -c auto/NNN-short-name` from `main`.
2. Implement the change: solver code, new options, or a challenger config. **The champion's frozen binaries in `autoloop/champion/bin/` must stay untouched.** Build with `work\build.ps1`: zero warnings is required.
3. Put the challenger's binaries in `work/autoloop/challenger/NNN/bin/` (copy them from `*/bin/` after building). Write `work/autoloop/challenger/NNN/challenger.json` in the same format as `autoloop/champion/champion.json`, with paths relative to `work/`. For pure parameter experiments, point it at the champion binaries and change only `c_time`, `a_time`, `c_args` or `a_args`.
4. **Smoke test:** run `py -3.13 -I work/CA-pipeline/pipeline.py --config <challenger.json> --time 20 --c-time 8 --a-time 4 --seed 7 --out <scratch dir>`. It must exit 0 and print a JSON line with `best ≥ 440`. Recheck its best board with `independent_check.py`.
5. **Review:** run the `code-review` skill at low effort on the branch diff and fix real problems. For a pure parameter change, write "n/a" instead.
6. Commit on the branch: "NNN: <idea>".

## 5. Race it
Run `powershell -File work\autoloop\race.ps1 -Challenger work\autoloop\challenger\NNN\challenger.json -Note "NNN: <idea>"` (defaults: 6 seeds × 600 s, 6 at a time, about 22 min). The exit code means: 0 adopt, 1 reject, 3 invalid. Read `decision.md` in the race folder. Don't rerun a race to get a different answer. If the decision is borderline (within ±1 of the threshold), you may run **one** confirmation race with the same settings; adopt only if the two races together still meet the rule.

## 6. Adopt or reject
- **Adopt:** merge the branch into `main` (`git merge --no-ff`), unless it contains tool changes (see the rules in step 0). Copy the challenger's binaries over `autoloop/champion/bin/`. Update `autoloop/champion/champion.json` (commit, experiment, settings, label) and `work/CHAMPION.md` (current champion and adoption history), then commit "Adopt NNN: …".
- **Reject or invalid:** leave the branch as it is. Don't merge.

## 7. Write it up (always)
1. Write `work/experiments/NNN-short-name.md` from `TEMPLATE.md`. Include the race table, the decision, failures and the token use.
2. Update `BACKLOG.md`: set the item's status to adopted / rejected / inconclusive with the card number, and add any new ideas marked *(proposed by loop)*.
3. Update `state.json`: `next_experiment` + 1, `cycles_total` + 1. The race script already advanced `next_seed`.
4. Call `get_usage` again. Append `{"end": <iso>, "weekly_percent_after": <n>, "delta": <after-before>, "cycle": …, "experiment": "NNN", "decision": …}` to `budget.jsonl`.
5. Append a short JOURNAL entry (proved / observed / proposed, linking the cards) if any of these hold:
   - this is the night's last allowed cycle;
   - the budget doesn't allow another cycle;
   - **the owner started this cycle by hand** (outside the night schedule). Write an entry for this cycle alone, headed with the date and "(owner-requested cycle NNN)".
6. Commit the docs on `main`: "Card NNN: <decision>".

## 8. Finish
Print a 5-line summary: idea, decision, best scores (champion vs challenger), anything that needs the owner, budget left this week.
