/* One-flip tabu search for large no-three-in-line sets in {0..n-1}^3, optionally
 * restricted to sets that are unions of orbits of a symmetry group H of the cube.
 *
 * A set has no three collinear points iff every grid line (a line holding >= 3 cells)
 * holds at most 2 chosen cells. With cnt[L] the number of chosen cells on line L and
 * f(x) = max(0, x - 2), the search minimizes E = WN * sum_L f(cnt[L]) - WD * |S| by
 * flipping one unit (one H-orbit of cells) per step: the best non-tabu flip is taken
 * (ties at random), a flipped unit stays tabu for TEN + rand(TEN) steps, and a tabu
 * flip is allowed only if it gives a new best feasible set. For every unit the exact
 * change of sum_L f(cnt[L]) under adding (A[]) or removing (R[]) it is kept up to date
 * incrementally. Whenever the set is feasible (no line with 3 chosen cells) and larger
 * than the best so far, it is written out. Without improvement for KICK steps, the
 * search restarts from the best set with a few random units removed.
 *
 * Integer arithmetic only; whatever it writes is re-checked by verify.py anyway.
 *
 * usage: c3l_ls n seed seconds outfile [-g PERM/FLIP ...] [-w WN WD] [-t TEN]
 *               [-k KICK KICKSIZE] [-i initfile] [-s stopsize]
 *   PERM/FLIP is a generator: PERM a permutation of "012" (new coordinate i = old
 *   coordinate PERM[i]) and FLIP three 0/1 digits (then x_i -> n-1-x_i where 1), e.g.
 *   "120/000" (cyclic axis rotation) or "012/111" (central inversion).
 * outfile: first line "n size", then size lines "x y z" (rewritten at each new best).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

static int n, N;
static unsigned long long rng = 88172645463325252ULL;
static unsigned long long xr(void) { rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17; return rng; }
static int rnd(int m) { return (int)(xr() % (unsigned long long)m); }
static int iabs(int a) { return a < 0 ? -a : a; }
static int gcd(int a, int b) { a = iabs(a); b = iabs(b); while (b) { int t = a % b; a = b; b = t; } return a; }
static inline int f(int x) { return x > 2 ? x - 2 : 0; }

/* lines */
static int nlines, *lstart, *lcell;
/* units */
static int nunits, *ustart, *ucell, *unit_of, *forbidden;
static int *ulstart, *ulline, *ulm;   /* unit -> (line, multiplicity) */
static int *lustart, *luunit, *lum;   /* line -> (unit, multiplicity) */
/* state */
static int *cnt, *inS, *A, *R;
static long long V, S;
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + 1e-9 * t.tv_nsec; }

static void build_lines(void) {
    int cap = 1 << 16, used = 0, lcap = 1 << 20;
    lstart = malloc(sizeof(int) * (cap + 1)); lcell = malloc(sizeof(int) * lcap);
    nlines = 0; lstart[0] = 0;
    int h = (n - 1) / 2;
    for (int dx = -h; dx <= h; dx++) for (int dy = -h; dy <= h; dy++) for (int dz = -h; dz <= h; dz++) {
        if (!dx && !dy && !dz) continue;
        if (gcd(gcd(dx, dy), dz) != 1) continue;
        /* canonical sign: first nonzero component positive */
        int fz = dx ? dx : (dy ? dy : dz);
        if (fz < 0) continue;
        for (int x = 0; x < n; x++) for (int y = 0; y < n; y++) for (int z = 0; z < n; z++) {
            int px = x - dx, py = y - dy, pz = z - dz;
            if (px >= 0 && px < n && py >= 0 && py < n && pz >= 0 && pz < n) continue; /* not a start */
            int len = 0, cx = x, cy = y, cz = z;
            while (cx >= 0 && cx < n && cy >= 0 && cy < n && cz >= 0 && cz < n) { len++; cx += dx; cy += dy; cz += dz; }
            if (len < 3) continue;
            if (nlines + 1 >= cap) { cap *= 2; lstart = realloc(lstart, sizeof(int) * (cap + 1)); }
            if (used + len >= lcap) { lcap *= 2; lcell = realloc(lcell, sizeof(int) * lcap); }
            cx = x; cy = y; cz = z;
            for (int k = 0; k < len; k++) { lcell[used++] = (cx * n + cy) * n + cz; cx += dx; cy += dy; cz += dz; }
            nlines++; lstart[nlines] = used;
        }
    }
}

#define MAXG 48
static int ngen, gens[MAXG][6];
static int *grp[MAXG]; static int gsize;

static void apply_gen(const int *g, int c, int *out) {
    int v[3] = { c / (n * n), (c / n) % n, c % n }, w[3];
    for (int i = 0; i < 3; i++) { w[i] = v[g[i]]; if (g[3 + i]) w[i] = n - 1 - w[i]; }
    *out = (w[0] * n + w[1]) * n + w[2];
}

static void build_group(void) {
    /* closure of the generators as permutations of cells */
    gsize = 1; grp[0] = malloc(sizeof(int) * N); for (int c = 0; c < N; c++) grp[0][c] = c;
    for (int i = 0; i < gsize; i++) {
        for (int g = 0; g < ngen; g++) {
            int *p = malloc(sizeof(int) * N);
            for (int c = 0; c < N; c++) { int d; apply_gen(gens[g], grp[i][c], &d); p[c] = d; }
            int dup = 0;
            for (int j = 0; j < gsize && !dup; j++) if (!memcmp(p, grp[j], sizeof(int) * N)) dup = 1;
            if (dup) { free(p); continue; }
            if (gsize >= MAXG) { fprintf(stderr, "group too large\n"); exit(1); }
            grp[gsize++] = p;
        }
    }
}

static void build_units(void) {
    unit_of = malloc(sizeof(int) * N); for (int c = 0; c < N; c++) unit_of[c] = -1;
    ustart = malloc(sizeof(int) * (N + 1)); ucell = malloc(sizeof(int) * N);
    nunits = 0; int used = 0; ustart[0] = 0;
    for (int c = 0; c < N; c++) {
        if (unit_of[c] >= 0) continue;
        for (int g = 0; g < gsize; g++) {
            int d = grp[g][c];
            if (unit_of[d] < 0) { unit_of[d] = nunits; ucell[used++] = d; }
        }
        nunits++; ustart[nunits] = used;
    }
    /* cell -> lines */
    int *cldeg = calloc(N + 1, sizeof(int));
    for (int L = 0; L < nlines; L++) for (int k = lstart[L]; k < lstart[L + 1]; k++) cldeg[lcell[k]]++;
    int *clstart = malloc(sizeof(int) * (N + 1)); clstart[0] = 0;
    for (int c = 0; c < N; c++) clstart[c + 1] = clstart[c] + cldeg[c];
    int *clline = malloc(sizeof(int) * clstart[N]); int *fill = calloc(N, sizeof(int));
    for (int L = 0; L < nlines; L++) for (int k = lstart[L]; k < lstart[L + 1]; k++) { int c = lcell[k]; clline[clstart[c] + fill[c]++] = L; }
    /* unit -> (line, m) */
    int *mark = calloc(nlines, sizeof(int)), *tmp = malloc(sizeof(int) * nlines);
    int cap = 1 << 16, u2 = 0;
    ulstart = malloc(sizeof(int) * (nunits + 1)); ulline = malloc(sizeof(int) * cap); ulm = malloc(sizeof(int) * cap);
    forbidden = calloc(nunits, sizeof(int)); ulstart[0] = 0;
    for (int u = 0; u < nunits; u++) {
        int nt = 0;
        for (int k = ustart[u]; k < ustart[u + 1]; k++) {
            int c = ucell[k];
            for (int j = clstart[c]; j < clstart[c + 1]; j++) { int L = clline[j]; if (!mark[L]++) tmp[nt++] = L; }
        }
        if (u2 + nt >= cap) { while (u2 + nt >= cap) cap *= 2; ulline = realloc(ulline, sizeof(int) * cap); ulm = realloc(ulm, sizeof(int) * cap); }
        for (int t = 0; t < nt; t++) { ulline[u2] = tmp[t]; ulm[u2] = mark[tmp[t]]; if (mark[tmp[t]] >= 3) forbidden[u] = 1; mark[tmp[t]] = 0; u2++; }
        ulstart[u + 1] = u2;
    }
    /* line -> (unit, m) */
    int *ldeg = calloc(nlines + 1, sizeof(int));
    for (int u = 0; u < nunits; u++) for (int k = ulstart[u]; k < ulstart[u + 1]; k++) ldeg[ulline[k]]++;
    lustart = malloc(sizeof(int) * (nlines + 1)); lustart[0] = 0;
    for (int L = 0; L < nlines; L++) lustart[L + 1] = lustart[L] + ldeg[L];
    luunit = malloc(sizeof(int) * lustart[nlines]); lum = malloc(sizeof(int) * lustart[nlines]);
    int *lf = calloc(nlines, sizeof(int));
    for (int u = 0; u < nunits; u++) for (int k = ulstart[u]; k < ulstart[u + 1]; k++) {
        int L = ulline[k]; luunit[lustart[L] + lf[L]] = u; lum[lustart[L] + lf[L]] = ulm[k]; lf[L]++;
    }
    free(cldeg); free(clstart); free(clline); free(fill); free(mark); free(tmp); free(ldeg); free(lf);
}

static inline int usize(int u) { return ustart[u + 1] - ustart[u]; }

static void reset_state(void) {
    memset(cnt, 0, sizeof(int) * nlines); memset(inS, 0, sizeof(int) * nunits);
    V = 0; S = 0;
    for (int u = 0; u < nunits; u++) {
        int a = 0;
        for (int k = ulstart[u]; k < ulstart[u + 1]; k++) a += f(ulm[k]);
        A[u] = a; R[u] = 0;
    }
}

static void flip(int u) {
    int sg = inS[u] ? -1 : 1;
    inS[u] = !inS[u]; S += sg * usize(u);
    for (int k = ulstart[u]; k < ulstart[u + 1]; k++) {
        int L = ulline[k], old = cnt[L], nw = old + sg * ulm[k];
        cnt[L] = nw; V += f(nw) - f(old);
        for (int j = lustart[L]; j < lustart[L + 1]; j++) {
            int u2 = luunit[j], m2 = lum[j];
            A[u2] += (f(nw + m2) - f(nw)) - (f(old + m2) - f(old));
            R[u2] += (f(nw) - f(nw - m2)) - (f(old) - f(old - m2));
        }
    }
}

static void write_set(const char *path, int *set) {
    char tmpn[4096]; snprintf(tmpn, sizeof tmpn, "%s.tmp", path);
    FILE *fo = fopen(tmpn, "w"); if (!fo) { perror("out"); exit(1); }
    long long s = 0; for (int u = 0; u < nunits; u++) if (set[u]) s += usize(u);
    fprintf(fo, "%d %lld\n", n, s);
    for (int u = 0; u < nunits; u++) if (set[u]) for (int k = ustart[u]; k < ustart[u + 1]; k++) {
        int c = ucell[k]; fprintf(fo, "%d %d %d\n", c / (n * n), (c / n) % n, c % n);
    }
    fclose(fo); rename(tmpn, path);
}

int main(int argc, char **argv) {
    if (argc < 5) { fprintf(stderr, "usage: c3l_ls n seed seconds outfile [opts]\n"); return 2; }
    n = atoi(argv[1]); N = n * n * n;
    unsigned long long seed = strtoull(argv[2], 0, 10); rng ^= seed * 0x9E3779B97F4A7C15ULL; for (int i = 0; i < 20; i++) xr();
    double secs = atof(argv[3]); const char *out = argv[4];
    int WN = 3, WD = 2, TEN = 10, KICK = 200000, KSIZE = 4, stop = 1 << 30; const char *init = 0;
    ngen = 0;
    for (int i = 5; i < argc; i++) {
        if (!strcmp(argv[i], "-g") && i + 1 < argc) {
            const char *s = argv[++i];
            if (strlen(s) != 7 || s[3] != '/') { fprintf(stderr, "bad gen %s\n", s); return 2; }
            for (int k = 0; k < 3; k++) { gens[ngen][k] = s[k] - '0'; gens[ngen][3 + k] = s[4 + k] - '0'; }
            ngen++;
        } else if (!strcmp(argv[i], "-w") && i + 2 < argc) { WN = atoi(argv[++i]); WD = atoi(argv[++i]); }
        else if (!strcmp(argv[i], "-t") && i + 1 < argc) TEN = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-k") && i + 2 < argc) { KICK = atoi(argv[++i]); KSIZE = atoi(argv[++i]); }
        else if (!strcmp(argv[i], "-i") && i + 1 < argc) init = argv[++i];
        else if (!strcmp(argv[i], "-s") && i + 1 < argc) stop = atoi(argv[++i]);
        else { fprintf(stderr, "bad option %s\n", argv[i]); return 2; }
    }
    build_lines(); build_group(); build_units();
    int nforb = 0; for (int u = 0; u < nunits; u++) nforb += forbidden[u];
    fprintf(stderr, "n=%d lines=%d |H|=%d units=%d forbidden=%d WN/WD=%d/%d TEN=%d\n", n, nlines, gsize, nunits, nforb, WN, WD, TEN);
    cnt = malloc(sizeof(int) * nlines); inS = malloc(sizeof(int) * nunits);
    A = malloc(sizeof(int) * nunits); R = malloc(sizeof(int) * nunits);
    long long *tabu = calloc(nunits, sizeof(long long));
    int *best = calloc(nunits, sizeof(int)); long long bestS = -1;
    reset_state();
    if (init) {
        FILE *fi = fopen(init, "r"); if (!fi) { perror("init"); return 1; }
        int nn, k; if (fscanf(fi, "%d %d", &nn, &k) != 2 || nn != n) { fprintf(stderr, "bad init\n"); return 1; }
        char *in = calloc(N, 1);
        for (int i = 0; i < k; i++) { int x, y, z; if (fscanf(fi, "%d %d %d", &x, &y, &z) != 3) return 1; in[(x * n + y) * n + z] = 1; }
        fclose(fi);
        for (int u = 0; u < nunits; u++) {
            int all = 1; for (int j = ustart[u]; j < ustart[u + 1]; j++) if (!in[ucell[j]]) all = 0;
            if (all && !forbidden[u]) flip(u);
        }
        free(in);
        fprintf(stderr, "init: S=%lld V=%lld\n", S, V);
    }
    double t0 = now(), tlast = t0;
    long long step = 0, lastimp = 0;
    int *cand = malloc(sizeof(int) * nunits);
    while (1) {
        step++;
        if ((step & 1023) == 0) {
            double t = now();
            if (t - t0 > secs) break;
            if (t - tlast > 30) { tlast = t; fprintf(stderr, "t=%.0f step=%lld best=%lld S=%lld V=%lld\n", t - t0, step, bestS, S, V); }
        }
        if (V == 0 && S > bestS) {
            bestS = S; memcpy(best, inS, sizeof(int) * nunits); lastimp = step;
            write_set(out, best);
            fprintf(stderr, "t=%.1f step=%lld new best %lld\n", now() - t0, step, bestS);
            if (bestS >= stop) break;
        }
        if (step - lastimp > KICK) {
            /* restart from best, minus a few random chosen units */
            reset_state();
            for (int u = 0; u < nunits; u++) if (best[u]) flip(u);
            for (int r = 0; r < KSIZE; r++) {
                int nc = 0; for (int u = 0; u < nunits; u++) if (inS[u]) cand[nc++] = u;
                if (!nc) break;
                int u = cand[rnd(nc)]; flip(u); tabu[u] = step + TEN + rnd(TEN + 1);
            }
            lastimp = step;
        }
        long long bd = 1LL << 60; int nb = 0;
        for (int u = 0; u < nunits; u++) {
            if (forbidden[u]) continue;
            long long d, dv; int sz = usize(u);
            if (inS[u]) { dv = -R[u]; d = (long long)WN * dv + (long long)WD * sz; }
            else { dv = A[u]; d = (long long)WN * dv - (long long)WD * sz; }
            if (tabu[u] > step) {
                /* aspiration: a feasible set larger than the best */
                if (!(V + dv == 0 && S + (inS[u] ? -sz : sz) > bestS)) continue;
            }
            if (d < bd) { bd = d; nb = 0; }
            if (d == bd) cand[nb++] = u;
        }
        if (!nb) continue;
        int u = cand[rnd(nb)];
        flip(u);
        tabu[u] = step + TEN + rnd(TEN + 1);
    }
    fprintf(stderr, "done steps=%lld best=%lld\n", step, bestS);
    printf("%lld\n", bestS);
    return 0;
}
