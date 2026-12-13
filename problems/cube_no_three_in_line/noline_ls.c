/* Tabu / min-conflicts local search for large no-three-in-line sets in {0..n-1}^3.
 *
 * cnt[c] = number of unordered pairs {p, q} of S, both != c, whose line passes through c.
 * For x in S, cnt[x] is the number of collinear triples of S containing x; adding a cell
 * y not in S creates exactly cnt[y] new collinear triples. Keeps |S| = K and minimizes the
 * number of collinear triples; when it reaches 0 the set is saved and K grows by one.
 * Integer-only. Every saved set is re-checked by verify.py anyway.
 *
 * usage: noline_ls n K seed seconds outfile [initfile]
 *   env ILS=1: iterated local search on valid sets (drop r points, greedily refill).
 * outfile gets "n K" then K lines "x y z" each time a valid set of a new size is found.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

static int n, N3, K;
static int *cnt, *inS;
static int pts[4096];
static int npts;
static long long *tabu_add, *tabu_rem, *t_removed;
static unsigned long long rng = 88172645463325252ULL;

static unsigned long long xr(void) { rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17; return rng; }
static int rnd(int m) { return (int)(xr() % (unsigned long long)m); }
static int iabs(int a) { return a < 0 ? -a : a; }
static int gcd(int a, int b) { a = iabs(a); b = iabs(b); while (b) { int t = a % b; a = b; b = t; } return a; }
static void decode(int c, int *v) { v[0] = c / (n * n); v[1] = (c / n) % n; v[2] = c % n; }
static int inr(const int *v) { return v[0] >= 0 && v[0] < n && v[1] >= 0 && v[1] < n && v[2] >= 0 && v[2] < n; }

/* add delta to cnt of every grid cell on line ab other than a and b */
static void line_apply(int a, int b, int delta) {
    int A[3], B[3], d[3], v[3];
    decode(a, A); decode(b, B);
    for (int i = 0; i < 3; i++) d[i] = B[i] - A[i];
    int g = gcd(gcd(d[0], d[1]), d[2]);
    for (int i = 0; i < 3; i++) d[i] /= g;
    for (int s = -1; s <= 1; s += 2) {
        for (int i = 0; i < 3; i++) v[i] = A[i] + s * d[i];
        while (inr(v)) {
            int c = v[0] * n * n + v[1] * n + v[2];
            if (c != b) cnt[c] += delta;
            for (int i = 0; i < 3; i++) v[i] += s * d[i];
        }
    }
}
static void add_pt(int c) {
    for (int i = 0; i < npts; i++) line_apply(c, pts[i], +1);
    inS[c] = npts; pts[npts++] = c;
}
static void rem_pt(int c) {
    int idx = inS[c];
    pts[idx] = pts[--npts]; inS[pts[idx]] = idx; inS[c] = -1;
    for (int i = 0; i < npts; i++) line_apply(c, pts[i], -1);
}
static void save(const char *fn) {
    FILE *f = fopen(fn, "a");
    fprintf(f, "%d %d\n", n, npts);
    for (int i = 0; i < npts; i++) { int v[3]; decode(pts[i], v); fprintf(f, "%d %d %d\n", v[0], v[1], v[2]); }
    fclose(f);
}
static int free_cells(int *buf) {
    int m = 0;
    for (int c = 0; c < N3; c++) if (inS[c] < 0 && cnt[c] == 0) buf[m++] = c;
    return m;
}

static int run_ils(double secs, const char *out) {
    clock_t t0 = clock();
    int *buf = malloc(N3 * sizeof(int));
    int removed[16], added[4096];
    int best = npts;
    long long it = 0;
    for (;; it++) {
        if ((it & 15) == 0 && (double)(clock() - t0) / CLOCKS_PER_SEC > secs) break;
        int before = npts, r = 1 + rnd(it % 7 == 0 ? 5 : 2);
        for (int i = 0; i < r; i++) { int x = pts[rnd(npts)]; removed[i] = x; rem_pt(x); t_removed[x] = it; }
        int na = 0;
        for (;;) {
            int m = free_cells(buf), k = -1;
            for (int tries = 0; m > 0 && tries < 8; tries++) {
                int c = buf[rnd(m)];
                if (t_removed[c] == it && m > 1 && tries < 7) continue;
                k = c; break;
            }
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

/* Symmetric ILS (env GENS, e.g. "inv" or "c3,inv"): S stays invariant under the group generated
 * by the named signed coordinate permutations; moves remove and add whole orbits. */
static int ngrp = 1;
static int grp[48][6]; /* perm[3], flip[3]: w_i = flip_i ? n-1-v[perm_i] : v[perm_i] */
static int apply_g(const int *g, int c) {
    int v[3], w[3]; decode(c, v);
    for (int i = 0; i < 3; i++) { int t = v[g[i]]; w[i] = g[3 + i] ? n - 1 - t : t; }
    return w[0] * n * n + w[1] * n + w[2];
}
static void add_gen(const int *g) {
    int list[48][6], nl = ngrp, changed = 1;
    memcpy(list, grp, sizeof(int) * 6 * ngrp);
    memcpy(list[nl++], g, sizeof(int) * 6);
    while (changed) { changed = 0;
        for (int a = 0; a < nl; a++) for (int b = 0; b < nl; b++) {
            int h[6];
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
static int try_add_orbit(int c) {
    int o[48], m = orbit(c, o), k;
    for (k = 0; k < m; k++) { if (inS[o[k]] >= 0 || cnt[o[k]] != 0) break; add_pt(o[k]); }
    if (k == m) return 1;
    for (int j = k - 1; j >= 0; j--) rem_pt(o[j]);
    return 0;
}
static int run_sym(double secs, const char *out) {
    clock_t t0 = clock();
    int *buf = malloc(N3 * sizeof(int));
    long long *bad = calloc(N3, sizeof(long long));
    int remc[512], nrem, addc[4096], nadd;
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
            for (int c = 0; c < N3; c++) if (inS[c] < 0 && cnt[c] == 0 && bad[c] != it + 1) buf[mfree++] = c;
            int ok = 0;
            while (mfree > 0) { int i = rnd(mfree), c = buf[i]; buf[i] = buf[--mfree];
                if (inS[c] >= 0 || cnt[c] != 0) continue;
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
    if (K > 4000 || N3 > 4096 * 64) { fprintf(stderr, "too large\n"); return 2; }
    cnt = calloc(N3, sizeof(int)); inS = malloc(N3 * sizeof(int));
    tabu_add = calloc(N3, sizeof(long long)); tabu_rem = calloc(N3, sizeof(long long));
    t_removed = calloc(N3, sizeof(long long));
    for (int i = 0; i < N3; i++) inS[i] = -1;
    if (argc > 6) {
        FILE *f = fopen(argv[6], "r"); int nn, kk;
        if (f && fscanf(f, "%d %d", &nn, &kk) == 2 && nn == n) {
            for (int i = 0; i < kk && npts < K; i++) { int x, y, z;
                if (fscanf(f, "%d %d %d", &x, &y, &z) != 3) break;
                int c = x * n * n + y * n + z; if (inS[c] < 0) add_pt(c); }
        }
        if (f) fclose(f);
    }
    if (getenv("GENS")) {
        char *gs = getenv("GENS");
        int id[6] = {0, 1, 2, 0, 0, 0}; memcpy(grp[0], id, sizeof(id)); ngrp = 1;
        int c3[6] = {1, 2, 0, 0, 0, 0};   /* (x,y,z) -> (y,z,x) */
        int inv[6] = {0, 1, 2, 1, 1, 1};  /* point reflection through the centre */
        int r2[6] = {0, 1, 2, 1, 1, 0};   /* half turn about the z axis */
        int sw[6] = {1, 0, 2, 0, 0, 0};   /* (x,y,z) -> (y,x,z) */
        int r4[6] = {1, 0, 2, 1, 0, 0};   /* quarter turn about z: (x,y,z) -> (n-1-y, x, z) */
        if (strstr(gs, "c3")) add_gen(c3);
        if (strstr(gs, "inv")) add_gen(inv);
        if (strstr(gs, "r2")) add_gen(r2);
        if (strstr(gs, "sw")) add_gen(sw);
        if (strstr(gs, "r4")) add_gen(r4);
        while (npts) rem_pt(pts[0]);
        return run_sym(secs, out);
    }
    if (getenv("ILS")) {
        int *buf = malloc(N3 * sizeof(int));
        for (;;) { int bad = -1; for (int i = 0; i < npts; i++) if (cnt[pts[i]] > 0) { bad = pts[i]; break; }
                   if (bad < 0) break; rem_pt(bad); }
        for (;;) { int m = free_cells(buf); if (!m) break; add_pt(buf[rnd(m)]); }
        printf("ils start K=%d\n", npts);
        return run_ils(secs, out);
    }
    while (npts < K) { int c = rnd(N3); if (inS[c] < 0) add_pt(c); }
    clock_t t0 = clock();
    long long step = 0, best = -1;
    int bestK = 0;
    for (;; step++) {
        if ((step & 255) == 0 && (double)(clock() - t0) / CLOCKS_PER_SEC > secs) break;
        long long tot = 0, mx = -1; int cand[4096], nc = 0, xsel = -1, nmx = 0;
        for (int i = 0; i < npts; i++) {
            long long v = cnt[pts[i]]; tot += v;
            if (v > 0 && tabu_rem[pts[i]] <= step) {
                cand[nc++] = pts[i];
                if (v > mx) { mx = v; xsel = pts[i]; nmx = 1; }
                else if (v == mx && rnd(++nmx) == 0) xsel = pts[i];
            }
        }
        tot /= 3;
        if (best < 0 || tot < best) best = tot;
        if (tot == 0) {
            save(out);
            if (npts > bestK) { bestK = npts;
                printf("n=%d valid K=%d step=%lld t=%.1fs\n", n, npts, step, (double)(clock() - t0) / CLOCKS_PER_SEC); fflush(stdout); }
            long long bv = -1; int yb = -1, nt = 0;
            for (int c = 0; c < N3; c++) if (inS[c] < 0) {
                long long v = cnt[c];
                if (bv < 0 || v < bv) { bv = v; yb = c; nt = 1; } else if (v == bv && rnd(++nt) == 0) yb = c; }
            add_pt(yb); K = npts; best = -1;
            continue;
        }
        if (nc == 0) xsel = pts[rnd(npts)];
        else if (rnd(100) < 30) xsel = cand[rnd(nc)];
        rem_pt(xsel);
        tabu_add[xsel] = step + 5 + rnd(10); t_removed[xsel] = step;
        long long bv = -1; int yb = -1, nt = 0;
        for (int c = 0; c < N3; c++) if (inS[c] < 0 && tabu_add[c] <= step) {
            long long v = cnt[c];
            if (bv < 0 || v < bv) { bv = v; yb = c; nt = 1; }
            else if (v == bv && rnd(++nt) == 0) yb = c; }
        add_pt(yb);
        tabu_rem[yb] = step + 2 + rnd(3);
        if ((step % 1000000) == 0 && step) { printf("  step=%lld K=%d tot=%lld min_tot=%lld\n", step, npts, tot, best); fflush(stdout); }
    }
    printf("done n=%d bestK=%d steps=%lld lastK=%d min_tot_at_lastK=%lld\n", n, bestK, step, npts, best);
    return 0;
}
