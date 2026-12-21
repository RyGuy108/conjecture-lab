/* ucycle_dfs2.c: like ucycle_dfs.c, for n up to 31 (k-subsets indexed by colex rank instead of
 * by bitmask).  Randomized DFS for universal cycles of k-subsets of [n] invariant under a
 * permutation g acting freely on k-subsets: cycle = B g(B) ... g^{t-1}(B), t = ord(g),
 * |B| = C(n,k)/t; the |B| windows starting in B must hit each <g>-orbit once.
 * Usage: ucycle_dfs2 n k seed node_limit max_restarts g0 g1 ... g_{n-1}
 * Prints B on stdout (symbols 0-9 then a, b, c, ...).  Pruning: letter counts (as in
 * ucycle_dfs.c) and, with env WARN=1, Warnsdorff ordering (fewest onward moves first; moves
 * with none are dropped, except at the last position); WARN=2 only drops those moves.  Search heuristic only: every output is re-checked by verify.py. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

static int n, k, t, m, warn;
static int g[32];
static long long binom[33][33];
static int *orbit_of;   /* indexed by colex rank */
static int norb;
static int s[1 << 16];
static unsigned char *used;
static int cls[32], ncls, ccount[32], cneed[32];
static long long nodes, node_limit;
static uint64_t rng_state;

static uint64_t rnd(void) {
    rng_state ^= rng_state << 13; rng_state ^= rng_state >> 7; rng_state ^= rng_state << 17;
    return rng_state;
}
static int popc(uint32_t x) { return __builtin_popcount(x); }
static uint32_t gmask(uint32_t x) { uint32_t y = 0; for (int i = 0; i < n; i++) if (x >> i & 1) y |= 1u << g[i]; return y; }
static long long rank_of(uint32_t x) { /* colex rank of a k-set */
    long long r = 0; int j = 1;
    for (int i = 0; i < n; i++) if (x >> i & 1) { r += binom[i][j]; j++; }
    return r;
}
static int sym(int q) { return q < m ? s[q] : g[s[q - m]]; }

static int dfs(int p) {
    if (++nodes > node_limit) return -1;
    if (p == m) {
        int marked[32], nm = 0, ok = 1;
        for (int q = m - k + 1; q < m; q++) {
            if (q < 0) continue;
            uint32_t mk = 0; for (int j = 0; j < k; j++) mk |= 1u << sym(q + j);
            if (popc(mk) != k) { ok = 0; break; }
            int o = orbit_of[rank_of(mk)];
            if (used[o]) { ok = 0; break; }
            used[o] = 1; marked[nm++] = o;
        }
        for (int i = 0; i < nm; i++) used[marked[i]] = 0;
        return ok; /* windows are m in number and distinct, so all orbits are hit */
    }
    { int deficit = 0; for (int j = 0; j < ncls; j++) if (ccount[j] < cneed[j]) deficit += cneed[j] - ccount[j];
      if (deficit > m - p) return 0; }
    int cand[32], nc = 0;
    for (int a = 0; a < n; a++) {
        int bad = 0;
        for (int j = 1; j < k && p - j >= 0; j++) if (s[p - j] == a) { bad = 1; break; }
        if (!bad) cand[nc++] = a;
    }
    for (int i = nc - 1; i > 0; i--) { int j = rnd() % (i + 1); int tmp = cand[i]; cand[i] = cand[j]; cand[j] = tmp; }
    if (warn && p >= k - 1 && p + 1 < m) {
        /* Warnsdorff order: fewest onward moves first; drop candidates with none */
        int deg[32], keep = 0;
        for (int ci = 0; ci < nc; ci++) {
            int a = cand[ci];
            uint32_t mk = 0; for (int j = 0; j < k - 1; j++) mk |= 1u << s[p - j - 1]; mk |= 1u << a;
            int o = orbit_of[rank_of(mk)];
            if (used[o]) continue;
            used[o] = 1;
            uint32_t tail = 0; for (int j = 0; j < k - 2; j++) tail |= 1u << s[p - j - 1]; tail |= 1u << a;
            int d = 0;
            for (int b = 0; b < n; b++) if (!(tail >> b & 1)) { if (!used[orbit_of[rank_of(tail | 1u << b)]]) d++; }
            used[o] = 0;
            if (d == 0) continue;
            cand[keep] = a; deg[keep] = d; keep++;
        }
        nc = keep;
        if (warn == 1) for (int i = 1; i < nc; i++) { int a = cand[i], d = deg[i], j = i - 1;
            while (j >= 0 && deg[j] > d) { cand[j + 1] = cand[j]; deg[j + 1] = deg[j]; j--; }
            cand[j + 1] = a; deg[j + 1] = d; }
    }
    for (int ci = 0; ci < nc; ci++) {
        int a = cand[ci];
        s[p] = a;
        int o = -1;
        if (p >= k - 1) {
            uint32_t mk = 0; for (int j = 0; j < k; j++) mk |= 1u << s[p - j];
            o = orbit_of[rank_of(mk)];
            if (used[o]) continue;
            used[o] = 1;
        }
        ccount[cls[a]]++;
        int r = dfs(p + 1);
        if (r != 0) return r;
        ccount[cls[a]]--;
        if (o >= 0) used[o] = 0;
    }
    return 0;
}

int main(int argc, char **argv) {
    if (argc < 6) { fprintf(stderr, "usage\n"); return 2; }
    n = atoi(argv[1]); k = atoi(argv[2]);
    if (n > 31 || k < 1 || k > n) { fprintf(stderr, "n <= 31\n"); return 2; }
    rng_state = strtoull(argv[3], 0, 10) * 2654435761ULL + 88172645463325252ULL;
    node_limit = atoll(argv[4]);
    long long restarts = atoll(argv[5]);
    if (argc != 6 + n) { fprintf(stderr, "need n entries of g\n"); return 2; }
    for (int i = 0; i < n; i++) g[i] = atoi(argv[6 + i]);
    for (int i = 0; i <= 32; i++) for (int j = 0; j <= 32; j++)
        binom[i][j] = j == 0 ? 1 : (i == 0 ? 0 : binom[i - 1][j - 1] + binom[i - 1][j]);
    long long total = binom[n][k];
    orbit_of = malloc(sizeof(int) * total);
    for (long long i = 0; i < total; i++) orbit_of[i] = -1;
    int id[32]; for (int i = 0; i < n; i++) id[i] = i;
    t = 0; { int cur[32]; memcpy(cur, id, sizeof cur);
        do { int nx[32]; for (int i = 0; i < n; i++) nx[i] = g[cur[i]]; memcpy(cur, nx, sizeof cur); t++; }
        while (memcmp(cur, id, n * sizeof(int)) != 0); }
    /* enumerate k-sets by Gosper's hack */
    norb = 0;
    for (uint32_t x = (1u << k) - 1; x < (1u << n) || (n == 31 && x); ) {
        long long r = rank_of(x);
        if (orbit_of[r] < 0) {
            uint32_t y = x; int sz = 0;
            do { orbit_of[rank_of(y)] = norb; y = gmask(y); sz++; } while (y != x);
            if (sz != t) { fprintf(stderr, "g does not act freely (orbit size %d, t=%d)\n", sz, t); return 2; }
            norb++;
        }
        uint32_t c = x & -x, rr = x + c;
        if (rr == 0 || rr >= (1u << n)) break;
        x = (((rr ^ x) >> 2) / c) | rr;
    }
    m = norb;
    { char *e = getenv("WARN"); warn = e ? atoi(e) : 0; }
    used = calloc(norb, 1);
    { int seen[32] = {0}; ncls = 0;
      long long occ = (binom[n - 1][k - 1] + k - 1) / k;
      for (int i = 0; i < n; i++) if (!seen[i]) { int z = 0, y = i; do { seen[y] = 1; cls[y] = ncls; y = g[y]; z++; } while (y != i);
          int per = t / z; cneed[ncls] = (int)((occ + per - 1) / per); ncls++; } }
    fprintf(stderr, "n=%d k=%d t=%d m=%d orbits=%d\n", n, k, t, m, norb);
    for (long long r = 0; r < restarts; r++) {
        memset(used, 0, norb); nodes = 0; memset(ccount, 0, sizeof ccount);
        int res = dfs(0);
        if (res == 1) {
            fprintf(stderr, "found after %lld restarts\n", r);
            for (int i = 0; i < m; i++) putchar(s[i] < 10 ? '0' + s[i] : 'a' + s[i] - 10);
            putchar('\n');
            return 0;
        }
    }
    fprintf(stderr, "not found\n");
    return 1;
}
