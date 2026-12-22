// Solver C: constructive backtracking with a scheduled mismatch ("break") budget.
//
// Cells are filled in a fixed scan order (the starter at cell 135 is pre-placed). At each
// position, every already-placed neighbour imposes a contact. A placement that matches all
// of them is exact; otherwise each unmatched contact is a break. The cumulative number of
// breaks at scan position k may not exceed sched[k]: zero before --break-start, then rising
// linearly to --budget at the last position. Exact placements are tried before breaking ones.
//
// A complete board with b breaks scores 480 - b. Each time one is found, the budget is
// lowered to b - 1, so the search then looks only for strictly better boards. The search
// restarts with freshly shuffled candidate orders after --restart-nodes nodes.
//
// Usage: breaks --data data.csv --time 300 --seed 1 --out DIR
//        [--order rows|frame] [--budget 48] [--break-start 200] [--restart-nodes 50000000]
//        [--stuck-only 1] [--break-tries 3] [--two-break-from 220] [--threshold 460]
//
// --order rows: plain row-major over the whole board (default; best in smoke tests, 453-456 in
//               10 s against 435-437 for frame). frame: the 60 frame cells clockwise from the
//               top-left, then the interior row by row.
// --stuck-only 1: break only at a position where no unused tile fits exactly.
// --break-tries N: try at most N breaking candidates per position (0 = all).
// --two-break-from K: allow placements that break two contacts only from position K.
#include "../common/e2.h"

using namespace e2;

namespace {

int pairIndex(int a, int b) {  // a < b, directions 0..3 -> 0..5
    static const int idx[4][4] = {{-1, 0, 1, 2}, {0, -1, 3, 4}, {1, 3, -1, 5}, {2, 4, 5, -1}};
    return idx[a][b];
}

struct Pos {
    int cell, cls;
    int nk;          // number of placed neighbours
    int dir[4];      // their directions, primary pair first
    int pair;        // pairIndex(dir[0], dir[1]) when nk >= 2
};

struct Solver {
    const Puzzle& P;
    Recorder& rec;
    Rng rng;
    int nc;
    std::vector<Pos> pos;
    // candidate codes per cell class
    std::vector<std::vector<int>> byPair[9][6];  // [(ca*nc+cb)], colours at the pair's two directions
    std::vector<std::vector<int>> byDir[9][4];   // [c], colour at one direction
    std::vector<int> all[9];
    std::vector<int> sched;
    int budget, breakStart;
    long long nodes = 0, restartNodes, totalNodes = 0, restarts = 0;
    bool abortRestart = false, outOfTime = false;
    double timeLimit;
    bool stuckOnly;
    int maxBreakTries, twoBreakFrom;
    int b[CELLS];
    bool used[256];
    int deepest = 0, deepestExact = 0;

    static int classOf(int i) {
        int r = i / W, c = i % W;
        int rr = r == 0 ? 0 : (r == W - 1 ? 2 : 1), cc = c == 0 ? 0 : (c == W - 1 ? 2 : 1);
        return rr * 3 + cc;
    }

    static std::vector<int> scanOrder(const std::string& kind) {
        std::vector<int> o;
        if (kind == "rows") {
            for (int i = 0; i < CELLS; i++) o.push_back(i);
        } else if (kind == "frame") {
            for (int c = 0; c < W; c++) o.push_back(c);                       // top, left to right
            for (int r = 1; r < W; r++) o.push_back(r * W + W - 1);           // right, downwards
            for (int c = W - 2; c >= 0; c--) o.push_back((W - 1) * W + c);    // bottom, right to left
            for (int r = W - 2; r >= 1; r--) o.push_back(r * W);              // left, upwards
            for (int r = 1; r < W - 1; r++)
                for (int c = 1; c < W - 1; c++) o.push_back(r * W + c);      // interior rows
        } else {
            throw std::runtime_error("unknown --order " + kind);
        }
        o.erase(std::remove(o.begin(), o.end(), STARTER_CELL), o.end());
        return o;
    }

    Solver(const Puzzle& p, Recorder& rc, const Args& a, double tl)
        : P(p), rec(rc), rng((uint64_t)a.num("seed", 1)), nc(p.ncolors),
          budget((int)a.num("budget", 48)), breakStart((int)a.num("break-start", 200)),
          restartNodes((long long)a.num("restart-nodes", 5e7)), timeLimit(tl),
          stuckOnly(a.num("stuck-only", 1) != 0), maxBreakTries((int)a.num("break-tries", 3)),
          twoBreakFrom((int)a.num("two-break-from", 220)) {
        // positions and their constraint directions
        std::vector<char> placed(CELLS, 0);
        placed[STARTER_CELL] = 1;
        static const int prio[4] = {0, 3, 1, 2};  // prefer N, W, then E, S as the lookup pair
        for (int cell : scanOrder(a.str("order", "rows"))) {
            Pos q{};
            q.cell = cell;
            q.cls = classOf(cell);
            for (int d : prio) { int j = nbr(cell, d); if (j >= 0 && placed[j]) q.dir[q.nk++] = d; }
            if (q.nk >= 2) {
                if (q.dir[0] > q.dir[1]) std::swap(q.dir[0], q.dir[1]);
                q.pair = pairIndex(q.dir[0], q.dir[1]);
            }
            pos.push_back(q);
            placed[cell] = 1;
        }
        // candidate tables
        int rep[9];
        for (int i = 0; i < CELLS; i++) rep[classOf(i)] = i;
        for (int k = 0; k < 9; k++) {
            for (int pi = 0; pi < 6; pi++) byPair[k][pi].assign(nc * nc, {});
            for (int d = 0; d < 4; d++) byDir[k][d].assign(nc, {});
            for (int t = 0; t < 256; t++) {
                if (t == STARTER_TILE) continue;
                for (int r = 0; r < 4; r++) {
                    int code = 4 * t + r;
                    if (!fits(P, code, rep[k])) continue;
                    all[k].push_back(code);
                    for (int d = 0; d < 4; d++) byDir[k][d][P.s(code, d)].push_back(code);
                    for (int x = 0; x < 4; x++)
                        for (int y = x + 1; y < 4; y++)
                            byPair[k][pairIndex(x, y)][P.s(code, x) * nc + P.s(code, y)].push_back(code);
                }
            }
        }
        setBudget(budget);
    }

    void setBudget(int bud) {
        budget = bud;
        int n = (int)pos.size(), span = std::max(1, n - breakStart);
        sched.assign(n + 1, 0);
        for (int k = 0; k < n; k++)
            sched[k] = k < breakStart ? 0 : std::min(bud, (int)(((long long)bud * (k - breakStart + 1) + span - 1) / span));
    }

    void shuffleAll() {
        for (int k = 0; k < 9; k++) {
            for (int pi = 0; pi < 6; pi++) for (auto& v : byPair[k][pi]) rng.shuffle(v);
            for (int d = 0; d < 4; d++) for (auto& v : byDir[k][d]) rng.shuffle(v);
            rng.shuffle(all[k]);
        }
    }

    void complete(int breaks) {
        rec.offer(b, MAXSCORE - breaks);
        if (breaks - 1 < budget) setBudget(std::max(0, breaks - 1));
    }

    // Place code at position k with `breaks` already used; recurse. Returns true to unwind.
    bool place(int k, int code, int total) {
        if (total > sched[k]) return false;
        int t = code >> 2;
        b[pos[k].cell] = code;
        used[t] = true;
        dfs(k + 1, total);
        used[t] = false;
        return abortRestart;
    }

    void dfs(int k, int breaks) {
        if (++nodes >= restartNodes) { abortRestart = true; return; }
        if ((nodes & 0xFFFFF) == 0 && rec.timer.sec() >= timeLimit) { abortRestart = outOfTime = true; return; }
        if (k > deepest) deepest = k;
        if (breaks == 0 && k > deepestExact) deepestExact = k;
        if (k == (int)pos.size()) { complete(breaks); return; }
        const Pos& q = pos[k];
        int want[4] = {-1, -1, -1, -1};
        for (int i = 0; i < q.nk; i++) {
            int d = q.dir[i];
            want[d] = P.s(b[nbr(q.cell, d)], (d + 2) & 3);
        }
        int da = q.nk >= 1 ? q.dir[0] : -1, db = q.nk >= 2 ? q.dir[1] : -1;
        // mismatches on constraint directions beyond the primary pair
        auto extra = [&](int code) {
            int m = 0;
            for (int i = 2; i < q.nk; i++) m += P.s(code, q.dir[i]) != want[q.dir[i]];
            return m;
        };
        const std::vector<int>& exactList =
            q.nk >= 2 ? byPair[q.cls][q.pair][want[da] * nc + want[db]] : q.nk == 1 ? byDir[q.cls][da][want[da]] : all[q.cls];
        bool hadExact = false;
        for (int code : exactList) {
            if (used[code >> 2]) continue;
            int m = extra(code);
            if (m == 0) hadExact = true;
            if (place(k, code, breaks + m)) return;
        }
        if (q.nk == 0 || breaks + 1 > sched[k] || (stuckOnly && hadExact)) return;
        int tries = 0;
        auto canTry = [&] { return maxBreakTries <= 0 || tries < maxBreakTries; };
        if (q.nk == 1) {
            for (int code : all[q.cls]) {
                if (!canTry()) return;
                if (used[code >> 2] || P.s(code, da) == want[da]) continue;
                tries++;
                if (place(k, code, breaks + 1)) return;
            }
            return;
        }
        // one break on the primary pair: match one side of it, miss the other
        bool aFirst = (nodes & 1) != 0;
        for (int pass = 0; pass < 2 && canTry(); pass++) {
            int keep = (pass == 0) == aFirst ? da : db, miss = keep == da ? db : da;
            for (int code : byDir[q.cls][keep][want[keep]]) {
                if (!canTry()) break;
                if (used[code >> 2] || P.s(code, miss) == want[miss]) continue;
                tries++;
                if (place(k, code, breaks + 1 + extra(code))) return;
            }
        }
        if (k < twoBreakFrom || breaks + 2 > sched[k]) return;
        for (int code : all[q.cls]) {
            if (!canTry()) return;
            if (used[code >> 2] || P.s(code, da) == want[da] || P.s(code, db) == want[db]) continue;
            tries++;
            if (place(k, code, breaks + 2 + extra(code))) return;
        }
    }

    void run() {
        while (!outOfTime && rec.timer.sec() < timeLimit) {
            shuffleAll();
            std::fill(used, used + 256, false);
            std::fill(b, b + CELLS, 0);
            b[STARTER_CELL] = STARTER_CODE;
            used[STARTER_TILE] = true;
            nodes = 0;
            abortRestart = false;
            dfs(0, 0);
            totalNodes += nodes;
            restarts++;
        }
    }
};

}  // namespace

int main(int argc, char** argv) {
    try {
        Args args(argc, argv);
        Puzzle P = load(args.str("data", "../reviews/2026-12-23/data.csv"));
        double timeLimit = args.num("time", 30);
        uint64_t seed = (uint64_t)args.num("seed", 1);
        Recorder rec(P, args.str("name", "C"), args.str("out", "."), seed, (int)args.num("threshold", 460));
        Solver S(P, rec, args, timeLimit);
        S.run();
        char extra[256];
        std::snprintf(extra, sizeof extra,
                      ",\"nodes\":%lld,\"restarts\":%lld,\"deepest\":%d,\"deepest_exact\":%d,\"final_budget\":%d",
                      S.totalNodes, S.restarts, S.deepest, S.deepestExact, S.budget);
        rec.summary(timeLimit, extra);
    } catch (const std::exception& e) {
        std::fprintf(stderr, "error: %s\n", e.what());
        return 1;
    }
}
