"""Summarise a run_compare.ps1 output folder.

Every best board is re-checked with reviews/2026-12-23/independent_check.py (a second,
independent checker; the solvers already self-check in C++). Writes summary.md next to
results.jsonl. Any board scoring >= 462 is flagged as a candidate record.

It also records the run in the git-tracked ledger work/RUNS.md: one row per run folder, with the
code version taken from the folder's manifest.json (written by run_compare.ps1). Re-collecting a
folder replaces its row, so the ledger never holds duplicates.

Usage: py -3.13 collect.py RUN_DIR [--no-ledger]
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
LEDGER = ROOT / "work" / "RUNS.md"
LEDGER_HEAD = """# Run ledger

Written automatically by `work/common/collect.py` at the end of every `run_compare.ps1` run, one row per
run folder under `work/runs/`; that folder holds the full detail (`summary.md`, `manifest.json`, boards, logs).
Do not edit rows by hand; write interpretation in `JOURNAL.md` instead.

- **code**: git commit when the run started; `+wip` means uncommitted changes (listed in `manifest.json`).
  `~` marks a code version inferred after the fact for runs made before manifests existed.
- **bins**: first 8 hex digits of the SHA-256 of each solver binary or script used.
- **checker**: every best board re-scored by `reviews/2026-12-23/independent_check.py`.

| run | started | code | bins | runs | per arm: best (median) | >=462 | checker | note |
|---|---|---|---|---|---|---|---|---|
"""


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
        ind = check(board) if r["file"] and board.is_file() else None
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
    if "--no-ledger" not in sys.argv:
        mismatches = sum(1 for l in lines if "CHECKER MISMATCH" in l)
        update_ledger(run_dir, rows, by_arm, candidates, mismatches)


def update_ledger(run_dir, rows, by_arm, candidates, mismatches):
    mpath = run_dir / "manifest.json"
    m = json.loads(mpath.read_text(encoding="utf-8-sig")) if mpath.exists() else {}
    if m.get("commit"):
        code = ("~" if m.get("inferred") else "") + m["commit"] + ("+wip" if m.get("uncommitted") else "")
    else:
        code = "unknown"
    bins = ", ".join(f"{pathlib.Path(k).name} {v[:8]}" for k, v in m.get("sha256", {}).items()) or "-"
    seeds = sorted({r["seed"] for r in rows})
    secs = m.get("seconds") or round(max(r.get("time_limit", 0) for r in rows))
    shape = f"{len(by_arm)} arms x {len(seeds)} seeds x {secs} s"
    per_arm = "; ".join(f"{a} {max(r['best'] for r in rs)} ({statistics.median([r['best'] for r in rs]):g})"
                        for a, rs in sorted(by_arm.items()))
    started = m.get("started", run_dir.name).replace("T", " ")
    cand = ", ".join(c.name for c in candidates) if candidates else "none"
    chk = "all agree" if mismatches == 0 else f"**{mismatches} MISMATCH**"
    note = m.get("note", "").replace("|", "/")
    row = f"| {run_dir.name} | {started} | {code} | {bins} | {shape} | {per_arm} | {cand} | {chk} | {note} |"
    lines = LEDGER.read_text(encoding="utf-8").splitlines() if LEDGER.exists() else LEDGER_HEAD.splitlines()
    key = f"| {run_dir.name} |"
    for i, l in enumerate(lines):
        if l.startswith(key):
            lines[i] = row
            break
    else:
        lines.append(row)
    eol = "\r\n" if LEDGER.exists() and b"\r\n" in LEDGER.read_bytes() else "\n"  # keep the file's line endings
    LEDGER.write_bytes((eol.join(lines) + eol).encode("utf-8"))
    print(f"ledger: {LEDGER}")


if __name__ == "__main__":
    main(sys.argv[1])
