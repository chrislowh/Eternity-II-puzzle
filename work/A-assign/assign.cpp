// Solver A: very-large-neighbourhood search by exact assignment (Schaus & Deville style).
//
// Each step picks a set S of cells of one type (interior / edge / corner) with no two
// cells adjacent, lifts their tiles out, and re-places them optimally. Because no two holes
// touch, the matches a tile earns in a hole depend only on fixed neighbours, so the best
// re-placement over all |S|! permutations (with the best rotation for each) is an
// assignment problem, solved exactly by the Hungarian algorithm. A step never lowers the
// score; ties are broken at random so the search drifts across plateaus.
//
// When no improvement is seen for --stall steps, the current local optimum is accepted as
// the new base if it is within --accept of the run's best (otherwise we return to the
// base), and the base is perturbed with --kick random swaps/turns near mismatches
// (iterated local search).
//
// Usage: assign --data data.csv --start board.json --time 300 --seed 1 --out DIR
//        [--kmax 96] [--kmin 8] [--stall 300] [--accept 2] [--kick 6] [--threshold 460] [--name A]
#include "../common/e2.h"

using namespace e2;

namespace {

// Hungarian algorithm (e-maxx form), minimising cost; a is (n+1)x(n+1), 1-indexed.
// Returns p where p[col] = row assigned to that column.
std::vector<int> hungarian(const std::vector<std::vector<long long>>& a, int n) {
    const long long INF = (long long)4e18;
    std::vector<long long> u(n + 1), v(n + 1), minv(n + 1);
    std::vector<int> p(n + 1), way(n + 1);
    std::vector<char> used(n + 1);
    for (int i = 1; i <= n; i++) {
        p[0] = i;
        int j0 = 0;
        std::fill(minv.begin(), minv.end(), INF);
        std::fill(used.begin(), used.end(), 0);
        do {
            used[j0] = 1;
            int i0 = p[j0], j1 = 0;
            long long delta = INF;
            for (int j = 1; j <= n; j++)
                if (!used[j]) {
                    long long cur = a[i0][j] - u[i0] - v[j];
                    if (cur < minv[j]) { minv[j] = cur; way[j] = j0; }
                    if (minv[j] < delta) { delta = minv[j]; j1 = j; }
                }
            for (int j = 0; j <= n; j++)
                if (used[j]) { u[p[j]] += delta; v[j] -= delta; } else minv[j] -= delta;
            j0 = j1;
        } while (p[j0] != 0);
        do { int j1 = way[j0]; p[j0] = p[j1]; j0 = j1; } while (j0);
    }
    return p;
}

struct Solver {
    const Puzzle& P;
    Rng rng;
    int kmax, kmin;
    std::vector<int> cellsByType[3];  // movable cells: 0 interior, 1 edge, 2 corner

    Solver(const Puzzle& p, uint64_t seed, int kmax_, int kmin_) : P(p), rng(seed), kmax(kmax_), kmin(kmin_) {
        for (int i = 0; i < CELLS; i++)
            if (i != STARTER_CELL) cellsByType[cellExt(i)].push_back(i);
    }

    // Best matches (and rotation) for tile t placed in hole h, counting only neighbours outside S.
    int bestGain(const int* b, int t, int h, int& rotOut) const {
        int rots[4], nr = 0;
        if (cellExt(h) == 0) { for (int r = 0; r < 4; r++) rots[nr++] = r; }
        else rots[nr++] = frameRot(P, t, h);
        int best = -1;
        for (int q = 0; q < nr; q++) {
            int code = 4 * t + rots[q], m = 0;
            for (int k = 0; k < 4; k++) {
                int j = nbr(h, k);
                if (j >= 0) m += P.s(code, k) == P.s(b[j], (k + 2) & 3);
            }
            if (m > best) { best = m; rotOut = rots[q]; }
        }
        return best;
    }

    // Choose an independent set of one type, biased towards cells on a mismatch.
    std::vector<int> pickSet(const int* b) {
        double u = rng.unit();
        int type = u < 0.76 ? 0 : (u < 0.98 ? 1 : 2);
        const auto& pool = cellsByType[type];
        int k = kmin + rng.below(std::max(1, kmax - kmin + 1));
        std::vector<std::pair<double, int>> order;
        order.reserve(pool.size());
        for (int c : pool) {
            int maxm = 4 - cellExt(c);
            double key = rng.unit() + (cellMatches(P, b, c) < maxm ? 0.7 : 0.0);
            order.push_back({-key, c});
        }
        std::sort(order.begin(), order.end());
        std::vector<int> S;
        std::vector<char> blocked(CELLS, 0);
        for (auto& [key, c] : order) {
            if ((int)S.size() >= k) break;
            if (blocked[c]) continue;
            S.push_back(c);
            blocked[c] = 1;
            for (int d = 0; d < 4; d++) { int j = nbr(c, d); if (j >= 0) blocked[j] = 1; }
        }
        return S;
    }

    // One exact assignment step; returns the score change (always >= 0).
    int step(int* b) {
        std::vector<int> S = pickSet(b);
        int n = (int)S.size();
        if (n < 2) return 0;
        // cost = -(gain * SCALE + noise); total noise < SCALE so gain is never traded for noise.
        const long long SCALE = 1024;
        int noiseMax = std::max(1, (int)(SCALE - 1) / n);
        std::vector<std::vector<long long>> a(n + 1, std::vector<long long>(n + 1, 0));
        std::vector<std::vector<int>> rot(n, std::vector<int>(n, 0));
        int oldGain = 0;
        for (int i = 0; i < n; i++) {
            int t = b[S[i]] >> 2;
            for (int j = 0; j < n; j++) {
                int r = 0, g = bestGain(b, t, S[j], r);
                rot[i][j] = r;
                a[i + 1][j + 1] = -(g * SCALE + rng.below(noiseMax));
            }
            oldGain += cellMatches(P, b, S[i]);
        }
        std::vector<int> p = hungarian(a, n);
        std::vector<int> tiles(n);
        for (int i = 0; i < n; i++) tiles[i] = b[S[i]] >> 2;
        for (int j = 1; j <= n; j++) {
            int i = p[j] - 1;
            b[S[j - 1]] = 4 * tiles[i] + rot[i][j - 1];
        }
        int newGain = 0;
        for (int c : S) newGain += cellMatches(P, b, c);
        return newGain - oldGain;
    }

    // Random swaps/turns concentrated around mismatched cells.
    void kick(int* b, int moves) {
        std::vector<int> bad;
        for (int i = 0; i < CELLS; i++)
            if (i != STARTER_CELL && cellMatches(P, b, i) < 4 - cellExt(i)) bad.push_back(i);
        for (int m = 0; m < moves; m++) {
            int a = bad.empty() ? cellsByType[0][rng.below((int)cellsByType[0].size())] : bad[rng.below((int)bad.size())];
            int type = cellExt(a);
            // partner: same type within Chebyshev distance 3, else anywhere of that type
            std::vector<int> near;
            for (int c : cellsByType[type])
                if (c != a && std::abs(c / W - a / W) <= 3 && std::abs(c % W - a % W) <= 3) near.push_back(c);
            if (type == 0 && rng.unit() < 0.25) {  // just turn it
                b[a] = (b[a] & ~3) | rng.below(4);
                continue;
            }
            const auto& pool = near.empty() ? cellsByType[type] : near;
            int c = pool[rng.below((int)pool.size())];
            if (c == a) continue;
            int ta = b[a] >> 2, tc = b[c] >> 2;
            if (type == 0) { b[a] = 4 * tc + rng.below(4); b[c] = 4 * ta + rng.below(4); }
            else { b[a] = 4 * tc + frameRot(P, tc, a); b[c] = 4 * ta + frameRot(P, ta, c); }
        }
    }
};

}  // namespace

int main(int argc, char** argv) {
    try {
        Args args(argc, argv);
        Puzzle P = load(args.str("data", "../reviews/2026-12-23/data.csv"));
        std::vector<int> b = readBoard(args.str("start", "../reviews/2026-12-23/best-H2-461.json"));
        double timeLimit = args.num("time", 30);
        uint64_t seed = (uint64_t)args.num("seed", 1);
        int stallLimit = (int)args.num("stall", 300), acceptDrop = (int)args.num("accept", 2);
        int kickMoves = (int)args.num("kick", 6);
        std::string err = check(P, b.data());
        if (!err.empty()) { std::fprintf(stderr, "start board illegal: %s\n", err.c_str()); return 2; }

        Solver S(P, seed, (int)args.num("kmax", 96), (int)args.num("kmin", 8));
        Recorder rec(P, args.str("name", "A"), args.str("out", "."), seed, (int)args.num("threshold", 460));
        int cur = score(P, b.data()), startScore = cur;
        rec.offer(b.data(), cur);
        std::vector<int> base = b;
        int baseScore = cur;
        long long steps = 0, kicks = 0, stall = 0;
        while (rec.timer.sec() < timeLimit) {
            int d = S.step(b.data());
            steps++;
            if (d > 0) { cur += d; stall = 0; } else stall++;
            rec.offer(b.data(), cur);
            if (stall >= stallLimit) {
                if (cur >= rec.best - acceptDrop) { base = b; baseScore = cur; }
                else { b = base; cur = baseScore; }
                S.kick(b.data(), kickMoves);
                cur = score(P, b.data());
                kicks++;
                stall = 0;
            }
        }
        if (score(P, b.data()) != cur) { std::fprintf(stderr, "INTERNAL ERROR: score drift\n"); return 3; }
        char extra[256];
        std::snprintf(extra, sizeof extra, ",\"start_score\":%d,\"steps\":%lld,\"kicks\":%lld", startScore, steps, kicks);
        rec.summary(timeLimit, extra);
    } catch (const std::exception& e) {
        std::fprintf(stderr, "error: %s\n", e.what());
        return 1;
    }
}
