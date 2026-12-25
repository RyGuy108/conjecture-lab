// Connected graphs of order n on which three cops lose to an attacking robber.
//
//   g++ -O2 -std=c++17 -o robber search.cpp -lnauty
//   ./robber n [low|high] [maximum degree]
//
// Generates, by the scheme of PROOF.md, Section 4, every connected graph of order n to which the guard
// lemma with three cops does not apply, once per isomorphism class (canonical forms by nauty), then
// solves the game on each. Prints a line "graph6 cc c" for each graph with cc >= 4 and, on stderr, one line of
// counts for each maximum degree. "high" does only the graphs of minimum degree >= 3, "low" the others.
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <functional>
#include <map>
#include <string>
#include <unordered_set>
#include <vector>
#define MAXN 32
extern "C" {
#include "nauty/nauty.h"
}
typedef uint32_t Mask;
typedef std::vector<Mask> Graph;
static int popcount(Mask m) { return __builtin_popcount(m); }

// ---------- canonical forms ----------
static std::string canonical(const Graph& g, const std::vector<int>& colour) {
    static DEFAULTOPTIONS_GRAPH(options);
    int n = (int)g.size();
    graph in[MAXN], out[MAXN];
    int lab[MAXN], ptn[MAXN], orbits[MAXN];
    statsblk stats;
    options.getcanon = TRUE;
    options.defaultptn = FALSE;
    std::vector<int> order(n);
    for (int i = 0; i < n; i++) order[i] = i;
    std::stable_sort(order.begin(), order.end(), [&](int x, int y) { return colour[x] < colour[y]; });
    for (int i = 0; i < n; i++) {
        lab[i] = order[i];
        ptn[i] = (i + 1 < n && colour[order[i]] == colour[order[i + 1]]) ? 1 : 0;
    }
    for (int i = 0; i < n; i++) {
        in[i] = 0;
        for (int j = 0; j < n; j++)
            if (g[i] >> j & 1) in[i] |= bit[j];
    }
    densenauty(in, lab, ptn, orbits, &options, &stats, 1, n, out);
    std::string s;  // graph6 without the first character, which main() adds
    int acc = 0, k = 0;
    for (int j = 1; j < n; j++)
        for (int i = 0; i < j; i++) {
            acc = acc * 2 + ((out[i] & bit[j]) != 0);
            if (++k == 6) { s += (char)(63 + acc); acc = k = 0; }
        }
    if (k) s += (char)(63 + (acc << (6 - k)));
    return s;
}

// ---------- the guard lemma ----------
static bool guardLemma(const Graph& closed) {
    int n = (int)closed.size();
    Mask full = (1u << n) - 1, high = 0;
    for (int i = 0; i < n; i++)
        if (popcount(closed[i]) >= 4) high |= 1u << i;
    for (int x = 0; x < n; x++)
        for (int y = x + 1; y < n; y++)
            for (int z = y + 1; z < n; z++) {
                Mask xy = closed[x] | closed[y], xz = closed[x] | closed[z], yz = closed[y] | closed[z];
                Mask left = full & ~(xy | closed[z]), todo = left & high;
                bool ok = true;
                while (todo && ok) {
                    int u = __builtin_ctz(todo);
                    todo &= todo - 1;
                    Mask nb = closed[u] & ~(1u << u);
                    ok = !(nb & left) && (!(nb & ~xy) || !(nb & ~xz) || !(nb & ~yz));
                }
                if (ok) return true;
            }
    return false;
}

// ---------- the game ----------
// win[j][C]: robber vertices from which the cops C (a multiset of size j, to move) win.
static bool copsWin(const Graph& g, int K, bool attack) {
    int n = (int)g.size();
    typedef std::vector<int> Cops;
    std::vector<std::vector<Cops>> sets(K + 1);
    std::vector<std::map<Cops, int>> index(K + 1);
    std::vector<std::vector<Mask>> win(K + 1);
    sets[0].push_back({});
    index[0][{}] = 0;
    win[0].push_back(0);
    for (int j = 1; j <= K; j++) {
        for (auto& s : sets[j - 1])
            for (int v = s.empty() ? 0 : s.back(); v < n; v++) {
                Cops t = s;
                t.push_back(v);
                index[j][t] = (int)sets[j].size();
                sets[j].push_back(t);
            }
        int M = (int)sets[j].size();
        std::vector<std::vector<int>> moves(M);
        std::vector<Mask> on(M, 0), hit(M, 0), good(M, 0);  // hit: cops' vertices where an attack fails
        for (int c = 0; c < M; c++) {
            const Cops& s = sets[j][c];
            for (int v : s) {
                on[c] |= 1u << v;
                Cops t = s;
                t.erase(std::find(t.begin(), t.end(), v));
                if (!attack || (win[j - 1][index[j - 1][t]] >> v & 1)) hit[c] |= 1u << v;
            }
            std::vector<Cops> now = {{}};
            for (int v : s) {
                std::vector<Cops> next;
                for (auto& q : now)
                    for (int w = 0; w < n; w++)
                        if (w == v || (g[v] >> w & 1)) { next.push_back(q); next.back().push_back(w); }
                now.swap(next);
            }
            for (auto& t : now) { std::sort(t.begin(), t.end()); moves[c].push_back(index[j][t]); }
            std::sort(moves[c].begin(), moves[c].end());
            moves[c].erase(std::unique(moves[c].begin(), moves[c].end()), moves[c].end());
        }
        win[j] = on;
        for (bool changed = true; changed;) {
            changed = false;
            for (int c = 0; c < M; c++) {
                Mask safe = 0;
                for (int x = 0; x < n; x++) {
                    bool caught = on[c] >> x & 1 ? hit[c] >> x & 1 : win[j][c] >> x & 1;
                    if (!caught) safe |= 1u << x;
                }
                good[c] = on[c];
                for (int r = 0; r < n; r++)
                    if (!((g[r] | 1u << r) & safe)) good[c] |= 1u << r;
            }
            for (int c = 0; c < M; c++) {
                Mask w = win[j][c];
                for (int d : moves[c]) w |= good[d];
                if (w != win[j][c]) { win[j][c] = w; changed = true; }
            }
        }
    }
    for (Mask w : win[K])
        if (w == (1u << n) - 1) return true;
    return false;
}
static int number(const Graph& g, bool attack) {
    int k = 1;
    while (!copsWin(g, k, attack)) k++;
    return k;
}

// ---------- generation ----------
static int n, top;                    // order, maximum degree
static Mask highSet;                  // vertices that must end with degree >= 3
static std::unordered_set<std::string> found;
static long long restGraphs, configurations, finished, tested;

static bool dominatedWith(const Graph& closed, int x) {
    for (int y = 0; y < n; y++) {
        Mask need = highSet & ~(closed[x] | closed[y]);
        if (!need) return true;
        for (int z = 0; z < y; z++)
            if (!(need & ~closed[z])) return true;
    }
    return false;
}
static bool isConnected(const Graph& closed) {
    Mask seen = 1, old = 0;
    while (seen != old) {
        old = seen;
        for (int i = 0; i < n; i++)
            if (old >> i & 1) seen |= closed[i];
    }
    return seen == (1u << n) - 1;
}
static void innerEdges(Graph& closed, const std::vector<std::pair<int, int>>& pairs, size_t at) {
    if (at == pairs.size()) {
        finished++;
        for (int i = 1; i <= top; i++) {
            int d = popcount(closed[i]) - 1;
            if (highSet >> i & 1 ? (d < 3 || d > top) : d > 2) return;
        }
        tested++;
        if (guardLemma(closed) || !isConnected(closed)) return;
        Graph g = closed;
        for (int i = 0; i < n; i++) g[i] &= ~(1u << i);
        found.insert(canonical(g, std::vector<int>(n, 0)));
        return;
    }
    innerEdges(closed, pairs, at + 1);
    int i = pairs[at].first, j = pairs[at].second;
    int limitI = highSet >> i & 1 ? top : 2, limitJ = highSet >> j & 1 ? top : 2;
    if (popcount(closed[i]) - 1 >= limitI || popcount(closed[j]) - 1 >= limitJ) return;
    closed[i] |= 1u << j;
    closed[j] |= 1u << i;
    if (!dominatedWith(closed, i) && !dominatedWith(closed, j)) innerEdges(closed, pairs, at + 1);
    closed[i] &= ~(1u << j);
    closed[j] &= ~(1u << i);
}
// Graphs on r vertices, the first lowR of degree <= 2, the others of degree <= top, up to isomorphism.
static std::vector<Graph> markedGraphs(int r, int lowR) {
    std::vector<Graph> current(1);
    std::vector<int> colour;
    for (int k = 0; k < r; k++) {
        colour.push_back(k < lowR ? 0 : 1);
        std::unordered_set<std::string> seen;
        std::vector<Graph> next;
        for (auto& g : current)
            for (Mask m = 0; m < (1u << k); m++) {
                Graph h = g;
                h.push_back(m);
                for (int i = 0; i < k; i++)
                    if (m >> i & 1) h[i] |= 1u << k;
                bool ok = true;
                for (int i = 0; i <= k && ok; i++) ok = popcount(h[i]) <= (colour[i] ? top : 2);
                if (ok && seen.insert(canonical(h, colour)).second) next.push_back(h);
            }
        current.swap(next);
    }
    return current;
}
static void generate(bool wantLow, bool wantHigh) {
    int r = n - 1 - top;
    Mask everything = (1u << r) - 1;
    for (int lowR = 0; lowR <= (wantLow ? r : 0); lowR++) {
        Mask highR = everything & ~((1u << lowR) - 1);
        std::vector<Graph> rests;
        for (auto& g : markedGraphs(r, lowR)) {
            auto copsHave = [&](Mask p, Mask q) {
                Mask left = everything & ~(p | q);
                for (Mask todo = left & highR; todo; todo &= todo - 1) {
                    Mask nb = g[__builtin_ctz(todo)];
                    if ((nb & left) || ((nb & ~p) && (nb & ~q))) return false;
                }
                return true;
            };
            bool dead = false;
            for (int i = 0; i < r && !dead; i++)
                for (int j = 0; j <= i && !dead; j++) dead = copsHave(g[i] | 1u << i, g[j] | 1u << j);
            if (!dead && r) rests.push_back(g);
        }
        for (int lowA = 0; lowA <= (wantLow ? top : 0); lowA++) {
            if (lowR + lowA == 0 ? !wantHigh : !wantLow) continue;
            highSet = 1 | highR << (top + 1);
            for (int i = lowA + 1; i <= top; i++) highSet |= 1u << i;
            std::vector<int> colour(n);
            for (int i = 1; i <= top; i++) colour[i] = i <= lowA ? 1 : 2;
            for (int i = 0; i < r; i++) colour[top + 1 + i] = i < lowR ? 3 : 4;
            std::unordered_set<std::string> seen;
            for (auto& g : rests) {
                restGraphs++;
                auto copsHave = [&](Mask p, Mask q) {
                    Mask left = everything & ~(p | q);
                    for (Mask todo = left & highR; todo; todo &= todo - 1) {
                        Mask nb = g[__builtin_ctz(todo)];
                        if ((nb & left) || ((nb & ~p) && (nb & ~q))) return false;
                    }
                    return true;
                };
                std::vector<Mask> lowMasks, highMasks;
                for (Mask m = 0; m <= everything; m++) {
                    bool ok = !copsHave(m, m);
                    for (int i = 0; i < r && ok; i++) ok = !copsHave(m, g[i] | 1u << i);
                    if (!ok) continue;
                    if (popcount(m) <= 1) lowMasks.push_back(m);
                    if (popcount(m) <= top - 1) highMasks.push_back(m);
                }
                std::vector<Mask> chosen(top);
                auto finish = [&]() {
                    for (int i = 0; i < r; i++) {
                        int d = popcount(g[i]);
                        for (int a = 0; a < top; a++) d += chosen[a] >> i & 1;
                        if (highR >> i & 1 ? (d < 3 || d > top) : d > 2) return;
                    }
                    Graph closed(n);
                    closed[0] = (1u << (top + 1)) - 1;
                    for (int a = 0; a < top; a++) closed[a + 1] = 1 | 1u << (a + 1) | chosen[a] << (top + 1);
                    for (int i = 0; i < r; i++) {
                        closed[top + 1 + i] = (g[i] | 1u << i) << (top + 1);
                        for (int a = 0; a < top; a++)
                            if (chosen[a] >> i & 1) closed[top + 1 + i] |= 1u << (a + 1);
                    }
                    for (int x = 0; x < n; x++)
                        if (dominatedWith(closed, x)) return;
                    Graph open = closed;
                    for (int i = 0; i < n; i++) open[i] &= ~(1u << i);
                    // same rest marks, same lowA: the coloured form decides isomorphism of configurations
                    if (!seen.insert(canonical(open, colour)).second) return;
                    configurations++;
                    std::vector<std::pair<int, int>> pairs;
                    for (int i = 1; i <= top; i++)
                        for (int j = i + 1; j <= top; j++) pairs.push_back({i, j});
                    innerEdges(closed, pairs, 0);
                };
                std::function<void(int, size_t)> choose = [&](int at, size_t start) {
                    if (at == top) return finish();
                    const std::vector<Mask>& pool = at < lowA ? lowMasks : highMasks;
                    for (size_t t = at == lowA ? 0 : start; t < pool.size(); t++) {
                        bool ok = true;
                        for (int q = 0; q < at && ok; q++) ok = !copsHave(pool[t], chosen[q]);
                        if (!ok) continue;
                        chosen[at] = pool[t];
                        choose(at + 1, t);
                    }
                };
                choose(0, 0);
            }
        }
    }
}

int main(int argc, char** argv) {
    if (argc < 2) return 2;
    n = atoi(argv[1]);
    std::string part = argc > 2 ? argv[2] : "all";
    int from = argc > 3 ? atoi(argv[3]) : 3, to = argc > 3 ? from : n - 1;
    if (n < 1 || n > 20) return 2;
    std::unordered_set<std::string> all;
    for (top = from; top <= to; top++) {
        restGraphs = configurations = finished = tested = 0;
        found.clear();
        generate(part != "high", part != "low");
        int lost = 0;
        std::vector<std::string> names(found.begin(), found.end());
        std::sort(names.begin(), names.end());
        for (auto& s : names) {
            Graph g(n, 0);
            size_t p = 0;
            for (int j = 1; j < n; j++)
                for (int i = 0; i < j; i++, p++)
                    if ((s[p / 6] - 63) >> (5 - p % 6) & 1) { g[i] |= 1u << j; g[j] |= 1u << i; }
            if (copsWin(g, 3, true)) continue;
            lost++;
            printf("%c%s %d %d\n", 63 + n, s.c_str(), number(g, true), number(g, false));
            fflush(stdout);
        }
        fprintf(stderr, "n=%d part=%s maxdeg=%d rests=%lld configurations=%lld edge_choices=%lld lemma_tests=%lld solved=%zu cc>=4: %d\n",
                n, part.c_str(), top, restGraphs, configurations, finished, tested, names.size(), lost);
    }
    return 0;
}
