/* Exact evaluation and simulated annealing for the SSW ring loading sequence value.
 * Instance: m pairs (u_i, v_i) of nonnegative integers with u_i + v_i <= N (numerators over N).
 * z_i in {v_i, -u_i}; f(z) = max_{k=1..m} |2 P_k - S|; alpha = min_z f(z) (integer, over N).
 *
 * Usage:
 *   ring_sa eval N m u1 v1 u2 v2 ...           -> prints "alpha_num count"
 *   ring_sa anneal N m seed iters T0 T1 [DW TS] -> prints best instance found (N <= 64)
 *   ring_sa anneal_from N m seed iters T0 T1 DW TS u1 v1 ... -> same, from a given start
 *   DW > 0 scores by a softmin over all f(z) <= alpha + DW at temperature TS.
 * Compile: gcc -O2 -o ring_sa ring_sa.c -lm
 */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>

#define MAXM 32
static int M, NN;
static int U[MAXM], V[MAXM];
static long long sufA[MAXM + 1], sufB[MAXM + 1]; /* sums of v (max add) and u (max subtract) over i..m-1 */
static long long best;
static long long cnt;
static int DW = 0;            /* soft window: also histogram f values up to best + DW */
static double TS = 1.0;       /* softmin temperature (numerator units) */
static long long hist[4 * 64 * MAXM + 64];

static void dfs(int i, long long P, long long mx, long long mn) {
    long long smax = P + sufA[i], smin = P - sufB[i];
    long long lb = mx - mn;
    long long t = 2 * mx - smax; if (t > lb) lb = t;
    t = smin - 2 * mn; if (t > lb) lb = t;
    if (lb > best + DW) return;
    if (i == M) {
        long long S = P, f = 2 * mx - S, g = S - 2 * mn;
        if (g > f) f = g;
        if (f < best) { best = f; cnt = 1; }
        else if (f == best) cnt++;
        if (DW) hist[f]++;
        return;
    }
    long long Q = P + V[i];
    dfs(i + 1, Q, (i == 0 || Q > mx) ? Q : mx, (i == 0 || Q < mn) ? Q : mn);
    Q = P - U[i];
    dfs(i + 1, Q, (i == 0 || Q > mx) ? Q : mx, (i == 0 || Q < mn) ? Q : mn);
}

static long long evaluate(long long *count) {
    sufA[M] = sufB[M] = 0;
    for (int i = M - 1; i >= 0; i--) { sufA[i] = sufA[i + 1] + V[i]; sufB[i] = sufB[i + 1] + U[i]; }
    best = (long long)4 * NN * M + 10; cnt = 0;
    if (DW) memset(hist, 0, sizeof(long long) * (4 * NN * M + 12));
    dfs(0, 0, 0, 0);
    *count = cnt;
    return best;
}

static unsigned long long rs;
static unsigned long long rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static double urand(void) { return (rnd() >> 11) * (1.0 / 9007199254740992.0); }

static double score(long long a, long long c) {
    if (!DW) return (double)a - log((double)c) / log(pow(2.0, M) + 1.0);
    double z = 0; /* softmin of f over z with f <= a + DW */
    for (int d = 0; d <= DW; d++) z += hist[a + d] * exp(-d / TS);
    return (double)a - TS * log(z);
}

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage\n"); return 2; }
    NN = atoi(argv[2]); M = atoi(argv[3]);
    if (M < 1 || M > MAXM) return 2;
    if (!strcmp(argv[1], "eval")) {
        for (int i = 0; i < M; i++) { U[i] = atoi(argv[4 + 2 * i]); V[i] = atoi(argv[5 + 2 * i]); }
        long long c, a = evaluate(&c);
        printf("%lld %lld\n", a, c);
        return 0;
    }
    rs = strtoull(argv[4], 0, 10) * 2654435761ULL + 12345;
    long iters = atol(argv[5]);
    double T0 = atof(argv[6]), T1 = atof(argv[7]);
    if (argc > 8) DW = atoi(argv[8]);
    if (argc > 9) TS = atof(argv[9]);
    if (NN > 64) return 2;
    for (int i = 0; i < M; i++) { int s = rnd() % (NN + 1); U[i] = rnd() % (s + 1); V[i] = s - U[i]; }
    if (!strcmp(argv[1], "anneal_from")) /* start instance follows DW TS */
        for (int i = 0; i < M; i++) { U[i] = atoi(argv[10 + 2 * i]); V[i] = atoi(argv[11 + 2 * i]); }
    long long c, a = evaluate(&c);
    double cur = score(a, c), bestsc = cur;
    int BU[MAXM], BV[MAXM]; long long ba = a, bc = c;
    memcpy(BU, U, sizeof U); memcpy(BV, V, sizeof V);
    for (long it = 0; it < iters; it++) {
        double T = T0 * pow(T1 / T0, (double)it / iters);
        int ou[MAXM], ov[MAXM]; memcpy(ou, U, sizeof U); memcpy(ov, V, sizeof V);
        int mv = rnd() % 4, i = rnd() % M;
        if (mv == 0) { int d = (int)(rnd() % 5) - 2; U[i] += d; }
        else if (mv == 1) { int d = (int)(rnd() % 5) - 2; V[i] += d; }
        else if (mv == 2) { int d = (int)(rnd() % 5) - 2; U[i] += d; V[i] -= d; }
        else { int j = rnd() % M; int t = U[i]; U[i] = U[j]; U[j] = t; t = V[i]; V[i] = V[j]; V[j] = t; }
        if (U[i] < 0 || V[i] < 0 || U[i] + V[i] > NN) { memcpy(U, ou, sizeof U); memcpy(V, ov, sizeof V); continue; }
        a = evaluate(&c);
        double sc = score(a, c);
        if (sc >= cur || urand() < exp((sc - cur) / T)) {
            cur = sc;
            if (sc > bestsc) { bestsc = sc; ba = a; bc = c; memcpy(BU, U, sizeof U); memcpy(BV, V, sizeof V); }
        } else { memcpy(U, ou, sizeof U); memcpy(V, ov, sizeof V); }
    }
    printf("%lld %lld", ba, bc);
    for (int i = 0; i < M; i++) printf(" %d %d", BU[i], BV[i]);
    printf("\n");
    return 0;
}
