# 1. The problem

Full primer: `reviews/2026-12-23-rules/RULES.md`. This chapter keeps only what the rest of the docs rely on.

## Rules [Literature + Proved]
- 256 square tiles on a 16×16 board: **4 corners, 56 edge tiles, 196 interior tiles**.
- Each tile edge carries a colour/pattern. Tiles can be **rotated but not flipped**.
- Grey (the border colour) must face outward. That forces the frame tiles' positions to the ring and fixes their orientation.
- There are **22 colours + grey**. **5 frame colours** occur only on the 60 joins between frame tiles; **17 interior colours** occur on the other 420 joins. Every colour occurs an even number of times. [Proved: `reviews/2026-12-23/REVIEW.md` §1]
- **The starter is mandatory:** tile #139 at I8, in its official orientation. Four extra clue tiles exist but are optional. [Proved against Eternity2Puzzles.jl: `reviews/2026-12-23-rules/`]

## Our encoding
- Cells are indexed `0..255`, row-major, from the top-left. Row = index ÷ 16, column = index mod 16. Rows A–P run top to bottom and columns 1–16 left to right, so **I8 = row 8, column 7 (0-based) = index 135**.
- A board is a list of 256 **codes**: `code = 4 × tileID + r`, where `r` is the number of clockwise quarter-turns. A tile's sides are listed N, E, S, W. After rotation, side *k* shows the original side *(k − r) mod 4*.
- **The starter is `board[135] == 552`**: tile ID 138 (0-based) = physical #139, with r = 0.

## Scoring
$$\text{score} = \#\{\text{joins } (c, c') : \text{colour}(c \to c') = \text{colour}(c' \to c)\} \in [0, 480]$$

A board must be *legal* (every tile used once, frame tiles on the frame with grey facing out, the starter in place) before its score counts. Records also need **two independent checkers** to agree, plus the original `verify.py` (see `reviews/*-record-*/VERIFY.md`).

## Goal
The project goal is ≥ 462 (**reached 2026-12-23**), then as high as possible. The best published result is 467 (Verhaard, 2008, prize-winning); 470 is cited as the highest known score. [Literature]
