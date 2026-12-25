// Finds the three profile lists of result.json. Off CI; search.py compiles and runs it.
//   certificate MODE CAP SECONDS SEED     MODE = a, b or c (Theorem A, B or C of PROOF.md)
// First a closure: start from the base cases, combine everything with everything, keep a new profile only
// if no kept one covers it, and drop the ones it covers. Entries further than CAP from the best one are
// widened to "no claim", which keeps the number of profiles finite. Then random simplification: remove,
// merge or weaken profiles as long as the list still passes. Nothing here needs to be trusted: verify.py
// checks the list with its own code.
// Output, one profile a line: linked, cost entries (16 or 9), packing entries (9); 1000 and -1000 = no claim.
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <ctime>
#include <random>
#include <utility>
#include <vector>
using namespace std;
const int INF = 1000;
enum { I, D, P, U };                // roots and S
enum { MEMBER, ATMOST, ZERO };      // roots and Q
char mode;
int cap_, m, factor, goal;          // cost table is m x m; covered: cost <= F + factor t; finish: cost - factor rho <= goal
struct T {
    int f[4][4], q[3][3];
    bool linked;
};
int add(int a, int b) { return a >= INF || b >= INF ? INF : a <= -INF || b <= -INF ? -INF : a + b; }
int less1(int a) { return abs(a) >= INF ? a : a - 1; }
T blank(bool linked) {
    T t;
    for (auto &r : t.f) for (int &x : r) x = INF;
    for (auto &r : t.q) for (int &x : r) x = -INF;
    t.linked = linked;
    return t;
}
T k2(bool e) {  // two roots, joined or not
    T t = blank(mode != 'c' || e);  // the flag matters only for Theorem C
    for (int x = 0; x < m; x++) for (int y = 0; y < m; y++) {
        bool bad = (x == D && !(e && y == I)) || (y == D && !(e && x == I)) || (e && x == U && y == U);
        t.f[x][y] = bad ? INF : (x == I) + (y == I);
    }
    for (int x = 0; x < 3; x++) for (int y = 0; y < 3; y++) {
        bool bad = e && ((x == MEMBER && y != ATMOST) || (y == MEMBER && x != ATMOST));
        t.q[x][y] = bad ? -INF : (x == MEMBER) + (y == MEMBER);
    }
    return t;
}
const vector<pair<int, int>> SS[4] = {{{I, I}}, {{D, P}, {P, D}}, {{P, P}}, {{U, U}}};
const vector<pair<int, int>> SQ[3] = {{{MEMBER, MEMBER}}, {{ATMOST, ZERO}, {ZERO, ATMOST}}, {{ZERO, ZERO}}};
T join(const T &a, const T &b) {
    T t = blank(a.linked || b.linked);
    for (int x = 0; x < m; x++) for (int y = 0; y < m; y++) {
        for (auto s : SS[x]) for (auto r : SS[y]) t.f[x][y] = min(t.f[x][y], add(a.f[s.first][r.first], b.f[s.second][r.second]));
        for (int k = (x == I) + (y == I); k--;) t.f[x][y] = less1(t.f[x][y]);
    }
    for (int x = 0; x < 3; x++) for (int y = 0; y < 3; y++) {
        for (auto s : SQ[x]) for (auto r : SQ[y]) t.q[x][y] = max(t.q[x][y], add(a.q[s.first][r.first], b.q[s.second][r.second]));
        for (int k = (x == MEMBER) + (y == MEMBER); k--;) t.q[x][y] = less1(t.q[x][y]);
    }
    return t;
}
T series(const T &a, const T &b) {
    T t = blank(a.linked && b.linked);
    for (int x = 0; x < m; x++) for (int y = 0; y < m; y++) {
        int v = min({less1(add(a.f[x][I], b.f[I][y])), add(a.f[x][D], b.f[P][y]), add(a.f[x][P], b.f[D][y])});
        t.f[x][y] = m == 4 ? min(v, add(a.f[x][U], b.f[U][y])) : v;
    }
    for (int x = 0; x < 3; x++) for (int y = 0; y < 3; y++)
        t.q[x][y] = max({less1(add(a.q[x][MEMBER], b.q[MEMBER][y])), add(a.q[x][ATMOST], b.q[ZERO][y]), add(a.q[x][ZERO], b.q[ATMOST][y])});
    return t;
}
T hang(const T &a, const T &b) {
    T t = blank(a.linked);
    int f[4], q[3];
    for (int s = 0; s < m; s++) {
        f[s] = min(b.f[s][I], b.f[s][D]);
        if (m == 4) f[s] = min(f[s], b.f[s][U]);
    }
    for (int s = 0; s < 3; s++) q[s] = max({b.q[s][0], b.q[s][1], b.q[s][2]});
    for (int y = 0; y < m; y++) for (int x = 0; x < m; x++) {
        for (auto s : SS[x]) t.f[x][y] = min(t.f[x][y], add(a.f[s.first][y], f[s.second]));
        if (x == I) t.f[x][y] = less1(t.f[x][y]);
    }
    for (int y = 0; y < 3; y++) for (int x = 0; x < 3; x++) {
        for (auto s : SQ[x]) t.q[x][y] = max(t.q[x][y], add(a.q[s.first][y], q[s.second]));
        if (x == MEMBER) t.q[x][y] = less1(t.q[x][y]);
    }
    return t;
}
T mirror(const T &a) {
    T t = a;
    for (int x = 0; x < 4; x++) for (int y = 0; y < 4; y++) t.f[x][y] = a.f[y][x];
    for (int x = 0; x < 3; x++) for (int y = 0; y < 3; y++) t.q[x][y] = a.q[y][x];
    return t;
}
vector<int> key(const T &t) {
    vector<int> k{t.linked};
    for (auto &r : t.f) for (int x : r) k.push_back(x);
    for (auto &r : t.q) for (int x : r) k.push_back(x);
    return k;
}
bool same(const T &a, const T &b) { return key(a) == key(b); }
int rho(const T &t) {
    int v = -INF;
    for (auto &r : t.q) for (int x : r) v = max(v, x);
    return v;
}
T closed(const T &t) { return join(t, k2(true)); }
int value(const T &p) {  // cost - factor rho of a finished graph
    if (mode == 'c' && !p.linked) return -INF;
    T t = mode == 'c' ? p : closed(p);
    int v = INF;
    for (int x = 0; x < m; x++) for (int y = 0; y < m; y++) if (x != P && y != P) v = min(v, t.f[x][y]);
    return v >= INF || rho(t) <= -INF ? INF : v - factor * rho(t);
}
bool covers(const T &x, const T &y) {  // y is covered by x
    if (x.linked != y.linked) return false;
    int up = -INF, down = INF;
    for (int a = 0; a < m; a++) for (int b = 0; b < m; b++) if (x.f[a][b] < INF) {
        if (y.f[a][b] >= INF) return false;
        up = max(up, y.f[a][b] - x.f[a][b]);
    }
    for (int a = 0; a < 3; a++) for (int b = 0; b < 3; b++) if (x.q[a][b] > -INF) {
        if (y.q[a][b] <= -INF) return false;
        down = min(down, y.q[a][b] - x.q[a][b]);
    }
    return up <= factor * down;
}
bool covered(const T &y, const vector<T> &L) {
    for (auto &x : L) if (covers(x, y)) return true;
    return false;
}
T widen(T p) {
    int low = INF, r = rho(p);
    for (auto &a : p.f) for (int x : a) low = min(low, x);
    for (auto &a : p.f) for (int &x : a) if (x < INF) x = x - low > cap_ ? INF : x - factor * r;
    for (auto &a : p.q) for (int &x : a) if (x > -INF) x = x - r < -cap_ ? -INF : x - r;
    return p;
}
vector<T> special;  // exceptional parts, not covered by the list
vector<T> base;     // must be covered
vector<T> results(const T &x, const T &y) {  // all combinations of two parts
    if (mode == 'a') return {series(closed(x), closed(y)), join(x, y), hang(x, closed(y)), mirror(hang(mirror(x), closed(y)))};
    if (mode == 'b') return {series(closed(x), closed(y))};
    if (!x.linked && !y.linked) return {};
    T s = series(x, y);
    return {s, closed(s)};
}
bool is_special(const T &t) {
    for (auto &x : special) if (same(x, t)) return true;
    return false;
}
bool passes(const vector<T> &L) {
    for (auto &p : L) if (value(p) > goal) return false;
    for (auto &t : base) if (!covered(t, L)) return false;
    for (auto &x : special) for (auto &y : special) for (auto &t : results(x, y)) if (!is_special(t) && !covered(t, L)) return false;
    for (auto &x : special) for (auto &y : L) for (auto &t : results(x, y)) if (!covered(t, L)) return false;  // L = its mirror image
    for (auto &x : L) for (auto &y : L) for (auto &t : results(x, y)) if (!covered(t, L)) return false;
    return true;
}
int weight(const vector<T> &L) {
    int c = 0;
    for (auto &p : L) {
        c += 1000;
        for (auto &r : p.f) for (int x : r) c += x < INF;
        for (auto &r : p.q) for (int x : r) c += x > -INF;
    }
    return c;
}
vector<T> with_mirrors(const vector<T> &L) {
    vector<T> M;
    for (auto &p : L) { M.push_back(p); M.push_back(mirror(p)); }
    sort(M.begin(), M.end(), [](const T &a, const T &b) { return key(a) < key(b); });
    M.erase(unique(M.begin(), M.end(), same), M.end());
    return M;
}
int main(int argc, char **argv) {
    if (argc != 5) return 2;
    mode = argv[1][0], cap_ = atoi(argv[2]);
    int seconds = atoi(argv[3]);
    mt19937 rnd(atoi(argv[4]));
    m = mode == 'b' ? 3 : 4, factor = mode == 'a' ? 1 : 2, goal = mode == 'a' ? 0 : -1;
    T edge = k2(true), empty = k2(false);
    if (mode == 'a') base = {empty};
    if (mode == 'b') {
        T t = results(empty, empty)[0], fan = results(t, t)[0];
        special = {empty, t, fan, results(empty, fan)[0], results(fan, empty)[0]};
    }
    if (mode == 'c') {
        T p3 = series(edge, edge), p4 = series(edge, p3);
        special = {edge, p3, p4, closed(series(p3, p3))}, base = {empty};
    }
    vector<T> all;
    vector<int> live;
    bool bad = false;
    auto insert = [&](const T &t) {
        T p = widen(t);
        for (int j : live) if (covers(all[j], p)) return;
        if (value(p) > goal) bad = true;
        vector<int> keep;
        for (int j : live) if (!covers(p, all[j])) keep.push_back(j);
        live = keep, live.push_back(all.size()), all.push_back(p);
    };
    for (auto &t : base) insert(t);
    for (auto &x : special) for (auto &y : special) for (auto &t : results(x, y)) if (!is_special(t)) insert(t);
    for (size_t k = 0; k < all.size() && !bad; k++) {
        if (find(live.begin(), live.end(), int(k)) == live.end()) continue;
        T x = all[k];
        for (auto &y : special) { for (auto &t : results(x, y)) insert(t); for (auto &t : results(y, x)) insert(t); }
        auto now = live;
        for (int j : now) if (j <= int(k)) { T y = all[j]; for (auto &t : results(x, y)) insert(t); for (auto &t : results(y, x)) insert(t); }
    }
    if (bad) { fprintf(stderr, "the closure left the allowed range\n"); return 1; }
    vector<T> start;
    for (int j : live) start.push_back(all[j]);
    start = with_mirrors(start);
    fprintf(stderr, "closure: %zu profiles, passes: %d\n", start.size(), passes(start));
    vector<T> best = start;
    for (time_t t0 = time(0); time(0) - t0 < seconds;) {
        vector<T> L = start;
        for (int fail = 0; fail < 4000 && time(0) - t0 < seconds; fail++) {
            int op = rnd() % 4;
            T p = L[rnd() % L.size()], z = p;
            vector<T> R, M;
            for (auto &x : L) if (!same(x, p) && !same(x, mirror(p))) R.push_back(x);
            if (op == 1) for (int k = 1 + rnd() % 3; k--;) {
                int c = rnd() % (m * m + 9);
                int &x = c < m * m ? z.f[c / m][c % m] : z.q[(c - m * m) / 3][(c - m * m) % 3];
                if (abs(x) < INF) x = c < m * m ? (rnd() % 2 ? INF : x + 1) : (rnd() % 2 ? -INF : x - 1);
            }
            if (op >= 2) {
                T y = L[rnd() % L.size()];
                if (y.linked != p.linked) continue;
                int t = int(rnd() % 3) - 1;
                for (int a = 0; a < m; a++) for (int b = 0; b < m; b++) z.f[a][b] = max(p.f[a][b], add(y.f[a][b], factor * t));
                for (int a = 0; a < 3; a++) for (int b = 0; b < 3; b++) z.q[a][b] = min(p.q[a][b], add(y.q[a][b], t));
            }
            if (op) {
                if (value(z) > goal) continue;
                for (auto &x : R) if (!covers(z, x) && !covers(mirror(z), x)) M.push_back(x);
                M.push_back(z);
                if (!same(z, mirror(z))) M.push_back(mirror(z));
            } else M = R;
            if (M.empty() || weight(M) > weight(L) || !passes(M)) continue;
            if (weight(M) < weight(L)) fail = 0;
            L = M;
        }
        if (weight(L) < weight(best)) best = L, fprintf(stderr, "%ld s: %zu profiles\n", long(time(0) - t0), best.size());
    }
    for (auto &p : best) {
        printf("%d", p.linked);
        for (int a = 0; a < m; a++) for (int b = 0; b < m; b++) printf(" %d", p.f[a][b]);
        for (auto &r : p.q) for (int x : r) printf(" %d", x);
        puts("");
    }
    return passes(best) ? 0 : 1;
}
