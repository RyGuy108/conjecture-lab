/* Focused local search for q-ary covering codes (search heuristic only; claims are
 * re-checked by verify.py).
 *
 * usage: covsearch q n R M seconds seed outprefix [initfile|-] [maxcand] [orbit]
 *
 * orbit = 1: the code is a union of orbits {b + a*(1,...,1) : a in Z_q} (M a multiple
 * of q); a move shifts the same coordinate of every member of an orbit, and a cover
 * step deletes a whole orbit.
 *
 * Keeps M codewords and cnt[x] = #codewords within distance R of x. A step picks a random
 * uncovered word u, lists the moves that shift one coordinate of a codeword at distance
 * R+1 from u onto u's value (each such move covers u), scores each move exactly by
 * gain - loss in the number of covered words, and applies the best non-tabu move (with
 * a little noise). When everything is covered it writes <outprefix>_M<M>.txt, deletes
 * the codeword that privately covers fewest words, and continues at M-1.
 * Words are integers base q, coordinate k has weight q^k.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>

static int q, n, R, M;
static long N;
static long pw[32];
static uint16_t *cnt;
static int *code;           /* code[i*n + k] */
static long *cidx;          /* index of codeword i */
static long *unc;           /* list of uncovered words */
static long *upos;          /* position in unc or -1 */
static long nunc;
static uint64_t rs;

static inline uint64_t rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + 1e-9 * t.tv_nsec; }

static inline void unc_add(long x) { upos[x] = nunc; unc[nunc++] = x; }
static inline void unc_del(long x) { long p = upos[x]; long y = unc[--nunc]; unc[p] = y; upos[y] = p; upos[x] = -1; }

/* enumerate words at distance exactly d from word w (digits wd), restricted to
 * coordinates in mask, calling f(index). */
typedef void (*cb_t)(long, void *);
static void enum_rec(const int *wd, long base, int start, int left, unsigned mask, cb_t f, void *ctx) {
    if (left == 0) { f(base, ctx); return; }
    for (int k = start; k < n; k++) {
        if (!(mask >> k & 1)) continue;
        if (n - k < left) break;
        for (int s = 1; s < q; s++) {
            int v = (wd[k] + s) % q;
            enum_rec(wd, base + (long)(v - wd[k]) * pw[k], k + 1, left - 1, mask, f, ctx);
        }
    }
}

static void cb_inc(long x, void *c) { (void)c; if (cnt[x]++ == 0) unc_del(x); }
static void cb_dec(long x, void *c) { (void)c; if (--cnt[x] == 0) unc_add(x); }
static void cb_gain(long x, void *c) { if (cnt[x] == 0) (*(long *)c)++; }
static void cb_loss(long x, void *c) { if (cnt[x] == 1) (*(long *)c)++; }

static long idx_of(const int *d) { long x = 0; for (int k = 0; k < n; k++) x += d[k] * pw[k]; return x; }

static void ball_apply(const int *wd, cb_t f) {
    long base = idx_of(wd);
    unsigned all = (1u << n) - 1;
    for (int d = 0; d <= R; d++) enum_rec(wd, base, 0, d, all, f, NULL);
}

/* gain - loss of moving codeword with digits cd to cd' = cd with coordinate j set to v */
static long move_delta(const int *cd, int j, int v) {
    int nd[32];
    memcpy(nd, cd, n * sizeof(int));
    nd[j] = v;
    unsigned others = ((1u << n) - 1) & ~(1u << j);
    long g = 0, l = 0;
    enum_rec(nd, idx_of(nd), 0, R, others, cb_gain, &g);   /* B(c')\B(c) */
    enum_rec(cd, idx_of(cd), 0, R, others, cb_loss, &l);   /* B(c)\B(c') */
    return g - l;
}

static long private_count(int i) {
    long l = 0;
    const int *cd = code + (long)i * n;
    long base = idx_of(cd);
    unsigned all = (1u << n) - 1;
    for (int d = 0; d <= R; d++) enum_rec(cd, base, 0, d, all, cb_loss, &l);
    return l;
}

static void write_code(const char *prefix) {
    char fn[512];
    snprintf(fn, sizeof fn, "%s_M%d.txt", prefix, M);
    FILE *f = fopen(fn, "w");
    for (int i = 0; i < M; i++) {
        for (int k = 0; k < n; k++) fprintf(f, k ? " %d" : "%d", code[i * n + k]);
        fprintf(f, "\n");
    }
    fclose(f);
    printf("COVER M=%d file=%s\n", M, fn);
    fflush(stdout);
}

int main(int argc, char **argv) {
    if (argc < 8) { fprintf(stderr, "usage: q n R M seconds seed outprefix [init]\n"); return 2; }
    q = atoi(argv[1]); n = atoi(argv[2]); R = atoi(argv[3]); M = atoi(argv[4]);
    double secs = atof(argv[5]); rs = strtoull(argv[6], 0, 10) * 2654435761ULL + 88172645463325252ULL;
    const char *prefix = argv[7];
    pw[0] = 1; for (int k = 1; k <= n; k++) pw[k] = pw[k - 1] * q;
    N = pw[n];
    cnt = calloc(N, sizeof(uint16_t));
    unc = malloc(N * sizeof(long)); upos = malloc(N * sizeof(long));
    code = malloc((size_t)M * n * sizeof(int)); cidx = malloc(M * sizeof(long));
    nunc = 0;
    for (long x = 0; x < N; x++) unc_add(x);
    int m0 = 0;
    int maxcand = argc > 9 ? atoi(argv[9]) : 1 << 30;
    int orb = (argc > 10 && atoi(argv[10])) ? q : 1;   /* orbit mode: codewords come in orbits base + a*(1,...,1) */
    if (M % orb) { fprintf(stderr, "M must be a multiple of q in orbit mode\n"); return 2; }
    if (argc > 8 && strcmp(argv[8], "-") != 0) {
        FILE *f = fopen(argv[8], "r");
        while (m0 < M) {
            int ok = 1;
            for (int k = 0; k < n; k++) if (fscanf(f, "%d", &code[m0 * n + k]) != 1) { ok = 0; break; }
            if (!ok) break;
            m0 += orb;   /* in orbit mode the file lists one base per orbit */
        }
        fclose(f);
    }
    for (int i = m0; i < M; i += orb) for (int k = 0; k < n; k++) code[i * n + k] = rnd() % q;
    for (int o = 0; o < M; o += orb) for (int a = 1; a < orb; a++) for (int k = 0; k < n; k++) code[(o + a) * n + k] = (code[o * n + k] + a) % q;
    for (int i = 0; i < M; i++) { cidx[i] = idx_of(code + i * n); ball_apply(code + i * n, cb_inc); }
    long *tabu = calloc(M, sizeof(long));   /* indexed by orbit start */
    int tenure = 2 + M / orb / 40;
    double t0 = now();
    long it = 0, best = nunc;
    int *cand_i = malloc(sizeof(int) * (size_t)M * n), *cand_j = malloc(sizeof(int) * (size_t)M * n);
    double lastrep = t0;
    while (1) {
        if (nunc == 0) {
            write_code(prefix);
            best = 1L << 60;
            /* remove the orbit with fewest private words */
            long bl = 1L << 60; int bo = 0;
            for (int o = 0; o < M; o += orb) { long l = 0; for (int a = 0; a < orb; a++) l += private_count(o + a); if (l < bl || (l == bl && rnd() % 2)) { bl = l; bo = o; } }
            for (int a = 0; a < orb; a++) ball_apply(code + (bo + a) * n, cb_dec);
            memcpy(code + bo * n, code + (M - orb) * n, (size_t)orb * n * sizeof(int));
            for (int a = 0; a < orb; a++) cidx[bo + a] = cidx[M - orb + a];
            tabu[bo] = tabu[M - orb];
            M -= orb;
            if (M == 0) break;
            tenure = 2 + M / orb / 40;
            continue;
        }
        it++;
        if ((it & 63) == 0) {
            double t = now();
            if (t - t0 > secs) break;
            if (t - lastrep > 30) { printf("t=%.0f M=%d it=%ld unc=%ld best=%ld\n", t - t0, M, it, nunc, best); fflush(stdout); lastrep = t; }
        }
        long u = unc[rnd() % nunc];
        int ud[32]; { long y = u; for (int k = 0; k < n; k++) { ud[k] = y % q; y /= q; } }
        int nc = 0;
        for (int i = 0; i < M; i++) {
            const int *cd = code + i * n;
            int d = 0; for (int k = 0; k < n; k++) d += cd[k] != ud[k];
            if (d != R + 1) continue;
            for (int k = 0; k < n; k++) if (cd[k] != ud[k]) { cand_i[nc] = i; cand_j[nc] = k; nc++; }
        }
        if (nc > maxcand) { /* keep a random subset */
            for (int c = 0; c < maxcand; c++) { int r = c + rnd() % (nc - c); int t = cand_i[c]; cand_i[c] = cand_i[r]; cand_i[r] = t; t = cand_j[c]; cand_j[c] = cand_j[r]; cand_j[r] = t; }
            nc = maxcand;
        }
        if (nc == 0) {
            /* no codeword at distance R+1: move a random orbit so that one member sits near u */
            int i = rnd() % M; int o = i - i % orb, a0 = i % orb;
            int nb[32];
            for (int k = 0; k < n; k++) nb[k] = ud[k];
            int dd = rnd() % (R + 1);
            for (int t = 0; t < dd; t++) { int k = rnd() % n; nb[k] = rnd() % q; }
            for (int a = 0; a < orb; a++) {
                int *cd = code + (o + a) * n;
                ball_apply(cd, cb_dec);
                for (int k = 0; k < n; k++) cd[k] = (nb[k] - a0 + a + q) % q;
            }
            for (int a = 0; a < orb; a++) { ball_apply(code + (o + a) * n, cb_inc); cidx[o + a] = idx_of(code + (o + a) * n); }
            tabu[o] = it + tenure;
            continue;
        }
        int pick = -1;
        if (rnd() % 100 < 3) pick = rnd() % nc;
        else {
            long bd = -(1L << 60); int ties = 0;
            for (int c = 0; c < nc; c++) {
                int i = cand_i[c], j = cand_j[c], o = i - i % orb;
                int shift = (ud[j] - code[i * n + j] + q) % q;
                long d = 0;
                for (int a = 0; a < orb; a++) { const int *cd = code + (o + a) * n; d += move_delta(cd, j, (cd[j] + shift) % q); }
                if (tabu[o] > it && nunc - d >= best) continue; /* aspiration */
                if (d > bd) { bd = d; pick = c; ties = 1; }
                else if (d == bd) { ties++; if (rnd() % ties == 0) pick = c; }
            }
            if (pick < 0) pick = rnd() % nc;
        }
        {
            int i = cand_i[pick], j = cand_j[pick], o = i - i % orb;
            int shift = (ud[j] - code[i * n + j] + q) % q;
            for (int a = 0; a < orb; a++) { int *cd = code + (o + a) * n; ball_apply(cd, cb_dec); cd[j] = (cd[j] + shift) % q; }
            for (int a = 0; a < orb; a++) { ball_apply(code + (o + a) * n, cb_inc); cidx[o + a] = idx_of(code + (o + a) * n); }
            tabu[o] = it + tenure;
        }
        if (nunc < best) best = nunc;
    }
    printf("END M=%d unc=%ld best=%ld it=%ld t=%.1f\n", M, nunc, best, it, now() - t0);
    return 0;
}
