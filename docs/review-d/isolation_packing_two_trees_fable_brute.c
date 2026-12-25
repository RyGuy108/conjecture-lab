/*
 * Review helper for problems/isolation_packing_two_trees (account D, reviewer's own code).
 *
 * Written from the definitions in STATEMENT.md only.  Nothing here is taken from the
 * author's programs or from the formulas of PROOF.md.  Integers only.
 *
 *   iota(G):  least |S| such that every edge has an end in N[S]
 *   gamma(G): least |S| with N[S] = V(G)
 *   rho(G):   largest number of vertices with pairwise disjoint closed neighbourhoods
 *
 * Each parameter is computed twice: "naive" (all subsets in order of size, the definition
 * as printed) and "fast" (a branching search that is exact for the reason given at each
 * function).  For orders up to NAIVE_MAX both are run on every graph and compared; above
 * that only the fast one is run.
 *
 * Modes (argv[1]):
 *   mop N [dumpN]       every maximal outerplanar graph (triangulated polygon) of order 3..N up to
 *                       isomorphism; tests A, B, C on each
 *   chordal N [dumpN]   every connected chordal graph without K4 of order 1..N up to isomorphism; tests A
 *   twotree N [dumpN]   every 2-tree of order 2..N up to isomorphism; tests A, and B, C on the outerplanar ones
 *   threetree N         every 3-tree of order 3..N up to isomorphism (to see that K4-free is needed in A)
 *   outerclasses N      the connected outerplanar graphs of order 3..N up to isomorphism; tests C, counts gamma = 2 rho
 *   outer NMIN NMAX     every connected spanning subgraph of every MOP of order NMIN..NMAX; tests C (fast functions only)
 *   cactus SEED COUNT NMAX   random graphs whose blocks are edges and cycles of length 3..7 (outerplanar), 5-cycles preferred; tests C
 *   filter N            every labelled graph of order 1..N (N <= 7): classes straight from their
 *                       definitions (induced cycles, K4, forbidden minors), tests A and C, labelled counts
 *   random SEED COUNT NMIN NMAX   random members of each class, and a hill climb for a counterexample
 *
 * Build: cc -O2 -o brute isolation_packing_two_trees_fable_brute.c
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

typedef uint64_t u64;
#define MAXN 64
#define PC(x) __builtin_popcountll(x)
#define CTZ(x) __builtin_ctzll(x)
#ifndef NAIVE_MAX
#define NAIVE_MAX 13
#endif

static int N;
static u64 ADJ[MAXN], CN[MAXN], N2[MAXN], ALL;

static void die(const char *msg) { fprintf(stderr, "FATAL: %s\n", msg); exit(2); }

/* adj: open neighbourhoods as bit masks */
static void setup(int n, const u64 *adj) {
    N = n;
    ALL = (n == 64) ? ~0ULL : ((1ULL << n) - 1);
    for (int v = 0; v < n; v++) {
        if (adj[v] >> v & 1) die("loop");
        ADJ[v] = adj[v];
        CN[v] = adj[v] | (1ULL << v);
    }
    for (int v = 0; v < n; v++)
        for (u64 t = adj[v]; t; t &= t - 1)
            if (!(adj[CTZ(t)] >> v & 1)) die("asymmetric adjacency");
    for (int v = 0; v < n; v++) {
        N2[v] = 0; /* w with N[v] and N[w] not disjoint (v itself included) */
        for (int w = 0; w < n; w++)
            if (CN[v] & CN[w]) N2[v] |= 1ULL << w;
    }
}

static u64 next_comb(u64 x) { u64 c = x & -x, r = x + c; return (((r ^ x) >> 2) / c) | r; }

static u64 closed_union(u64 S) { u64 D = 0; for (; S; S &= S - 1) D |= CN[CTZ(S)]; return D; }

/* ---- naive: the definitions as printed ---- */
static int naive_gamma(void) {
    if (ALL == 0) return 0;
    for (int k = 1; k <= N; k++) {
        u64 lim = 1ULL << N;
        for (u64 S = (1ULL << k) - 1; S < lim; S = next_comb(S))
            if (closed_union(S) == ALL) return k;
    }
    die("naive_gamma"); return -1;
}
static int isolating(u64 S) {
    u64 U = ALL & ~closed_union(S); /* vertices outside N[S] */
    for (u64 t = U; t; t &= t - 1)
        if (ADJ[CTZ(t)] & U) return 0; /* an edge with no end in N[S] */
    return 1;
}
static int naive_iota(void) {
    if (isolating(0)) return 0;
    for (int k = 1; k <= N; k++) {
        u64 lim = 1ULL << N;
        for (u64 S = (1ULL << k) - 1; S < lim; S = next_comb(S))
            if (isolating(S)) return k;
    }
    die("naive_iota"); return -1;
}
static int is_packing(u64 S) {
    u64 acc = 0;
    for (; S; S &= S - 1) { int v = CTZ(S); if (CN[v] & acc) return 0; acc |= CN[v]; }
    return 1;
}
/* a subset of a packing is a packing, so the first size with no packing ends the search */
static int naive_rho(void) {
    for (int k = 1; k <= N; k++) {
        u64 lim = 1ULL << N; int found = 0;
        for (u64 S = (1ULL << k) - 1; S < lim; S = next_comb(S))
            if (is_packing(S)) { found = 1; break; }
        if (!found) return k - 1;
    }
    return N;
}

/* ---- fast: exact branching ---- */
/* a dominating set contains a vertex of N[v] for each v; branch on an undominated v */
static int dom_rec(u64 D, int k) {
    if (D == ALL) return 1;
    if (k == 0) return 0;
    u64 U = ALL & ~D; int best = -1, bc = 1000;
    for (u64 t = U; t; t &= t - 1) { int v = CTZ(t), c = PC(CN[v]); if (c < bc) { bc = c; best = v; } }
    for (u64 t = CN[best]; t; t &= t - 1)
        if (dom_rec(D | CN[CTZ(t)], k - 1)) return 1;
    return 0;
}
static int fast_gamma(void) { for (int k = 0;; k++) if (dom_rec(0, k)) return k; }

/* an isolating set contains, for each edge uv, a vertex of N[u] or N[v]; branch on an uncovered edge */
static int iso_rec(u64 D, int k) {
    u64 U = ALL & ~D; int bu = -1, bv = -1, bc = 1000;
    for (u64 t = U; t; t &= t - 1) {
        int u = CTZ(t); u64 nb = ADJ[u] & U;
        for (; nb; nb &= nb - 1) {
            int v = CTZ(nb), c = PC(CN[u] | CN[v]);
            if (c < bc) { bc = c; bu = u; bv = v; }
        }
    }
    if (bu < 0) return 1;
    if (k == 0) return 0;
    for (u64 t = CN[bu] | CN[bv]; t; t &= t - 1)
        if (iso_rec(D | CN[CTZ(t)], k - 1)) return 1;
    return 0;
}
static int fast_iota(void) { for (int k = 0;; k++) if (iso_rec(0, k)) return k; }
static int iota_at_most(int k) { return k >= 0 && iso_rec(0, k); }

/* A = vertices that can still join the packing.  A packing that is maximal inside A contains
 * a vertex w of A with N[w] meeting N[v], for any v in A; branch on those, each w dropped
 * from A after its turn. */
static int pack_best;
static void pack_rec(u64 A, int cur) {
    if (cur > pack_best) pack_best = cur;
    if (!A || cur + PC(A) <= pack_best) return;
    int best = -1, bc = 1000;
    for (u64 t = A; t; t &= t - 1) { int v = CTZ(t), c = PC(N2[v] & A); if (c < bc) { bc = c; best = v; } }
    u64 C = N2[best] & A;
    for (; C; C &= C - 1) {
        int w = CTZ(C);
        pack_rec(A & ~N2[w], cur + 1);
        A &= ~(1ULL << w);
        if (cur + PC(A) <= pack_best) return;
    }
}
static int fast_rho(void) { pack_best = 0; pack_rec(ALL, 0); return pack_best; }

static void params(int *io, int *ga, int *rh) {
    *io = fast_iota(); *ga = fast_gamma(); *rh = fast_rho();
    if (N <= NAIVE_MAX) {
        if (naive_iota() != *io) die("naive and fast iota differ");
        if (naive_gamma() != *ga) die("naive and fast gamma differ");
        if (naive_rho() != *rh) die("naive and fast rho differ");
    }
}

static void print_graph(const char *tag, int n, const u64 *adj, int io, int ga, int rh) {
    printf("%s %d %d %d %d", tag, n, io, ga, rh);
    for (int u = 0; u < n; u++)
        for (int v = u + 1; v < n; v++)
            if (adj[u] >> v & 1) printf(" %d-%d", u, v);
    printf("\n");
}

static int connected(int n, const u64 *adj) {
    if (n == 0) return 1;
    u64 all = (n == 64) ? ~0ULL : ((1ULL << n) - 1), seen = 1, fr = 1;
    while (fr) { int v = CTZ(fr); fr &= fr - 1; u64 nw = adj[v] & ~seen; seen |= nw; fr |= nw; }
    return seen == all;
}

/* ---- statistics shared by the modes ---- */
#define HMAX 24
typedef struct {
    long long count, hist[HMAX][HMAX][HMAX];
    long long violA, violB, violC, eqA, eqB, eqC, twoRho;
} Stat;
static void stat_add(Stat *s, int io, int ga, int rh) {
    if (io >= HMAX || ga >= HMAX || rh >= HMAX) die("histogram too small");
    s->count++; s->hist[io][ga][rh]++;
}
static void stat_print(const char *tag, int n, const Stat *s) {
    printf("%s n=%d count=%lld violA=%lld violB=%lld violC=%lld iota=rho:%lld gamma=2rho-1:%lld iota=2rho-1:%lld gamma=2rho:%lld\n",
           tag, n, s->count, s->violA, s->violB, s->violC, s->eqA, s->eqB, s->eqC, s->twoRho);
    printf("%s n=%d hist(iota,gamma,rho:count)", tag, n);
    for (int i = 0; i < HMAX; i++) for (int g = 0; g < HMAX; g++) for (int r = 0; r < HMAX; r++)
        if (s->hist[i][g][r]) printf(" %d,%d,%d:%lld", i, g, r, s->hist[i][g][r]);
    printf("\n");
    fflush(stdout);
}

/* =====================  MOPs  ===================== */
#define MOPMAX 20
typedef struct { uint32_t a[MOPMAX]; } MG; /* vertices 0..n-1 in the order of the polygon */

static uint32_t rotl_n(uint32_t x, int s, int n) {
    uint32_t all = (1u << n) - 1; s %= n;
    if (s == 0) return x;
    return ((x << s) | (x >> (n - s))) & all;
}
static uint32_t rev_n(uint32_t x, int n) { uint32_t r = 0; for (int i = 0; i < n; i++) if (x >> i & 1) r |= 1u << (n - 1 - i); return r; }

static void mop_canon(int n, const MG *g, MG *out) {
    MG best, cur, refl; int have = 0;
    memset(&refl, 0, sizeof refl);
    for (int i = 0; i < n; i++) refl.a[n - 1 - i] = rev_n(g->a[i], n);
    for (int f = 0; f < 2; f++) {
        const MG *src = f ? &refl : g;
        for (int s = 0; s < n; s++) {
            memset(&cur, 0, sizeof cur);
            for (int i = 0; i < n; i++) cur.a[(i + s) % n] = rotl_n(src->a[i], s, n);
            if (!have || memcmp(cur.a, best.a, sizeof(uint32_t) * n) < 0) { best = cur; have = 1; }
        }
    }
    *out = best;
}
static u64 hash_bytes(const void *p, size_t len) {
    const unsigned char *b = p; u64 h = 1469598103934665603ULL;
    for (size_t i = 0; i < len; i++) { h ^= b[i]; h *= 1099511628211ULL; }
    h ^= h >> 29; h *= 0xbf58476d1ce4e5b9ULL; h ^= h >> 32;
    return h;
}

typedef struct { MG *v; long long cnt, cap; long long *tab; long long tsize; } MopLevel;
static void mop_level_init(MopLevel *L, long long expect) {
    L->cap = expect + 16; L->cnt = 0; L->v = malloc(sizeof(MG) * L->cap);
    L->tsize = 1; while (L->tsize < 3 * expect + 64) L->tsize <<= 1;
    L->tab = malloc(sizeof(long long) * L->tsize);
    if (!L->v || !L->tab) die("memory");
    for (long long i = 0; i < L->tsize; i++) L->tab[i] = -1;
}
static void mop_insert(MopLevel *L, int n, const MG *canon) {
    u64 h = hash_bytes(canon->a, sizeof(uint32_t) * n);
    long long p = h & (L->tsize - 1);
    while (L->tab[p] >= 0) {
        if (memcmp(L->v[L->tab[p]].a, canon->a, sizeof(uint32_t) * n) == 0) return;
        p = (p + 1) & (L->tsize - 1);
    }
    if (L->cnt == L->cap) {
        L->cap *= 2; L->v = realloc(L->v, sizeof(MG) * L->cap); if (!L->v) die("memory");
        if (3 * L->cnt > L->tsize) die("mop hash table too small");
    }
    L->v[L->cnt] = *canon; L->tab[p] = L->cnt; L->cnt++;
}
/* new vertex between polygon positions p and p+1 (mod n), joined to both */
static void mop_child(int n, const MG *g, int p, MG *out) {
    int q = (p + 1) % n; /* new vertex gets label p+1; old labels > p move up by one */
    memset(out, 0, sizeof *out);
    for (int u = 0; u < n; u++) {
        int nu = u > p ? u + 1 : u;
        for (int v = 0; v < n; v++) if (g->a[u] >> v & 1) { int nv = v > p ? v + 1 : v; out->a[nu] |= 1u << nv; }
    }
    int np = p, nq = q > p ? q + 1 : q, nw = p + 1;
    out->a[nw] |= (1u << np) | (1u << nq);
    out->a[np] |= 1u << nw; out->a[nq] |= 1u << nw;
}
/* the polygon really is a triangulated polygon: sides present, 2n-3 edges, no two chords cross */
static void mop_validate(int n, const MG *g) {
    int m = 0;
    for (int i = 0; i < n; i++) { if (!(g->a[i] >> ((i + 1) % n) & 1)) die("polygon side missing"); m += __builtin_popcount(g->a[i]); }
    if (m != 2 * (2 * n - 3)) die("edge count is not 2n-3");
    for (int a = 0; a < n; a++) for (int b = a + 1; b < n; b++) if (g->a[a] >> b & 1)
        for (int c = a + 1; c < b; c++) for (int d = b + 1; d < n; d++)
            if (g->a[c] >> d & 1) die("crossing chords");
}
static long long catalan(int k) { /* exact for k <= 30 */
    if (k < 0) return 0;
    __int128 c = 1; for (int i = 0; i < k; i++) c = c * 2 * (2 * i + 1) / (i + 2);
    return (long long)c;
}
/* triangulations of the n-gon up to rotation and reflection (Burnside; written out in the Python file too) */
static long long mop_formula(int n) {
    /* a(n) = C(n-2)/(2n) + C(n/2-1)/4 [n even] + C(k)/2 + C(n/3-1)/3 [3 | n], with k = (n-3)/2 for odd n and n/2-1 for even n;
     * the Python file counts the same orbits by Burnside's lemma over all labelled triangulations, without this formula */
    __int128 num = 0;
    num += (__int128)6 * catalan(n - 2);
    if (n % 2 == 0) num += (__int128)3 * n * catalan(n / 2 - 1);
    num += (__int128)6 * n * catalan(n % 2 ? (n - 3) / 2 : n / 2 - 1);
    if (n % 3 == 0) num += (__int128)4 * n * catalan(n / 3 - 1);
    if (num % (12 * n)) return -1;
    return (long long)(num / (12 * n));
}

static MopLevel *mop_levels;
static void mop_generate(int nmax) {
    mop_levels = calloc(nmax + 2, sizeof(MopLevel));
    mop_level_init(&mop_levels[3], 1);
    MG tri; memset(&tri, 0, sizeof tri); tri.a[0] = 6; tri.a[1] = 5; tri.a[2] = 3;
    MG c; mop_canon(3, &tri, &c); mop_insert(&mop_levels[3], 3, &c);
    for (int n = 3; n < nmax; n++) {
        long long expect = mop_formula(n + 1); if (expect < 0) expect = 1000;
        mop_level_init(&mop_levels[n + 1], expect);
        for (long long i = 0; i < mop_levels[n].cnt; i++)
            for (int p = 0; p < n; p++) {
                MG ch, cc; mop_child(n, &mop_levels[n].v[i], p, &ch); mop_canon(n + 1, &ch, &cc);
                mop_insert(&mop_levels[n + 1], n + 1, &cc);
            }
    }
}
static int is_sun(int n, const u64 *adj) {
    if (n != 6) return 0;
    /* a triangle whose three sides each carry one more vertex of degree 2 */
    int deg[6], c4 = 0, c2 = 0; u64 big = 0;
    for (int v = 0; v < 6; v++) { deg[v] = PC(adj[v]); if (deg[v] == 4) { c4++; big |= 1ULL << v; } else if (deg[v] == 2) c2++; }
    if (c4 != 3 || c2 != 3) return 0;
    for (int v = 0; v < 6; v++) {
        if (deg[v] == 4 && PC(adj[v] & big) != 2) return 0;
        if (deg[v] == 2 && PC(adj[v] & big) != 2) return 0;
    }
    /* the three degree-2 vertices sit on three different sides */
    u64 seen = 0;
    for (int v = 0; v < 6; v++) if (deg[v] == 2) { u64 side = adj[v]; for (int w = 0; w < v; w++) if (deg[w] == 2 && adj[w] == side) return 0; seen |= side; }
    return seen == big;
}
static int is_c5(int n, const u64 *adj) {
    if (n != 5 || !connected(n, adj)) return 0;
    for (int v = 0; v < 5; v++) if (PC(adj[v]) != 2) return 0;
    return 1;
}

static void mode_mop(int nmax, int dumpn) {
    if (nmax > MOPMAX) die("N too large");
    mop_generate(nmax);
    for (int n = 3; n <= nmax; n++) {
        MopLevel *L = &mop_levels[n];
        Stat *s = calloc(1, sizeof(Stat));
        for (long long i = 0; i < L->cnt; i++) {
            u64 adj[MAXN];
            mop_validate(n, &L->v[i]);
            for (int v = 0; v < n; v++) adj[v] = L->v[i].a[v];
            setup(n, adj);
            int io, ga, rh; params(&io, &ga, &rh);
            stat_add(s, io, ga, rh);
            if (io > rh) { s->violA++; print_graph("VIOL_A", n, adj, io, ga, rh); }
            if (io == rh) s->eqA++;
            if (ga > 2 * rh - 1) {
                if (is_sun(n, adj)) print_graph("SUN_EXCEPTION_B", n, adj, io, ga, rh);
                else { s->violB++; print_graph("VIOL_B", n, adj, io, ga, rh); }
            }
            if (ga == 2 * rh - 1) s->eqB++;
            if (ga == 2 * rh) s->twoRho++;
            if (io > 2 * rh - 1) { s->violC++; print_graph("VIOL_C", n, adj, io, ga, rh); }
            if (io == 2 * rh - 1) s->eqC++;
            if (n <= dumpn) print_graph("G", n, adj, io, ga, rh);
        }
        printf("MOP n=%d generated=%lld burnside_formula=%lld %s\n", n, L->cnt, mop_formula(n), L->cnt == mop_formula(n) ? "MATCH" : "MISMATCH");
        stat_print("MOP", n, s);
        free(s);
    }
}

/* every connected spanning subgraph of every MOP of order n: all connected outerplanar graphs of order n >= 3 */
static void mode_outer(int nmin, int nmax, int part, int parts) {
    if (nmax > MOPMAX) die("N too large");
    mop_generate(nmax);
    for (int n = nmin; n <= nmax; n++) {
        MopLevel *L = &mop_levels[n];
        long long tested = 0, viol = 0, c5 = 0, eq = 0, maxdiff = -1000;
        int m = 2 * n - 3;
        for (long long i = 0; i < L->cnt; i++) {
            if (i % parts != part) continue;
            int eu[64], ev[64], k = 0;
            for (int u = 0; u < n; u++) for (int v = u + 1; v < n; v++) if (L->v[i].a[u] >> v & 1) { eu[k] = u; ev[k] = v; k++; }
            if (k != m) die("edge count");
            for (u64 sub = 0; sub < (1ULL << m); sub++) {
                if (PC(sub) < n - 1) continue;
                u64 adj[MAXN]; memset(adj, 0, sizeof(u64) * n);
                for (u64 t = sub; t; t &= t - 1) { int e = CTZ(t); adj[eu[e]] |= 1ULL << ev[e]; adj[ev[e]] |= 1ULL << eu[e]; }
                if (!connected(n, adj)) continue;
                setup(n, adj);
                int rh = fast_rho();
                tested++;
                if (!iota_at_most(2 * rh - 1)) {
                    int io = fast_iota();
                    if (is_c5(n, adj)) { c5++; if (io != 2 || rh != 1) die("C5 values"); }
                    else { viol++; print_graph("VIOL_C", n, adj, io, -1, rh); }
                } else if (!iota_at_most(2 * rh - 2)) eq++;
                (void)maxdiff;
            }
        }
        printf("OUTER n=%d part=%d/%d mops=%lld connected_spanning_subgraphs_tested=%lld violC=%lld C5_exceptions(labelled copies)=%lld iota=2rho-1:%lld\n",
               n, part, parts, L->cnt, tested, viol, c5, eq);
        fflush(stdout);
    }
}

/* =====================  general small graphs with isomorphism rejection  ===================== */
#define SMAX 16
typedef struct { uint16_t a[SMAX]; } SG;

static u64 mix(u64 x) { x += 0x9e3779b97f4a7c15ULL; x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ULL; x = (x ^ (x >> 27)) * 0x94d049bb133111ebULL; return x ^ (x >> 31); }
/* colour refinement; the result depends only on the isomorphism class */
static u64 wl(int n, const uint16_t *a, u64 *col) {
    u64 nc[SMAX]; int m = 0;
    for (int v = 0; v < n; v++) { col[v] = mix(__builtin_popcount(a[v]) + 17); m += __builtin_popcount(a[v]); }
    for (int it = 0; it < 6; it++) {
        for (int v = 0; v < n; v++) {
            u64 s = 0;
            for (unsigned t = a[v]; t; t &= t - 1) s += mix(col[__builtin_ctz(t)] ^ 0x5bd1e995);
            nc[v] = mix(col[v] * 3 + s);
        }
        memcpy(col, nc, sizeof(u64) * n);
    }
    u64 h = 0; for (int v = 0; v < n; v++) h += mix(col[v]);
    return mix(h + (u64)n * 1000003 + m);
}
static int iso_n; static const uint16_t *iA, *iB; static u64 colA[SMAX], colB[SMAX]; static int ord[SMAX], mp[SMAX]; static unsigned usedB;
static int iso_consistent(int pos, int v, int w) {
    for (int j = 0; j < pos; j++) { int u = ord[j]; if (((iA[v] >> u) & 1) != ((iB[w] >> mp[u]) & 1)) return 0; }
    return 1;
}
static int iso_ext(int pos) {
    if (pos == iso_n) return 1;
    int v = ord[pos];
    for (int w = 0; w < iso_n; w++) {
        if (usedB >> w & 1) continue;
        if (colB[w] != colA[v]) continue;
        if (!iso_consistent(pos, v, w)) continue;
        mp[v] = w; usedB |= 1u << w;
        if (iso_ext(pos + 1)) return 1;
        usedB &= ~(1u << w);
    }
    return 0;
}
static void bfs_order(int n, const uint16_t *a) {
    unsigned seen = 1; int k = 0; ord[k++] = 0;
    for (int i = 0; i < k; i++) for (unsigned t = a[ord[i]] & ~seen; t; t &= t - 1) { int w = __builtin_ctz(t); seen |= 1u << w; ord[k++] = w; }
    for (int v = 0; v < n; v++) if (!(seen >> v & 1)) ord[k++] = v;
}
static int isomorphic(int n, const uint16_t *a, const uint16_t *b) {
    iso_n = n; iA = a; iB = b; wl(n, a, colA); wl(n, b, colB); bfs_order(n, a); usedB = 0;
    return iso_ext(0);
}
/* |Aut| as a product of orbit sizes along a chain of point stabilisers */
static u64 aut_count(int n, const uint16_t *a) {
    iso_n = n; iA = a; iB = a; wl(n, a, colA); memcpy(colB, colA, sizeof(u64) * n); bfs_order(n, a);
    u64 total = 1;
    for (int i = 0; i < n; i++) {
        int cnt = 0, v = ord[i];
        for (int w = 0; w < n; w++) {
            usedB = 0;
            for (int j = 0; j < i; j++) { mp[ord[j]] = ord[j]; usedB |= 1u << ord[j]; }
            if (usedB >> w & 1) continue;
            if (colB[w] != colA[v]) continue;
            if (!iso_consistent(i, v, w)) continue;
            mp[v] = w; usedB |= 1u << w;
            if (iso_ext(i + 1)) cnt++;
        }
        total *= cnt;
    }
    return total;
}

typedef struct { SG *v; u64 *h; long long cnt, cap; long long *tab; long long tsize; } SLevel;
static void slevel_init(SLevel *L) {
    L->cap = 1024; L->cnt = 0; L->v = malloc(sizeof(SG) * L->cap); L->h = malloc(sizeof(u64) * L->cap);
    L->tsize = 4096; L->tab = malloc(sizeof(long long) * L->tsize);
    for (long long i = 0; i < L->tsize; i++) L->tab[i] = -1;
}
static void slevel_grow(SLevel *L) {
    if (L->cnt == L->cap) { L->cap *= 2; L->v = realloc(L->v, sizeof(SG) * L->cap); L->h = realloc(L->h, sizeof(u64) * L->cap); if (!L->v || !L->h) die("memory"); }
    if (3 * L->cnt > L->tsize) {
        free(L->tab); L->tsize *= 4; L->tab = malloc(sizeof(long long) * L->tsize); if (!L->tab) die("memory");
        for (long long i = 0; i < L->tsize; i++) L->tab[i] = -1;
        for (long long i = 0; i < L->cnt; i++) { long long p = L->h[i] & (L->tsize - 1); while (L->tab[p] >= 0) p = (p + 1) & (L->tsize - 1); L->tab[p] = i; }
    }
}
static void slevel_insert(SLevel *L, int n, const SG *g) {
    u64 c[SMAX]; u64 h = wl(n, g->a, c);
    long long p = h & (L->tsize - 1);
    while (L->tab[p] >= 0) {
        long long j = L->tab[p];
        if (L->h[j] == h && isomorphic(n, g->a, L->v[j].a)) return;
        p = (p + 1) & (L->tsize - 1);
    }
    L->v[L->cnt] = *g; L->h[L->cnt] = h; L->tab[p] = L->cnt; L->cnt++;
    slevel_grow(L);
}
static u64 factorial(int n) { u64 f = 1; for (int i = 2; i <= n; i++) f *= i; return f; }

/* kind 0: connected chordal graphs without K4 = start from K1, add a vertex joined to one vertex or to both ends of an edge
 * kind 1: 2-trees = start from K2, add a vertex joined to both ends of an edge
 * kind 2: 3-trees = start from K3, add a vertex joined to the three vertices of a triangle (here iota > rho is expected to occur) */
static void mode_gen(int kind, int nmax, int dumpn, int autmax) {
    if (nmax > SMAX) die("N too large");
    const char *tag = kind == 2 ? "THREETREE" : (kind ? "TWOTREE" : "CHORDAL");
    SLevel *lv = calloc(nmax + 2, sizeof(SLevel));
    int n0 = kind == 2 ? 3 : (kind ? 2 : 1);
    slevel_init(&lv[n0]);
    SG g0; memset(&g0, 0, sizeof g0); if (kind == 1) { g0.a[0] = 2; g0.a[1] = 1; } if (kind == 2) { g0.a[0] = 6; g0.a[1] = 5; g0.a[2] = 3; }
    slevel_insert(&lv[n0], n0, &g0);
    for (int n = n0; n <= nmax; n++) {
        SLevel *L = &lv[n];
        Stat *s = calloc(1, sizeof(Stat));
        long long n2tree_edges = 0, nmop = 0; __int128 labelled = 0, labelled_m = 0;
        for (long long i = 0; i < L->cnt; i++) {
            u64 adj[MAXN]; int m = 0;
            for (int v = 0; v < n; v++) { adj[v] = L->v[i].a[v]; m += PC(adj[v]); }
            m /= 2;
            setup(n, adj);
            int io, ga, rh; params(&io, &ga, &rh);
            stat_add(s, io, ga, rh);
            if (io > rh) { s->violA++; print_graph(kind == 2 ? "THREETREE_iota>rho" : "VIOL_A", n, adj, io, ga, rh); }
            if (io == rh) s->eqA++;
            if (m == 2 * n - 3) n2tree_edges++;
            /* outerplanar 2-tree: no edge in three triangles */
            int maxtri = 0;
            for (int u = 0; u < n; u++) for (int v = u + 1; v < n; v++) if (adj[u] >> v & 1) { int t = PC(adj[u] & adj[v]); if (t > maxtri) maxtri = t; }
            if (kind == 1 && n >= 3 && maxtri <= 2) {
                nmop++;
                if (ga > 2 * rh - 1) { if (is_sun(n, adj)) print_graph("SUN_EXCEPTION_B", n, adj, io, ga, rh); else { s->violB++; print_graph("VIOL_B", n, adj, io, ga, rh); } }
                if (io > 2 * rh - 1) { s->violC++; print_graph("VIOL_C", n, adj, io, ga, rh); }
            }
            if (ga == 2 * rh) s->twoRho++;
            if (ga > 2 * rh && kind != 2) print_graph("GAMMA_GT_2RHO", n, adj, io, ga, rh);
            if (n <= autmax) { u64 au = aut_count(n, L->v[i].a); if (factorial(n) % au) die("aut does not divide n!"); labelled += factorial(n) / au; if (m == 2 * n - 3) labelled_m += factorial(n) / au; }
            if (n <= dumpn) print_graph("G", n, adj, io, ga, rh);
        }
        printf("%s n=%d classes=%lld with_2n-3_edges=%lld outerplanar_2trees=%lld", tag, n, L->cnt, n2tree_edges, nmop);
        if (n <= autmax) printf(" labelled=%llu labelled_with_2n-3_edges=%llu", (unsigned long long)labelled, (unsigned long long)labelled_m);
        printf("\n");
        stat_print(tag, n, s);
        free(s);
        if (n == nmax) break;
        slevel_init(&lv[n + 1]);
        for (long long i = 0; i < L->cnt; i++) {
            SG ch;
            if (kind == 2) {
                for (int u = 0; u < n; u++) for (int v = u + 1; v < n; v++) if (L->v[i].a[u] >> v & 1)
                    for (int w = v + 1; w < n; w++) if ((L->v[i].a[u] >> w & 1) && (L->v[i].a[v] >> w & 1)) {
                        ch = L->v[i]; ch.a[n] = (1u << u) | (1u << v) | (1u << w); ch.a[u] |= 1u << n; ch.a[v] |= 1u << n; ch.a[w] |= 1u << n;
                        slevel_insert(&lv[n + 1], n + 1, &ch);
                    }
                continue;
            }
            if (kind == 0)
                for (int v = 0; v < n; v++) { ch = L->v[i]; ch.a[n] = 1u << v; ch.a[v] |= 1u << n; slevel_insert(&lv[n + 1], n + 1, &ch); }
            for (int u = 0; u < n; u++) for (int v = u + 1; v < n; v++) if (L->v[i].a[u] >> v & 1) {
                ch = L->v[i]; ch.a[n] = (1u << u) | (1u << v); ch.a[u] |= 1u << n; ch.a[v] |= 1u << n;
                slevel_insert(&lv[n + 1], n + 1, &ch);
            }
        }
    }
}

/* connected outerplanar graphs up to isomorphism: the connected spanning subgraphs of the MOPs, with isomorphism rejection */
static void mode_outerclasses(int nmax) {
    if (nmax > SMAX) die("N too large");
    mop_generate(nmax);
    for (int n = 3; n <= nmax; n++) {
        MopLevel *L = &mop_levels[n];
        SLevel lv; slevel_init(&lv);
        int m = 2 * n - 3;
        for (long long i = 0; i < L->cnt; i++) {
            int eu[64], ev[64], k = 0;
            for (int u = 0; u < n; u++) for (int v = u + 1; v < n; v++) if (L->v[i].a[u] >> v & 1) { eu[k] = u; ev[k] = v; k++; }
            for (u64 sub = 0; sub < (1ULL << m); sub++) {
                if (PC(sub) < n - 1) continue;
                SG g; memset(&g, 0, sizeof g); u64 adj[MAXN]; memset(adj, 0, sizeof(u64) * n);
                for (u64 t = sub; t; t &= t - 1) { int e = CTZ(t); adj[eu[e]] |= 1ULL << ev[e]; adj[ev[e]] |= 1ULL << eu[e]; }
                if (!connected(n, adj)) continue;
                for (int v = 0; v < n; v++) g.a[v] = (uint16_t)adj[v];
                slevel_insert(&lv, n, &g);
            }
        }
        long long violC = 0, c5 = 0, dbl = 0, dbl1 = 0, gt = 0;
        for (long long i = 0; i < lv.cnt; i++) {
            u64 adj[MAXN]; for (int v = 0; v < n; v++) adj[v] = lv.v[i].a[v];
            setup(n, adj);
            int io, ga, rh; params(&io, &ga, &rh);
            if (io > 2 * rh - 1) { if (is_c5(n, adj)) c5++; else { violC++; print_graph("VIOL_C", n, adj, io, ga, rh); } }
            if (ga > 2 * rh) gt++;
            if (ga == 2 * rh) { if (rh >= 2) { dbl++; if (dbl <= 12 && n <= 10) print_graph("GAMMA=2RHO>=4", n, adj, io, ga, rh); } else dbl1++; }
        }
        printf("OUTERCLASSES n=%d classes=%lld violC=%lld C5=%lld gamma>2rho=%lld gamma=2rho_with_rho>=2=%lld gamma=2rho_with_rho=1=%lld\n", n, lv.cnt, violC, c5, gt, dbl, dbl1);
        fflush(stdout);
        free(lv.v); free(lv.h); free(lv.tab);
    }
}

/* =====================  all labelled graphs of small order, classes from their definitions  ===================== */
static int pair_index[8][8];
static void code_to_adj(int n, unsigned code, u64 *adj) {
    for (int v = 0; v < n; v++) adj[v] = 0;
    for (int i = 0; i < n; i++) for (int j = i + 1; j < n; j++) if (code >> pair_index[i][j] & 1) { adj[i] |= 1ULL << j; adj[j] |= 1ULL << i; }
}
/* chordal by definition: no vertex set of size >= 4 induces a cycle */
static int is_chordal_def(int n, const u64 *adj) {
    for (u64 S = 0; S < (1ULL << n); S++) {
        if (PC(S) < 4) continue;
        int ok = 1;
        for (u64 t = S; t; t &= t - 1) if (PC(adj[CTZ(t)] & S) != 2) { ok = 0; break; }
        if (!ok) continue;
        /* 2-regular induced subgraph; a cycle if connected */
        u64 seen = S & -S, fr = seen;
        while (fr) { int v = CTZ(fr); fr &= fr - 1; u64 nw = adj[v] & S & ~seen; seen |= nw; fr |= nw; }
        if (seen == S) return 0;
    }
    return 1;
}
static int has_k4_sub(int n, const u64 *adj) {
    for (int a = 0; a < n; a++) for (int b = a + 1; b < n; b++) if (adj[a] >> b & 1) {
        u64 c = adj[a] & adj[b];
        for (u64 t = c; t; t &= t - 1) if (adj[CTZ(t)] & c) return 1;
    }
    return 0;
}
static int has_k23_sub(int n, const u64 *adj) {
    for (int a = 0; a < n; a++) for (int b = a + 1; b < n; b++)
        if (PC(adj[a] & adj[b]) >= 3) return 1;
    return 0;
}
static unsigned char *minor_tab[8][2]; /* [n][which]: 1 if the labelled graph has a K4 (0) or K2,3 (1) minor */
static unsigned contract_code(int n, const u64 *adj, int i, int j) { /* merge j into i (i<j), relabel to 0..n-2 */
    u64 b[8]; int map[8];
    for (int v = 0; v < n; v++) map[v] = v < j ? v : (v == j ? i : v - 1);
    for (int v = 0; v < n - 1; v++) b[v] = 0;
    for (int u = 0; u < n; u++) for (int v = u + 1; v < n; v++) if (adj[u] >> v & 1) {
        int x = map[u], y = map[v]; if (x == y) continue; b[x] |= 1ULL << y; b[y] |= 1ULL << x;
    }
    unsigned code = 0; int idx = 0;
    for (int x = 0; x < n - 1; x++) for (int y = x + 1; y < n - 1; y++) { if (b[x] >> y & 1) code |= 1u << idx; idx++; }
    return code;
}
static void build_minor_tabs(int nmax) {
    for (int n = 1; n <= nmax; n++) {
        int idx = 0; for (int i = 0; i < n; i++) for (int j = i + 1; j < n; j++) pair_index[i][j] = idx++;
        unsigned total = 1u << idx;
        minor_tab[n][0] = calloc(total, 1); minor_tab[n][1] = calloc(total, 1);
        for (unsigned code = 0; code < total; code++) {
            u64 adj[8]; code_to_adj(n, code, adj);
            int k4 = has_k4_sub(n, adj), k23 = has_k23_sub(n, adj);
            if (n >= 2 && !(k4 && k23))
                for (int i = 0; i < n; i++) for (int j = i + 1; j < n; j++) if (adj[i] >> j & 1) {
                    unsigned c = contract_code(n, adj, i, j); /* indices of order n-1 are laid out the same way */
                    if (minor_tab[n - 1][0][c]) k4 = 1;
                    if (minor_tab[n - 1][1][c]) k23 = 1;
                }
            minor_tab[n][0][code] = k4; minor_tab[n][1][code] = k23;
        }
    }
}
static void mode_filter(int nmax) {
    if (nmax > 7) die("filter: N <= 7");
    build_minor_tabs(nmax);
    for (int n = 1; n <= nmax; n++) {
        int idx = 0; for (int i = 0; i < n; i++) for (int j = i + 1; j < n; j++) pair_index[i][j] = idx++;
        unsigned total = 1u << idx;
        /* mark every labelled graph that is a spanning subgraph of a triangulated polygon on some cyclic order */
        unsigned char *sub_of_mop = calloc(total, 1);
        if (n >= 3) {
            mop_generate(n);
            int perm[8]; for (int i = 0; i < n; i++) perm[i] = i;
            for (;;) {
                for (long long i = 0; i < mop_levels[n].cnt; i++) {
                    unsigned full = 0;
                    for (int u = 0; u < n; u++) for (int v = u + 1; v < n; v++) if (mop_levels[n].v[i].a[u] >> v & 1) {
                        int x = perm[u], y = perm[v]; if (x > y) { int t = x; x = y; y = t; }
                        full |= 1u << pair_index[x][y];
                    }
                    for (unsigned s = full;; s = (s - 1) & full) { sub_of_mop[s] = 1; if (s == 0) break; }
                }
                /* next permutation */
                int i = n - 2; while (i >= 0 && perm[i] > perm[i + 1]) i--;
                if (i < 0) break;
                int j = n - 1; while (perm[j] < perm[i]) j--;
                int t = perm[i]; perm[i] = perm[j]; perm[j] = t;
                for (int a = i + 1, b = n - 1; a < b; a++, b--) { t = perm[a]; perm[a] = perm[b]; perm[b] = t; }
            }
        } else for (unsigned s = 0; s < total; s++) sub_of_mop[s] = 1; /* orders 1, 2: every graph is outerplanar */
        long long ck = 0, ck_conn = 0, ck_conn_2tree_edges = 0, violA = 0, eqA = 0, op = 0, op_conn = 0, violC = 0, c5 = 0, mismatch = 0;
        long long chordal_k4_bad = 0, nonchordal_k4free_bad = 0, shown1 = 0, shown2 = 0;
        SLevel tw2; slevel_init(&tw2); /* connected, no K4 minor, not outerplanar, iota >= 2 rho: up to isomorphism */
        for (unsigned code = 0; code < total; code++) {
            u64 adj[8]; code_to_adj(n, code, adj);
            int ch = is_chordal_def(n, adj), k4 = has_k4_sub(n, adj), conn = connected(n, adj);
            int outer = !minor_tab[n][0][code] && !minor_tab[n][1][code];
            if (outer != sub_of_mop[code]) mismatch++;
            setup(n, adj);
            int io = naive_iota(), rh = naive_rho();
            if (io != fast_iota() || rh != fast_rho()) die("naive and fast differ");
            if (ch && !k4) {
                ck++; if (conn) { ck_conn++; if (PC(code) == 2 * n - 3) ck_conn_2tree_edges++; }
                if (io > rh) { violA++; print_graph("VIOL_A", n, adj, io, -1, rh); }
                if (io == rh) eqA++;
            }
            if (ch && k4 && io > rh) { chordal_k4_bad++; if (shown1 < 2) { shown1++; print_graph("CHORDAL_WITH_K4_iota>rho", n, adj, io, -1, rh); } }
            if (!ch && !k4 && io > rh) { nonchordal_k4free_bad++; if (shown2 < 2) { shown2++; print_graph("NONCHORDAL_K4FREE_iota>rho", n, adj, io, -1, rh); } }
            if (conn && !minor_tab[n][0][code] && !outer && io >= 2 * rh) {
                SG g; memset(&g, 0, sizeof g); for (int v = 0; v < n; v++) g.a[v] = (uint16_t)adj[v];
                long long before = tw2.cnt; slevel_insert(&tw2, n, &g);
                if (tw2.cnt > before) print_graph("TREEWIDTH2_NOT_OUTERPLANAR_iota>=2rho", n, adj, io, -1, rh);
            }
            if (outer) { op++; if (conn) {
                op_conn++;
                if (io > 2 * rh - 1) { if (is_c5(n, adj)) c5++; else { violC++; print_graph("VIOL_C", n, adj, io, -1, rh); } }
            } }
        }
        printf("FILTER n=%d labelled_graphs=%u chordal_K4free=%lld connected=%lld connected_with_2n-3_edges=%lld violA=%lld iota=rho:%lld | "
               "outerplanar(minors)=%lld connected=%lld violC=%lld C5_exceptions(labelled)=%lld minors_vs_subgraph_of_MOP_mismatches=%lld | "
               "chordal_with_K4_iota>rho=%lld nonchordal_K4free_iota>rho=%lld | connected_noK4minor_not_outerplanar_iota>=2rho_classes=%lld\n",
               n, total, ck, ck_conn, ck_conn_2tree_edges, violA, eqA, op, op_conn, violC, c5, mismatch, chordal_k4_bad, nonchordal_k4free_bad, tw2.cnt);
        fflush(stdout);
        free(sub_of_mop);
    }
}

/* =====================  random members and a hill climb  ===================== */
static u64 rng_state;
static u64 rnd(void) { rng_state ^= rng_state >> 12; rng_state ^= rng_state << 25; rng_state ^= rng_state >> 27; return rng_state * 2685821657736338717ULL; }

/* decode a list of numbers into a graph; every list is valid.
 * kind 0: chordal without K4 (vertex or edge), 1: 2-tree, 2: MOP, 3: connected outerplanar (MOP, then edges removed while connected) */
static int g_style; /* 0 uniform; 1 prefer recent places (strips); 2 prefer old places (hubs); 3 mixed */
static int pick(u64 r, int choices) {
    int st = g_style == 3 ? (int)((r >> 40) % 3) : g_style;
    u64 x = r % 1000003;
    if (st == 1) { int w = choices < 4 ? choices : 4; return choices - 1 - (int)(x % w); }
    if (st == 2) { int w = choices < 6 ? choices : 6; return (int)(x % w); }
    return (int)(x % choices);
}
static void decode(int kind, int n, const u64 *r, u64 *adj) {
    int eu[200], ev[200], m = 0, cyc[MAXN], cl = 0;
    for (int v = 0; v < n; v++) adj[v] = 0;
    if (kind >= 2) {
        if (n < 3) die("decode");
        adj[0] = 6; adj[1] = 5; adj[2] = 3; cyc[0] = 0; cyc[1] = 1; cyc[2] = 2; cl = 3;
        for (int v = 3; v < n; v++) {
            int p = pick(r[v], cl), a = cyc[p], b = cyc[(p + 1) % cl];
            adj[v] = (1ULL << a) | (1ULL << b); adj[a] |= 1ULL << v; adj[b] |= 1ULL << v;
            for (int i = cl; i > p + 1; i--) cyc[i] = cyc[i - 1];
            cyc[p + 1] = v; cl++;
        }
        if (kind == 3) {
            /* r[n..2n-1] choose edges to try to remove */
            for (int t = 0; t < n; t++) {
                u64 x = r[n + t]; if (x % 3 == 0) continue;
                int u = (x >> 8) % n; if (!adj[u]) continue;
                int d = PC(adj[u]), pick = (x >> 20) % d, w = -1; u64 tt = adj[u];
                for (int i = 0; i <= pick; i++) { w = CTZ(tt); tt &= tt - 1; }
                adj[u] &= ~(1ULL << w); adj[w] &= ~(1ULL << u);
                if (!connected(n, adj)) { adj[u] |= 1ULL << w; adj[w] |= 1ULL << u; }
            }
        }
        return;
    }
    if (kind == 1) { if (n < 2) die("decode"); adj[0] = 2; adj[1] = 1; eu[0] = 0; ev[0] = 1; m = 1; }
    for (int v = (kind == 1 ? 2 : 1); v < n; v++) {
        int choices = (kind == 0 ? v : 0) + m, c = pick(r[v], choices);
        if (kind == 0 && c < v) { adj[v] = 1ULL << c; adj[c] |= 1ULL << v; eu[m] = c; ev[m] = v; m++; }
        else {
            int e = c - (kind == 0 ? v : 0), a = eu[e], b = ev[e];
            adj[v] = (1ULL << a) | (1ULL << b); adj[a] |= 1ULL << v; adj[b] |= 1ULL << v;
            eu[m] = a; ev[m] = v; m++; eu[m] = b; ev[m] = v; m++;
        }
        if (m > 190) die("too many edges");
    }
}
static int objective(int kind, const u64 *adj, int n, int *io, int *ga, int *rh) {
    setup(n, adj);
    *rh = fast_rho(); *io = fast_iota(); *ga = -1;
    if (kind == 0 || kind == 1) return *io - *rh;            /* A fails iff > 0 */
    if (kind == 2) { *ga = fast_gamma(); return *ga - 2 * *rh + 1; } /* B fails iff > 0 (the sun aside) */
    return *io - 2 * *rh + 1;                                 /* C fails iff > 0 (C5 aside) */
}
static void mode_random(u64 seed, long long count, int nmin, int nmax, int climb_steps) {
    rng_state = seed * 0x9e3779b97f4a7c15ULL + 88172645463325252ULL;
    for (int i = 0; i < 20; i++) rnd();
    static const char *names[4] = {"chordal_K4free", "2-tree", "MOP", "connected_outerplanar"};
    for (int kind = 0; kind < 4; kind++) {
        long long tested = 0, viol = 0, tight = 0, exc = 0; int best = -1000;
        for (long long it = 0; it < count; it++) {
            int n = nmin + rnd() % (nmax - nmin + 1);
            u64 r[2 * MAXN], adj[MAXN];
            int style = rnd() % 4, span = kind == 3 ? 2 * n : n;
            g_style = style;
            for (int v = 0; v < 2 * n; v++) r[v] = rnd();
            int io, ga, rh, obj;
            decode(kind, n, r, adj);
            obj = objective(kind, adj, n, &io, &ga, &rh);
            /* hill climb: change one choice, keep it when the objective does not drop */
            for (int st = 0; st < climb_steps; st++) {
                u64 r2[2 * MAXN], adj2[MAXN]; memcpy(r2, r, sizeof(u64) * 2 * n);
                int pos = rnd() % span; r2[pos] = rnd();
                if (rnd() % 2) { int pos2 = rnd() % span; r2[pos2] = rnd(); }
                int io2, ga2, rh2, obj2;
                decode(kind, n, r2, adj2);
                obj2 = objective(kind, adj2, n, &io2, &ga2, &rh2);
                tested++;
                int bad2 = obj2 > 0 && !(kind == 2 && is_sun(n, adj2)) && !(kind == 3 && is_c5(n, adj2));
                if (bad2) { viol++; print_graph(kind == 2 ? "VIOL_B" : (kind == 3 ? "VIOL_C" : "VIOL_A"), n, adj2, io2, ga2, rh2); }
                if (obj2 >= obj) { memcpy(r, r2, sizeof(u64) * 2 * n); memcpy(adj, adj2, sizeof(u64) * n); obj = obj2; io = io2; ga = ga2; rh = rh2; }
            }
            tested++;
            int bad = obj > 0 && !(kind == 2 && is_sun(n, adj)) && !(kind == 3 && is_c5(n, adj));
            if (obj > 0 && !bad) exc++;
            if (bad) { viol++; print_graph(kind == 2 ? "VIOL_B" : (kind == 3 ? "VIOL_C" : "VIOL_A"), n, adj, io, ga, rh); }
            if (obj == 0) tight++;
            if (obj > best) best = obj;
            if (it < 2) print_graph("SAMPLE", n, adj, io, ga, rh);
        }
        printf("RANDOM %s seed=%llu starts=%lld climb_steps=%d n=%d..%d graphs_tested=%lld violations=%lld final_tight=%lld exceptions=%lld best_objective=%d (violation iff > 0)\n",
               names[kind], (unsigned long long)seed, count, climb_steps, nmin, nmax, tested, viol, tight, exc, best);
        fflush(stdout);
    }
}

/* random connected graphs in which every block is an edge or a cycle (so outerplanar); near the extremal graphs of Theorem C */
static void mode_cactus(u64 seed, long long count, int nmax) {
    rng_state = seed * 0x9e3779b97f4a7c15ULL + 1234567;
    for (int i = 0; i < 20; i++) rnd();
    static const int sizes[10] = {2, 2, 3, 4, 5, 5, 5, 5, 6, 7};
    long long viol = 0, tight = 0, c5 = 0; int best = -1000;
    for (long long it = 0; it < count; it++) {
        u64 adj[MAXN]; memset(adj, 0, sizeof adj);
        int target = 5 + rnd() % (nmax - 4), n = 1, style = rnd() % 3;
        for (;;) {
            int s = sizes[rnd() % 10];
            if (style == 2 && rnd() % 3) s = (rnd() % 2) ? 5 : 2;
            if (n + s - 1 > target) break;
            int v = style == 1 ? (int)(rnd() % (n < 3 ? n : 3)) : (int)(rnd() % n); /* style 1: a few hubs */
            int prev = v;
            for (int j = 0; j < s - 1; j++) { adj[prev] |= 1ULL << n; adj[n] |= 1ULL << prev; prev = n; n++; }
            if (s > 2) { adj[prev] |= 1ULL << v; adj[v] |= 1ULL << prev; }
        }
        setup(n, adj);
        int rh = fast_rho(), io = fast_iota(), obj = io - 2 * rh + 1;
        if (obj > 0) { if (is_c5(n, adj)) c5++; else { viol++; print_graph("VIOL_C", n, adj, io, -1, rh); } }
        if (obj == 0) tight++;
        if (obj > best && !is_c5(n, adj)) best = obj;
    }
    printf("CACTUS seed=%llu graphs=%lld order<=%d violC=%lld C5=%lld iota=2rho-1:%lld best_slack=%d (violation iff > 0)\n",
           (unsigned long long)seed, count, nmax, viol, c5, tight, best);
}

/* read graphs "n u-v u-v ..." from stdin, one per line, print "P n iota gamma rho" with the naive functions when n <= NAIVE_MAX */
static void mode_stdin(void) {
    char line[65536];
    while (fgets(line, sizeof line, stdin)) {
        u64 adj[MAXN]; int n, off = 0, used;
        if (sscanf(line, "%d%n", &n, &used) != 1) continue;
        off = used; memset(adj, 0, sizeof adj);
        int u, v;
        while (sscanf(line + off, " %d-%d%n", &u, &v, &used) == 2) { off += used; adj[u] |= 1ULL << v; adj[v] |= 1ULL << u; }
        setup(n, adj);
        int io, ga, rh; params(&io, &ga, &rh);
        printf("P %d %d %d %d\n", n, io, ga, rh);
    }
}

int main(int argc, char **argv) {
    if (argc < 2) die("mode missing");
    if (!strcmp(argv[1], "mop")) mode_mop(atoi(argv[2]), argc > 3 ? atoi(argv[3]) : 0);
    else if (!strcmp(argv[1], "chordal")) mode_gen(0, atoi(argv[2]), argc > 3 ? atoi(argv[3]) : 0, argc > 4 ? atoi(argv[4]) : (atoi(argv[2]) < 9 ? atoi(argv[2]) : 9));
    else if (!strcmp(argv[1], "twotree")) mode_gen(1, atoi(argv[2]), argc > 3 ? atoi(argv[3]) : 0, argc > 4 ? atoi(argv[4]) : (atoi(argv[2]) < 10 ? atoi(argv[2]) : 10));
    else if (!strcmp(argv[1], "threetree")) mode_gen(2, atoi(argv[2]), 0, 0);
    else if (!strcmp(argv[1], "outerclasses")) mode_outerclasses(atoi(argv[2]));
    else if (!strcmp(argv[1], "outer")) mode_outer(atoi(argv[2]), atoi(argv[3]), argc > 4 ? atoi(argv[4]) : 0, argc > 5 ? atoi(argv[5]) : 1);
    else if (!strcmp(argv[1], "filter")) mode_filter(atoi(argv[2]));
    else if (!strcmp(argv[1], "random")) mode_random(strtoull(argv[2], 0, 10), atoll(argv[3]), atoi(argv[4]), atoi(argv[5]), argc > 6 ? atoi(argv[6]) : 20);
    else if (!strcmp(argv[1], "cactus")) mode_cactus(strtoull(argv[2], 0, 10), atoll(argv[3]), atoi(argv[4]));
    else if (!strcmp(argv[1], "stdin")) mode_stdin();
    else die("unknown mode");
    return 0;
}
