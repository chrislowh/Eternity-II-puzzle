# Understanding Eternity II: index

A living explanation of **why the puzzle is hard, how our methods work, and what we have learned**. It is written for someone new to the project. It is maintained by the Scribe agent (`work/autoloop/prompts/scribe.md`) and by the owner.

**Evidence tags** (on every claim):
- **[Proved]**: a proof or an independently checked certificate or board.
- **[Observed]**: measured by us, with a run id (see `work/RUNS.md`) or commit.
- **[Literature]**: from a cited source.
- **[Conjecture]**: a plausible belief, not yet tested.

## Reading order
1. [01-problem.md](01-problem.md): rules, coordinates, scoring.
2. [02-mathematics.md](02-mathematics.md): how big and how hard; why high scores are plentiful but hard to reach.
3. [03-landscape.md](03-landscape.md): what we measured about the search space.
4. [04-algorithms/](04-algorithms/): one file per method.
5. [05-difficulties.md](05-difficulties.md): dead ends and negative results.
6. [06-open-questions.md](06-open-questions.md): what we don't know yet.
7. [07-history.md](07-history.md): timeline of scores.

## Glossary
| Term | Meaning |
|---|---|
| **Join** | A shared edge between two neighbouring cells. There are 480 joins: 240 horizontal + 240 vertical. Pairs with the border don't count. |
| **Score** | The number of joins whose two colours match. 480 = solved. |
| **Mismatch / break / slip** | A join whose colours differ. "Break" and "slip" are used for mismatches allowed *on purpose* during a constructive search. |
| **Frame** | The outer ring: 4 corner cells and 56 edge cells. Their grey side faces outward, so each frame tile has one legal orientation. |
| **Frame colour / interior colour** | 5 colours appear only on joins *between* frame tiles. 17 colours appear on all other joins. |
| **Starter** | Official tile #139, fixed at I8: index 135, code 552 in our format. |
| **Basin** | A family of near-identical high-scoring boards reachable from each other by small moves. Two boards that differ in most cells are in different basins. |
| **Champion** | The solver configuration that currently wins equal-time races (`work/CHAMPION.md`). |
| **Race** | Champion against challenger, on the same fresh seeds at equal time (`work/autoloop/race.ps1`). |
| **Seed** | The random-number seed of a run. Same seed + same binary = same search. |

## Template for an algorithm file (`04-algorithms/*.md`)
1. **Idea in plain words** (3–5 sentences).
2. **Pseudo-code.**
3. **Why it works: the key maths.**
4. **Cost and speed** (complexity, measured rates).
5. **Parameters** (defaults, tuned values, what they do).
6. **Results** (tables with run ids).
7. **Failure modes** (what it can't do).
8. **Relation to the literature.**
