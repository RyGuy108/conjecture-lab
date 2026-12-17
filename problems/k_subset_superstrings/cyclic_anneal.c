/* Simulated annealing for g-invariant cyclic covering sequences: the cycle is
 * B g(B) g^2(B) ... g^{t-1}(B) with |B| = m; the m windows starting in B must reach every
 * <g>-orbit of k-subsets (g acting freely). Minimises the number of unreached orbits.
 * Usage: cyclic_anneal n k m seed iterations T0 T1 g0 ... g_{n-1}. Prints B on success.
 * Search heuristic only; search.py expands B and verify.py re-checks the cover. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>

static int n, k, m, g[16], B[4096], orbit_of[1 << 13], cnt[1 << 13], norb, unreached;
static uint64_t rs;
static uint64_t rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static double urand(void) { return (rnd() >> 11) * (1.0 / 9007199254740992.0); }
static int gm(int x) { int y = 0; for (int i = 0; i < n; i++) if (x >> i & 1) y |= 1 << g[i]; return y; }
static int sym(int q) { return q < m ? B[q] : g[B[q - m]]; }
static void win(int p, int d) {
    int mk = 0; for (int j = 0; j < k; j++) { int b = 1 << sym(p + j); if (mk & b) return; mk |= b; }
    int o = orbit_of[mk];
    if (d > 0) { if (cnt[o]++ == 0) unreached--; } else { if (--cnt[o] == 0) unreached++; }
}
static unsigned char mark[4096];
static int list[4096], nl;
static void collect(int a, int b) { /* windows touching B positions a..b */
    nl = 0;
    for (int q = a; q <= b; q++) {
        for (int p = q - k + 1; p <= q; p++) { int pp = (p + m) % m; if (!mark[pp]) { mark[pp] = 1; list[nl++] = pp; } }
    }
    for (int i = 0; i < nl; i++) mark[list[i]] = 0;
}
static void apply(int d) { for (int i = 0; i < nl; i++) win(list[i], d); }

int main(int argc, char **argv) {
    n = atoi(argv[1]); k = atoi(argv[2]); m = atoi(argv[3]);
    rs = strtoull(argv[4], 0, 10) * 2654435761ULL + 88172645463325252ULL;
    long long iters = atoll(argv[5]); double T0 = atof(argv[6]), T1 = atof(argv[7]);
    for (int i = 0; i < n; i++) g[i] = atoi(argv[8 + i]);
    memset(orbit_of, -1, sizeof orbit_of); norb = 0;
    for (int x = 0; x < (1 << n); x++) if (__builtin_popcount(x) == k && orbit_of[x] < 0) {
        int y = x; do { orbit_of[y] = norb; y = gm(y); } while (y != x); norb++; }
    for (int i = 0; i < m; i++) B[i] = rnd() % n;
    unreached = norb; memset(cnt, 0, sizeof cnt);
    for (int p = 0; p < m; p++) win(p, 1);
    int best = unreached;
    static int bestB[4096]; memcpy(bestB, B, sizeof(int) * m);
    for (long long it = 0; it < iters && best > 0; it++) {
        double T = T0 * pow(T1 / T0, (double)it / iters);
        int old = unreached;
        if (rnd() % 3) {
            int q = rnd() % m, a = rnd() % n, o = B[q]; if (a == o) continue;
            collect(q, q); apply(-1); B[q] = a; apply(1);
            int d = unreached - old;
            if (d > 0 && urand() >= exp(-d / T)) { apply(-1); B[q] = o; apply(1); }
        } else {
            int p = rnd() % m, q = p + (int)(rnd() % 31) - 15; if (q < 0 || q >= m || q == p) continue;
            int a = p < q ? p : q, b = p < q ? q : p;
            static int save[64]; for (int i = a; i <= b; i++) save[i - a] = B[i];
            collect(a, b); apply(-1);
            int sy = rnd() % n;
            if (p < q) { for (int i = p; i < q; i++) B[i] = B[i + 1]; B[q] = sy; }
            else { for (int i = p; i > q; i--) B[i] = B[i - 1]; B[q] = sy; }
            apply(1);
            int d = unreached - old;
            if (d > 0 && urand() >= exp(-d / T)) { apply(-1); for (int i = a; i <= b; i++) B[i] = save[i - a]; apply(1); }
        }
        if (unreached < best) { best = unreached; memcpy(bestB, B, sizeof(int) * m); }
    }
    fprintf(stderr, "n=%d k=%d m=%d orbits=%d best unreached=%d\n", n, k, m, norb, best);
    if (best == 0) { for (int i = 0; i < m; i++) putchar(bestB[i] < 10 ? '0' + bestB[i] : 'a' + bestB[i] - 10); putchar('\n'); return 0; }
    return 1;
}
