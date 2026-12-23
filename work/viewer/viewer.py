"""Local run viewer for the Eternity II work.

    py -3.13 work/viewer/viewer.py            (then open http://127.0.0.1:8765)
    py -3.13 work/viewer/viewer.py --port 9000 --no-browser

Read-only: it reads work/runs/, reviews/ and the tile data, and never writes anything.
It listens on 127.0.0.1 only. Scores shown are the viewer's own count of matched joins,
for display; records still need the two independent checkers.
"""
import argparse
import http.server
import json
import os
import pathlib
import re
import threading
import time
import urllib.parse
import webbrowser

HERE = pathlib.Path(__file__).resolve().parent
WORK = HERE.parent
ROOT = WORK.parent
RUNS = WORK / "runs"
REVIEWS = ROOT / "reviews"
DATA = REVIEWS / "2026-12-23" / "data.csv"
FRAME = 65535
LIVE_SECONDS = 180  # a run counts as live if a file in it changed this recently

BOARD_RE = re.compile(r"best-(?P<arm>.+?)-(?P<stage>[A-Z])-w(?P<w>\d+)c(?P<c>\d+)-seed(?P<seed>\d+)\.json$")
CYCLES_RE = re.compile(r"cycles-(?P<arm>.+)-s(?P<seed>\d+)\.jsonl$")


def load_pieces():
    rows = DATA.read_text().splitlines()[1:]
    raw = [tuple(int(x, 2) for x in r.split(",")[:4]) for r in rows if r.strip()]
    # map colour ids to small indices: 0 = frame grey, then border colours, then interior colours
    border = sorted({c for p in raw if FRAME in p for c in p if c != FRAME})
    inner = sorted({c for p in raw for c in p} - set(border) - {FRAME})
    index = {FRAME: 0}
    for c in border + inner:
        index[c] = len(index)
    return [[index[c] for c in p] for p in raw], len(border), len(inner)


PIECES, N_BORDER, N_INNER = load_pieces()


def oriented(code):
    p = PIECES[code // 4]
    r = code % 4  # clockwise quarter turns: new north = old west
    return [p[(k - r) % 4] for k in range(4)]


def score_board(codes):
    """Return (score, h, v, mismatches, valid) for a list of 256 tile codes."""
    valid = len(codes) == 256 and sorted(c // 4 for c in codes) == list(range(256))
    if len(codes) != 256:
        return 0, 0, 0, [], False
    a = [oriented(c) for c in codes]
    bad = []
    h = v = 0
    for i in range(256):
        r, c = divmod(i, 16)
        if c < 15:
            if a[i][1] == a[i + 1][3]:
                h += 1
            else:
                bad.append([i, "E"])
        if r < 15:
            if a[i][2] == a[i + 16][0]:
                v += 1
            else:
                bad.append([i, "S"])
    return h + v, h, v, bad, valid


_cache = {}  # path -> (mtime, result)
_lock = threading.Lock()


def read_board(path):
    path = pathlib.Path(path)
    mt = path.stat().st_mtime
    with _lock:
        hit = _cache.get(path)
        if hit and hit[0] == mt:
            return hit[1]
    codes = json.loads(path.read_text(encoding="utf-8-sig"))
    if not (isinstance(codes, list) and len(codes) == 256 and all(isinstance(c, int) and 0 <= c < 1024 for c in codes)):
        raise ValueError("not a board file (expected 256 tile codes)")
    s, h, v, bad, valid = score_board(codes)
    res = {"codes": codes, "score": s, "h": h, "v": v, "mismatches": bad, "valid": valid, "mtime": mt}
    with _lock:
        _cache[path] = (mt, res)
    return res


def rel(p):
    return pathlib.Path(p).resolve().relative_to(ROOT).as_posix()


BOARD_DIRS = (RUNS, REVIEWS, WORK / "autoloop" / "candidates")


def safe_path(relpath):
    """Only board files under the run, review and candidate folders may be read."""
    p = (ROOT / relpath).resolve()
    if p.suffix != ".json" or not p.is_file() or not any(d.resolve() in p.parents for d in BOARD_DIRS):
        raise PermissionError(relpath)
    return p


def read_json(p, default=None):
    try:
        return json.loads(pathlib.Path(p).read_text(encoding="utf-8-sig"))
    except Exception:
        return default


def run_started(d, manifest):
    s = (manifest or {}).get("started")
    if s:
        try:
            return time.mktime(time.strptime(s[:19], "%Y-%m-%dT%H:%M:%S"))
        except ValueError:
            pass
    m = re.match(r"(\d{8}-\d{6})", d.name)
    if m:
        return time.mktime(time.strptime(m.group(1), "%Y%m%d-%H%M%S"))
    return d.stat().st_mtime


def run_overview(d):
    manifest = read_json(d / "manifest.json", {}) or {}
    files = list(d.iterdir())
    newest = max((f.stat().st_mtime for f in files), default=d.stat().st_mtime)
    done = (d / "results.jsonl").exists() and (d / "summary.md").exists()
    best = None
    for f in d.glob("cycles-*.jsonl"):
        for line in f.read_text(encoding="utf-8-sig").splitlines():
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            for k in ("a_best", "c_best"):
                if isinstance(rec.get(k), int):
                    best = rec[k] if best is None else max(best, rec[k])
    if best is None:
        for line in (d / "results.jsonl").read_text(encoding="utf-8-sig").splitlines() if (d / "results.jsonl").exists() else []:
            try:
                b = json.loads(line).get("best")
            except ValueError:
                continue
            if isinstance(b, int):
                best = b if best is None else max(best, b)
    return {
        "name": d.name,
        "started": run_started(d, manifest),
        "seconds": manifest.get("seconds"),
        "until": manifest.get("until"),
        "note": manifest.get("note", ""),
        "commit": manifest.get("commit"),
        "branch": manifest.get("branch"),
        "boards": sum(1 for f in files if f.name.startswith("best-")),
        "best": best,
        "live": (not done) and (time.time() - newest < LIVE_SECONDS),
        "done": done,
        "newest": newest,
    }


def list_runs():
    if not RUNS.exists():
        return []
    out = [run_overview(d) for d in RUNS.iterdir() if d.is_dir()]
    out.sort(key=lambda r: r["started"], reverse=True)
    return out


def run_detail(name):
    d = (RUNS / name).resolve()
    if d.parent != RUNS.resolve() or not d.is_dir():
        raise PermissionError(name)
    ov = run_overview(d)
    t0 = ov["started"]
    streams = {}  # key -> {arm, seed, worker, cycles: [...]}
    boards = []
    have_cycles = False
    for f in sorted(d.glob("cycles-*.jsonl")):
        m = CYCLES_RE.search(f.name)
        if not m:
            continue
        have_cycles = True
        arm = m.group("arm")
        for line in f.read_text(encoding="utf-8-sig").splitlines():
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            w, c, seed = rec.get("worker", 0), rec.get("cycle", 0), rec.get("seed")
            key = f"{arm} s{m.group('seed')} w{w}"
            st = streams.setdefault(key, {"key": key, "arm": arm, "seed": int(m.group("seed")), "worker": w, "cycles": []})
            a_file = d / f"best-{arm}-A-w{w}c{c}-seed{seed}.json"
            t = (a_file.stat().st_mtime - t0) if a_file.exists() else None
            st["cycles"].append({"cycle": c, "c_best": rec.get("c_best"), "a_best": rec.get("a_best"), "t": t})
            if a_file.exists() and isinstance(rec.get("a_best"), int):
                boards.append({"path": rel(a_file), "score": rec["a_best"], "stream": key, "cycle": c, "t": t})
    if not have_cycles:  # older runs: score the boards directly
        for f in d.glob("best-*.json"):
            m = BOARD_RE.search(f.name)
            try:
                b = read_board(f)
            except Exception:
                continue
            arm = m.group("arm") if m else f.stem
            key = f"{arm} w{m.group('w')}" if m else arm
            t = f.stat().st_mtime - t0
            st = streams.setdefault(key, {"key": key, "arm": arm, "seed": None, "worker": 0, "cycles": []})
            st["cycles"].append({"cycle": int(m.group("c")) if m else 0, "c_best": None, "a_best": b["score"], "t": t})
            boards.append({"path": rel(f), "score": b["score"], "stream": key, "cycle": st["cycles"][-1]["cycle"], "t": t})
    for st in streams.values():
        st["cycles"].sort(key=lambda x: (x["t"] is None, x["t"] or 0, x["cycle"]))
        scores = [x["a_best"] for x in st["cycles"] if isinstance(x["a_best"], int)]
        st["best"] = max(scores) if scores else None
        st["latest"] = scores[-1] if scores else None
        st["n"] = len(st["cycles"])
    boards.sort(key=lambda b: (-b["score"], b["t"] or 0))
    decision = (d / "decision.md").read_text(encoding="utf-8-sig") if (d / "decision.md").exists() else None
    hist = {}
    for b in boards:
        hist[b["score"]] = hist.get(b["score"], 0) + 1
    return {
        "run": ov,
        "streams": sorted(streams.values(), key=lambda s: (s["arm"], s["seed"] or 0, s["worker"])),
        "boards": boards[:300],
        "histogram": sorted(hist.items(), reverse=True),
        "decision": decision,
        "now": time.time() - t0,
    }


def list_records():
    out = []
    for f in sorted(REVIEWS.rglob("*.json")):
        codes = read_json(f)
        if isinstance(codes, list) and len(codes) == 256:
            b = read_board(f)
            out.append({"path": rel(f), "name": f.name, "folder": f.parent.name, "score": b["score"]})
    cand = WORK / "autoloop" / "candidates"
    if cand.exists():
        for f in sorted(cand.glob("*.json")):
            b = read_board(f)
            out.append({"path": rel(f), "name": f.name, "folder": "autoloop/candidates", "score": b["score"]})
    out.sort(key=lambda r: -r["score"])
    return out


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, body, ctype="application/json", code=200):
        if isinstance(body, (dict, list)):
            body = json.dumps(body)
        data = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        q = {k: v[0] for k, v in urllib.parse.parse_qs(u.query).items()}
        try:
            if u.path in ("/", "/index.html"):
                return self.send((HERE / "index.html").read_text(encoding="utf-8"), "text/html")
            if u.path == "/api/pieces":
                return self.send({"pieces": PIECES, "n_border": N_BORDER, "n_inner": N_INNER})
            if u.path == "/api/runs":
                return self.send({"runs": list_runs(), "now": time.time()})
            if u.path == "/api/run":
                return self.send(run_detail(q.get("name", "")))
            if u.path == "/api/board":
                p = safe_path(q.get("path", ""))
                b = read_board(p)
                return self.send({**b, "path": rel(p)})
            if u.path == "/api/records":
                return self.send({"records": list_records()})
            return self.send({"error": "not found"}, code=404)
        except PermissionError:
            return self.send({"error": "not allowed"}, code=403)
        except Exception as e:  # keep the viewer up
            return self.send({"error": f"{type(e).__name__}: {e}"}, code=500)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--no-browser", action="store_true")
    a = ap.parse_args()
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", a.port), Handler)
    url = f"http://127.0.0.1:{a.port}/"
    print(f"Eternity II viewer at {url}  (Ctrl+C to stop)", flush=True)
    if not a.no_browser:
        threading.Timer(0.5, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
