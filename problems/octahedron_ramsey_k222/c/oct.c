/* oct: search tools for K_{2,2,2}-free 2-colourings of K_n (n <= 32).
   oct test                          self-test of the counters
   oct circ n                        all circulant colourings of K_n (red distance sets)
   oct sa n seed iters T0 [init]     simulated annealing, min #monochromatic copies
   oct count file                    count copies in red and blue of a 0/1 matrix file
   Matrix file: n lines of n chars '0'/'1' (red adjacency). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include "oct.h"

static int N;
static row_t R[32], B[32];
static uint64_t rs = 88172645463325252ULL;
static inline uint64_t rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static double urand(void) { return (rnd() >> 11) * (1.0 / 9007199254740992.0); }

static void complement(void) {
    row_t all = (N == 32) ? 0xffffffffu : (((row_t)1 << N) - 1);
    for (int i = 0; i < N; i++) B[i] = all & ~R[i] & ~((row_t)1 << i);
}
static void setedge(row_t *g, int u, int v, int on) {
    if (on) { g[u] |= (row_t)1 << v; g[v] |= (row_t)1 << u; }
    else { g[u] &= ~((row_t)1 << v); g[v] &= ~((row_t)1 << u); }
}
static void printmat(FILE *f) {
    for (int i = 0; i < N; i++) { for (int j = 0; j < N; j++) fputc((R[i] >> j & 1) ? '1' : '0', f); fputc('\n', f); }
}
static int readmat(const char *path) {
    FILE *f = fopen(path, "r"); if (!f) return -1;
    char line[128]; int n = 0;
    memset(R, 0, sizeof R);
    while (fgets(line, sizeof line, f)) {
        int L = strcspn(line, "\r\n"); if (L == 0) continue;
        for (int j = 0; j < L; j++) if (line[j] == '1') R[n] |= (row_t)1 << j;
        n++;
    }
    fclose(f); N = n; complement(); return n;
}

/* brute force reference: all 6-sets and 15 perfect matchings */
static long long brute(const row_t *g, int n) {
    long long s = 0; int v[6];
    for (v[0] = 0; v[0] < n; v[0]++) for (v[1] = v[0]+1; v[1] < n; v[1]++)
    for (v[2] = v[1]+1; v[2] < n; v[2]++) for (v[3] = v[2]+1; v[3] < n; v[3]++)
    for (v[4] = v[3]+1; v[4] < n; v[4]++) for (v[5] = v[4]+1; v[5] < n; v[5]++) {
        /* the 15 splits of positions 0..5 into pairs: 0 with i, then rest[0] with rest[m] */
        for (int i = 1; i < 6; i++) {
            int rest[4], k = 0; for (int t = 1; t < 6; t++) if (t != i) rest[k++] = t;
            for (int m = 1; m < 4; m++) {
                int o[2], kk = 0;
                for (int t = 1; t < 4; t++) if (t != m) o[kk++] = rest[t];
                int part[6]; part[0] = part[i] = 0; part[rest[0]] = part[rest[m]] = 1; part[o[0]] = part[o[1]] = 2;
                int ok = 1;
                for (int a = 0; a < 6 && ok; a++) for (int b = a+1; b < 6; b++)
                    if (part[a] != part[b] && !(g[v[a]] >> v[b] & 1)) { ok = 0; break; }
                s += ok;
            }
        }
    }
    return s;
}

static int cmd_test(void) {
    int bad = 0;
    for (int n = 6; n <= 12; n++) for (int trial = 0; trial < 30; trial++) {
        row_t g[32] = {0};
        int dens = rnd() % 100;
        for (int i = 0; i < n; i++) for (int j = i+1; j < n; j++) if ((int)(rnd() % 100) < dens) setedge(g, i, j, 1);
        long long a = oct_count(g, n), b = brute(g, n);
        long long th = 0;
        for (int u = 0; u < n; u++) for (int v = u+1; v < n; v++) if (g[u] >> v & 1) th += oct_through(g, u, v);
        if (a != b || th != 12 * a) { printf("MISMATCH n=%d count=%lld brute=%lld through/12=%lld\n", n, a, b, th); bad = 1; }
        /* through for a non-edge = copies created by adding it */
        for (int u = 0; u < n; u++) for (int v = u+1; v < n; v++) if (!(g[u] >> v & 1)) {
            long long t = oct_through(g, u, v); setedge(g, u, v, 1);
            long long c2 = oct_count(g, n); setedge(g, u, v, 0);
            if (c2 - a != t) { printf("MISMATCH add n=%d\n", n); bad = 1; }
        }
    }
    row_t k6[32] = {0}; for (int i = 0; i < 6; i++) k6[i] = 0x3f & ~(1u << i);
    printf("K6 copies: %lld (expect 15)\n", oct_count(k6, 6));
    printf(bad ? "TEST FAILED\n" : "test ok\n");
    return bad;
}

static int cmd_circ(int n) {
    N = n; int h = n / 2, found = 0;
    for (long mask = 0; mask < (1L << h); mask++) {
        memset(R, 0, sizeof R);
        for (int i = 0; i < n; i++) for (int j = i+1; j < n; j++) {
            int d = j - i; if (d > n - d) d = n - d;
            if (mask >> (d - 1) & 1) setedge(R, i, j, 1);
        }
        complement();
        if (oct_count(R, n) == 0 && oct_count(B, n) == 0) {
            found++; printf("free red distances:");
            for (int d = 1; d <= h; d++) if (mask >> (d - 1) & 1) printf(" %d", d);
            printf("\n");
        }
    }
    printf("n=%d circulants K222-free: %d of %ld\n", n, found, 1L << h);
    return 0;
}

static int cmd_sa(int n, unsigned long seed, long iters, double T0, const char *init) {
    rs ^= seed * 0x9E3779B97F4A7C15ULL; for (int i = 0; i < 10; i++) rnd();
    if (init) { if (readmat(init) < 0) return 1; if (N < n) {
            /* extend: new vertices get random colours */
            int old = N; N = n;
            for (int i = old; i < n; i++) for (int j = 0; j < i; j++) if (rnd() & 1) setedge(R, i, j, 1);
        } N = n; complement();
    } else {
        N = n; memset(R, 0, sizeof R);
        for (int i = 0; i < n; i++) for (int j = i+1; j < n; j++) if (rnd() & 1) setedge(R, i, j, 1);
        complement();
    }
    long long cost = oct_count(R, n) + oct_count(B, n), best = cost;
    double T = T0;
    for (long it = 0; it < iters && cost > 0; it++) {
        int u = rnd() % n, v = rnd() % n; if (u == v) continue;
        int red = R[u] >> v & 1;
        row_t *cur = red ? R : B, *oth = red ? B : R;
        long long d = oct_through(oth, u, v) - oct_through(cur, u, v);
        if (d <= 0 || urand() < exp(-d / T)) {
            setedge(cur, u, v, 0); setedge(oth, u, v, 1); cost += d;
            if (cost < best) { best = cost; }
        }
        T = T0 * (1.0 - (double)it / iters) + 1e-3;
        if ((it & ((1 << 22) - 1)) == 0) { fprintf(stderr, "it=%ld cost=%lld best=%lld T=%.3f\n", it, cost, best, T); }
    }
    long long chk = oct_count(R, n) + oct_count(B, n);
    printf("n=%d seed=%lu final cost=%lld (recount %lld) best=%lld\n", n, seed, cost, chk, best);
    if (chk == 0) { printf("FOUND\n"); printmat(stdout); }
    return 0;
}

int main(int argc, char **argv) {
    if (argc >= 2 && !strcmp(argv[1], "test")) return cmd_test();
    if (argc >= 3 && !strcmp(argv[1], "circ")) return cmd_circ(atoi(argv[2]));
    if (argc >= 6 && !strcmp(argv[1], "sa")) return cmd_sa(atoi(argv[2]), strtoul(argv[3], 0, 10), atol(argv[4]), atof(argv[5]), argc > 6 ? argv[6] : NULL);
    if (argc >= 3 && !strcmp(argv[1], "count")) { if (readmat(argv[2]) < 0) return 1;
        printf("n=%d red=%lld blue=%lld\n", N, oct_count(R, N), oct_count(B, N)); return 0; }
    fprintf(stderr, "usage: see header\n"); return 2;
}
