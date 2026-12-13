/* Tabu / min-conflicts local search for large no-four-coplanar sets in {0..n-1}^3.
 *
 * Keeps |S| = K and minimizes the number of coplanar 4-subsets. cnt[c] counts the
 * triples T of S whose plane (or, for collinear T, every cell via `glob`) contains c,
 * so for x in S, viol(x) = cnt[x] + glob - C(K-1,2) is the number of 4-subsets
 * {x} + T that are coplanar. When the total reaches 0 the set is written out and
 * K grows by one. Float-free; the result is re-checked by verify.py anyway.
 *
 * usage: coplanar_ls n K seed seconds outfile [initfile]
 * outfile gets lines "n K" then K lines "x y z" each time a valid set of size K is found.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

static int n, N3, K;
static int *cnt;          /* per cell */
static long long glob;    /* number of collinear triples in S */
static int *inS;          /* cell -> index in pts or -1 */
static int pts[512];
static int npts;
static long long *tabu_add, *tabu_rem;
static long long *t_added, *t_removed; static int AGE = 0;
static unsigned long long rng = 88172645463325252ULL;

static unsigned long long xr(void) {
    rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17; return rng;
}
static int rnd(int m) { return (int)(xr() % (unsigned long long)m); }
static int iabs(int a) { return a < 0 ? -a : a; }
static int gcd(int a, int b) { a = iabs(a); b = iabs(b); while (b) { int t = a % b; a = b; b = t; } return a; }
static int modinv(int a, int m) { /* a, m coprime, m >= 1 */
    if (m == 1) return 0;
    long long t = 0, nt = 1, r = m, nr = ((a % m) + m) % m;
    while (nr) { long long q = r / nr, tmp;
        tmp = t - q * nt; t = nt; nt = tmp;
        tmp = r - q * nr; r = nr; nr = tmp; }
    if (t < 0) t += m;
    return (int)t;
}
static void decode(int c, int *v) { v[0] = c / (n * n); v[1] = (c / n) % n; v[2] = c % n; }

static void plane_apply(int p, int q, int r, int delta) {
    int P[3], Q[3], R[3], u[3], w[3], nv[3];
    decode(p, P); decode(q, Q); decode(r, R);
    for (int i = 0; i < 3; i++) { u[i] = Q[i] - P[i]; w[i] = R[i] - P[i]; }
    nv[0] = u[1] * w[2] - u[2] * w[1];
    nv[1] = u[2] * w[0] - u[0] * w[2];
    nv[2] = u[0] * w[1] - u[1] * w[0];
    if (!nv[0] && !nv[1] && !nv[2]) { glob += delta; return; }
    int g = gcd(gcd(nv[0], nv[1]), nv[2]);
    for (int i = 0; i < 3; i++) nv[i] /= g;
    int d = nv[0] * P[0] + nv[1] * P[1] + nv[2] * P[2];
    int k = 0;
    for (int i = 1; i < 3; i++) if (iabs(nv[i]) > iabs(nv[k])) k = i;
    int ia = (k + 1) % 3, ib = (k + 2) % 3;
    int A = nv[ia], B = nv[ib], C = nv[k], M = iabs(C);
    int Bm = ((B % M) + M) % M;
    int g2 = gcd(Bm, M); /* gcd(0,M)=M */
    int m = M / g2;
    int inv = modinv(Bm / g2, m);
    int str[3] = { n * n, n, 1 };
    for (int xa = 0; xa < n; xa++) {
        int rhs = d - A * xa;
        int rr = ((rhs % M) + M) % M;
        if (rr % g2) continue;
        int y0 = (int)(((long long)(rr / g2) * inv) % m);
        for (int y = y0; y < n; y += m) {
            int num = rhs - B * y;
            int z = num / C;              /* exact by construction */
            if (z < 0 || z >= n) continue;
            cnt[xa * str[ia] + y * str[ib] + z * str[k]] += delta;
        }
    }
}

static void add_pt(int c) {
    for (int i = 0; i < npts; i++)
        for (int j = i + 1; j < npts; j++) plane_apply(c, pts[i], pts[j], +1);
    inS[c] = npts; pts[npts++] = c;
}
static void rem_pt(int c) {
    int idx = inS[c];
    pts[idx] = pts[--npts]; inS[pts[idx]] = idx; inS[c] = -1;
    for (int i = 0; i < npts; i++)
        for (int j = i + 1; j < npts; j++) plane_apply(c, pts[i], pts[j], -1);
}
static long long viol(int c) { long long k1 = npts - 1; return cnt[c] + glob - k1 * (k1 - 1) / 2; }

static void save(const char *fn) {
    FILE *f = fopen(fn, "a");
    fprintf(f, "%d %d\n", n, npts);
    for (int i = 0; i < npts; i++) { int v[3]; decode(pts[i], v); fprintf(f, "%d %d %d\n", v[0], v[1], v[2]); }
    fclose(f);
}


/* Iterated local search on valid sets (ARW-style): remove r random points, greedily refill
 * with free cells (cnt == 0), accept if size does not drop, else undo. */
static int free_cells(int *buf) {
    int m = 0;
    for (int c = 0; c < N3; c++) if (inS[c] < 0 && cnt[c] + glob == 0) buf[m++] = c;
    return m;
}
static int run_ils(double secs, const char *out) {
    clock_t t0 = clock();
    int *buf = malloc(N3 * sizeof(int));
    int removed[16], added[512];
    int best = npts;
    long long it = 0;
    for (;; it++) {
        if ((it & 15) == 0 && (double)(clock() - t0) / CLOCKS_PER_SEC > secs) break;
        int before = npts;
        int r = 1 + rnd(it % 7 == 0 ? 4 : 2);
        for (int i = 0; i < r; i++) { int x = pts[rnd(npts)]; removed[i] = x; rem_pt(x); t_removed[x] = it; }
        int na = 0;
        for (;;) {
            int m = free_cells(buf);
            /* forbid immediately re-adding a removed point unless nothing else */
            int k = -1, tries = 0;
            while (m > 0 && tries < 8) { int c = buf[rnd(m)]; tries++;
                if (t_removed[c] == it && m > 1 && tries < 8) continue; k = c; break; }
            if (k < 0) break;
            add_pt(k); added[na++] = k;
        }
        if (npts >= before || rnd(1000) < 2) {
            if (npts > best) { best = npts; save(out);
                printf("ils n=%d valid K=%d it=%lld t=%.1fs\n", n, npts, it, (double)(clock() - t0) / CLOCKS_PER_SEC); fflush(stdout); }
        } else {
            for (int i = na - 1; i >= 0; i--) rem_pt(added[i]);
            for (int i = 0; i < r; i++) add_pt(removed[i]);
        }
    }
    printf("done ils n=%d best=%d it=%lld\n", n, best, it);
    return 0;
}


/* Symmetric ILS: S is kept invariant under a group generated by signed coordinate
 * permutations (GENS env, e.g. "c3" or "c3,s"). Moves add/remove whole orbits. */
static int ngrp = 1;
static int grp[48][6]; /* perm[3], flip[3] */
static int apply_g(const int *g, int c) {
    int v[3], w[3]; decode(c, v);
    for (int i = 0; i < 3; i++) { int t = v[g[i]]; w[i] = g[3 + i] ? n - 1 - t : t; }
    return w[0] * n * n + w[1] * n + w[2];
}
static void add_gen(const int *g) {
    /* closure by repeated products */
    int changed = 1;
    memcpy(grp[0], (int[]){0, 1, 2, 0, 0, 0}, sizeof(grp[0]));
    if (ngrp < 1) ngrp = 1;
    int cand[6]; memcpy(cand, g, sizeof(cand));
    (void)cand;
    int list[48][6]; int nl = ngrp; memcpy(list, grp, sizeof(int) * 6 * ngrp);
    memcpy(list[nl++], g, sizeof(int) * 6);
    while (changed) { changed = 0;
        for (int a = 0; a < nl; a++) for (int b = 0; b < nl; b++) {
            int h[6]; /* (list[a] o list[b])(v)_i = A applied to (B v) */
            for (int i = 0; i < 3; i++) { int j = list[a][i]; h[i] = list[b][j]; h[3 + i] = list[a][3 + i] ^ list[b][3 + j]; }
            int dup = 0; for (int k = 0; k < nl; k++) if (!memcmp(list[k], h, sizeof(h))) { dup = 1; break; }
            if (!dup && nl < 48) { memcpy(list[nl++], h, sizeof(h)); changed = 1; }
        } }
    memcpy(grp, list, sizeof(int) * 6 * nl); ngrp = nl;
}
static int orbit(int c, int *o) {
    int m = 0;
    for (int k = 0; k < ngrp; k++) { int d = apply_g(grp[k], c), dup = 0;
        for (int j = 0; j < m; j++) if (o[j] == d) dup = 1;
        if (!dup) o[m++] = d; }
    return m;
}
static int try_add_orbit(int c) { /* returns 1 and keeps it if the whole orbit fits */
    int o[48], m = orbit(c, o), k;
    for (k = 0; k < m; k++) { if (inS[o[k]] >= 0 || cnt[o[k]] + glob != 0) break; add_pt(o[k]); }
    if (k == m) return 1;
    for (int j = k - 1; j >= 0; j--) rem_pt(o[j]);
    return 0;
}
static int run_sym(double secs, const char *out) {
    clock_t t0 = clock();
    int *buf = malloc(N3 * sizeof(int));
    int *bad = calloc(N3, sizeof(int));
    int remc[64], nrem, addc[512], nadd;
    int best = npts; long long it = 0;
    for (;; it++) {
        if ((it & 7) == 0 && (double)(clock() - t0) / CLOCKS_PER_SEC > secs) break;
        int before = npts, r = 1 + rnd(it % 5 == 0 ? 3 : 1);
        nrem = 0;
        for (int i = 0; i < r && npts; i++) { int x = pts[rnd(npts)], o[48], m = orbit(x, o);
            for (int j = 0; j < m; j++) { rem_pt(o[j]); remc[nrem++] = o[j]; t_removed[o[j]] = it; } }
        nadd = 0;
        for (;;) {
            int mfree = 0;
            for (int c = 0; c < N3; c++) if (inS[c] < 0 && cnt[c] + glob == 0 && bad[c] != it + 1) buf[mfree++] = c;
            int ok = 0;
            while (mfree > 0) { int i = rnd(mfree), c = buf[i]; buf[i] = buf[--mfree];
                if (inS[c] >= 0 || cnt[c] + glob != 0) continue;
                if (t_removed[c] == it && rnd(4)) continue;
                int o[48], m = orbit(c, o);
                if (try_add_orbit(c)) { for (int j = 0; j < m; j++) addc[nadd++] = o[j]; ok = 1; break; }
                for (int j = 0; j < m; j++) bad[o[j]] = it + 1; }
            if (!ok) break;
        }
        if (npts >= before || rnd(1000) < 2) {
            if (npts > best) { best = npts; save(out);
                printf("sym n=%d g=%d valid K=%d it=%lld t=%.1fs\n", n, ngrp, npts, it, (double)(clock() - t0) / CLOCKS_PER_SEC); fflush(stdout); }
        } else {
            for (int i = nadd - 1; i >= 0; i--) rem_pt(addc[i]);
            for (int i = 0; i < nrem; i++) add_pt(remc[i]);
        }
    }
    printf("done sym n=%d g=%d best=%d it=%lld\n", n, ngrp, best, it);
    return 0;
}

int main(int argc, char **argv) {
    if (argc < 6) { fprintf(stderr, "usage: n K seed seconds outfile [init]\n"); return 2; }
    n = atoi(argv[1]); K = atoi(argv[2]); rng ^= (unsigned long long)atoll(argv[3]) * 2654435761ULL;
    for (int i = 0; i < 20; i++) xr();
    double secs = atof(argv[4]); const char *out = argv[5];
    N3 = n * n * n;
    cnt = calloc(N3, sizeof(int)); inS = malloc(N3 * sizeof(int));
    tabu_add = calloc(N3, sizeof(long long)); tabu_rem = calloc(N3, sizeof(long long));
    for (int i = 0; i < N3; i++) inS[i] = -1;
    t_added = calloc(N3, sizeof(long long)); t_removed = calloc(N3, sizeof(long long));
    if (getenv("AGE")) AGE = atoi(getenv("AGE"));
    if (argc > 6) {
        FILE *f = fopen(argv[6], "r"); int nn, kk;
        if (f && fscanf(f, "%d %d", &nn, &kk) == 2 && nn == n) {
            for (int i = 0; i < kk && npts < K; i++) { int x, y, z;
                if (fscanf(f, "%d %d %d", &x, &y, &z) != 3) break;
                int c = x * n * n + y * n + z; if (inS[c] < 0) add_pt(c); }
        }
        if (f) fclose(f);
    }
    while (npts < K) { int c = rnd(N3); if (inS[c] < 0) add_pt(c); }
    if (getenv("GENS")) {
        char *gs = getenv("GENS");
        grp[0][0] = 0; grp[0][1] = 1; grp[0][2] = 2; grp[0][3] = grp[0][4] = grp[0][5] = 0; ngrp = 1;
        int c3[6] = {1, 2, 0, 0, 0, 0};          /* (x,y,z) -> (y,z,x) */
        int s2[6] = {1, 0, 2, 1, 1, 1};          /* (x,y,z) -> (n-1-y, n-1-x, n-1-z) */
        int r2[6] = {0, 1, 2, 1, 1, 0};          /* 180 deg about z axis */
        int e2[6] = {1, 0, 2, 0, 0, 1};          /* (x,y,z) -> (y, x, n-1-z) */
        if (strstr(gs, "c3")) add_gen(c3);
        if (strstr(gs, "s2")) add_gen(s2);
        if (strstr(gs, "r2")) add_gen(r2);
        if (strstr(gs, "e2")) add_gen(e2);
        /* start empty (init ignored) */
        while (npts) rem_pt(pts[0]);
        return run_sym(secs, out);
    }
    if (getenv("ILS")) { /* start from a valid set: greedy fill from the init points */
        int *buf = malloc(N3 * sizeof(int));
        /* drop conflicted points until valid, then fill */
        for (;;) { int bad = -1; for (int i = 0; i < npts; i++) if (viol(pts[i]) > 0) { bad = pts[i]; break; }
                   if (bad < 0) break; rem_pt(bad); }
        for (;;) { int m = free_cells(buf); if (!m) break; add_pt(buf[rnd(m)]); }
        save(out);
        printf("ils start K=%d\n", npts);
        return run_ils(secs, out);
    }
    clock_t t0 = clock();
    long long step = 0, best = -1;
    int bestK = 0;
    for (;; step++) {
        if ((step & 255) == 0 && (double)(clock() - t0) / CLOCKS_PER_SEC > secs) break;
        /* conflicted points */
        long long tot = 0, mx = -1; int cand[512], nc = 0, xsel = -1, nmx = 0;
        for (int i = 0; i < npts; i++) {
            long long v = viol(pts[i]); tot += v;
            if (v > 0 && tabu_rem[pts[i]] <= step) {
                cand[nc++] = pts[i];
                if (v > mx) { mx = v; xsel = pts[i]; nmx = 1; }
                else if (v == mx) { if (AGE) { if (t_added[pts[i]] < t_added[xsel]) xsel = pts[i]; }
                                    else if (rnd(++nmx) == 0) xsel = pts[i]; }
            }
        }
        tot /= 4;
        if (best < 0 || tot < best) { best = tot; }
        if (tot == 0) {
            save(out);
            if (npts > bestK) { bestK = npts;
                printf("n=%d valid K=%d step=%lld t=%.1fs\n", n, npts, step, (double)(clock() - t0) / CLOCKS_PER_SEC); fflush(stdout); }
            /* grow: add the cell with minimal count */
            long long bv = -1; int yb = -1, nt = 0;
            for (int c = 0; c < N3; c++) if (inS[c] < 0) {
                long long v = cnt[c] + glob;
                if (bv < 0 || v < bv) { bv = v; yb = c; nt = 1; } else if (v == bv && rnd(++nt) == 0) yb = c; }
            add_pt(yb); K = npts; best = -1;
            continue;
        }
        if (AGE && nc) { /* keep oldest max-viol choice, small random walk */ if (rnd(100) < 10) xsel = cand[rnd(nc)]; }
        else if (nc == 0) { /* all conflicted are tabu: pick a random point in S */
            xsel = pts[rnd(npts)];
        } else if (rnd(100) < 30) xsel = cand[rnd(nc)];
        rem_pt(xsel);
        tabu_add[xsel] = step + 5 + rnd(10); t_removed[xsel] = step;
        long long bv = -1; int yb = -1, nt = 0;
        for (int c = 0; c < N3; c++) if (inS[c] < 0 && tabu_add[c] <= step) {
            long long v = cnt[c] + glob;
            if (bv < 0 || v < bv) { bv = v; yb = c; nt = 1; }
            else if (v == bv) { if (AGE) { if (t_removed[c] < t_removed[yb] || (t_removed[c] == t_removed[yb] && rnd(++nt) == 0)) yb = c; }
                                else if (rnd(++nt) == 0) yb = c; } }
        add_pt(yb); t_added[yb] = step;
        tabu_rem[yb] = step + 2 + rnd(3);
        if ((step % 200000) == 0 && step) { printf("  step=%lld K=%d tot=%lld min_tot=%lld\n", step, npts, tot, best); fflush(stdout); }
    }
    printf("done n=%d bestK=%d steps=%lld lastK=%d min_tot_at_lastK=%lld\n", n, bestK, step, npts, best);
    return 0;
}
