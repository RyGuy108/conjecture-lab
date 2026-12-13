/* Simulated annealing for n x n integer matrices with entries in [-q, q] whose discrepancy
 * (in units of 1/q) is at least T: every sign vector x has some row with |(A x)_i| >= T.
 *
 * Energy = number of sign vectors x (with x_0 = +1; x and -x are equivalent) not covered by
 * any row. Energy 0 means disc(A) >= T/q. All arithmetic is integer; the temperature schedule
 * uses doubles only to decide acceptance (a heuristic, not a check).
 *
 * usage: disc_sa n q T iters seed [t0 t1 restarts zero_frac]
 *   prints "BEST e" lines and, on success, "FOUND" then the matrix rows, exit 0.
 *   exit 2 if no energy-0 matrix found.
 * Also: disc_sa --eval n q  (reads an n x n matrix from stdin, prints the scaled disc).
 */
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static uint64_t rng_s;
static inline uint64_t rnd(void) {
    rng_s ^= rng_s << 13; rng_s ^= rng_s >> 7; rng_s ^= rng_s << 17; return rng_s;
}
static inline double urand(void) { return (rnd() >> 11) * (1.0 / 9007199254740992.0); }

static int n, q, T;
static long X;          /* 2^(n-1) */
static int A[32][32];
static int16_t *S[32];  /* S[i][x] = (A x)_i, x bit (j-1) set means x_j = -1, x_0 = +1 */
static int16_t *tmp;
static uint8_t *cnt;    /* number of covering rows per x */

static inline int sgn(long x, int j) { return (j == 0) ? 1 : (((x >> (j - 1)) & 1) ? -1 : 1); }

static void full_rebuild(long *energy) {
    memset(cnt, 0, X);
    for (int i = 0; i < n; i++) {
        for (long x = 0; x < X; x++) {
            int s = 0;
            for (int j = 0; j < n; j++) s += A[i][j] * sgn(x, j);
            S[i][x] = (int16_t)s;
            if (abs(s) >= T) cnt[x]++;
        }
    }
    long e = 0;
    for (long x = 0; x < X; x++) e += (cnt[x] == 0);
    *energy = e;
}

/* change A[i][j] by d; returns energy delta, fills tmp with the new row sums */
static long try_move(int i, int j, int d) {
    long de = 0;
    int16_t *r = S[i];
    if (j == 0) {
        for (long x = 0; x < X; x++) {
            int s = r[x] + d;
            tmp[x] = (int16_t)s;
            int was = abs(r[x]) >= T, now = abs(s) >= T;
            if (was != now) {
                if (was) { if (cnt[x] == 1) de++; } else { if (cnt[x] == 0) de--; }
            }
        }
    } else {
        long bit = 1L << (j - 1);
        for (long x = 0; x < X; x++) {
            int s = r[x] + ((x & bit) ? -d : d);
            tmp[x] = (int16_t)s;
            int was = abs(r[x]) >= T, now = abs(s) >= T;
            if (was != now) {
                if (was) { if (cnt[x] == 1) de++; } else { if (cnt[x] == 0) de--; }
            }
        }
    }
    return de;
}

static void apply_move(int i) {
    int16_t *r = S[i];
    for (long x = 0; x < X; x++) {
        int was = abs(r[x]) >= T, now = abs(tmp[x]) >= T;
        if (was != now) { if (was) cnt[x]--; else cnt[x]++; }
    }
    int16_t *t = S[i]; S[i] = tmp; tmp = t;
}

static int eval_mode(void) {
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++)
            if (scanf("%d", &A[i][j]) != 1) return 1;
    long best = -1;
    for (long x = 0; x < X; x++) {
        int m = 0;
        for (int i = 0; i < n; i++) {
            int s = 0;
            for (int j = 0; j < n; j++) s += A[i][j] * sgn(x, j);
            if (abs(s) > m) m = abs(s);
        }
        if (best < 0 || m < best) best = m;
    }
    printf("%ld\n", best);
    return 0;
}

/* Tabu search in the style of covering-code searches: pick an uncovered x, consider the
 * single-entry changes that make some row cover x, take the best non-tabu one. */
static int tabu_run(long steps, int tenure, int maxcand, double zero_frac) {
    static int ci[4096], cj[4096], cv[4096];
    static long tabu_until[32][32];
    for (int i = 0; i < n; i++)
        for (int j = 0; j < n; j++) {
            if (urand() < zero_frac) A[i][j] = 0;
            else A[i][j] = (rnd() & 1) ? q : -q;
            tabu_until[i][j] = 0;
        }
    long e;
    full_rebuild(&e);
    long best = e;
    printf("START %ld\n", e);
    for (long it = 1; it <= steps && e > 0; it++) {
        long x0 = rnd() % X, x = -1;
        for (long k = 0; k < X; k++) { long y = (x0 + k) % X; if (cnt[y] == 0) { x = y; break; } }
        if (x < 0) break;
        int nc = 0;
        for (int i = 0; i < n; i++) {
            int s = S[i][x];
            for (int j = 0; j < n; j++) {
                int sg = sgn(x, j);
                for (int v = -q; v <= q; v++) {
                    if (v == A[i][j]) continue;
                    int ns = s + (v - A[i][j]) * sg;
                    if (abs(ns) >= T && nc < 4096) { ci[nc] = i; cj[nc] = j; cv[nc] = v; nc++; }
                }
            }
        }
        if (nc == 0) continue;
        /* random subset of at most maxcand candidates */
        for (int k = 0; k < nc && k < maxcand; k++) {
            int r = k + (int)(rnd() % (nc - k));
            int t;
            t = ci[k]; ci[k] = ci[r]; ci[r] = t;
            t = cj[k]; cj[k] = cj[r]; cj[r] = t;
            t = cv[k]; cv[k] = cv[r]; cv[r] = t;
        }
        if (nc > maxcand) nc = maxcand;
        long bestde = 1L << 40; int bk = -1, ties = 0;
        for (int k = 0; k < nc; k++) {
            long de = try_move(ci[k], cj[k], cv[k] - A[ci[k]][cj[k]]);
            int tabu = tabu_until[ci[k]][cj[k]] > it;
            if (tabu && e + de >= best) continue;
            if (de < bestde) { bestde = de; bk = k; ties = 1; }
            else if (de == bestde && (rnd() % (++ties)) == 0) bk = k;
        }
        if (bk < 0) continue;
        try_move(ci[bk], cj[bk], cv[bk] - A[ci[bk]][cj[bk]]);
        apply_move(ci[bk]);
        A[ci[bk]][cj[bk]] = cv[bk];
        tabu_until[ci[bk]][cj[bk]] = it + tenure;
        e += bestde;
        if (e < best) { best = e; printf("BEST %ld step %ld\n", best, it); fflush(stdout); }
    }
    if (e == 0) {
        printf("FOUND\n");
        for (int a = 0; a < n; a++) {
            for (int b = 0; b < n; b++) printf("%d ", A[a][b]);
            printf("\n");
        }
        fflush(stdout);
        return 0;
    }
    printf("END best %ld\n", best);
    return 2;
}

int main(int argc, char **argv) {
    if (argc >= 2 && strcmp(argv[1], "--tabu") == 0) {
        /* disc_sa --tabu n q T steps seed tenure maxcand zero_frac restarts */
        if (argc < 11) { fprintf(stderr, "usage: --tabu n q T steps seed tenure maxcand zero_frac restarts\n"); return 1; }
        n = atoi(argv[2]); q = atoi(argv[3]); T = atoi(argv[4]);
        long steps = atol(argv[5]);
        rng_s = strtoull(argv[6], 0, 10) * 2654435761ULL + 88172645463325252ULL;
        int tenure = atoi(argv[7]), maxcand = atoi(argv[8]);
        double zf = atof(argv[9]);
        int restarts = atoi(argv[10]);
        X = 1L << (n - 1);
        for (int i = 0; i < n; i++) S[i] = malloc(X * sizeof(int16_t));
        tmp = malloc(X * sizeof(int16_t));
        cnt = malloc(X);
        for (int r = 0; r < restarts; r++) if (tabu_run(steps, tenure, maxcand, zf) == 0) return 0;
        return 2;
    }
    if (argc >= 4 && strcmp(argv[1], "--eval") == 0) {
        n = atoi(argv[2]); q = atoi(argv[3]); X = 1L << (n - 1);
        return eval_mode();
    }
    if (argc < 6) { fprintf(stderr, "usage\n"); return 1; }
    n = atoi(argv[1]); q = atoi(argv[2]); T = atoi(argv[3]);
    long iters = atol(argv[4]); rng_s = strtoull(argv[5], 0, 10) * 2654435761ULL + 88172645463325252ULL;
    double t0 = argc > 6 ? atof(argv[6]) : 2.0, t1 = argc > 7 ? atof(argv[7]) : 0.05;
    int restarts = argc > 8 ? atoi(argv[8]) : 1;
    double zero_frac = argc > 9 ? atof(argv[9]) : 0.1;
    X = 1L << (n - 1);
    for (int i = 0; i < n; i++) S[i] = malloc(X * sizeof(int16_t));
    tmp = malloc(X * sizeof(int16_t));
    cnt = malloc(X);
    long global_best = -1;
    for (int rs = 0; rs < restarts; rs++) {
        for (int i = 0; i < n; i++)
            for (int j = 0; j < n; j++) {
                if (urand() < zero_frac) A[i][j] = 0;
                else A[i][j] = (rnd() & 1) ? q : -q;
            }
        long e;
        full_rebuild(&e);
        long best = e;
        for (long it = 0; it < iters; it++) {
            double temp = t0 * pow(t1 / t0, (double)it / iters);
            int i = rnd() % n, j = rnd() % n;
            int v;
            do { v = (int)(rnd() % (2 * q + 1)) - q; } while (v == A[i][j]);
            long de = try_move(i, j, v - A[i][j]);
            if (de <= 0 || urand() < exp(-de / temp)) {
                apply_move(i);
                A[i][j] = v;
                e += de;
                if (e < best) {
                    best = e;
                    if (global_best < 0 || best < global_best) {
                        global_best = best;
                        printf("BEST %ld restart %d iter %ld\n", best, rs, it);
                        fflush(stdout);
                    }
                }
                if (e == 0) {
                    printf("FOUND\n");
                    for (int a = 0; a < n; a++) {
                        for (int b = 0; b < n; b++) printf("%d ", A[a][b]);
                        printf("\n");
                    }
                    fflush(stdout);
                    return 0;
                }
            }
        }
        printf("RESTART %d end best %ld\n", rs, best);
        fflush(stdout);
    }
    return 2;
}
