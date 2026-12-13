/* Randomized sampler for girth >= 6 graphs with a semiregular cyclic automorphism.

   Search code only (search.py compiles and drives it); nothing here is trusted by verify.py.

   Vertices are (i, x) with orbit i in [0, r) and x in Z_s, numbered i*s + x, n = r*s <= 128.
   The automorphism is (i, x) -> (i, x + 1). An edge orbit is either
     (i, j, a) with i < j:            edges (i, x) -- (j, x + a) for all x, or
     (i, i, a) with 1 <= a <= s/2:   edges (i, x) -- (i, x + a) for all x
   (for a = s/2 with s even that orbit has s/2 edges, a perfect matching inside orbit i).
   One sample: shuffle all edge orbits, add each in turn if every vertex stays at degree <= cap
   and the girth stays >= 6, giving a maximal set. By the symmetry, adding an orbit creates a
   cycle of length <= 5 exactly when one passes through its representative edge u--v, i.e.
   when dist(u, v) <= 4 in the graph with the orbit added and u--v removed.
   Then take the 3-core (a 4-chromatic graph has a 4-critical subgraph of minimum degree >= 3)
   and try to 3-colour it by DSATUR backtracking, restarted with random tie-breaks and
   doubling node limits up to a total node budget. Graphs not coloured within
   the limit, or proved uncolourable, are printed as "HARD n m u1 v1 u2 v2 ..." for SAT.

   usage: sampler s r cap samples seed nodelimit [mincap [walksteps walkmin [mode [f fcap]]]]
     cap for each sample is drawn uniformly from [mincap, cap] (mincap defaults to cap).
     With walksteps > 0 each sample starts a walk on maximal sets: drop one or two present
     orbits, refill greedily in a fresh random order, keep the move unless the edge count
     drops; every new state with at least walkmin edges is tested. This drifts toward the
     densest maximal sets, which plain greedy sampling rarely reaches. With a tenth argument
     "hard" the walk instead keeps a move when the DSATUR effort (nodes over its restarts)
     is at least 80% of the current state's, testing every state. With "perclass" instead, each
     orbit class i gets its own cap drawn from [mincap, cap] (G64 has classes of degree 4 and 5).
     mode "none" is the plain sampler. With f > 0 the action also has f fixed points
     (n = r*s + f), numbered r*s .. r*s+f-1, with degree cap fcap; their edge orbits are
     "fixed point p joined to all of orbit j" (s edges) and "p joined to fixed point q"
     (one edge). The representative-edge girth test still applies: the automorphism fixes p.
   Prints a summary line "STAT ..." at the end. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

typedef unsigned __int128 u64;
#define ONE ((u64)1)
static inline int ctz(u64 x) { uint64_t lo = (uint64_t)x; return lo ? __builtin_ctzll(lo) : 64 + __builtin_ctzll((uint64_t)(x >> 64)); }
static inline int pc(u64 x) { return __builtin_popcountll((uint64_t)x) + __builtin_popcountll((uint64_t)(x >> 64)); }
static int S, R, N, F = 0, FCAP = 0; /* F fixed points R*S .. R*S+F-1, degree cap FCAP */
static u64 adj[128];
static int deg[128];

static uint64_t rng_state;
static inline uint64_t rnd(void) { /* splitmix64 */
    uint64_t z = (rng_state += 0x9E3779B97F4A7C15ULL);
    z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL;
    z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL;
    return z ^ (z >> 31);
}

typedef struct { int i, j, a; } orb_t;
static orb_t orbs[128 * 128];
static int norbs;

static inline int V(int i, int x) { return i * S + ((x % S) + S) % S; }

/* is v within distance 4 of u in the current graph minus edge u--v ? */
static int close4(int u, int v) {
    u64 vb = ONE << v;
    u64 ball = (ONE << u), front = adj[u] & ~vb;
    ball |= front;
    for (int d = 2; d <= 4; d++) {
        u64 nf = 0, f = front;
        while (f) { int w = ctz(f); f &= f - 1; nf |= adj[w]; }
        nf &= ~ball;
        if (nf & vb) return 1;
        ball |= nf; front = nf;
        if (!front) break;
    }
    return 0;
}

static inline void edge(int u, int v, int on) {
    if (on) { adj[u] |= ONE << v; adj[v] |= ONE << u; deg[u]++; deg[v]++; }
    else { adj[u] &= ~(ONE << v); adj[v] &= ~(ONE << u); deg[u]--; deg[v]--; }
}

static void set_orbit(const orb_t *o, int on) {
    if (o->i >= R) { /* fixed point o->i - R joined to all of orbit o->j, or to fixed point o->j - R */
        int p = R * S + (o->i - R);
        if (o->j >= R) { edge(p, R * S + (o->j - R), on); return; }
        for (int x = 0; x < S; x++) edge(p, V(o->j, x), on);
        return;
    }
    for (int x = 0; x < S; x++) {
        int u = V(o->i, x), v = V(o->j, x + o->a);
        if (o->i == o->j && 2 * o->a == S && x >= S / 2) break; /* matching: S/2 edges */
        edge(u, v, on);
    }
}

static int classcap[128], perclass;
static int try_orbit(const orb_t *o, int cap) {
    int u, v, inc_u = 1, inc_v = 1, cu, cv;
    if (o->i >= R) {
        u = R * S + (o->i - R);
        if (o->j >= R) { v = R * S + (o->j - R); cv = FCAP; }
        else { v = V(o->j, 0); inc_u = S; cv = perclass ? classcap[o->j] : cap; }
        cu = FCAP;
    } else {
        u = V(o->i, 0); v = V(o->j, o->a);
        cu = perclass ? classcap[o->i] : cap; cv = perclass ? classcap[o->j] : cap;
        if (o->i == o->j) { inc_u = (2 * o->a == S) ? 1 : 2; inc_v = 0; }
    }
    if (adj[u] >> v & 1) return 0;
    if (deg[u] + inc_u > cu) return 0;
    if (inc_v && deg[v] + inc_v > cv) return 0;
    set_orbit(o, 1);
    adj[u] &= ~(ONE << v); adj[v] &= ~(ONE << u);
    int bad = close4(u, v);
    adj[u] |= ONE << v; adj[v] |= ONE << u;
    if (bad) { set_orbit(o, 0); return 0; }
    return 1;
}

/* ---------- 3-colouring by DSATUR backtracking ---------- */
static u64 alive;            /* vertices of the 3-core */
static long nodes, nodelimit;
static int col[128];
static unsigned char dom[128];
static unsigned char tiebreak[128];

static int dsat(int ncol, int maxused) {
    if (++nodes > nodelimit) return -1;
    int best = -1, bd = 9, bdeg = -1;
    u64 un = alive;
    while (un) {
        int v = ctz(un); un &= un - 1;
        if (col[v] >= 0) continue;
        int d = __builtin_popcount(dom[v]);
        int dg = deg[v] * 64 + (int)(tiebreak[v]);
        if (d < bd || (d == bd && dg > bdeg)) { bd = d; best = v; bdeg = dg; }
    }
    if (best < 0) return 1;
    int v = best;
    unsigned char saved[128];
    u64 nb = adj[v] & alive;
    for (int c = 0; c < 3; c++) {
        if (!(dom[v] >> c & 1)) continue;
        if (c > maxused + 1) break;
        memcpy(saved, dom, sizeof dom);
        col[v] = c;
        int ok = 1;
        u64 f = nb;
        while (f) {
            int w = ctz(f); f &= f - 1;
            if (col[w] >= 0) continue;
            dom[w] &= ~(1 << c);
            if (!dom[w]) { ok = 0; break; }
        }
        if (ok) {
            int r = dsat(ncol + 1, c > maxused ? c : maxused);
            if (r != 0) { if (r < 0) { col[v] = -1; memcpy(dom, saved, sizeof dom); } return r; }
        }
        col[v] = -1;
        memcpy(dom, saved, sizeof dom);
    }
    return 0;
}

static int present[128 * 128], spresent[128 * 128];
static u64 sadj[128];
static int sdeg[128];

static int nedges(void) { int e = 0; for (int v = 0; v < N; v++) e += deg[v]; return e / 2; }

static long test_graph(int e, long *tested, long *belowcut, long *coloured, long *hard, long *uncol,
                       long *totnodes, long *maxnodes) {
    (*tested)++;
    /* 3-core */
    alive = (N == 128) ? ~(u64)0 : ((ONE << N) - 1);
    int changed = 1;
    while (changed) {
        changed = 0;
        u64 a = alive;
        while (a) {
            int v = ctz(a); a &= a - 1;
            if (pc(adj[v] & alive) < 3) { alive &= ~(ONE << v); changed = 1; }
        }
    }
    int e2 = 0;
    for (int v = 0; v < N; v++) if (alive >> v & 1) e2 += pc(adj[v] & alive);
    e2 /= 2;
    int na = pc(alive);
    /* Liu-Postle: a 4-critical graph of girth >= 5 on k vertices has >= (5k+2)/3 edges */
    if (na < 4 || 3 * e2 < 5 * na + 2) { (*belowcut)++; return 0; }
    /* restarts with random tie-breaking and doubling node limits, up to nodelimit in total */
    int r = -1; long used = 0;
    for (long lim = 256; used < nodelimit && r < 0; lim *= 2) {
        for (int v = 0; v < N; v++) { col[v] = -1; dom[v] = 7; tiebreak[v] = (unsigned char)(rnd() & 63); }
        if (lim > nodelimit - used) lim = nodelimit - used;
        nodes = 0; long save = nodelimit; nodelimit = lim;
        r = dsat(0, -1);
        nodelimit = save; used += nodes;
    }
    *totnodes += used; if (used > *maxnodes) *maxnodes = used;
    if (r == 1) { (*coloured)++; return used; }
    if (r == 0) (*uncol)++; else (*hard)++;
    printf("HARD %s %d %d", r == 0 ? "UNCOL" : "LIMIT", N, e);
    for (int u = 0; u < N; u++) { u64 f = adj[u] & ~((ONE << u << 1) - 1); while (f) { int w = ctz(f); f &= f - 1; printf(" %d %d", u, w); } }
    printf("\n"); fflush(stdout);
    return used;
}

int main(int argc, char **argv) {
    if (argc < 7) { fprintf(stderr, "usage: sampler s r cap samples seed nodelimit [mincap [walksteps walkmin [mode [f fcap]]]]\n"); return 2; }
    S = atoi(argv[1]); R = atoi(argv[2]); int cap = atoi(argv[3]);
    long samples = atol(argv[4]); rng_state = strtoull(argv[5], 0, 10) * 0x2545F4914F6CDD1DULL + 1;
    nodelimit = atol(argv[6]);
    int mincap = argc > 7 ? atoi(argv[7]) : cap;
    if (argc > 12) { F = atoi(argv[11]); FCAP = atoi(argv[12]); }
    N = R * S + F;
    if (N > 128) { fprintf(stderr, "n > 128\n"); return 2; }
    norbs = 0;
    for (int i = 0; i < R; i++) {
        for (int a = 1; 2 * a <= S; a++) {
            /* a loop orbit (i,i,a) lies on cycles of length S/gcd(S,a); skip if < 6 */
            int g = S, b = a; while (b) { int t = g % b; g = b; b = t; }
            if (2 * a != S && S / g < 6) continue;
            orbs[norbs++] = (orb_t){i, i, a};
        }
        for (int j = i + 1; j < R; j++)
            for (int a = 0; a < S; a++) orbs[norbs++] = (orb_t){i, j, a};
    }
    for (int p = 0; p < F; p++) {
        for (int j = 0; j < R; j++) orbs[norbs++] = (orb_t){R + p, j, 0};
        for (int q = p + 1; q < F; q++) orbs[norbs++] = (orb_t){R + p, R + q, 0};
    }
    long hist_e[700] = {0}, hard = 0, uncol = 0, belowcut = 0, coloured = 0;
    long totnodes = 0, maxnodes = 0, tested = 0;
    int walksteps = argc > 8 ? atoi(argv[8]) : 0, walkmin = argc > 9 ? atoi(argv[9]) : 0;
    int hardwalk = argc > 10 && strcmp(argv[10], "hard") == 0;
    perclass = argc > 10 && strcmp(argv[10], "perclass") == 0;
    static int perm[128 * 128];
    for (int k = 0; k < norbs; k++) perm[k] = k;
    for (long t = 0; t < samples; t++) {
        memset(adj, 0, sizeof adj); memset(deg, 0, sizeof deg);
        int c = mincap + (int)(rnd() % (uint64_t)(cap - mincap + 1));
        if (perclass) for (int i = 0; i < R; i++) classcap[i] = mincap + (int)(rnd() % (uint64_t)(cap - mincap + 1));
        for (int k = norbs - 1; k > 0; k--) { int l = (int)(rnd() % (uint64_t)(k + 1)); int tmp = perm[k]; perm[k] = perm[l]; perm[l] = tmp; }
        for (int k = 0; k < norbs; k++) present[perm[k]] = try_orbit(&orbs[perm[k]], c);
        int e = nedges();
        if (e < 700) hist_e[e]++;
        long h = 0;
        if (hardwalk) h = test_graph(e, &tested, &belowcut, &coloured, &hard, &uncol, &totnodes, &maxnodes);
        if (walksteps == 0) {
            test_graph(e, &tested, &belowcut, &coloured, &hard, &uncol, &totnodes, &maxnodes);
            continue;
        }
        /* walk on maximal sets: drop 1 or 2 present orbits, refill in random order, keep the
           move unless the edge count drops; test each new state with >= walkmin edges */
        for (int st = 0; st < walksteps; st++) {
            memcpy(sadj, adj, sizeof adj); memcpy(sdeg, deg, sizeof deg); memcpy(spresent, present, norbs * sizeof(int));
            int drop = 1 + (int)(rnd() & 1);
            for (int d = 0; d < drop; d++) {
                int cnt = 0; for (int k = 0; k < norbs; k++) cnt += present[k];
                if (!cnt) break;
                int pick = (int)(rnd() % (uint64_t)cnt);
                for (int k = 0; k < norbs; k++) if (present[k] && pick-- == 0) { set_orbit(&orbs[k], 0); present[k] = 0; break; }
            }
            for (int k = norbs - 1; k > 0; k--) { int l = (int)(rnd() % (uint64_t)(k + 1)); int tmp = perm[k]; perm[k] = perm[l]; perm[l] = tmp; }
            for (int k = 0; k < norbs; k++) if (!present[perm[k]]) present[perm[k]] = try_orbit(&orbs[perm[k]], c);
            int e2 = nedges();
            if (hardwalk && memcmp(present, spresent, norbs * sizeof(int)) != 0) {
                /* hardness walk: keep the move if the colouring effort did not fall much */
                long h2 = test_graph(e2, &tested, &belowcut, &coloured, &hard, &uncol, &totnodes, &maxnodes);
                if (10 * h2 >= 8 * h) { h = h2; e = e2; if (e < 700) hist_e[e]++; continue; }
                memcpy(adj, sadj, sizeof adj); memcpy(deg, sdeg, sizeof deg); memcpy(present, spresent, norbs * sizeof(int));
                continue;
            }
            if (e2 < e || memcmp(present, spresent, norbs * sizeof(int)) == 0) {
                memcpy(adj, sadj, sizeof adj); memcpy(deg, sdeg, sizeof deg); memcpy(present, spresent, norbs * sizeof(int));
                continue;
            }
            e = e2;
            if (e < 700) hist_e[e]++;
            if (e >= walkmin) test_graph(e, &tested, &belowcut, &coloured, &hard, &uncol, &totnodes, &maxnodes);
        }
    }
    printf("STAT f=%d fcap=%d s=%d r=%d n=%d cap=%d..%d samples=%ld walksteps=%d walkmin=%d tested=%ld orbits=%d coloured=%ld below_cut=%ld hard_limit=%ld uncolourable=%ld avg_nodes=%.1f max_nodes=%ld edges:",
           F, FCAP, S, R, N, mincap, cap, samples, walksteps, walkmin, tested, norbs, coloured, belowcut, hard, uncol,
           (double)totnodes / (tested - belowcut > 0 ? tested - belowcut : 1), maxnodes);
    for (int e = 0; e < 700; e++) if (hist_e[e]) printf(" %d:%ld", e, hist_e[e]);
    printf("\n");
    return 0;
}
