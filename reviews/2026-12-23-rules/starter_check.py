"""Check our data.csv and the record board against an independent encoding of the official
Eternity II rules: Eternity2Puzzles.jl (Janos Wortmann, MIT licence), commit 951e3b3.

That package stores pieces as edge colours in order [bottom, left, top, right] (clockwise),
board[row, col] with row 1 = top row A, column 1 = left, rotation = clockwise quarter turns,
and places the pre-set pieces as (src/core.jl):
    board[9, 8]   = 139 << 2 | 2    # I8  starter (mandatory)
    board[14, 3]  = 181 << 2 | 3    # N3  (Clue Puzzle 1, optional)
    board[3, 14]  = 255 << 2 | 3    # C14 (Clue Puzzle 2, optional)
    board[14, 14] = 249 << 2 | 0    # N14 (Clue Puzzle 3, optional)
    board[3, 3]   = 208 << 2 | 3    # C3  (Clue Puzzle 4, optional)

Usage (from this folder):
    py -3.13 starter_check.py ../2026-12-23/data.csv ../2026-12-23/best-H2-461.json
"""
import json
import sys

PIECES = "e2pieces-Eternity2Puzzles.jl.txt"  # sha256 14b5ff7e...6d46f2e
PRESET = {"I8 (starter)": (9, 8, 139, 2), "N3 (clue 1)": (14, 3, 181, 3), "C14 (clue 2)": (3, 14, 255, 3),
          "N14 (clue 3)": (14, 14, 249, 0), "C3 (clue 4)": (3, 3, 208, 3)}


def rot(p, r):  # our convention: N,E,S,W; r clockwise turns; new side k = old side k-r
    return tuple(p[(k - r) % 4] for k in range(4))


def main(data_csv, board_json):
    jl = [list(map(int, l.split())) for l in open(PIECES) if l.strip()]
    ours = [tuple(int(x, 2) for x in l.split(",")[:4]) for l in open(data_csv).read().splitlines()[1:] if l.strip()]
    assert len(jl) == len(ours) == 256
    theirs = [(p[2], p[3], p[0], p[1]) for p in jl]  # [bottom,left,top,right] -> N,E,S,W

    # 1. Same pieces, same numbering: one colour bijection and one fixed rotation offset for all 256.
    cmap, offsets = {}, set()
    for i, (a, b) in enumerate(zip(ours, theirs)):
        for r in range(4):
            m = dict(cmap)
            if all(m.setdefault(x, y) == y for x, y in zip(a, rot(b, r))):
                cmap, _ = m, offsets.add(r)
                break
        else:
            sys.exit(f"piece {i + 1} does not correspond")
    assert len(set(cmap.values())) == len(cmap), "colour map not one-to-one"
    print(f"pieces: all 256 correspond by number; colour map one-to-one ({len(cmap)} colours); "
          f"stored-orientation offset {offsets}")
    inv = {v: k for k, v in cmap.items()}

    # 2. Preset squares: where the official piece/orientation lands in our conventions.
    b = json.load(open(board_json))
    for name, (row, col, piece, r) in PRESET.items():
        q = jl[piece - 1]
        bottom, left, top, right = (q[(s - r) % 4] for s in range(4))  # Julia mod1(s - r, 4) with s = 1..4
        want = tuple(inv[c] for c in (top, right, bottom, left))
        idx = (row - 1) * 16 + (col - 1)
        code = next(4 * (piece - 1) + rr for rr in range(4) if rot(ours[piece - 1], rr) == want)
        have = b[idx]
        status = "MATCHES" if have == code else f"differs (board has piece {have // 4 + 1}, code {have})"
        print(f"{name:14s} index {idx:3d}  official code {code:4d}  record board: {status}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
