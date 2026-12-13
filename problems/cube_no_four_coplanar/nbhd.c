/* nbhd.c: exhaustive (drop d, add d+1) exchange neighbourhood of a no-four-coplanar set.
 *
 * Usage: ./nbhd INPUT DMAX [OUT]
 *   INPUT: "n k" then k points (x y z), a valid set S in {0..n-1}^3 with no four coplanar.
 *   For every d = 1..DMAX, every D subset of S with |D| = d, and every set A of d+1 cells outside S,
 *   decides whether (S \ D) + A has no four coplanar points. All valid exchanges found are printed
 *   (and the first is written to OUT as "n k" + points). Exact integer arithmetic throughout.
 *
 * Method: a cell c can be in A only if every S-triple whose plane contains c meets D. For each
 * empty cell we list those blocking triples and compute all minimal hitting sets of size <= DMAX
 * (branching on the first unhit triple). For each D, F(D) = cells with a hitting set inside D;
 * then a backtracking search picks A from F(D), checking pairs, triples and the 4-set of A against
 * S \ D with determinants. Requires k <= 64 (sets are 64-bit masks).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

typedef long long ll;
typedef uint64_t u64;

static int n, k, dmax;
static int P[64][3];
static int NC;              /* number of cells n^3 */
static int *cx, *cy, *cz;   /* cell coordinates */
static unsigned char *inS;
/* blocking triples per cell (CSR) */
static int *tstart, *tlist;
static int *TA, *TB, *TC;   /* triple t = (TA[t], TB[t], TC[t]) */
/* minimal hitting sets per cell */
static int *hstart; static u64 *hmask; static int hcount;

static void cross(const int *u, const int *v, ll *w) {
    w[0] = (ll)u[1] * v[2] - (ll)u[2] * v[1];
    w[1] = (ll)u[2] * v[0] - (ll)u[0] * v[2];
    w[2] = (ll)u[0] * v[1] - (ll)u[1] * v[0];
}
/* det[b-a, c-a, d-a] == 0 ? */
static int coplanar(const int *a, const int *b, const int *c, const int *d) {
    int u[3], v[3], w[3]; ll N[3];
    for (int i = 0; i < 3; i++) { u[i] = b[i] - a[i]; v[i] = c[i] - a[i]; w[i] = d[i] - a[i]; }
    cross(u, v, N);
    return N[0] * w[0] + N[1] * w[1] + N[2] * w[2] == 0;
}

/* hitting-set enumeration for one cell */
static u64 found[4096]; static int nfound;
static void hs(int cell, u64 chosen, int depth) {
    int s = tstart[cell], e = tstart[cell + 1];
    for (int i = s; i < e; i++) {
        int t = tlist[i];
        u64 m = (1ULL << TA[t]) | (1ULL << TB[t]) | (1ULL << TC[t]);
        if (!(m & chosen)) {
            if (depth == dmax) return;
            int el[3] = {TA[t], TB[t], TC[t]};
            for (int j = 0; j < 3; j++) hs(cell, chosen | (1ULL << el[j]), depth + 1);
            return;
        }
    }
    if (nfound < 4096) found[nfound++] = chosen;
}

/* backtracking over A */
static int *F; static int nF;
static int T[128][3]; static int nT;  /* current set (S \ D) + chosen */
static int nbase;                       /* |S \ D|, chosen are T[nbase..nT-1] */
static int need, delta = 1, allout = 0;
static long long hits; static FILE *out; static int wrote;
static u64 curD;

static int ok_add(const int *x) {
    /* x must not be coplanar with any triple of T that contains a chosen point */
    for (int a = nbase; a < nT; a++)
        for (int b = 0; b < nT; b++) {
            if (b == a) continue;
            for (int c = b + 1; c < nT; c++) {
                if (c == a) continue;
                /* count each triple once: require a to be the smallest chosen index in it */
                if (b >= nbase && b < a) continue;
                if (c >= nbase && c < a) continue;
                if (coplanar(T[a], T[b], T[c], x)) return 0;
            }
        }
    return 1;
}

static void bt(int from) {
    if (nT - nbase == need) {
        hits++;
        if (!allout) {
        printf("HIT D={");
        for (int i = 0; i < k; i++) if (curD >> i & 1) printf(" %d", i);
        printf(" } A={");
        for (int i = nbase; i < nT; i++) printf(" (%d,%d,%d)", T[i][0], T[i][1], T[i][2]);
        printf(" }\n");
        }
        if (out && (allout || !wrote)) {
            fprintf(out, "%d %d\n", n, nT);
            for (int i = 0; i < nT; i++) fprintf(out, "%d %d %d\n", T[i][0], T[i][1], T[i][2]);
            fflush(out); wrote = 1;
        }
        return;
    }
    for (int i = from; i < nF; i++) {
        if (nF - i < need - (nT - nbase)) return;
        int c = F[i]; int x[3] = {cx[c], cy[c], cz[c]};
        if (!ok_add(x)) continue;
        memcpy(T[nT], x, sizeof x); nT++;
        bt(i + 1);
        nT--;
    }
}

/* pruned enumeration of all D with |D| = d and |F(D)| >= d+1 */
typedef struct { int cell; u64 m; } item;
static long long dfs_nodes, dfs_bigD;
static int dd;
static void process_D(u64 D, item *act, int na) {
    nF = 0;
    for (int i = 0; i < na; i++)
        if ((act[i].m & D) == act[i].m && (nF == 0 || F[nF - 1] != act[i].cell)) F[nF++] = act[i].cell;
    if (nF < dd + delta) return;
    dfs_bigD++;
    curD = D; nT = 0;
    for (int i = 0; i < k; i++) if (!(D >> i & 1)) { memcpy(T[nT], P[i], sizeof P[i]); nT++; }
    nbase = nT; need = dd + delta;
    bt(0);
}
static void dfs(int idx, u64 Pm, int depth, item *act, int na) {
    dfs_nodes++;
    if (depth == dd) { process_D(Pm, act, na); return; }
    item *nx = malloc((size_t)(na + 1) * sizeof(item));
    for (int e = idx; e <= k - (dd - depth); e++) {
        u64 skipped = (e > idx) ? (((1ULL << e) - 1) & ~((1ULL << idx) - 1)) : 0;
        u64 NP = Pm | (1ULL << e);
        int rem = dd - depth - 1, nn = 0, distinct = 0, last = -1;
        for (int i = 0; i < na; i++) {
            u64 m = act[i].m;
            if (m & skipped) continue;
            if (__builtin_popcountll(m & ~NP) > rem) continue;
            nx[nn++] = act[i];
            if (act[i].cell != last) { distinct++; last = act[i].cell; }
        }
        if (distinct >= dd + delta) dfs(e + 1, NP, depth + 1, nx, nn);
    }
    free(nx);
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: nbhd INPUT DMAX [OUT]\n"); return 2; }
    FILE *f = fopen(argv[1], "r");
    if (!f || fscanf(f, "%d %d", &n, &k) != 2 || k > 64 || k < 4) { fprintf(stderr, "bad input\n"); return 2; }
    for (int i = 0; i < k; i++)
        if (fscanf(f, "%d %d %d", &P[i][0], &P[i][1], &P[i][2]) != 3) { fprintf(stderr, "bad input\n"); return 2; }
    fclose(f);
    dmax = atoi(argv[2]);
    if (dmax < 1 || dmax > 7) { fprintf(stderr, "DMAX in 1..7\n"); return 2; }
    out = argc > 3 ? fopen(argv[3], "w") : NULL;

    NC = n * n * n;
    cx = malloc(NC * sizeof(int)); cy = malloc(NC * sizeof(int)); cz = malloc(NC * sizeof(int));
    inS = calloc(NC, 1);
    for (int c = 0; c < NC; c++) { cx[c] = c / (n * n); cy[c] = (c / n) % n; cz[c] = c % n; }
    for (int i = 0; i < k; i++) inS[(P[i][0] * n + P[i][1]) * n + P[i][2]] = 1;

    /* sanity: S itself valid */
    for (int a = 0; a < k; a++) for (int b = a + 1; b < k; b++) for (int c = b + 1; c < k; c++)
        for (int d = c + 1; d < k; d++)
            if (coplanar(P[a], P[b], P[c], P[d])) { fprintf(stderr, "input not valid\n"); return 3; }

    int ntr = k * (k - 1) * (k - 2) / 6;
    TA = malloc(ntr * sizeof(int)); TB = malloc(ntr * sizeof(int)); TC = malloc(ntr * sizeof(int));
    ll (*NN)[4] = malloc(ntr * sizeof *NN);
    int t = 0;
    for (int a = 0; a < k; a++) for (int b = a + 1; b < k; b++) for (int c = b + 1; c < k; c++) {
        int u[3], v[3]; ll N[3];
        for (int i = 0; i < 3; i++) { u[i] = P[b][i] - P[a][i]; v[i] = P[c][i] - P[a][i]; }
        cross(u, v, N);
        TA[t] = a; TB[t] = b; TC[t] = c;
        NN[t][0] = N[0]; NN[t][1] = N[1]; NN[t][2] = N[2];
        NN[t][3] = N[0] * P[a][0] + N[1] * P[a][1] + N[2] * P[a][2];
        t++;
    }
    /* count, then fill blocking triples per cell */
    int *cnt = calloc(NC + 1, sizeof(int));
    for (int s = 0; s < ntr; s++) for (int c = 0; c < NC; c++)
        if (!inS[c] && NN[s][0] * cx[c] + NN[s][1] * cy[c] + NN[s][2] * cz[c] == NN[s][3]) cnt[c]++;
    tstart = malloc((NC + 1) * sizeof(int));
    tstart[0] = 0;
    for (int c = 0; c < NC; c++) tstart[c + 1] = tstart[c] + cnt[c];
    tlist = malloc((size_t)tstart[NC] * sizeof(int) + 4);
    int *pos = malloc(NC * sizeof(int));
    for (int c = 0; c < NC; c++) pos[c] = tstart[c];
    for (int s = 0; s < ntr; s++) for (int c = 0; c < NC; c++)
        if (!inS[c] && NN[s][0] * cx[c] + NN[s][1] * cy[c] + NN[s][2] * cz[c] == NN[s][3]) tlist[pos[c]++] = s;
    int nfree = 0, minc = 1 << 30;
    for (int c = 0; c < NC; c++) if (!inS[c]) { if (cnt[c] == 0) nfree++; if (cnt[c] < minc) minc = cnt[c]; }
    printf("n=%d k=%d triples=%d incidences=%d free_cells=%d min_blocking=%d\n", n, k, ntr, tstart[NC], nfree, minc);

    /* minimal hitting sets of size <= dmax per cell */
    hstart = malloc((NC + 1) * sizeof(int));
    int cap = 1 << 20; hmask = malloc(cap * sizeof(u64)); hcount = 0;
    int bysize[8] = {0}; int ncand = 0;
    for (int c = 0; c < NC; c++) {
        hstart[c] = hcount;
        if (inS[c]) continue;
        nfound = 0; hs(c, 0, 0);
        if (nfound >= 4096) { fprintf(stderr, "hitting-set overflow at cell %d\n", c); return 4; }
        /* keep minimal, distinct */
        int any = 0;
        for (int i = 0; i < nfound; i++) {
            int minimal = 1;
            for (int j = 0; j < nfound && minimal; j++) {
                if (j == i) continue;
                if ((found[j] & found[i]) == found[j] && (found[j] != found[i] || j < i)) minimal = 0;
            }
            if (!minimal) continue;
            if (hcount >= cap) { cap *= 2; hmask = realloc(hmask, cap * sizeof(u64)); }
            hmask[hcount++] = found[i]; any = 1;
            bysize[__builtin_popcountll(found[i])]++;
        }
        ncand += any;
    }
    hstart[NC] = hcount;
    printf("cells freed by some D with |D|<=%d: %d; minimal hitting sets by size:", dmax, ncand);
    for (int s = 0; s <= dmax; s++) printf(" %d:%d", s, bysize[s]);
    printf("\n");

    F = malloc(NC * sizeof(int));
    int *clist = malloc(NC * sizeof(int)), ncl = 0;   /* cells with some hitting set */
    for (int c = 0; c < NC; c++) if (hstart[c + 1] > hstart[c]) clist[ncl++] = c;
    /* (cell, minimal hitting set) items sorted by cell */
    item *all = malloc((size_t)(hcount + 1) * sizeof(item)); int nall = 0;
    for (int c = 0; c < NC; c++) for (int h = hstart[c]; h < hstart[c + 1]; h++) { all[nall].cell = c; all[nall].m = hmask[h]; nall++; }
    if (getenv("DELTA")) delta = atoi(getenv("DELTA"));
    if (delta < 0 || delta > 2) { fprintf(stderr, "DELTA in 0..2\n"); return 2; }
    allout = delta == 0;
    int brute_max = getenv("BRUTE_MAX") ? atoi(getenv("BRUTE_MAX")) : 3;
    for (dd = 1; dd <= dmax; dd++) {
        dfs_nodes = dfs_bigD = 0; long long h0 = hits;
        item *sub = malloc((size_t)(nall + 1) * sizeof(item)); int ns = 0;
        for (int i = 0; i < nall; i++) if (__builtin_popcountll(all[i].m) <= dd) sub[ns++] = all[i];
        dfs(0, 0, 0, sub, ns);
        free(sub);
        printf("dfs d=%d: nodes=%lld, D with |F(D)|>=d+%d: %lld, valid exchanges=%lld\n", dd, dfs_nodes, delta, dfs_bigD, hits - h0);
        fflush(stdout);
    }
    for (int d = 1; d <= dmax && d <= brute_max; d++) {
        long long nD = 0, sumF = 0; int maxF = 0; long long hits0 = hits;
        int idx[8];
        for (int i = 0; i < d; i++) idx[i] = i;
        int fhist[6] = {0}; /* |F| buckets: 0, 1..d, d+1..9, 10..99, 100+ */
        while (1) {
            u64 D = 0;
            for (int i = 0; i < d; i++) D |= 1ULL << idx[i];
            curD = D; nD++;
            nF = 0;
            for (int ci = 0; ci < ncl; ci++) {
                int c = clist[ci];
                for (int h = hstart[c]; h < hstart[c + 1]; h++)
                    if ((hmask[h] & D) == hmask[h]) { F[nF++] = c; break; }
            }
            sumF += nF; if (nF > maxF) maxF = nF;
            fhist[nF == 0 ? 0 : nF <= d ? 1 : nF < 10 ? 2 : nF < 100 ? 3 : 4]++;
            if (delta == 1 && nF >= d + 1) {
                nT = 0;
                for (int i = 0; i < k; i++) if (!(D >> i & 1)) { memcpy(T[nT], P[i], sizeof P[i]); nT++; }
                nbase = nT; need = d + 1;
                bt(0);
            }
            /* next combination */
            int i = d - 1;
            while (i >= 0 && idx[i] == k - d + i) i--;
            if (i < 0) break;
            idx[i]++;
            for (int j = i + 1; j < d; j++) idx[j] = idx[j - 1] + 1;
        }
        printf("d=%d: |D| sets=%lld, mean|F|=%.2f max|F|=%d, |F| hist [0]=%d [1..d]=%d [d+1..9]=%d [10..99]=%d [100+]=%d, valid exchanges=%lld\n",
               d, nD, (double)sumF / nD, maxF, fhist[0], fhist[1], fhist[2], fhist[3], fhist[4], hits - hits0);
        fflush(stdout);
    }
    if (out) fclose(out);
    return hits ? 0 : 1;
}
