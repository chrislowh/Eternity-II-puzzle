# Eternity II: rules, goals and where this project stands

*A primer for a new owner of the project, 23 Dec 2026. It also settles the starter-position question left open in `reviews/2026-12-23/REVIEW.md` §1.*

## 1. What the puzzle is

Eternity II ("E2") is an **edge-matching puzzle**: 256 square tiles go into a **16 × 16 grid** so that touching edges match.

- Each tile has a pattern (here just called a "colour") on each of its four edges. Tiles may be **rotated** but not flipped, since the back is blank apart from a number 1–256. That gives 4 orientations per tile.
- **Tile types:**
  - **4 corner tiles**: two grey edges.
  - **56 edge tiles**: one grey edge.
  - **196 interior tiles**: no grey edges.
- **The frame.** Grey edges must face outward and form the frame, so a frame tile has only one legal orientation.
- **22 colours plus grey:**
  - **5 frame colours** appear only on the 60 joins between frame tiles.
  - **17 interior colours** are used on the other 420 joins.
- **Uniqueness.** No two tiles are alike and no tile looks the same after a rotation, so all 1024 tile/orientation choices are different.
- **One mandatory piece.** Tile **#139** must go on square **I8** in a fixed orientation. This also stops a solution from being re-counted as four rotated copies.

**Board coordinates.** Rows are lettered **A–P from top to bottom**. Columns are numbered **1–16 from left to right**. So **I8 is the 9th row from the top, 8th column from the left**. In this project's 0-based row-major index (`index = 16·row + col`) that is **index 135**.

## 2. Scoring and goals

- A **join** is a pair of touching edges between two neighbouring tiles. There are 15 × 16 = 240 horizontal and 240 vertical joins, so **480** in total. Edges on the outside of the board aren't joins.
- **Score** = the number of joins whose colours match. A complete, legal board scores between 0 and 480. **480 is a full solution.**
- **Legal board, as this project defines it:**
  - every tile used exactly once;
  - grey edges exactly on the outside;
  - tile #139 on I8 in the official orientation.
- **The four clue (hint) pieces are optional.** The official rule book says the puzzle can be solved without them, and this project doesn't require them.

## 3. The competition (history)

| | |
|---|---|
| Launched | 28 July 2007 by TOMY UK. Designed by Christopher Monckton, with a computer-generated design by Alex Selby and Oliver Riordan (who had solved the first Eternity puzzle) |
| Prize | **$2 million** for the first complete solution |
| Scrutiny dates | 31 Dec 2008, 2009, 2010. The competition closed at noon on **31 Dec 2010** with **no solution**, and the $2M went unclaimed |
| Partial-solution prize | **$10,000** at the 2008 scrutiny, won by **Louis Verhaard** (Lund, Sweden) with **467/480** |
| Clue puzzles | Four small puzzles (6×6 and 12×6). Solving one reveals one tile's position on the main board |

No verified 480 has ever been published. Monckton's intended solution has never been released, and fake "solutions" have circulated online.

## 4. The known frontier

| Score | Who / source | Notes |
|---|---|---|
| **467** | Verhaard, Aug 2008 (prize-winning) | He found it 4 times. By end 2008, users of his solver had reached 467 more than 50 times, with **no 468** |
| **470** | cited by Eternity2Puzzles.jl docs as "the highest known score" | Origin not traced here |
| **461** | **this project** (`H2-461`) | 19 mismatches |

**How hard is it?** There are about **10^557** frame-legal boards with the starter fixed. Naive estimates of the number of perfect solutions come out near 1, between 0.02 and 16. Brendan Owen's refined model gives about 14,700. Either way, the puzzle was designed to have very few solutions. Owen estimated a full backtracking search at about **2 × 10^47** steps. High partial scores are much more plentiful. The 2026-12-23 review estimates roughly 10^44 boards scoring exactly 462.

**How the 467s were found** (Verhaard's own write-up):
- Backtracking row by row from the bottom, at 30–50M nodes/s.
- Mismatches allowed only late: 1 by depth 193, rising to **12 by depth 240**. Edges between frame tiles are never mismatched.
- Heuristics that save "good" tiles for late in the search, gaining about 100×.
- Aggressive restart rules.
- The search order is tuned to the target score. For a high partial score, he fills the last rows column by column instead of leaving a frame row for last.

The Eternity2Puzzles.jl docs make the same point: the frame should not be left until the very end. This is directly relevant to our solver C (see §7).

## 5. Starter check: settled ✅

The open question was whether index 135 really is I8, and whether the starter's orientation matches the official one.

**What I checked** (reproducible: `starter_check.py` in this folder, output below):
1. **Eternity2Puzzles.jl** (J. Wortmann, MIT licence, commit 951e3b3) encodes the official rules. It places the starter as `board[9, 8] = 139 << 2 | 2  # I8`, with row 1 at the top. Its 256-tile file (copied here as `e2pieces-Eternity2Puzzles.jl.txt`) matches our `data.csv` **tile for tile by number**, through one consistent colour renaming. Converted into our conventions, the official starter is **code 552 at index 135**: exactly `board[135] == 552`.
2. **Verhaard's solver page** uses the same coordinate system independently. His search order starts at "P1–P16" and runs "row by row from the bottom", so the letters are rows with P at the bottom. His diagram marks "the mandatory piece 139".

```
pieces: all 256 correspond by number; colour map one-to-one (23 colours); stored-orientation offset {2}
I8 (starter)   index 135  official code  552  record board: MATCHES
N3 (clue 1)    index 210  official code  721  record board: differs (...)
C14 (clue 2)   index  45  official code 1017  record board: differs (...)
N14 (clue 3)   index 221  official code  994  record board: differs (...)
C3 (clue 4)    index  34  official code  829  record board: differs (...)
```

**Conclusion.** H2-461 is a **starter-legal board under the official rules**. The handoff's wording "row 9, column 8 (I8)" was right: I is the 9th row.

**Two limits on this check:**
- **The booklet itself wasn't read.** I couldn't open the archived official instruction booklet: the fetch tool was blocked from web.archive.org, and auto mode blocked the browser. The check rests on two independent secondary sources that agree. To confirm against the primary source, open [the archived booklet](https://web.archive.org/web/20071006033127/http://uk.eternityii.com/Download.ashx?id=19934) and look at the starter diagram.
- **The record doesn't use the clue pieces.** H2-461 has none of the four optional hint tiles in its hinted squares. That's allowed. It does mean the record wouldn't qualify under a stricter "all five hints" variant that some solvers use.

## 6. Conventions used in this repo

| Item | Convention |
|---|---|
| Tile data | `reviews/2026-12-23/data.csv`: header line, then rows `N,E,S,W` as 16-bit binary; grey = `1111111111111111` |
| Tile IDs | 0-based in code (official #139 = ID 138) |
| Board file | JSON list of 256 ints, row-major from top-left; `code = 4·ID + r`, r = clockwise quarter turns |
| Starter | `board[135] == 552` |
| Record rule | Full board passes two independent checkers and is saved under a new name |

## 7. What this means for the work

- The goal is consistent with the official puzzle. **462 is the next milestone. Reaching 467–470 would match the best results ever published**, and 480 has never been achieved.
- Verhaard's 467 recipe is the closest model for our solver **C**: late breaks with a capped schedule, no breaks between frame tiles, and a search order that doesn't end on a frame row. The best next change to C is probably its search order (finish the last rows column by column) plus his "save good tiles for late" heuristic.

Sources: [Wikipedia: Eternity II puzzle](https://en.wikipedia.org/wiki/Eternity_II_puzzle) · [Eternity2Puzzles.jl source](https://github.com/jwortmann/Eternity2Puzzles.jl) (`src/core.jl`, `docs/src/theory.md`) · [Verhaard: EII results](http://www.shortestpath.se/eii/results.html) · [Verhaard: solver details](http://www.shortestpath.se/eii/eii_details.html)
