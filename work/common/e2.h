// Shared Eternity II definitions for the solvers in work/.
// Conventions match reviews/2026-12-23/independent_check.py and the H521 engine:
//   - data.csv: header line, then 256 rows "N,E,S,W,..." as 16-bit binary strings;
//     the exterior colour is 1111111111111111.
//   - board: 256 ints, row-major from the top-left, code = 4*tileId + r,
//     r = clockwise quarter turns, so rotated side k = original side (k - r) mod 4.
//   - sides: 0 = north, 1 = east, 2 = south, 3 = west.
//   - starter: board[135] == 552 (tile 138, rotation 0), fixed.
#pragma once
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <map>
#include <sstream>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <vector>

namespace e2 {

constexpr int W = 16, CELLS = 256, MAXSCORE = 480;
constexpr int STARTER_CELL = 135, STARTER_CODE = 552, STARTER_TILE = 138;
constexpr int EXT = 0;  // dense colour id of the exterior

struct Puzzle {
    uint8_t side[256][4][4];  // [tile][rotation][direction]
    int ncolors = 0;
    int nExt[256];            // exterior sides per tile: 0 interior, 1 edge, 2 corner
    uint8_t s(int code, int dir) const { return side[code >> 2][code & 3][dir]; }
};

inline Puzzle load(const std::string& path) {
    std::ifstream f(path);
    if (!f) throw std::runtime_error("cannot open " + path);
    std::string line;
    std::getline(f, line);  // header
    Puzzle P{};
    std::map<long, int> remap;
    remap[0xFFFF] = EXT;
    int t = 0;
    while (t < 256 && std::getline(f, line)) {
        if (line.empty()) continue;
        std::stringstream ss(line);
        std::string fld;
        int raw[4];
        for (int k = 0; k < 4; k++) {
            std::getline(ss, fld, ',');
            long v = std::stol(fld, nullptr, 2);
            auto it = remap.find(v);
            if (it == remap.end()) it = remap.emplace(v, (int)remap.size()).first;
            raw[k] = it->second;
        }
        P.nExt[t] = 0;
        for (int k = 0; k < 4; k++) P.nExt[t] += raw[k] == EXT;
        for (int r = 0; r < 4; r++)
            for (int k = 0; k < 4; k++) P.side[t][r][k] = (uint8_t)raw[(k - r + 4) & 3];
        t++;
    }
    if (t != 256) throw std::runtime_error("expected 256 tiles in " + path);
    P.ncolors = (int)remap.size();
    return P;
}

// Neighbour of cell i in direction k, or -1 outside the board.
inline int nbr(int i, int k) {
    int r = i / W, c = i % W;
    switch (k) {
        case 0: return r > 0 ? i - W : -1;
        case 1: return c < W - 1 ? i + 1 : -1;
        case 2: return r < W - 1 ? i + W : -1;
        default: return c > 0 ? i - 1 : -1;
    }
}
inline bool mustBeExt(int i, int k) { return nbr(i, k) < 0; }
inline int cellExt(int i) { int n = 0; for (int k = 0; k < 4; k++) n += mustBeExt(i, k); return n; }

// True if the oriented piece has the exterior colour on exactly the board-edge sides of cell i.
inline bool fits(const Puzzle& P, int code, int i) {
    for (int k = 0; k < 4; k++)
        if ((P.s(code, k) == EXT) != mustBeExt(i, k)) return false;
    return true;
}
// The rotation that fits tile t at frame cell i, or -1 (interior cells accept all four).
inline int frameRot(const Puzzle& P, int t, int i) {
    for (int r = 0; r < 4; r++) if (fits(P, 4 * t + r, i)) return r;
    return -1;
}

inline int score(const Puzzle& P, const int* b) {
    int s = 0;
    for (int i = 0; i < CELLS; i++) {
        int r = i / W, c = i % W;
        if (c < W - 1) s += P.s(b[i], 1) == P.s(b[i + 1], 3);
        if (r < W - 1) s += P.s(b[i], 2) == P.s(b[i + W], 0);
    }
    return s;
}

// Matches on the up-to-4 contacts of cell i.
inline int cellMatches(const Puzzle& P, const int* b, int i) {
    int m = 0;
    for (int k = 0; k < 4; k++) {
        int j = nbr(i, k);
        if (j >= 0) m += P.s(b[i], k) == P.s(b[j], (k + 2) & 3);
    }
    return m;
}

// Empty string if the board is a legal starter-respecting board, else the reason.
inline std::string check(const Puzzle& P, const int* b) {
    std::vector<int> seen(256, 0);
    for (int i = 0; i < CELLS; i++) {
        if (b[i] < 0 || b[i] >= 1024) return "bad code at " + std::to_string(i);
        if (seen[b[i] >> 2]++) return "tile used twice: " + std::to_string(b[i] >> 2);
        if (!fits(P, b[i], i)) return "frame violation at " + std::to_string(i);
    }
    if (b[STARTER_CELL] != STARTER_CODE) return "starter not at cell 135";
    return "";
}

inline std::vector<int> readBoard(const std::string& path) {
    std::ifstream f(path);
    if (!f) throw std::runtime_error("cannot open " + path);
    std::vector<int> b;
    std::string tok;
    char ch;
    while (f.get(ch)) {
        if (ch >= '0' && ch <= '9') tok += ch;
        else if (!tok.empty()) { b.push_back(std::stoi(tok)); tok.clear(); }
    }
    if (!tok.empty()) b.push_back(std::stoi(tok));
    if (b.size() != 256) throw std::runtime_error("board does not have 256 entries: " + path);
    return b;
}

inline void writeBoard(const std::string& path, const int* b) {
    std::ofstream f(path);
    f << "[";
    for (int i = 0; i < CELLS; i++) f << (i ? ", " : "") << b[i];
    f << "]\n";
}

// xoshiro256** seeded by splitmix64.
struct Rng {
    uint64_t s[4];
    explicit Rng(uint64_t seed) {
        for (int i = 0; i < 4; i++) {
            seed += 0x9E3779B97F4A7C15ULL;
            uint64_t z = seed;
            z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL;
            z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL;
            s[i] = z ^ (z >> 31);
        }
    }
    static uint64_t rotl(uint64_t x, int k) { return (x << k) | (x >> (64 - k)); }
    uint64_t next() {
        uint64_t r = rotl(s[1] * 5, 7) * 9, t = s[1] << 17;
        s[2] ^= s[0]; s[3] ^= s[1]; s[1] ^= s[2]; s[0] ^= s[3]; s[2] ^= t; s[3] = rotl(s[3], 45);
        return r;
    }
    int below(int n) { return (int)((next() >> 33) % (uint64_t)n); }
    double unit() { return (next() >> 11) * (1.0 / 9007199254740992.0); }
    template <class T> void shuffle(std::vector<T>& v) {
        for (int i = (int)v.size() - 1; i > 0; i--) std::swap(v[i], v[below(i + 1)]);
    }
};

inline uint64_t hashBoard(const int* b) {
    uint64_t h = 1469598103934665603ULL;
    for (int i = 0; i < CELLS; i++) { h ^= (uint64_t)b[i] + 0x9E37; h *= 1099511628211ULL; h ^= h >> 29; }
    return h;
}

struct Timer {
    std::chrono::steady_clock::time_point t0 = std::chrono::steady_clock::now();
    double sec() const {
        return std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
    }
};

// Minimal "--key value" argument parsing.
struct Args {
    std::unordered_map<std::string, std::string> kv;
    Args(int argc, char** argv) {
        for (int i = 1; i < argc; i++) {
            std::string k = argv[i];
            if (k.rfind("--", 0) != 0) throw std::runtime_error("unexpected argument " + k);
            std::string v = (i + 1 < argc && std::string(argv[i + 1]).rfind("--", 0) != 0) ? argv[++i] : "1";
            kv[k.substr(2)] = v;
        }
    }
    std::string str(const std::string& k, const std::string& d) const { auto it = kv.find(k); return it == kv.end() ? d : it->second; }
    double num(const std::string& k, double d) const { auto it = kv.find(k); return it == kv.end() ? d : std::stod(it->second); }
};

// Tracks the run's best board, the first time each threshold was hit, and distinct boards >= a threshold.
struct Recorder {
    std::string solver, outDir;
    uint64_t seed;
    int threshold;
    const Puzzle* P;
    Timer timer;
    int best = -1;
    double tBest = -1, tThreshold = -1;
    std::vector<int> bestBoard;
    std::unordered_set<uint64_t> distinct;
    size_t distinctCap = 20000000;

    Recorder(const Puzzle& p, std::string s, std::string out, uint64_t sd, int thr)
        : solver(std::move(s)), outDir(std::move(out)), seed(sd), threshold(thr), P(&p) {}

    std::string bestPath() const {
        return outDir + "/best-" + solver + "-seed" + std::to_string(seed) + ".json";
    }
    // Call with any full board and its score; returns true on a new best.
    bool offer(const int* b, int sc) {
        if (sc >= threshold) {
            if (tThreshold < 0) tThreshold = timer.sec();
            if (distinct.size() < distinctCap) distinct.insert(hashBoard(b));
        }
        if (sc <= best) return false;
        std::string err = check(*P, b);
        int s2 = score(*P, b);
        if (!err.empty() || s2 != sc) {
            std::fprintf(stderr, "INTERNAL ERROR: rejected board (%s, score %d vs %d)\n", err.c_str(), s2, sc);
            std::exit(3);
        }
        best = sc;
        tBest = timer.sec();
        bestBoard.assign(b, b + CELLS);
        writeBoard(bestPath(), b);
        std::fprintf(stderr, "[%s seed %llu] %.1fs best %d\n", solver.c_str(), (unsigned long long)seed, tBest, best);
        return true;
    }
    static std::string jsonEscape(const std::string& s) {
        std::string o;
        for (char ch : s) {
            if (ch == '\\' || ch == '"') o += '\\';
            o += ch;
        }
        return o;
    }
    void summary(double timeLimit, const std::string& extra) const {
        std::printf("{\"solver\":\"%s\",\"seed\":%llu,\"time_limit\":%.0f,\"elapsed\":%.2f,\"best\":%d,"
                    "\"t_best\":%.2f,\"threshold\":%d,\"t_threshold\":%.2f,\"distinct_ge_threshold\":%zu,"
                    "\"file\":\"%s\"%s}\n",
                    solver.c_str(), (unsigned long long)seed, timeLimit, timer.sec(), best, tBest, threshold,
                    tThreshold, distinct.size(), jsonEscape(bestPath()).c_str(), extra.c_str());
        std::fflush(stdout);
    }
};

}  // namespace e2
