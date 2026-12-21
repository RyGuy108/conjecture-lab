/* Weighted local search (breakout / clause weighting with tabu) for an L-free 3-colouring of
 * the n x n grid.  An L is {(i,j),(i,j+t),(i+t,j+t)}, t >= 1.
 *
 * Usage: lsw n maxflips seed [init_file] [sym] [smooth] [secs]
 *   init_file: optional n x n (or smaller, padded randomly) digit grid to start from ("-" = none)
 *   sym: 1 = keep the colouring symmetric under (i,j) -> (n-1-j, n-1-i) (moves act on orbits)
 *   secs: optional wall-clock limit in seconds (0 = none)
 *   smooth: P > 0 = after every P weight bumps, lower every weight above 1 by one (PAWS-style)
 * Prints "FOUND n" and the grid on success, else "BEST k" and the best grid seen
 * (k = least number of monochromatic L's).  Evidence only; verify.py re-checks any witness.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#define MAXN 32
#define MAXL (MAXN * MAXN * MAXN)
static int n, NC;                 /* NC = n*n cells */
static int nL, Lc[MAXL][3];       /* the L's, as cell ids */
static int *inc[MAXN * MAXN], ninc[MAXN * MAXN]; /* L ids through each cell */
static int col[MAXN * MAXN], best_col[MAXN * MAXN];
static long long K[MAXN * MAXN][3]; /* weight of L's through cell whose other two cells have colour c */
static long long w[MAXL];
static int monoL[MAXL], posmono[MAXL], nmono; /* list of monochromatic L's */
static long long tabu[MAXN * MAXN][3];
static int orbit[MAXN * MAXN]; /* partner under anti-diagonal reflection */
static int symm, smoothP, nbump;

static unsigned long long rs = 88172645463325252ULL;
static inline unsigned long long rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }

static void add_mono(int l) { posmono[l] = nmono; monoL[nmono++] = l; }
static void del_mono(int l) { int p = posmono[l], q = monoL[--nmono]; monoL[p] = q; posmono[q] = p; posmono[l] = -1; }

static int is_mono(int l) { return col[Lc[l][0]] == col[Lc[l][1]] && col[Lc[l][1]] == col[Lc[l][2]]; }

static void rebuild(void) {
    memset(K, 0, sizeof(long long) * NC * 3);
    nmono = 0;
    for (int l = 0; l < nL; l++) {
        posmono[l] = -1;
        for (int k = 0; k < 3; k++) {
            int a = Lc[l][(k + 1) % 3], b = Lc[l][(k + 2) % 3];
            if (col[a] == col[b]) K[Lc[l][k]][col[a]] += w[l];
        }
        if (is_mono(l)) add_mono(l);
    }
}

/* set cell x to colour c1, updating K and the mono list */
static void setcol(int x, int c1) {
    int c0 = col[x];
    if (c0 == c1) return;
    for (int r = 0; r < ninc[x]; r++) {
        int l = inc[x][r];
        int k = (Lc[l][0] == x) ? 0 : (Lc[l][1] == x) ? 1 : 2;
        int p = Lc[l][(k + 1) % 3], q = Lc[l][(k + 2) % 3];
        /* pair (x,q) seen from p, pair (x,p) seen from q */
        if (col[q] == c0) K[p][c0] -= w[l];
        if (col[q] == c1) K[p][c1] += w[l];
        if (col[p] == c0) K[q][c0] -= w[l];
        if (col[p] == c1) K[q][c1] += w[l];
        if (posmono[l] >= 0) del_mono(l);
    }
    col[x] = c1;
    for (int r = 0; r < ninc[x]; r++) {
        int l = inc[x][r];
        if (posmono[l] < 0 && is_mono(l)) add_mono(l);
    }
}

static long long score(void) { long long s = 0; for (int i = 0; i < nmono; i++) s += w[monoL[i]]; return s; }

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: lsw n maxflips seed [init|-] [sym]\n"); return 2; }
    n = atoi(argv[1]); long long maxflips = atoll(argv[2]); rs ^= (unsigned long long)atoll(argv[3]) * 2654435761ULL;
    for (int i = 0; i < 20; i++) rnd();
    symm = argc > 5 ? atoi(argv[5]) : 0;
    smoothP = argc > 6 ? atoi(argv[6]) : 0;
    double secs = argc > 7 ? atof(argv[7]) : 0; time_t t0 = time(NULL);
    NC = n * n;
    nL = 0;
    for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) for (int t = 1; i + t < n && j + t < n; t++) {
        Lc[nL][0] = i * n + j; Lc[nL][1] = i * n + j + t; Lc[nL][2] = (i + t) * n + j + t; nL++;
    }
    for (int x = 0; x < NC; x++) { ninc[x] = 0; }
    for (int l = 0; l < nL; l++) for (int k = 0; k < 3; k++) ninc[Lc[l][k]]++;
    for (int x = 0; x < NC; x++) { inc[x] = malloc(sizeof(int) * (ninc[x] + 1)); ninc[x] = 0; }
    for (int l = 0; l < nL; l++) for (int k = 0; k < 3; k++) { int x = Lc[l][k]; inc[x][ninc[x]++] = l; }
    for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) orbit[i * n + j] = (n - 1 - j) * n + (n - 1 - i);
    for (int l = 0; l < nL; l++) w[l] = 1;
    for (int x = 0; x < NC; x++) col[x] = rnd() % 3;
    if (argc > 4 && strcmp(argv[4], "-") != 0) {
        FILE *f = fopen(argv[4], "r"); if (!f) { perror("init"); return 2; }
        char line[256]; int i = 0;
        while (i < n && fgets(line, sizeof line, f)) {
            int j = 0; for (char *p = line; *p && j < n; p++) if (*p >= '0' && *p <= '2') { col[i * n + j] = *p - '0'; j++; }
            if (j > 0) i++;
        }
        fclose(f);
    }
    if (symm) for (int x = 0; x < NC; x++) if (orbit[x] < x) col[x] = col[orbit[x]];
    rebuild();
    long long cur = score(); int bestm = nmono; memcpy(best_col, col, sizeof(int) * NC);
    int tenure = 8 + n / 2;
    long long it;
    for (it = 0; it < maxflips; it++) {
        if (nmono == 0) break;
        if (secs > 0 && (it & 65535) == 0 && difftime(time(NULL), t0) > secs) break;
        /* candidate cells: those in monochromatic L's */
        long long bd = (1LL << 60); int bx = -1, bc = -1, ties = 0;
        for (int m = 0; m < nmono; m++) {
            int l = monoL[m];
            for (int k = 0; k < 3; k++) {
                int x = Lc[l][k], c0 = col[x];
                for (int c = 0; c < 3; c++) {
                    if (c == c0) continue;
                    long long d = K[x][c] - K[x][c0];
                    if (symm && orbit[x] != x) { int y = orbit[x]; d += K[y][c] - K[y][c0]; }
                    if (tabu[x][c] > it && cur + d >= cur) continue; /* aspiration: improving moves only */
                    if (d < bd) { bd = d; bx = x; bc = c; ties = 1; }
                    else if (d == bd && (rnd() % (++ties)) == 0) { bx = x; bc = c; }
                }
            }
        }
        if (bx < 0 || bd >= 0) {
            /* local minimum: bump weights of the monochromatic L's (breakout) */
            for (int m = 0; m < nmono; m++) {
                int l = monoL[m]; int c = col[Lc[l][0]];
                w[l]++; cur++;
                for (int k = 0; k < 3; k++) K[Lc[l][k]][c] += 1;
            }
            if (smoothP > 0 && ++nbump % smoothP == 0) {
                for (int l = 0; l < nL; l++) if (w[l] > 1) w[l]--;
                rebuild(); cur = score();
            }
            if (bx < 0 || (rnd() % 100) < 70) continue;
        }
        int c0 = col[bx];
        tabu[bx][c0] = it + tenure + (rnd() % 8);
        setcol(bx, bc);
        if (symm && orbit[bx] != bx) setcol(orbit[bx], bc);
        cur = score();
        if (nmono < bestm) { bestm = nmono; memcpy(best_col, col, sizeof(int) * NC); }
        if ((it & ((1 << 22) - 1)) == 0 && it) fprintf(stderr, "it=%lld mono=%d best=%d\n", it, nmono, bestm);
    }
    if (nmono == 0) {
        printf("FOUND %d it=%lld\n", n, it);
        for (int i = 0; i < n; i++) { for (int j = 0; j < n; j++) putchar('0' + col[i * n + j]); putchar('\n'); }
        return 0;
    }
    printf("BEST %d it=%lld\n", bestm, it);
    for (int i = 0; i < n; i++) { for (int j = 0; j < n; j++) putchar('0' + best_col[i * n + j]); putchar('\n'); }
    return 1;
}
