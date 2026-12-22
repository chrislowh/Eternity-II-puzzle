"""Summarise a run_compare.ps1 output folder.

Every best board is re-checked with reviews/2026-12-23/independent_check.py (a second,
independent checker; the solvers already self-check in C++). Writes summary.md next to
results.jsonl. Any board scoring >= 462 is flagged as a candidate record.

Usage: py -3.13 collect.py RUN_DIR
"""
import json
import pathlib
import re
import statistics
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
REVIEW = ROOT / "reviews" / "2026-12-23"
CHECKER = REVIEW / "independent_check.py"
DATA = REVIEW / "data.csv"
RECORD = 461


def check(board_path):
    """Return the independent checker's score, or None if it failed."""
    r = subprocess.run([sys.executable, "-I", str(CHECKER), str(DATA), str(board_path)],
                       capture_output=True, text=True)
    m = re.search(r"^score (\d+)", r.stdout, re.M)
    if r.returncode != 0 or not m:
        return None
    if "I8 tile 552" not in r.stdout:
        return None
    return int(m.group(1))


def main(run_dir):
    run_dir = pathlib.Path(run_dir)
    rows = [json.loads(l) for l in (run_dir / "results.jsonl").read_text(encoding="utf-8-sig").splitlines() if l.strip()]
    lines = [f"# Comparison run {run_dir.name}", "",
             "| arm | seed | best | checker | t_best (s) | t_460 (s) | distinct >=460 | notes |",
             "|---|---:|---:|---:|---:|---:|---:|---|"]
    by_arm = {}
    candidates = []
    for r in sorted(rows, key=lambda r: (r["solver"], r["seed"])):
        board = pathlib.Path(r["file"])
        ind = check(board) if board.exists() else None
        ok = ind == r["best"]
        note = "" if ok else "**CHECKER MISMATCH**"
        if ok and ind >= RECORD + 1:
            note = "**CANDIDATE RECORD**"
            candidates.append(board)
        t460 = f'{r["t_threshold"]:.1f}' if r["t_threshold"] >= 0 else "-"
        lines.append(f'| {r["solver"]} | {r["seed"]} | {r["best"]} | {ind if ind is not None else "FAIL"} | '
                     f'{r["t_best"]:.1f} | {t460} | {r["distinct_ge_threshold"]} | {note} |')
        by_arm.setdefault(r["solver"], []).append(r)

    lines += ["", "| arm | runs | best | median best | runs reaching 460 | total distinct >=460 |",
              "|---|---:|---:|---:|---:|---:|"]
    for arm, rs in sorted(by_arm.items()):
        bests = [r["best"] for r in rs]
        lines.append(f"| {arm} | {len(rs)} | {max(bests)} | {statistics.median(bests)} | "
                     f'{sum(r["t_threshold"] >= 0 for r in rs)} | {sum(r["distinct_ge_threshold"] for r in rs)} |')
    if candidates:
        lines += ["", "## Candidate records (>= 462)", "",
                  "Copy these boards out of runs/ under a new name and verify them again before claiming anything:", ""]
        lines += [f"- `{c}`" for c in candidates]
    text = "\n".join(lines) + "\n"
    (run_dir / "summary.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main(sys.argv[1])
