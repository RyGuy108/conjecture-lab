/*
 * house_saturation_fable_gen.c -- reviewer's own exhaustive generator (account D, claude-fable-5-2).
 *
 * Written from the definitions in problems/house_saturation/STATEMENT.md, before reading the
 * author's verify.py, search.py, check_lemmas.py, components.py or the off-CI C programs.
 * Uses no nauty/geng: it has its own canonical form.  Integers only.
 *
 * What it does.  Level by level (k = 2, ..., N) it builds a list L_k that contains at least one
 * labelled copy of EVERY connected house-free graph on k vertices with at most B_k edges, where
 * B_k = M - (N - k).  Then it prints every graph of L_k that is house-saturated by the
 * definition (no house; every missing edge creates one).
 *
 * Why the list is complete.  House-free is hereditary.  Let G be connected, house-free, on k >= 3
 * vertices with e(G) <= B_k, and let v be a non-cut vertex of G of least degree among the non-cut
 * vertices (a connected graph on >= 2 vertices has one).  G - v is connected, house-free, on k-1
 * vertices and has e(G) - deg(v) <= B_k - 1 = B_(k-1) edges, so by induction a copy P of it is in
 * L_(k-1); the program extends every P in L_(k-1) by a new vertex v with every neighbour set S
 * (non-empty), and keeps the result when it is house-free, has at most B_k edges, and v has least
 * degree among the non-cut vertices of the result (the "rule").  The copy of G obtained from P passes.
 *
 * Why duplicates cannot lose a graph.  Each kept graph is stored as an actual relabelling of itself
 * (the upper triangle of its adjacency matrix under some permutation found by refinement and
 * search).  Two graphs are merged only when these matrices are equal, and then they are isomorphic.
 * If the form were not canonical, the only effect would be repeated graphs in the list, never a
 * missing one.  Mode "all" (no house filter) reproduces the known numbers of connected graphs
 * 1, 2, 6, 21, 112, 853, 11117, 261080 for k = 2..9, which shows the form is canonical there.
 *
 * A house-saturated graph on >= 2 vertices is connected or complete-free trivial: if u, v lie in
 * different components then uv is a bridge of G + uv, and every edge of a house lies in a cycle.
 * (So restricting to connected graphs loses nothing for k >= 2; checked separately for k <= 7 by a
 * brute force over all labelled graphs, house_saturation_fable_check.py.)
 *
 * Usage: gen N M [all | part i m | dump FILE | load FILE i m]      N <= 15.
 *        "dump FILE" stores the whole list L_N and writes it to FILE; "load FILE i m" reads
 *        L_(N-1) from FILE (written by "gen N-1 M-1 dump FILE") and does part i of m of level N.  "part i m" handles, at the last level only, the
 *        parents whose hash is i mod m; the union over i = 0..m-1 is the full last level.  M >= N*(N-1)/2 means no edge bound at any level.
 * Output lines: "S k e a-b a-b ..." for each house-saturated graph (one per isomorphism class),
 *               "L k count_in_list count_saturated bound candidates" per level.
 * At the last level k = N (not in mode "all") a candidate is tested for saturation before it is
 * stored, so there count_in_list = count_saturated and "candidates" is the number of house-free
 * graphs that passed the rule (with repetitions).  Neighbour sets are enumerated by size, up to
 * bound - e(P).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

typedef unsigned __int128 u128;
typedef uint16_t u16;
typedef uint64_t u64;

#define MAXN 15

static int n;                 /* number of vertices of the graph being handled */
static u16 adj[MAXN];

static inline int pc(unsigned x) { return __builtin_popcount(x); }

/* House: triangle x a b and 4-cycle a b c d sharing the edge ab (x, c, d distinct, not a, b). */
static int has_house(const u16 *g, int nn)
{
    for (int a = 0; a < nn; a++) {
        unsigned na = g[a];
        for (unsigned bs = na; bs; bs &= bs - 1) {
            int b = __builtin_ctz(bs);
            unsigned common = na & g[b];
            for (unsigned xs = common; xs; xs &= xs - 1) {
                int x = __builtin_ctz(xs);
                unsigned cs = g[b] & ~((1u << a) | (1u << x));
                for (; cs; cs &= cs - 1) {
                    int c = __builtin_ctz(cs);
                    /* d adjacent to c and a, d not in {b, x, c}; d != a automatically */
                    if (g[c] & na & ~((1u << b) | (1u << x) | (1u << c))) return 1;
                }
            }
        }
    }
    return 0;
}

static int is_saturated(u16 *g, int nn)
{
    if (has_house(g, nn)) return 0;
    for (int u = 0; u < nn; u++)
        for (int v = u + 1; v < nn; v++) {
            if (g[u] >> v & 1) continue;
            g[u] |= 1u << v; g[v] |= 1u << u;
            int h = has_house(g, nn);
            g[u] &= ~(1u << v); g[v] &= ~(1u << u);
            if (!h) return 0;
        }
    return 1;
}

/* ---------- canonical form ---------- */
static u128 best;
static int have_best;

static int refine(int *col)
{   /* col[v] = start index of the cell of v.  Returns the number of cells. */
    int order[MAXN];
    u64 sig[MAXN];
    int cells = 0, prev = -1;
    for (;;) {
        for (int v = 0; v < n; v++) {
            u64 s = 0;
            for (unsigned ns = adj[v]; ns; ns &= ns - 1) s += (u64)1 << (4 * col[__builtin_ctz(ns)]);
            sig[v] = ((u64)col[v] << 60) | s;   /* n <= 15: 15 colours * 4 bits = 60 bits, counts <= 14 */
        }
        for (int i = 0; i < n; i++) order[i] = i;
        for (int i = 1; i < n; i++) {
            int t = order[i], j = i;
            while (j > 0 && sig[order[j - 1]] > sig[t]) { order[j] = order[j - 1]; j--; }
            order[j] = t;
        }
        cells = 0;
        int start = 0;
        for (int i = 0; i < n; i++) {
            if (i == 0 || sig[order[i]] != sig[order[i - 1]]) { start = i; cells++; }
            col[order[i]] = start;
        }
        if (cells == prev) break;
        prev = cells;
    }
    return cells;
}

static void search(int *col, int cells)
{
    if (cells == n) {
        u128 key = 0;
        int inv[MAXN];
        for (int v = 0; v < n; v++) inv[col[v]] = v;
        for (int i = 0; i < n; i++)
            for (int j = i + 1; j < n; j++) {
                key <<= 1;
                if (adj[inv[i]] >> inv[j] & 1) key |= 1;
            }
        if (!have_best || key < best) { best = key; have_best = 1; }
        return;
    }
    /* target: the non-singleton cell of least size, then least colour */
    int size[MAXN + 1];
    memset(size, 0, sizeof size);
    for (int v = 0; v < n; v++) size[col[v]]++;
    int tc = -1;
    for (int c = 0; c < n; c++)
        if (size[c] > 1 && (tc < 0 || size[c] < size[tc])) tc = c;
    int tried[MAXN], nt = 0;
    for (int v = 0; v < n; v++) {
        if (col[v] != tc) continue;
        int twin = 0;
        for (int i = 0; i < nt; i++) {
            int u = tried[i];
            unsigned m = ~((1u << u) | (1u << v));
            if ((adj[u] & m) == (adj[v] & m)) { twin = 1; break; }
        }
        if (twin) continue;
        tried[nt++] = v;
        int c2[MAXN];
        for (int x = 0; x < n; x++) c2[x] = (col[x] == tc && x != v) ? tc + 1 : col[x];
        int nc = refine(c2);
        search(c2, nc);
    }
}

static u128 canon(void)
{
    int col[MAXN];
    for (int v = 0; v < n; v++) col[v] = 0;
    int nc = refine(col);
    have_best = 0;
    search(col, nc);
    return best;
}

/* ---------- hash set of u128 ---------- */
static u128 *tab;
static size_t tabsize, tabcount;

static void tab_init(size_t sz) { tabsize = sz; tabcount = 0; tab = calloc(sz, sizeof(u128)); if (!tab) { fprintf(stderr, "no memory\n"); exit(2); } }

static size_t hash128(u128 k) { u64 a = (u64)k, b = (u64)(k >> 64); a ^= b * 0x9E3779B97F4A7C15ull; a ^= a >> 31; a *= 0xBF58476D1CE4E5B9ull; a ^= a >> 29; return (size_t)a; }

static int tab_insert_raw(u128 k)
{
    size_t i = hash128(k) & (tabsize - 1);
    while (tab[i]) { if (tab[i] == k) return 0; i = (i + 1) & (tabsize - 1); }
    tab[i] = k; tabcount++;
    return 1;
}

static int tab_insert(u128 k)
{
    if (tabcount * 10 >= tabsize * 6) {
        u128 *old = tab; size_t os = tabsize;
        tab_init(os * 2);
        for (size_t i = 0; i < os; i++) if (old[i]) tab_insert_raw(old[i]);
        free(old);
    }
    return tab_insert_raw(k);
}

static void decode(u128 key, int nn, u16 *g)
{
    for (int i = 0; i < nn; i++) g[i] = 0;
    int nb = nn * (nn - 1) / 2;
    int pos = nb - 1;
    for (int i = 0; i < nn; i++)
        for (int j = i + 1; j < nn; j++) {
            if (key >> pos & 1) { g[i] |= 1u << j; g[j] |= 1u << i; }
            pos--;
        }
}

static unsigned comp_of(const u16 *g, unsigned allowed, int start)
{   /* vertex set of the component of start in g restricted to allowed */
    unsigned seen = 1u << start, front = seen;
    while (front) {
        int x = __builtin_ctz(front);
        front &= front - 1;
        unsigned nw = g[x] & allowed & ~seen;
        seen |= nw; front |= nw;
    }
    return seen;
}

int main(int argc, char **argv)
{
    if (argc < 3) { fprintf(stderr, "usage: gen N M [all]\n"); return 2; }
    int N = atoi(argv[1]), M = atoi(argv[2]);
    int all = argc > 3 && !strcmp(argv[3], "all");
    int part_i = 0, part_m = 1;                  /* "part i m": at the last level only the parents with hash % m == i */
    if (argc > 5 && !strcmp(argv[3], "part")) { part_i = atoi(argv[4]); part_m = atoi(argv[5]); if (part_m < 1 || part_i < 0 || part_i >= part_m) return 2; }
    const char *dumpfile = NULL, *loadfile = NULL;
    if (argc > 4 && !strcmp(argv[3], "dump")) dumpfile = argv[4];      /* store all of L_N and write it */
    if (argc > 6 && !strcmp(argv[3], "load")) {                        /* read L_(N-1), do level N only */
        loadfile = argv[4]; part_i = atoi(argv[5]); part_m = atoi(argv[6]);
        if (part_m < 1 || part_i < 0 || part_i >= part_m) return 2;
    }
    if (N < 2 || N > MAXN) { fprintf(stderr, "N out of range\n"); return 2; }

    size_t ncur = 1;
    unsigned long long candidates = 0;
    u128 *cur = malloc(sizeof(u128));
    cur[0] = 1;                                  /* K_2 */
    int kstart = 2;
    if (loadfile) {
        FILE *f = fopen(loadfile, "rb");
        long long hdr[3];
        if (!f || fread(hdr, sizeof hdr, 1, f) != 1) { fprintf(stderr, "cannot read %s\n", loadfile); return 2; }
        int maxe = (N - 1) * (N - 2) / 2;
        int want = M - 1 < maxe ? M - 1 : maxe, got = hdr[1] < maxe ? (int)hdr[1] : maxe;
        if (hdr[0] != N - 1 || got != want) { fprintf(stderr, "%s holds level %lld with bound %lld, not what N, M need\n", loadfile, hdr[0], hdr[1]); return 2; }
        ncur = (size_t)hdr[2];
        free(cur);
        cur = malloc(ncur * sizeof(u128));
        if (!cur || fread(cur, sizeof(u128), ncur, f) != ncur) { fprintf(stderr, "short read\n"); return 2; }
        fclose(f);
        kstart = N;
    }
    for (int k = kstart; k <= N; k++) {
        int bound = M - (N - k);
        if (k > 2) {
            int kp = k - 1;                      /* parents have kp vertices */
            tab_init(1 << 16);
            for (size_t pi = 0; pi < ncur; pi++) {
                u16 P[MAXN];
                if (k == N && part_m > 1 && (int)(hash128(cur[pi]) % (size_t)part_m) != part_i) continue;
                decode(cur[pi], kp, P);
                int eP = 0, deg[MAXN];
                for (int i = 0; i < kp; i++) { deg[i] = pc(P[i]); eP += deg[i]; }
                eP /= 2;
                /* components of P - x, for the rule */
                unsigned comps[MAXN][MAXN]; int ncomp[MAXN];
                unsigned full = (1u << kp) - 1;
                for (int x = 0; x < kp; x++) {
                    unsigned rest = full & ~(1u << x); ncomp[x] = 0;
                    while (rest) {
                        unsigned c = comp_of(P, full & ~(1u << x), __builtin_ctz(rest));
                        comps[x][ncomp[x]++] = c; rest &= ~c;
                    }
                }
                int dmax = bound - eP < kp ? bound - eP : kp;
                /* A non-cut vertex x of P stays a non-cut vertex of the child whenever d >= 2 (then
                   S - x is not empty and P - x is connected), and its degree there is at most
                   deg(x) + 1.  So the rule can only hold for d <= deg(x) + 1.  (deg(x) + 1 >= 2.) */
                for (int x = 0; x < kp; x++)
                    if (ncomp[x] == 1 && deg[x] + 1 < dmax) dmax = deg[x] + 1;
                for (int d = 1; d <= dmax; d++)
                for (unsigned S = (1u << d) - 1; S <= full; ) {
                    /* rule: no non-cut vertex x of the child has degree < d */
                    int ok = 1;
                    for (int x = 0; x < kp && ok; x++) {
                        int dx = deg[x] + (S >> x & 1);
                        if (dx >= d) continue;
                        unsigned S2 = S & ~(1u << x);
                        int conn = S2 != 0;
                        for (int c = 0; c < ncomp[x] && conn; c++) if (!(comps[x][c] & S2)) conn = 0;
                        if (conn) ok = 0;         /* x is a non-cut vertex of smaller degree */
                    }
                    if (ok) {
                        n = k;
                        for (int i = 0; i < kp; i++) adj[i] = P[i] | ((S >> i & 1) ? (1u << kp) : 0);
                        adj[kp] = (u16)S;
                        if (all || !has_house(adj, n)) {
                            /* last level: only the house-saturated graphs are needed, so test first
                               and store only those (the list is then not the full list L_N) */
                            if (k < N || all || dumpfile || is_saturated(adj, n)) tab_insert(canon());
                            candidates++;
                        }
                    }
                    /* next subset with d elements (Gosper) */
                    unsigned c = S & -S, r = S + c;
                    S = (((r ^ S) >> 2) / c) | r;
                }
            }
            free(cur);
            cur = malloc((tabcount ? tabcount : 1) * sizeof(u128));
            ncur = 0;
            for (size_t i = 0; i < tabsize; i++) if (tab[i]) cur[ncur++] = tab[i];
            free(tab);
        }
        if (k == N && dumpfile) {
            FILE *f = fopen(dumpfile, "wb");
            long long hdr[3] = { N, bound, (long long)ncur };
            if (!f || fwrite(hdr, sizeof hdr, 1, f) != 1 || fwrite(cur, sizeof(u128), ncur, f) != ncur || fclose(f)) { fprintf(stderr, "cannot write %s\n", dumpfile); return 2; }
        }
        size_t nsat = 0;
        if (!all) {
            for (size_t i = 0; i < ncur; i++) {
                u16 g[MAXN];
                decode(cur[i], k, g);
                if (is_saturated(g, k)) {
                    nsat++;
                    int e = 0;
                    for (int a = 0; a < k; a++) e += pc(g[a]);
                    printf("S %d %d", k, e / 2);
                    for (int a = 0; a < k; a++) for (int b = a + 1; b < k; b++) if (g[a] >> b & 1) printf(" %d-%d", a, b);
                    printf("\n");
                }
            }
        }
        printf("L %d %zu %zu %d %llu\n", k, ncur, nsat, bound, candidates);
        candidates = 0;
        fflush(stdout);
    }
    return 0;
}
