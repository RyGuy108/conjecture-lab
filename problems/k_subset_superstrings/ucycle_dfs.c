/* Randomized DFS for universal cycles of k-subsets of [n] that are invariant under a
 * permutation g acting freely on k-subsets: cycle = B g(B) g^2(B) ... g^{t-1}(B), t = ord(g),
 * |B| = C(n,k)/t.  The m = |B| windows starting in B must hit each <g>-orbit of k-subsets once.
 * With env WASTE=w > 0 the block gets w extra windows that may repeat a symbol or an orbit
 * (a g-invariant cyclic covering sequence of length t*(#orbits + w), not a universal cycle).
 * Usage: ucycle_dfs n k seed node_limit max_restarts g0 g1 ... g_{n-1}
 * Prints the block B (symbols as decimal digits / letters a.. for >= 10) on success.
 * Search heuristic only: every output is re-checked by verify.py. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

static int n, k, t, m, waste_max, waste;
static int g[16];
static int orbit_of[1 << 13];
static int norb;
static int s[4096];
static unsigned char used[1 << 13];
/* letter-count pruning: letter class (cycle of g) j must occur >= cneed[j] times in B, since each
   letter needs >= ceil(C(n-1,k-1)/k) occurrences in the cyclic sequence (one occurrence lies in
   at most k cyclic windows) and a letter in a g-cycle of size z occurs (t/z) times per B-occurrence */
static int cls[16], ncls, ccount[16], cneed[16];
static long long nodes, node_limit;
static uint64_t rng_state;

static uint64_t rnd(void) {
    rng_state ^= rng_state << 13; rng_state ^= rng_state >> 7; rng_state ^= rng_state << 17;
    return rng_state;
}
static int popc(int x) { return __builtin_popcount(x); }
static int gmask(int x) { int y = 0; for (int i = 0; i < n; i++) if (x >> i & 1) y |= 1 << g[i]; return y; }

/* window starting at p, positions p..p+k-1, symbols s[] with wrap via g for indices >= m */
static int sym(int q) { return q < m ? s[q] : g[s[q - m]]; }

static int window_mask(int p) {
    int mk = 0;
    for (int j = 0; j < k; j++) mk |= 1 << sym(p + j);
    return mk;
}

static int dfs(int p) { /* place s[p] */
    if (++nodes > node_limit) return -1;
    if (p == m) {
        /* check the k-1 wrap windows p = m-k+1 .. m-1 */
        int marked[16]; int nm = 0, ok = 1;
        for (int q = m - k + 1; q < m && ok; q++) {
            if (q < 0) continue;
            int mk = window_mask(q);
            if (popc(mk) != k || used[orbit_of[mk]]) { if (waste < waste_max) { waste++; marked[nm++] = -1; continue; } ok = 0; break; }
            int o = orbit_of[mk];
            used[o] = 1; marked[nm++] = o;
        }
        int unc = 0; for (int o = 0; o < norb; o++) if (!used[o]) unc++;
        if (unc) ok = 0;
        for (int i = 0; i < nm; i++) { if (marked[i] >= 0) used[marked[i]] = 0; else waste--; }
        return ok;
    }
    { int deficit = 0; for (int j = 0; j < ncls; j++) if (ccount[j] < cneed[j]) deficit += cneed[j] - ccount[j];
      if (deficit > m - p) return 0; }
    int cand[16], nc = 0;
    for (int a = 0; a < n; a++) cand[nc++] = a;
    for (int i = nc - 1; i > 0; i--) { int j = rnd() % (i + 1); int tmp = cand[i]; cand[i] = cand[j]; cand[j] = tmp; }
    for (int ci = 0; ci < nc; ci++) {
        int a = cand[ci], bad = 0;
        for (int j = 1; j < k && p - j >= 0; j++) if (s[p - j] == a) { bad = 1; break; }
        s[p] = a; ccount[cls[a]]++;
        int o = -1, w = 0;
        if (p >= k - 1) {
            int mk = 0;
            for (int j = 0; j < k; j++) mk |= 1 << s[p - j];
            if (bad || used[orbit_of[mk]]) { if (waste >= waste_max) { ccount[cls[a]]--; continue; } w = 1; waste++; }
            else { o = orbit_of[mk]; used[o] = 1; }
        } else if (bad) { ccount[cls[a]]--; continue; }
        int r = dfs(p + 1);
        if (r != 0) return r;
        if (o >= 0) used[o] = 0;
        if (w) waste--;
        ccount[cls[a]]--;
    }
    return 0;
}

int main(int argc, char **argv) {
    if (argc < 6) { fprintf(stderr, "usage\n"); return 2; }
    n = atoi(argv[1]); k = atoi(argv[2]);
    rng_state = strtoull(argv[3], 0, 10) * 2654435761ULL + 88172645463325252ULL;
    node_limit = atoll(argv[4]);
    long long restarts = atoll(argv[5]);
    if (argc != 6 + n) { fprintf(stderr, "need n entries of g\n"); return 2; }
    for (int i = 0; i < n; i++) g[i] = atoi(argv[6 + i]);
    /* order of g */
    int id[16]; for (int i = 0; i < n; i++) id[i] = i;
    t = 0; { int cur[16]; memcpy(cur, id, sizeof cur);
        do { int nx[16]; for (int i = 0; i < n; i++) nx[i] = g[cur[i]]; memcpy(cur, nx, sizeof cur); t++; }
        while (memcmp(cur, id, n * sizeof(int)) != 0); }
    memset(orbit_of, -1, sizeof orbit_of);
    norb = 0; int total = 0;
    for (int x = 0; x < (1 << n); x++) if (popc(x) == k) {
        total++;
        if (orbit_of[x] >= 0) continue;
        int y = x, sz = 0;
        do { orbit_of[y] = norb; y = gmask(y); sz++; } while (y != x);
        if (sz != t) { fprintf(stderr, "g does not act freely (orbit size %d, t=%d)\n", sz, t); return 2; }
        norb++;
    }
    { char *e = getenv("WASTE"); waste_max = e ? atoi(e) : 0; }
    m = norb + waste_max; waste = 0;
    { int seen[16] = {0}; ncls = 0; int cnk1 = 0;
      for (int x = 0; x < (1 << n); x++) if (popc(x) == k && (x & 1)) cnk1++;
      int occ = (cnk1 + k - 1) / k;
      for (int i = 0; i < n; i++) if (!seen[i]) { int z = 0, y = i; do { seen[y] = 1; cls[y] = ncls; y = g[y]; z++; } while (y != i);
          int per = t / z; cneed[ncls] = (occ + per - 1) / per; ncls++; } }
    fprintf(stderr, "n=%d k=%d t=%d m=%d orbits=%d\n", n, k, t, m, norb);
    for (long long r = 0; r < restarts; r++) {
        memset(used, 0, sizeof used); nodes = 0; waste = 0; memset(ccount, 0, sizeof ccount);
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
