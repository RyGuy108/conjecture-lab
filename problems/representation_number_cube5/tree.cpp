// Writes a branching tree showing that a graph has no k-uniform representant (or prints a representant).
// No SAT solver. verify.py replays the tree; it does not trust anything here but the choice of branches.
//
// usage: tree cube N K | tree rook M N K | tree knight M N K FIRST
// Events are the letter occurrences v*k+i (vertex v, i = 0..k-1). State: the transitive closure of the order
// known so far. Output: the branching pairs a b ("a before b" first, then "b before a") in preorder.
#include <algorithm>
#include <bitset>
#include <cstdio>
#include <cstdlib>
#include <ctime>
#include <string>
#include <vector>
using namespace std;
const int MAXE = 256;
typedef bitset<MAXE> BS;
int V, K, N;
vector<vector<char>> adj;
long long nodes = 0, probes = 0;
vector<pair<int, int>> tree;
struct St { BS s[MAXE], p[MAXE]; };
static inline int ev(int v, int i) { return v * K + i; }
bool add(St &S, int a, int b) {  // impose a before b; false on a contradiction
    if (S.s[a][b]) return true;
    if (S.s[b][a]) return false;
    BS P = S.p[a], Q = S.s[b];
    P[a] = 1; Q[b] = 1;
    for (int e = P._Find_first(); e < N; e = P._Find_next(e)) S.s[e] |= Q;
    for (int e = Q._Find_first(); e < N; e = Q._Find_next(e)) S.p[e] |= P;
    return true;
}
// the pattern x y x y ... is the conjunction of 2k-1 comparisons a before b
static inline void cmp(int x, int y, int c, int &a, int &b) {
    if (c % 2 == 0) { a = ev(x, c / 2); b = ev(y, c / 2); } else { a = ev(y, c / 2); b = ev(x, c / 2 + 1); }
}
struct Pat { int unk, a, b; bool dead; };
Pat look(const St &S, int x, int y) {
    Pat r = {0, -1, -1, false};
    for (int c = 0; c < 2 * K - 1; c++) {
        int a, b; cmp(x, y, c, a, b);
        if (S.s[b][a]) { r.dead = true; return r; }
        if (!S.s[a][b]) { if (!r.unk) { r.a = a; r.b = b; } r.unk++; }
    }
    return r;
}
bool force(St &S, int x, int y) {
    for (int c = 0; c < 2 * K - 1; c++) { int a, b; cmp(x, y, c, a, b); if (!add(S, a, b)) return false; }
    return true;
}
bool propagate(St &S, int &ba, int &bb, bool &done) {
    for (;;) {
        bool ch = false; int best = 1 << 30; done = true;
        for (int x = 0; x < V; x++) for (int y = x + 1; y < V; y++) {
            Pat A = look(S, x, y), B = look(S, y, x);
            if (adj[x][y]) {
                if (A.dead && B.dead) return false;
                if (A.dead) { if (B.unk) { if (!force(S, y, x)) return false; ch = true; } }
                else if (B.dead) { if (A.unk) { if (!force(S, x, y)) return false; ch = true; } }
                else { done = false; if (best > 1) { best = 1; ba = ev(x, 0); bb = ev(y, 0); } }
            } else for (int t = 0; t < 2; t++) {
                Pat &P = t ? B : A;
                if (P.dead) continue;
                if (P.unk == 0) return false;
                if (P.unk == 1) { if (!add(S, P.b, P.a)) return false; ch = true; }
                else { done = false; if (P.unk < best) { best = P.unk; ba = P.a; bb = P.b; } }
            }
        }
        if (!ch) return true;
    }
}
int size(const St &S) { int r = 0; for (int e = 0; e < N; e++) r += S.s[e].count(); return r; }
bool rec(St S) {  // true if a representant exists
    nodes++;
    int a = -1, b = -1; bool done;
    if (!propagate(S, a, b, done)) return false;
    for (bool again = !done; again;) {
        again = false;
        long best = -1; int base = size(S);
        for (int x = 0; x < V && !again; x++) for (int y = x + 1; y < V && !again; y++) {
            Pat A = look(S, x, y), B = look(S, y, x); int ca, cb;
            if (adj[x][y]) { if (A.dead || B.dead) continue; ca = ev(x, 0); cb = ev(y, 0); }
            else if (!A.dead && A.unk == 2) { ca = A.a; cb = A.b; }
            else if (!B.dead && B.unk == 2) { ca = B.a; cb = B.b; }
            else continue;
            int p, q; bool d; probes += 2;
            St T1 = S, T2 = S;
            bool r1 = add(T1, ca, cb) && propagate(T1, p, q, d), r2 = add(T2, cb, ca) && propagate(T2, p, q, d);
            if (!r1 || !r2) {
                tree.push_back({ca, cb});  // one side fails at once
                if (!r1 && !r2) return false;
                S = r1 ? T1 : T2; again = true;
            } else {
                long g1 = size(T1) - base, g2 = size(T2) - base, sc = g1 * g2 + min(g1, g2);
                if (sc > best) { best = sc; a = ca; b = cb; }
            }
        }
        if (again) { int p, q; propagate(S, p, q, done); a = p; b = q; if (done) break; }
    }
    if (done) {  // every pair of letters is decided: any linear extension is a representant
        vector<char> used(N, 0);
        printf("WORD");
        for (int t = 0; t < N; t++) for (int e = 0; e < N; e++) if (!used[e]) {
            bool ok = true;
            for (int f = 0; f < N; f++) if (!used[f] && S.s[f][e]) { ok = false; break; }
            if (ok) { used[e] = 1; printf(" %d", e / K); break; }
        }
        printf("\n");
        return true;
    }
    tree.push_back({a, b});
    St T = S;
    if (add(T, a, b) && rec(T)) return true;
    T = S;
    return add(T, b, a) && rec(T);
}
int main(int argc, char **v) {
    string g = v[1]; int m = atoi(v[2]), n, first = 0;
    if (g == "cube") { n = m; m = 1; V = 1 << n; K = atoi(v[3]); }
    else { n = atoi(v[3]); V = m * n; K = atoi(v[4]); if (argc > 5) first = atoi(v[5]); }
    N = V * K; if (N > MAXE) return 2;
    adj.assign(V, vector<char>(V, 0));
    for (int x = 0; x < V; x++) for (int y = 0; y < V; y++) {
        int dr = abs(x / n - y / n), dc = abs(x % n - y % n);
        adj[x][y] = g == "cube" ? __builtin_popcount(x ^ y) == 1 : g == "rook" ? (dr == 0) != (dc == 0) : dr * dc == 2;
    }
    static St S; bool ok = true;
    for (int x = 0; x < V; x++) for (int i = 0; i + 1 < K; i++) ok &= add(S, ev(x, i), ev(x, i + 1));
    for (int x = 0; x < V; x++) if (x != first) ok &= add(S, ev(first, 0), ev(x, 0));
    if (g == "cube") for (int i = 0; i + 1 < n; i++) ok &= add(S, ev(1 << i, 0), ev(2 << i, 0));
    if (g == "rook") {
        for (int c = 0; c + 1 < n; c++) ok &= add(S, ev(c, 0), ev(c + 1, 0));
        for (int r = 0; r + 1 < m; r++) ok &= add(S, ev(r * n, 0), ev(r * n + n, 0));
    }
    clock_t t = clock(); bool r = ok && rec(S);
    if (!r) { printf("TREE"); for (auto &q : tree) printf(" %d %d", q.first, q.second); printf("\n"); }
    fprintf(stderr, "%s %d %d k=%d: %s, %lld nodes, %zu branchings, %lld probes, %.1f s\n", v[1], m, n, K,
            r ? "representant found" : "none", nodes, tree.size(), probes, double(clock() - t) / CLOCKS_PER_SEC);
}
