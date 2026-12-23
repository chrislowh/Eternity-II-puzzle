"""Scan every board in a run folder for scores >= --min and verify hits with two more checkers.

1. independent_check.py (reviews/2026-12-23), on every best-*.json in the folder.
2. For boards scoring >= --min: the original handoff verify.py, read unmodified from the archived
   ZIP into a temporary folder each time, next to its own data.csv.
   (The C++ solvers already self-checked every best board: that is the third checker.)

Confirmed boards are copied to work/autoloop/candidates/ and listed in candidates.md (in the run
folder) and in work/autoloop/CANDIDATES_FOUND.md (which the Improver cycle reads first).
Exit code 2 if any confirmed candidate, else 0.

Usage: py -3.13 scan_candidates.py RUN_DIR [--min 463]
"""
import argparse
import datetime
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import zipfile

WORK = pathlib.Path(__file__).resolve().parents[1]
ROOT = WORK.parent
sys.path.insert(0, str(WORK / "common"))
from collect import check  # noqa: E402  (independent_check.py wrapper)

ZIP = ROOT / "archive" / "2026-12-23-handoff-send-first" / "Claude_EternityII_Review_20261223.zip"
CAND_DIR = WORK / "autoloop" / "candidates"
FOUND = WORK / "autoloop" / "CANDIDATES_FOUND.md"


def legacy_verify(board):
    """Score from the handoff's verify.py, or None if it failed."""
    with tempfile.TemporaryDirectory() as t:
        z = zipfile.ZipFile(ZIP)
        for n in ("verify461/verify.py", "verify461/data.csv"):
            (pathlib.Path(t) / n.split("/")[1]).write_bytes(z.read(n))
        shutil.copy(board, pathlib.Path(t) / "best-candidate.json")
        r = subprocess.run([sys.executable, "-I", "verify.py"], cwd=t, capture_output=True, text=True)
        try:
            return json.loads(r.stdout.strip().splitlines()[0])[0] if r.returncode == 0 else None
        except (ValueError, IndexError):
            return None


def main():
    p = argparse.ArgumentParser()
    p.add_argument("run_dir")
    p.add_argument("--min", type=int, default=463)
    a = p.parse_args()
    run = pathlib.Path(a.run_dir).resolve()
    boards = sorted(run.glob("best-*.json"))
    hits, best = [], (-1, None)
    for b in boards:
        s = check(b)
        if s is None:
            print(f"CHECK FAILED: {b.name}")
            continue
        if s > best[0]:
            best = (s, b)
        if s >= a.min:
            lv = legacy_verify(b)
            hits.append((s, lv, b))
    lines = [f"# Candidate scan of {run.name}", "",
             f"Boards scanned: {len(boards)}. Best: {best[0]} ({best[1].name if best[1] else '-'}). Threshold: {a.min}.", ""]
    confirmed = []
    for s, lv, b in hits:
        ok = lv == s
        lines.append(f"- {b.name}: independent_check {s}, verify.py {lv}: {'CONFIRMED' if ok else '**DISAGREE**'}")
        if ok:
            CAND_DIR.mkdir(parents=True, exist_ok=True)
            dest = CAND_DIR / f"{datetime.date.today():%Y%m%d}-{s}-{run.name}-{b.stem}.json"
            shutil.copy(b, dest)
            confirmed.append((s, dest))
    if not hits:
        lines.append("No board at or above the threshold.")
    (run / "candidates.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    if confirmed:
        with open(FOUND, "a", encoding="utf-8") as f:
            for s, dest in confirmed:
                f.write(f"- {datetime.datetime.now():%Y-%m-%d %H:%M} **{s}** `{dest.relative_to(ROOT)}` "
                        f"(run {run.name}); needs a records folder under reviews/ and a CHAMPION.md entry\n")
        sys.exit(2)


if __name__ == "__main__":
    main()
