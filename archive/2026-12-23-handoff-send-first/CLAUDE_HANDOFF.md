# Eternity II research handoff for Claude
**Snapshot of 23 December 2026 • H.5.2.1 • Windows • Project best 461/480**

## Start here

We are trying to solve the official 16×16 Eternity II puzzle under starter-only rules. **The next target is a legal, independently verified 462. The ultimate target is 480.** The broader research goal is to find inexpensive ways to identify which resources must move together to escape a local optimum, and test whether they help on unfamiliar optimisation problems. Practical solving currently has priority. No general breakthrough or uniqueness result has been established.

**There are two project trees.** The original `Desktop/Eternity-II-Research` contains the early browser solver, Python checker, 453/453/454 baselines and the `research/` work through 460. Its top-level README is historical. Most later work lives in `Documents/Codex/Eternity-II-Inverse`, despite the name. Paths below are relative to this second tree unless noted. The installed engine is **H521**, not H5, H51 or H52. The latest export supersedes the migration counts in those guides.

The accompanying review ZIP is a curated snapshot. Its `verify461/` directory is self-contained. Other directories contain selected original reports, source and metadata. It omits binaries, the full database, raw search archives and worker checkpoints. It cannot resume a search or reproduce the large closure proof on its own.

## Rules and verification

- Use the original `H521/core/data.csv`. Each of 256 physical tiles appears once. The row-major integer code is `4 × zero-based tile ID + clockwise quarter turns`. Sides are north, east, south, west. Exterior colour must occur exactly on the frame.
- Fix physical tile #139 at row 9, column 8 (I8), rotation zero. Thus `board[135] == 552`. The four optional clues are unrestricted. Count each right and down internal contact once, 240 in each direction.
- The record is `H521/core/H2-461.json`, with 19 mismatches. To check the review copy, run `python verify.py` **inside verify461/** with assertions enabled. Expected output is `[461]`. The copy is named `best-H2-461.json` for the original checker's file pattern.
- The full engine's `common.both` checks the board with Python and native C++. Independently verify every improvement, preserve the exact board and reconstructible parent moves, and save it under a new name. A partial placement or a promising predicted gain is not a record.

## What we established

1. **Construction and repair.** We advanced from 454 through 458, 459 and 460. An independent continuation of Cycle 5 found 461 from the 460 board H2. Cycle 6 checked all 20 boards in the 19-move route. It dipped to 458, changed 26 oriented positions between endpoints and finished by exchanging #11 and #43. Credit for the discovery belongs to that continuation. See `cycle6/intake.json` and `cycle6/RESULTS.md`.
2. **Certified local barrier.** Define a floor as the minimum score allowed along a path. Small moves are a legal single turn, swap or directed three-tile cycle with legal reorientations. From H2-461, exhaustive closed components contained 9 boards at floor 461, 997 at 460, 61,727 at 459 and **3,916,763 at 458**. Phase G checked 155,423,256 directed transitions in the last component. It contained 22 boards at 461 and none higher. Therefore **any improvement from this record using only those small moves must visit 457 or lower**. Whether 457 suffices is open. This says nothing definitive about arbitrary four-to-eight-piece changes, different starting components or the existence of a perfect board. The 459 closure with specified rigid rectangle rotations contained 61,939 boards. Do not extend the small-move 458 proof to that larger neighbourhood.
3. **GPU search.** Phase H kept exact full-board keys on the RTX 4090. On matched fixed work, GPU bookkeeping gave a reported 1.20× end-to-end speedup over tuned CPU bookkeeping with identical discoveries. More roots processed can explain more exits. Thirteen additional 460s were verified. The H.5 engine then imported a 7,513,519-board index spanning several searches. This larger index and its descendants are **not** a closed floor-457 component.

## Latest evidence

Export `H521/Research/Exports/Codex_20261223_020318_872870/`  
Run `Run-20261221_134626_030321` • generation `1797952638507358900`  
The snapshot hash, installed build, 73 manifest file hashes including linked raw files, and graph chain counts matched at handoff. The 461 board passed both engine scorers again. The multi-million-state proof was not recomputed for this handoff.

| Cumulative run metric | Value |
|---|---:|
| Active time and final state | 11 hours, duration complete |
| Committed events / retained board table rows | 63,979 / 8,239 |
| Graph batches / move offers | 47 / 271,025,600 |
| New unique indexed boards | 7,959,728 |
| Imported plus new boards | **15,473,247** |
| New graph endpoints scoring at least 458 | 134,946 |
| Pending recovery / wider queries | **0 / 3,161,851** |
| Highest new graph batch score / overall record | 460 / **461** |

The board table is a retained sample and archive, distinct from the graph index. The endpoint counter counts newly indexed states reaching a threshold. It does not count independent components, record improvements or perfect solutions. A zero recovery backlog means the currently queued immediate recoveries drained. Wider exploration can generate more. Completion here means the timer expired. Neither exact ordering finished the puzzle.

## Why graph growth stalled

- H.5.1 stopped at 9,397,090 because capacity was treated as exhaustion. H.5.2 reopened that frontier. At 12,445,552, two CUDA allocation failures parked the graph. A bounded probe reproduced CUDA error 2 with ample free VRAM under Windows job commitment pressure. The precise historical failing buffer was unlogged.
- H.5.2.1 keeps a packed host prefix of 5,472,868 boards and replays later parent edits. The GPU compares full boards. The scheduler estimates combined Windows job and CUDA demand and retries allocation failures with less extra room and increasing delays. Sandbox gains are excluded from the run.
- The last graph event was **52,948**, at 21:03:18 local on Dec 22. Its ceiling was 15,477,637, leaving 4,390 slots, below the 65,536 minimum. The final saved configuration **already has 16 GiB for both Windows job and GPU**, four CPU workers, 60% GPU duty, 25 GiB session disk and weights 35/25/15/15/10 for hunt/escape/fresh/exact/test. The old advice to change 12 to 16 is obsolete. The end status estimated 23,401,111 boards with this configuration, subject to live headroom and a 24 million implementation cap.
- **Eligibility and scheduling are separate.** After raising memory, the graph still competes in the escape group, which shares its weight with stochastic escape. `workers.choose` compares cumulative device seconds divided by current weight. At the exported endpoint GPU escape was at 556.37 versus roughly 411 for hunt, fresh and test. Even granting graph eligibility and extra time, a read-only replay of the next choice selected GPU test. Prior time spent in Escape Landscape can delay graph work after a mode change. This explains a plausible delay, not every historical decision. Check configuration history before diagnosing another fault.
- The last batch took about 41 seconds end to end, including 2.45 seconds in the device loop and 17.48 seconds in independent audit. Reload, reconstruction and verification matter. Do not extrapolate throughput from kernel time alone.

## What earlier experiments taught us

| Evidence location | Lesson |
|---|---|
| Original tree, `research/scaling/` | The improved frozen-neighbour estimate corrected a predicted +19 that actually scored −37. Simultaneously moved neighbours invalidate independent gains. Correcting arithmetic did not improve fresh escape coverage. Backward search, tabu and annealing remain important controls. |
| `Journal.md`, `objectives/` | Legal 0/480 boards exist. Inverse search has no proven advantage. On small enumerated puzzles an increased score can move farther from every perfect solution. Score still carries useful information. |
| `hierarchy/`, `confidence/`, `crossover/` | Reversible regions and outside compatibility can protect viable alternatives. Maintaining many candidates is expensive. Better local prediction did not establish faster completion. No confirmed budget crossover in the powered comparisons. |
| `preservation/`, `partition/` | Hard colour quotas can exclude all perfect solutions on some generated puzzles. Official compatibility remains unknown. Conservation can reject impossible allocations, but choosing full regional inventories first lost to controls in the tested setting. |
| `information/`, `allocation/` | Ideal early hints can save considerable work. Buying the information cheaply is unresolved. Shared rotational search is worth retaining alongside ordinary exact backtracking. |
| `engine/`, `cycle5/`, `cycle6/`, `phaseG/`, `phaseH/` | Multiple approaches return to known 460s and 461s. More ties and faster enumeration alone have not delivered 462. |

## Suggested next work, subject to owner approval

1. **Diagnose before changing code.** Reconstruct when the graph was eligible versus selected. Compare lifetime weighting with a bounded catch-up rule on recorded traces. Preserve the raw accounting. Measure actual graph opportunities and effect on other lanes before recommending a scheduler change.
2. **Hunt 462.** Compare bounded 457/456 excursions, coordinated four-to-eight-tile reconstruction and independent starts against simple relocation and annealing. Track genuinely new high boards, component transitions backed by witnesses, repeated states and total cost. Do not assume one-step gain or protecting existing matches is optimal.
3. **Keep exact 480 search separate.** Preserve both row and shared-rotation stacks. They overlap and must not be counted as disjoint coverage. Do not discard feasible branches using statistical predictions. Before growing beyond 24 million, examine index width, hash occupancy, memory, replay costs and independent audit limits together.
4. **Protect research integrity.** Use frozen protocols, paired equal end-to-end budgets, independent puzzles and unfamiliar generators. Separate development, tuning, reusable validation and untouched final holdout. Never tune on holdout outcomes. Multiple boards or random seeds on the official inventory are one puzzle family. Preserve timeouts, failed hypotheses, counterexamples and negative results. Check prior work before claiming novelty.

## Operating and preservation notes

- Windows x64, RTX 4090, approximately 32 GB installed RAM. The desktop launcher is `H521/Eternity II Research.exe`. Read `H521/GUIDE.md`, `Journal.md` in H521 and the actual snapshot before acting. Use `desktop.py` for UI, `engine.py` for scheduling and checkpoints, `frontier52.py` for admission, `workers.py` for job selection, and `core/bridge521.cpp`, `index521.h`, `audit52.cpp` for graph work.
- For a real continuation keep the entire H521 installation including runtime, core, build fingerprints and the full `Research/` tree. The export references external raw files. A Git checkout or export alone is insufficient. Preserve earlier installations, all graph segments, snapshots, SQLite files, logs, random states, exact stacks and verifier versions. Work on copies. Never edit an old manifest to force compatibility.
- The owner's resume path is the existing Run → **Extend Time** → **Resume**. Start creates a different session. Save Checkpoint continues work. Stop and Save finishes active slices, saves and stops. Do not run two installations against the same evidence.
- **Begin with read-only review.** The owner prefers short, bounded foreground validation and starts long runs personally. No intensive unattended or overnight jobs, external uploads or destructive changes without explicit approval. Keep a dated research journal. Report what was proved, what was observed and what remains a proposal separately.
