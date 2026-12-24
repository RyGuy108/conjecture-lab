// Direct test of every connected claw-free subcubic graph with minimum degree at least 2 and order at most N, without
// any of the exchanges of PROOF.md (Lemmas 2 to 7) and without its list of multigraphs. Not used by verify.py.
//
//   g++ -O2 -std=c++17 -o direct direct.cpp
//   for n in 2 3 4 5 6 7 8; do nauty-geng -cq -D3 $n | nauty-multig -T -D3 2>/dev/null; done | ./direct N [out.g6]
//
// Input: connected loopless multigraphs of maximum degree at most 3 on n >= 2 vertices ("n m a b mult a b mult ..."),
// every n up to N/3. Used are those in which each degree is 1 or 3. A vertex of degree 3 becomes a triangle; a vertex
// of degree 1 becomes in turn an end triangle, an end diamond, and a triangle two corners of which are joined by a
// string. Each edge carries every word over p, t, D (path vertex, triangle, diamond) that fits. The rings, and the
// one-vertex case, are made here too. By Lemma 1 this gives every such graph other than K4 (many of them several
// times). Each graph is tested from the definition of a (1,1,3,3,4)-packing colouring: five classes, distances.
// With a second argument the graphs are written in graph6 form, to compare their number with nauty's.
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <map>
#include <sstream>
#include <string>
#include <vector>
using namespace std;

struct Graph {
    int n = 0;
    uint64_t a[64] = {};
    int fresh() { a[n] = 0; return n++; }
    void edge(int x, int y) { a[x] |= 1ull << y; a[y] |= 1ull << x; }
};

// ---- packing colouring: domains as five bitsets, smallest domain first
static const int R[5] = {1, 1, 3, 3, 4};
static uint64_t ball[5][64];
static bool place(const uint64_t cand[5], uint64_t left) {
    if (!left) return true;
    uint64_t one = 0, two = 0, three = 0;  // vertices with at least one, two, three possible classes
    for (int c = 0; c < 5; c++) {
        three |= two & cand[c];
        two |= one & cand[c];
        one |= cand[c];
    }
    if (left & ~one) return false;
    uint64_t pick = left & ~two ? left & ~two : left & ~three ? left & ~three : left;
    int v = __builtin_ctzll(pick);
    for (int c = 0; c < 5; c++)
        if (cand[c] >> v & 1) {
            if (c == 1 && cand[0] == cand[1]) continue;  // equal classes with equal candidates
            if (c == 3 && cand[2] == cand[3]) continue;
            uint64_t next[5];
            for (int d = 0; d < 5; d++) next[d] = cand[d] & ~(1ull << v);
            next[c] &= ~ball[c][v];
            if (place(next, left & ~(1ull << v))) return true;
        }
    return false;
}
static bool colourable(const Graph& g) {
    for (int v = 0; v < g.n; v++) {
        uint64_t reach = 1ull << v;
        for (int d = 1; d <= 4; d++) {
            uint64_t more = reach;
            for (uint64_t x = reach; x; x &= x - 1) more |= g.a[__builtin_ctzll(x)];
            reach = more;
            for (int c = 0; c < 5; c++)
                if (R[c] == d) ball[c][v] = reach;
        }
    }
    uint64_t all = (1ull << g.n) - 1, cand[5] = {all, all, all, all, all};
    return place(cand, all);
}

// ---- the graphs
static int N;
static map<int, long> tested, bad;
static ofstream out;
static vector<vector<string>> words;  // words[k]: all words of order at most k
static int order_of(const string& w) {
    int s = 0;
    for (char c : w) s += c == 'p' ? 1 : c == 't' ? 3 : 4;
    return s;
}
static string g6(const Graph& g) {
    string s(1, char(63 + g.n));
    int b = 0, k = 0;
    for (int j = 1; j < g.n; j++)
        for (int i = 0; i < j; i++) {
            b = 2 * b + (g.a[i] >> j & 1);
            if (++k == 6) { s += char(63 + b); b = k = 0; }
        }
    if (k) s += char(63 + (b << (6 - k)));
    return s;
}
static void test(const Graph& g) {
    tested[g.n]++;
    if (out.is_open()) out << g6(g) << "\n";
    if (!colourable(g)) {
        bad[g.n]++;
        printf("no colouring: %d vertices %s\n", g.n, g6(g).c_str());
        fflush(stdout);
    }
}
static int chain(Graph& g, int from, const string& w) {  // returns the last vertex
    for (char c : w) {
        int x = g.fresh();
        g.edge(from, x);
        from = x;
        if (c == 't') { int y = g.fresh(), z = g.fresh(); g.edge(x, y); g.edge(x, z); g.edge(y, z); from = y; }
        if (c == 'D') {
            int y = g.fresh(), z = g.fresh(), q = g.fresh();
            g.edge(x, y); g.edge(x, z); g.edge(y, z); g.edge(y, q); g.edge(z, q);
            from = q;
        }
    }
    return from;
}
struct Skeleton {
    int n;
    vector<pair<int, int>> e;
    vector<char> kind;  // 'T' triangle, 't' end triangle, 'D' end diamond, 'L' triangle with a string from corner to corner
};
static void fill(const Skeleton& s, size_t i, int room, Graph g, vector<vector<int>> ports) {
    if (i < s.e.size()) {
        auto [a, b] = s.e[i];
        int x = ports[a].back(), y;
        ports[a].pop_back();
        y = ports[b].back();
        ports[b].pop_back();
        for (const string& w : words[room]) {
            Graph h = g;
            h.edge(chain(h, x, w), y);
            fill(s, i + 1, room - order_of(w), h, ports);
        }
        return;
    }
    for (int v = 0; v < s.n; v++)
        if (s.kind[v] == 'L' && !ports[v].empty()) {
            int x = ports[v][0], y = ports[v][1];
            ports[v].clear();
            for (const string& w : words[room])
                if (w != "" && w != "p") {  // a double edge; a diamond
                    Graph h = g;
                    h.edge(chain(h, x, w), y);
                    fill(s, i, room - order_of(w), h, ports);
                }
            return;
        }
    test(g);
}
static void run(const Skeleton& s) {
    Graph g;
    vector<vector<int>> ports(s.n);
    int need = 0;
    for (char k : s.kind) need += k == 'D' ? 4 : k == 'L' ? 6 : 3;  // a string at an L has order at least 2 (pp); 5 is
    for (char k : s.kind) need -= k == 'L';                         // the least order of such a piece
    if (need > N) return;
    int used = 0;
    for (int v = 0; v < s.n; v++) {
        int x = g.fresh(), y = g.fresh(), z = g.fresh();
        g.edge(x, y); g.edge(x, z); g.edge(y, z);
        if (s.kind[v] == 'D') { int q = g.fresh(); g.edge(y, q); g.edge(z, q); }
        if (s.kind[v] == 'T') ports[v] = {x, y, z};
        else if (s.kind[v] == 'L') ports[v] = {x, y, z};
        else ports[v] = {x};
        used = g.n;
    }
    fill(s, 0, N - used, g, ports);
}
int main(int argc, char** argv) {
    N = atoi(argv[1]);
    if (argc > 2) out.open(argv[2]);
    words.resize(N + 1);
    vector<vector<string>> exact(N + 1);
    exact[0] = {""};
    for (int k = 1; k <= N; k++)
        for (auto [c, w] : {pair<char, int>{'p', 1}, {'t', 3}, {'D', 4}})
            if (k >= w)
                for (auto& s : exact[k - w]) exact[k].push_back(s + c);
    for (int k = 0; k <= N; k++)
        for (int j = 0; j <= k; j++) words[k].insert(words[k].end(), exact[j].begin(), exact[j].end());
    // rings; a unit alone; a triangle with a string between two corners and nothing at the third
    for (const string& w : words[N]) {
        if (w == "" || w == "p") continue;
        if (w == "t" || w == "D" || (w.size() >= 2 && w != "pp" && w != "pt" && w != "tp")) {
            Graph g;
            int hook = g.fresh();  // vertex 0 is only a hook, removed below
            int last = chain(g, hook, w);
            if (w.size() >= 2) g.edge(last, 1);
            Graph h;
            h.n = g.n - 1;
            for (int v = 1; v < g.n; v++) h.a[v - 1] = g.a[v] >> 1;
            test(h);
        }
    }
    string line;
    long skeletons = 0;
    while (getline(cin, line)) {
        istringstream is(line);
        int n, m;
        is >> n >> m;
        Skeleton s{n, {}, {}};
        vector<int> deg(n);
        for (int i = 0; i < m; i++) {
            int a, b, c;
            is >> a >> b >> c;
            for (int j = 0; j < c; j++) s.e.push_back({a, b});
            deg[a] += c;
            deg[b] += c;
        }
        if (count(deg.begin(), deg.end(), 2)) continue;
        vector<int> ends;
        s.kind.assign(n, 'T');
        for (int v = 0; v < n; v++)
            if (deg[v] == 1) ends.push_back(v);
        long total = 1;
        for (size_t i = 0; i < ends.size(); i++) total *= 3;
        for (long code = 0; code < total; code++) {
            long x = code;
            for (int v : ends) { s.kind[v] = "tDL"[x % 3]; x /= 3; }
            skeletons++;
            run(s);
        }
    }
    printf("skeletons %ld\n", skeletons);
    for (auto& [n, c] : tested) printf("order %d: graphs tested %ld, without a colouring %ld\n", n, c, bad[n]);
}
