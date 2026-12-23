# H521 engine (previous owner): small moves and graph indexing

The original engine is preserved in `archive/` and is not developed further. It searched with moves of at most 3 tiles around H2-461 and indexed the boards it reached (15.47M boards).

- **Result:** reached 461 (H2-461); **no 462** in 15.47M indexed boards. [Observed by the previous owner]
- **Proved under its move set:** every path from H2-461 to ≥ 462 using ≤ 3-tile moves passes through ≤ 457 (the floor-458 closure certificate). [Proved, reviewed in REVIEW.md §2]
- **Lesson:** a search that walks short paths from one board can't cross a 4+ point barrier. That motivated A (larger exact moves) and C (new basins). See 05-difficulties.
