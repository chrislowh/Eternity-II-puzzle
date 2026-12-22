// Baseline: simulated annealing with swaps and turns, for equal-time comparison with A and C.
//
// Moves (the starter never moves): turn one interior tile; swap two tiles of the same type
// (frame tiles take their forced rotation, interior tiles a random one). Metropolis
// acceptance; the temperature falls geometrically from --t0 to --t1 over each --cycle
// seconds (default: the whole run), then reheats from the current board.
//
// Usage: anneal --data data.csv --start random|board.json --time 300 --seed 1 --out DIR
//        [--t0 1.2] [--t1 0.08] [--cycle <time>] [--threshold 460] [--name SA]
#include <cmath>

#include "../common/e2.h"

using namespace e2;

namespace {

struct Anneal {
    const Puzzle& P;
    Rng rng;
    std::vector<int> cellsByType[3];
    int b[CELLS];

    Anneal(const Puzzle& p, uint64_t seed) : P(p), rng(seed) {
        for (int i = 0; i < CELLS; i++)
            if (i != STARTER_CELL) cellsByType[cellExt(i)].push_back(i);
    }

    void randomBoard() {
        std::vector<int> tiles[3];
        for (int t = 0; t < 256; t++) if (t != STARTER_TILE) tiles[P.nExt[t]].push_back(t);
        for (int k = 0; k < 3; k++) {
            rng.shuffle(tiles[k]);
            for (size_t q = 0; q < cellsByType[k].size(); q++) {
                int c = cellsByType[k][q], t = tiles[k][q];
                b[c] = 4 * t + (k == 0 ? rng.below(4) : frameRot(P, t, c));
            }
        }
        b[STARTER_CELL] = STARTER_CODE;
    }

    // Matches on contacts touching cell x or y, each contact counted once.
    int local(int x, int y) const {
        int m = cellMatches(P, b, x);
        if (y >= 0 && y != x) {
            m += cellMatches(P, b, y);
            for (int k = 0; k < 4; k++)
                if (nbr(x, k) == y) m -= P.s(b[x], k) == P.s(b[y], (k + 2) & 3);
        }
        return m;
    }

    // Propose and maybe accept one move; returns the score change applied.
    int move(double T) {
        int x, y = -1, ox, oy = 0;
        if (rng.unit() < 0.2) {  // turn
            const auto& pool = cellsByType[0];
            x = pool[rng.below((int)pool.size())];
            ox = b[x];
            int before = local(x, -1);
            b[x] = (ox & ~3) | ((ox + 1 + rng.below(3)) & 3);
            int d = local(x, -1) - before;
            if (d >= 0 || rng.unit() < std::exp(d / T)) return d;
            b[x] = ox;
            return 0;
        }
        double u = rng.unit();
        int type = u < 0.76 ? 0 : (u < 0.99 ? 1 : 2);
        const auto& pool = cellsByType[type];
        x = pool[rng.below((int)pool.size())];
        y = pool[rng.below((int)pool.size())];
        if (x == y) return 0;
        ox = b[x]; oy = b[y];
        int before = local(x, y);
        int tx = ox >> 2, ty = oy >> 2;
        if (type == 0) { b[x] = 4 * ty + rng.below(4); b[y] = 4 * tx + rng.below(4); }
        else { b[x] = 4 * ty + frameRot(P, ty, x); b[y] = 4 * tx + frameRot(P, tx, y); }
        int d = local(x, y) - before;
        if (d >= 0 || rng.unit() < std::exp(d / T)) return d;
        b[x] = ox; b[y] = oy;
        return 0;
    }
};

}  // namespace

int main(int argc, char** argv) {
    try {
        Args args(argc, argv);
        Puzzle P = load(args.str("data", "../reviews/2026-12-23/data.csv"));
        double timeLimit = args.num("time", 30);
        uint64_t seed = (uint64_t)args.num("seed", 1);
        double t0 = args.num("t0", 1.2), t1 = args.num("t1", 0.08), cycle = args.num("cycle", timeLimit);
        std::string start = args.str("start", "random");
        Anneal A(P, seed);
        if (start == "random") A.randomBoard();
        else {
            std::vector<int> v = readBoard(start);
            std::copy(v.begin(), v.end(), A.b);
        }
        std::string err = check(P, A.b);
        if (!err.empty()) { std::fprintf(stderr, "start board illegal: %s\n", err.c_str()); return 2; }
        Recorder rec(P, args.str("name", "SA"), args.str("out", "."), seed, (int)args.num("threshold", 460));
        int cur = score(P, A.b), startScore = cur;
        rec.offer(A.b, cur);
        long long moves = 0;
        double T = t0, now = 0;
        while (true) {
            if ((moves & 4095) == 0) {
                now = rec.timer.sec();
                if (now >= timeLimit) break;
                double ph = std::fmod(now, cycle) / cycle;
                T = t0 * std::pow(t1 / t0, ph);
            }
            int d = A.move(T);
            moves++;
            if (d) {
                cur += d;
                if (cur >= rec.threshold || cur > rec.best) rec.offer(A.b, cur);
            }
        }
        if (score(P, A.b) != cur) { std::fprintf(stderr, "INTERNAL ERROR: score drift\n"); return 3; }
        char extra[256];
        std::snprintf(extra, sizeof extra, ",\"start_score\":%d,\"moves\":%lld", startScore, moves);
        rec.summary(timeLimit, extra);
    } catch (const std::exception& e) {
        std::fprintf(stderr, "error: %s\n", e.what());
        return 1;
    }
}
