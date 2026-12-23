"""C -> A pipeline: build fresh basins with solver C, polish each with solver A.

Each worker loops until the time budget runs out:
  1. run C-breaks for --c-time seconds with a fresh seed (a new board from scratch);
  2. run A-assign for --a-time seconds starting from C's best board;
  3. record both scores.
Every cycle starts a new, independent basin, so each one is another chance at 462.

Writes all boards and per-cycle results (cycles-<name>-s<seed>.jsonl) to --out, and prints one final JSON
line in the same format as the C++ solvers, so run_compare.ps1 / collect.py can treat it as
an arm ("CA"). Progress goes to stderr. Standard library only.

Usage (from work/):
    py -3.13 CA-pipeline/pipeline.py --time 300 --workers 1 --seed 1 --out runs/ca
    [--c-time 60] [--a-time 15] [--threshold 460] [--name CA]
    [--config champion.json] [--breaks EXE] [--assign EXE] [--c-args "..."] [--a-args "..."]

--config reads breaks/assign/c_time/a_time/c_args/a_args from a JSON file (paths relative to
work/), e.g. autoloop/champion/champion.json. Explicit command-line options override it.
--c-args / --a-args are extra options passed to C-breaks / A-assign (e.g. "--budget 28").
"""
import argparse
import json
import pathlib
import shlex
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

WORK = pathlib.Path(__file__).resolve().parents[1]
ROOT = WORK.parent
BREAKS = WORK / "C-breaks" / "bin" / "breaks.exe"
ASSIGN = WORK / "A-assign" / "bin" / "assign.exe"
DATA = ROOT / "reviews" / "2026-12-23" / "data.csv"
MIN_STAGE = 3.0  # seconds; do not start a stage shorter than this


def run_solver(exe, args):
    """Run one solver; return its summary dict (last JSON line on stdout) or None."""
    r = subprocess.run([str(exe), *map(str, args)], capture_output=True, text=True)
    lines = [l for l in r.stdout.splitlines() if l.startswith("{")]
    if r.returncode != 0 or not lines:
        sys.stderr.write(f"solver failed ({exe.name}, code {r.returncode}): {r.stderr[-500:]}\n")
        return None
    return json.loads(lines[-1])


class Pipeline:
    def __init__(self, a):
        self.a = a
        self.out = pathlib.Path(a.out).resolve()
        self.out.mkdir(parents=True, exist_ok=True)
        self.t0 = time.monotonic()
        self.deadline = self.t0 + a.time
        self.lock = threading.Lock()
        self.best, self.best_file, self.t_best, self.t_thr = -1, "", -1.0, -1.0
        self.distinct = 0
        self.cycles = []

    def elapsed(self):
        return time.monotonic() - self.t0

    def note(self, sc, path, distinct=0):
        with self.lock:
            self.distinct += distinct
            if sc >= self.a.threshold and self.t_thr < 0:
                self.t_thr = self.elapsed()
            if sc > self.best:
                self.best, self.best_file, self.t_best = sc, path, self.elapsed()
                sys.stderr.write(f"[{self.a.name} seed {self.a.seed}] {self.t_best:.1f}s best {sc} ({pathlib.Path(path).name})\n")

    def worker(self, w):
        cycle = 0
        while True:
            left = self.deadline - time.monotonic()
            if left < MIN_STAGE:
                return
            seed = self.a.seed * 100000 + w * 1000 + cycle
            tag = f"w{w}c{cycle}"
            c_time = min(self.a.c_time, left)
            common = ["--data", DATA, "--seed", seed, "--out", self.out, "--threshold", self.a.threshold]
            c = run_solver(self.a.breaks, ["--time", f"{c_time:.1f}", "--name", f"{self.a.name}-C-{tag}",
                                           *common, *shlex.split(self.a.c_args)])
            rec = {"worker": w, "cycle": cycle, "seed": seed, "c_best": c["best"] if c else None, "a_best": None}
            if c and c["best"] >= 0:
                self.note(c["best"], c["file"])
                left = self.deadline - time.monotonic()
                if left >= MIN_STAGE:
                    a_time = min(self.a.a_time, left)
                    ar = run_solver(self.a.assign, [*shlex.split(self.a.a_args), "--time", f"{a_time:.1f}", "--start", c["file"],
                                            "--name", f"{self.a.name}-A-{tag}", *common])
                    if ar:
                        rec["a_best"] = ar["best"]
                        rec["a_distinct"] = ar["distinct_ge_threshold"]
                        self.note(ar["best"], ar["file"], ar["distinct_ge_threshold"])
            with self.lock:
                self.cycles.append(rec)
                with open(self.out / f"cycles-{self.a.name}-s{self.a.seed}.jsonl", "a", encoding="utf-8") as f:
                    f.write(json.dumps(rec) + "\n")
            cycle += 1

    def run(self):
        with ThreadPoolExecutor(self.a.workers) as ex:
            list(ex.map(self.worker, range(self.a.workers)))
        finals = [max(x for x in (c["c_best"], c["a_best"]) if x is not None)
                  for c in self.cycles if c["c_best"] is not None and c["c_best"] >= 0]
        summary = {
            "solver": self.a.name, "seed": self.a.seed, "time_limit": self.a.time,
            "elapsed": round(self.elapsed(), 2), "best": self.best, "t_best": round(self.t_best, 2),
            "threshold": self.a.threshold, "t_threshold": round(self.t_thr, 2),
            "distinct_ge_threshold": self.distinct, "file": self.best_file,
            "cycles": len(self.cycles), "basins_ge460": sum(f >= 460 for f in finals),
            "basins_ge461": sum(f >= 461 for f in finals),
            "a_gain": [c["a_best"] - c["c_best"] for c in self.cycles if c.get("a_best") is not None],
        }
        print(json.dumps(summary), flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--time", type=float, default=300)
    p.add_argument("--workers", type=int, default=1)
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--out", default=".")
    p.add_argument("--c-time", type=float, default=None)
    p.add_argument("--a-time", type=float, default=None)
    p.add_argument("--config", help="JSON with breaks/assign/c_time/a_time/c_args/a_args")
    p.add_argument("--breaks", help="C-breaks executable")
    p.add_argument("--assign", help="A-assign executable")
    p.add_argument("--c-args", default=None, help="extra options for C-breaks")
    p.add_argument("--a-args", default=None, help="extra options for A-assign")
    p.add_argument("--threshold", type=int, default=460)
    p.add_argument("--name", default="CA")
    p.add_argument("--data", help="ignored; accepted so run_compare.ps1 can pass its common arguments")
    a = p.parse_args()
    cfg = json.loads(pathlib.Path(a.config).read_text(encoding="utf-8")) if a.config else {}
    defaults = {"breaks": BREAKS, "assign": ASSIGN, "c_time": 60.0, "a_time": 15.0, "c_args": "", "a_args": ""}
    for k, d in defaults.items():
        if getattr(a, k) is None:
            v = cfg.get(k, d)
            if k in ("breaks", "assign") and k in cfg:
                v = WORK / v
            setattr(a, k, v)
    a.breaks, a.assign = pathlib.Path(a.breaks), pathlib.Path(a.assign)
    a.c_time, a.a_time = float(a.c_time), float(a.a_time)
    for exe in (a.breaks, a.assign):
        if not exe.exists():
            sys.exit(f"missing {exe}; run build.ps1 first")
    Pipeline(a).run()


if __name__ == "__main__":
    main()
