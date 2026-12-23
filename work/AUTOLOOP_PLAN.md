# Plan: an overnight loop that keeps improving the solver

**Status: AGREED, 23 Dec 2026. Phase 0 steps 1–4b are BUILT and smoke-tested (see `work/README.md`, "The overnight improvement loop"). Still to do: the supervised daytime dry run (step 5), then scheduling (step 6). Nothing is scheduled yet.**

Owner's decisions so far:
- **Autonomy:** the loop adopts winning changes itself.
- **Schedule:** overnight only, on **6 cores**.
- **Token budget:** at most **25% of the weekly plan this week**, then **5% a week**, shared by all agents (§9).
- **Documentation:** Markdown in the repo.
- **Understanding report:** intuitive explanations plus the key formulas (§8).
- **Agents:** Improver, Scout, Scribe, Analyst and Reviewer (§9).
- **Scout sources:** forums and groups, solver authors' sites, GitHub repos and academic papers.
- **Night window:** **23:00–07:00**. The Claude app stays open and the PC is kept awake.
- **Hunt launch:** **Windows Task Scheduler** runs `autoloop/hunt.ps1` nightly, independent of the Claude app. The owner registers the job with a command supplied in phase 0.
- **Merge scope:** the loop may adopt and merge **solver code only** (A, C, SA, the pipeline and their parameters). Changes to the measuring and verification tools (`run_compare.ps1`, `collect.py`, race and adoption scripts, checker wrappers) stay on a branch until the owner approves them. The independent checker in `reviews/` is never touched.

## 1. The idea in one paragraph

Two loops run each night. The **hunt** runs the current best solver (the "champion", today the C→A pipeline that found 462) on the PC's cores. It saves and verifies anything ≥ 463, and it **costs no tokens**. The **improvement cycle** is a fresh Claude session started by the app's scheduler. It reads the docs, picks one idea from the backlog, builds it on a branch, and races it against the champion at equal time on fresh seeds. It adopts the change only if it wins, then writes everything down. **Only this cycle spends tokens.**

## 2. A night, step by step (6 cores, 23:00–07:00)

| Time | What runs | Cores | Tokens |
|---|---|---|---|
| 23:00 | **Cycle 1** (Claude): read state, pick an idea, implement it, smoke-test it (≤30 s runs), then race it against the champion | 6 during the race | yes |
| ~00:30 | **Cycle 2** (same, next idea) | 6 | yes |
| ~02:00 | **Cycle 3** (week 1 only) | 6 | yes |
| ~03:30–07:00 | **Hunt** with whichever version is champion by then. Started detached so it outlives the Claude session | 6 | **no** |

**Once the token budget for the week runs out, cycles are skipped and the hunt runs all night**, still costing no tokens. On the 5%-a-week budget that means roughly 1 cycle a night on 3–5 nights, and hunt-only nights otherwise.

**The race (equal-time evaluation).** 6 fresh seeds × 10 min each, champion and challenger alternating on the 6 cores. That's 2 waves of about 20 min. Seeds come from a counter in `work/autoloop/state.json`, so no seed is ever reused for tuning and racing. All runs go through `run_compare.ps1`, so each race automatically gets a `manifest.json` and a `RUNS.md` row.

**Adoption rule** (draft; noise is large, so the threshold is deliberately conservative): the challenger becomes champion if the sum of best scores over the 6 seeds is at least **2 points higher**, *or* it ties on that sum but finds more distinct basins at 461 or above. Anything else is rejected. Rejected ideas are still written up.

## 3. Guardrails

**Git and scope**
- Each experiment works on a branch `auto/NNN-short-name`. Only a winner is merged into `main`, and nothing is ever pushed (there is no remote).
- The loop may edit only `work/` and `docs/` (code, docs, backlog) and append to `JOURNAL.md`. **It merges solver code only.** Tool changes wait for the owner. It never touches `archive/` or existing `reviews/` folders, and never deletes run folders.

**Quality bar for any change**
- It builds with no warnings.
- Smoke runs complete.
- Every board passes the C++ check and `independent_check.py`.

**Records (≥ 463)**
- Verified by all **three** checkers: C++, `independent_check.py`, and the original `verify.py`.
- Saved to `reviews/<date>-record-<score>/` with a `VERIFY.md`, the same way the 462 was.
- Committed, and you get a desktop notification. A partial board or a "predicted" gain never counts.

**Budget**
- Each cycle reads the plan-usage meter at its start and end and logs the change in `work/autoloop/budget.jsonl`.
- A cycle doesn't start if this week's logged spend, plus a cycle's typical cost, would go over the cap.
- **Hard cap per night:** 3 cycles in week 1, 1 cycle after that.

**When things go wrong**
- If anything fails (build, test, an unclear result), the cycle writes up the failure and stops without merging.
- Unattended sessions can't ask you anything, so any action that needs your approval is skipped and listed in the morning summary.

**What the machine needs**
- The Claude app must be **open** and the PC **awake** overnight. Scheduled tasks only run while the app is open. If the app is closed when one is due, it runs at next launch.

## 4. Documentation system (Markdown, in git)

| File | Purpose | Written by |
|---|---|---|
| `work/CHAMPION.md` | **The one-page answer to "where are we?"**: the current champion (commit and settings), the record table (462 → …), and adoption history (which change gave how much) | each cycle, on adoption or record |
| `work/experiments/NNN-short-name.md` | **One card per idea tried.** Hypothesis, where the idea came from, what changed (files and short diff summary), branch and commit, smoke result, race run id(s), result table against the champion, **decision (adopted / rejected / inconclusive)**, follow-ups, tokens spent | each cycle |
| `work/experiments/BACKLOG.md` | Ranked ideas. The loop takes the top one and may add new ones (marked "proposed by loop"). **You can reorder or strike ideas at any time; the loop obeys this file** | you + the loop |
| `work/RUNS.md` | Every run, automatically (already exists) | `collect.py` |
| `JOURNAL.md` | One short entry per night: proved / observed / proposed, linking the cards | last cycle of the night |
| `work/autoloop/budget.jsonl`, `state.json` | Token accounting, seed counter, cycle counter | each cycle |

**Experiment card template:** title · date · hypothesis · source · change · branch/commit · smoke · race (run ids, table) · decision and reason · tokens · follow-ups.

## 5. Starting backlog (ranked)

1. **Split of C and A time** in the pipeline. Today it's 60 s / 15 s. Try 30/15, 90/20, and "only polish C boards ≥ 457".
2. **A tuning on fresh C boards:** neighbourhood size, kick strength, stall limit, acceptance.
3. **Several A passes per basin,** or A with restarts from the best of a cycle.
4. **C restart rules** à la Verhaard (abort a restart that hasn't reached a given depth within a given number of nodes).
5. **Proposal B,** exact region re-solve: remove a 5×5–7×7 region around mismatches and solve it optimally. It's a new move type for the polishing stage.
6. **Breaks only in the top rows** (Verhaard's 470-style slip arrays), now that A cleans up afterwards.
7. **C and A in one process,** to avoid writing boards to disk and enable tighter loops.

## 6. Token cost estimate

**Calibration from today:** this whole session used about **4% of the weekly limit** (and 4% of the 5-hour window) on the Pro plan. That covered building three solvers, the research, two revisions of C, the pipeline, the logging and verifying the 462.

**One improvement cycle** is a fresh session. It reads the docs and code (~40k tokens of context), makes one change, smoke-tests it, launches a race, waits, then documents. That's about 40–60 model turns, with the context growing to about 100–150k tokens. Thanks to prompt caching, most of that is cheap cached re-reading.

| | Per cycle | Week 1 (cap 25%) | Later weeks (cap 5%) |
|---|---|---|---|
| Model output | ~20–50k tokens | | |
| Input processed (mostly cached) | ~2–6M tokens | | |
| Share of the weekly plan limit | **~0.5–1.5%** | **≤ 18 cycles** (3/night × 6 nights) ≈ **9–25%** | **~3–8 cycles** |
| Hunt (solver only) | **0 tokens** | every night | every night |

These numbers are estimates. The first few cycles log their real cost, and the cap is enforced from measured spend, not from this table. If a cycle turns out to cost more than about 2%, the loop cuts itself to fewer cycles per night.

## 7. Building it (phase 0, in a fresh session, supervised)

1. Create `CHAMPION.md`, `experiments/` (template, card 000 for the 462 pipeline, `BACKLOG.md`), and `autoloop/state.json` / `budget.jsonl`.
2. Write `autoloop/hunt.ps1`: a detached pipeline run with the champion settings, N workers, until a set time. It collects results and verifies anything ≥ 463 automatically.
3. Write `autoloop/race.ps1`: champion against challenger on the next fresh seeds, applying the adoption rule. It's a thin wrapper around `run_compare.ps1`.
4. Write the cycle prompt: a self-contained set of instructions with all the guardrails above. It becomes the scheduled task.
4b. Write the first version of `docs/understanding/` (chapters 00–05, §8) from the existing material, and the prompts for the Scout, Scribe and Analyst. Run the Scout once, supervised, to check which sites the web tools can reach. (Archive.org is already known to be blocked for fetching.)
5. **Dry run:** you watch one full cycle in the daytime, at reduced times, before anything is scheduled.
6. Create the scheduled tasks (cycles at 23:00 / 00:30 / 02:00, and the hunt kick-off), and the automatic switch from 25% to 5% after the weekly reset on **29 Dec 2026 09:00**.

## 8. Understanding first: a framework for the "logic and algorithms" report

The goal is a living explanation of *why* the puzzle is hard, *how* each method works and *what we learned*. It should be readable by someone new to the project, and every claim should point to evidence.

**Location:** `docs/understanding/`, a set of short chapters plus an index. Each chapter tags every statement as **Proved** (with a proof or certificate), **Observed** (with a run id or commit), **Literature** (with a citation) or **Conjecture**, using the same discipline as the journal.

| Chapter | Contents |
|---|---|
| `00-index.md` | One-page map, glossary (join, basin, break/slip, frame vs interior colour, champion…), reading order |
| `01-problem.md` | Rules, board coordinates, tile and colour inventory, what a score means (from `RULES.md`) |
| `02-mathematics.md` (depth: **intuitive plus key formulas**; proofs are cited, not reproduced) | Search-space size (10^557), expected-solution estimates (naive about 1 vs Owen's model), why the score landscape is "needle-like", per-point rarity (about 300× per point near 461), parity and colour-count constraints, what is *proven* (NP-completeness, the floor-457 certificate for ≤3-tile moves) |
| `03-landscape.md` | What we measured about the search space: basins, plateaus (A sees hundreds of 460/461 boards around H2 but few around C boards), where mismatches cluster (top rows under Verhaard's order), how far apart the records are (462 vs H2-461: 253/256 cells differ) |
| `04-algorithms/` | **One file per method**, all in the same template: idea in plain words · pseudo-code · the maths that makes it work (e.g. why non-adjacent holes make re-placement an exact assignment problem) · complexity and speed (nodes/s, steps/s) · parameters and tuned values · measured results (run ids) · failure modes · relation to the literature. Files: `A-assignment.md`, `C-break-backtracking.md`, `CA-pipeline.md`, `SA-baseline.md`, `H521-small-moves.md` (the old engine, from the handoff), and each future idea |
| `05-difficulties.md` | Dead ends and negative results, with the reasons (deep searches around one board, frame-first order, budgets that are too tight, an annealing baseline that hadn't converged…) |
| `06-open-questions.md` | What we don't know yet, ranked by how much it would change the strategy |
| `07-history.md` | Timeline of scores and the change that produced each (generated from `CHAMPION.md` and `RUNS.md`) |

**Process:** phase 0 writes chapters 00–05 once, from what already exists. After that, the **Scribe** agent (below) updates the affected chapters whenever an experiment is adopted, a record falls or the scout brings in a relevant idea. Diagrams (search order, schedule shape, mismatch heatmaps) are generated from run data as SVG or PNG.

## 9. Additional agents (loops)

All of these are scheduled Claude sessions with fixed, self-contained instructions, and all of them share the token cap in §6. **Chosen:** Improver, Scout, Scribe, Analyst, Reviewer. **Not now:** Auditor and Generaliser. Record verification stays inside the Improver and hunt. The Housekeeper script and the Morning brief can be added later.

| Agent | What it does | Output | Suggested cadence | Est. cost |
|---|---|---|---|---|
| **Scout** *(chosen; all four source types)* | Read-only, no sign-ins or posting, short quotes with citations. Reads the community and literature for current methods: the Eternity II groups.io forum, solver authors' pages (Verhaard, others), GitHub solver repos (e.g. Eternity2Puzzles.jl, e2 solvers), papers on arXiv and Scholar (edge-matching, LNS, SAT/CP, MILP). It summarises what's new, rates each idea's relevance to our solvers, and adds ideas to `BACKLOG.md` marked *source: scout* | `research/scout/YYYY-MM-DD.md` + backlog entries | weekly | ~1–3% per run (web-heavy) |
| **Scribe** *(chosen)* | Keeps `docs/understanding/` current: updates the algorithm files, history and difficulties after adoptions and records | updated chapters | after each adoption, or weekly | ~0.3–1% |
| **Improver** | The improvement cycle from §2 | experiment cards, merges | nightly within budget | ~0.5–1.5% per cycle |
| **Auditor** *(suggested)* | Integrity check: re-verifies every record with all three checkers, confirms that docs claims match the ledger and run folders, and flags `+wip` runs, missing manifests and checker mismatches | `research/audit/YYYY-MM-DD.md` | weekly | ~0.3% |
| **Analyst** *(chosen)* | Mines accumulated run data for patterns: mismatch heatmaps, which colours or tiles cause breaks, how A's gain depends on C's starting score, seed variance (to tune the adoption threshold). Turns findings into backlog hypotheses | analysis notes + charts | weekly | ~0.5–1% |
| **Reviewer** *(chosen; runs as a step inside each Improver cycle, before merging, to save a separate session)* | Reviews the Improver's branch with the code-review skill before any merge, and adds small unit tests (e.g. scoring and rotation edge cases) | review notes on the card | before each merge | ~0.3% |
| **Generaliser** *(suggested)* | Pursues the original research goal: tests our methods on generated puzzles of other sizes and colour counts (meta puzzles, random generators), to see whether they help beyond the official puzzle. Uses held-out puzzles only | `research/generalise/…` | occasional | ~0.5–1% |
| **Housekeeper** *(suggested, no tokens)* | A script, not Claude: compresses old run folders, watches disk space, rotates logs | — | nightly | 0 |
| **Morning brief** *(suggested)* | 5-line summary of the night (cycles, decisions, best score, budget used) as a desktop notification | notification + journal entry | daily | ~0.1% |

### Sharing the token cap (priority order and draft split)

Priority when the budget is tight: **(1) verify any record → (2) Improver cycles → (3) Scout → (4) Scribe → (5) Analyst.** The hunt costs nothing and always runs.

| | Week 1 (≤ 25%) | Later weeks (≤ 5%) |
|---|---|---|
| Improver (with Reviewer step) | up to ~14 cycles ≈ 14–18% | ~2 cycles ≈ 2–3% |
| Scout | 1 run ≈ 2–3% | 1 run every other week ≈ 1–1.5% |
| Scribe | phase-0 write-up + 1 update ≈ 2–3% | 1 update ≈ 0.5% |
| Analyst | 1 run ≈ 1% | 1 run every other week ≈ 0.5% |
| Reserve | ~1–2% | ~0.5% |

## 10. Decisions log

All questions are answered (see the decision list at the top). Hunt timing under the Task Scheduler: the job starts at 03:30. If the improvement cycles finish early or are skipped (budget used up), the last cycle may start the hunt earlier. In both cases it stops at 07:00.
