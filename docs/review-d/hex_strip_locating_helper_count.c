/* Reviewer's own column DP for locating-dominating sets of the strip H_k, written from the definitions.
 * Vertices (i,x), 0<=i<k; horizontal edges always; vertical edge (i,x)-(i+1,x) iff i+x is odd.
 * LD: every vertex outside S has a neighbour in S, and no vertex of S is the only S-neighbour of two outside vertices
 * (the grid has no 4-cycle). Integer arithmetic only.
 *
 * State after choosing S on column x (parity of x kept), one code per row for v=(i,x):
 *   0 v in S, no private vertex so far      1 v in S, has one
 *   2 v out, no S-neighbour yet             3 v out, only S-neighbour so far is the left one, which is free
 *   4 v out, the left one, already taken    5 v out, only the vertical one        6 v out, two or more
 *
 * modes:
 *   lower K P Q      is there a cycle with mean |S| per column below K*P/Q ?  prints HOLDS or FAILS
 *   cycle K L        least |S| over all LD sets of period L (L even)
 *   trap  K N A      least number of defects in the trapezoid {(i,x): A+i <= x <= A+2N-2-i}
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

static int K, NS, pw[12];

static int vpartner(int i, int x) { /* row joined to (i,x) by a vertical edge, or -1 */
    if ((i + x) & 1) return i + 1 < K ? i + 1 : -1;
    return i - 1 >= 0 ? i - 1 : -1;
}

static int inT(int i, int x, int N, int A) { return x >= A + i && x <= A + 2 * N - 2 - i; }

/* From code (column of parity par) choose bits b for the next column. Returns the new code, or -1.
 * If cost != NULL, adds the defects of T decided by this step (x = the true index of the old column). */
static int step(int code, int par, int b, int *cost, int x, int N, int A) {
    int c[12], inS[12], fl[12], i, out = 0, cs = 0;
    for (i = 0; i < K; i++) {
        c[i] = code / pw[i] % 7;
        inS[i] = c[i] <= 1;
        fl[i] = c[i] == 1;
    }
    for (i = 0; i < K; i++)
        if (c[i] == 5) {
            int j = vpartner(i, par);
            if (j < 0 || !inS[j]) return -1;
        }
    int nf[12] = {0};
    for (i = 0; i < K; i++) {
        if (inS[i]) continue;
        int right = (b >> i) & 1;
        int known = c[i] == 2 ? 0 : (c[i] == 6 ? 2 : 1);
        int total = known + right;
        if (total == 0) return -1;
        if (cost && total >= 3 && inT(i, x, N, A)) cs++;
        if (total != 1) continue;
        if (right) { /* private to (i,x+1) */
            nf[i] = 1;
            if (cost && inT(i, x + 1, N, A)) cs--;
        } else if (c[i] == 3) {
            if (cost && inT(i, x - 1, N, A)) cs--;
        } else if (c[i] == 4) {
            return -1;
        } else { /* c==5 */
            int j = vpartner(i, par);
            if (fl[j]) return -1;
            fl[j] = 1;
            if (cost && inT(j, x, N, A)) cs--;
        }
    }
    for (i = 0; i < K; i++) {
        if (cost && inS[i]) {
            int j = vpartner(i, par);
            if (inT(i, x, N, A)) cs += 4 - (2 + (j >= 0)) + (j >= 0 && inS[j]);
            if ((b >> i) & 1) cs += inT(i, x, N, A) + inT(i, x + 1, N, A);
        }
        int nc;
        if ((b >> i) & 1) {
            nc = nf[i];
        } else {
            int j = vpartner(i, par ^ 1);
            int v = j >= 0 && ((b >> j) & 1);
            if (inS[i] && v) nc = 6;
            else if (inS[i]) nc = fl[i] ? 4 : 3;
            else if (v) nc = 5;
            else nc = 2;
        }
        out += nc * pw[i];
    }
    if (cost) *cost = cs;
    return out;
}

static int bitsS(int code) {
    int i, n = 0;
    for (i = 0; i < K; i++) n += code / pw[i] % 7 <= 1;
    return n;
}

static int lower(long P, long Q) {
    int total = 2 * NS; /* node = 2*code + parity */
    char *live = malloc(total), *next = malloc(total);
    memset(live, 1, total);
    long count = total, prev = -1;
    while (count != prev) { /* forward images until stable: the states with an infinite past */
        prev = count;
        memset(next, 0, total);
        for (int s = 0; s < total; s++) {
            if (!live[s]) continue;
            for (int b = 0; b < (1 << K); b++) {
                int t = step(s / 2, s % 2, b, NULL, 0, 0, 0);
                if (t >= 0) next[2 * t + (s % 2 ^ 1)] = 1;
            }
        }
        count = 0;
        for (int s = 0; s < total; s++) { live[s] = live[s] && next[s]; count += live[s]; }
    }
    int *id = malloc(sizeof(int) * total), *node = malloc(sizeof(int) * count);
    long n = 0;
    for (int s = 0; s < total; s++) { id[s] = -1; if (live[s]) { id[s] = (int)n; node[n++] = s; } }
    long *off = malloc(sizeof(long) * (n + 1)), m = 0, cap = 1 << 22;
    int *to = malloc(sizeof(int) * cap);
    for (long u = 0; u < n; u++) {
        off[u] = m;
        int s = node[u];
        for (int b = 0; b < (1 << K); b++) {
            int t = step(s / 2, s % 2, b, NULL, 0, 0, 0);
            if (t < 0) continue;
            int v = id[2 * t + (s % 2 ^ 1)];
            if (v < 0) continue;
            if (m == cap) { cap *= 2; to = realloc(to, sizeof(int) * cap); if (!to) { puts("NOMEM"); exit(2); } }
            to[m++] = v;
        }
    }
    off[n] = m;
    fprintf(stderr, "states %ld edges %ld\n", n, m);
    long *h = calloc(n, sizeof(long)), *w = malloc(sizeof(long) * n);
    int *par = malloc(sizeof(int) * n), *mark = malloc(sizeof(int) * n);
    for (long u = 0; u < n; u++) { w[u] = Q * bitsS(node[u] / 2) - P * K; par[u] = -1; }
    for (int sweep = 1;; sweep++) {
        int changed = 0;
        for (long u = 0; u < n; u++)
            for (long e = off[u]; e < off[u + 1]; e++) {
                int v = to[e];
                if (h[u] + w[v] < h[v]) { h[v] = h[u] + w[v]; par[v] = (int)u; changed = 1; }
            }
        if (!changed) { printf("HOLDS sweeps=%d states=%ld\n", sweep, n); return 0; }
        if (sweep % 16 == 0) { /* a cycle among the predecessor links is a cycle of negative weight */
            memset(mark, 0, sizeof(int) * n);
            for (long u = 0; u < n; u++) {
                long v = u;
                while (v >= 0 && !mark[v]) { mark[v] = (int)u + 1; v = par[v]; }
                if (v >= 0 && mark[v] == (int)u + 1) {
                    long sum = 0, len = 0, z = v;
                    do { sum += bitsS(node[z] / 2); len++; z = par[z]; } while (z != v);
                    if (Q * sum - P * K * len < 0) { printf("FAILS period=%ld size=%ld\n", len, sum); return 0; }
                }
            }
        }
        if (sweep > 200000) { puts("UNDECIDED"); return 2; }
    }
}

static void cycle(int L) {
    int total = 2 * NS, best = 1 << 28;
    int *cur = malloc(sizeof(int) * NS), *nxt = malloc(sizeof(int) * NS);
    for (int s0 = 0; s0 < total; s0 += 2) { /* closed walks starting at an even column */
        for (int i = 0; i < NS; i++) cur[i] = 1 << 28;
        cur[s0 / 2] = 0;
        for (int x = 0; x < L; x++) {
            for (int i = 0; i < NS; i++) nxt[i] = 1 << 28;
            for (int s = 0; s < NS; s++) {
                if (cur[s] >= best) continue;
                for (int b = 0; b < (1 << K); b++) {
                    int t = step(s, x & 1, b, NULL, 0, 0, 0);
                    if (t < 0) continue;
                    int c = cur[s] + __builtin_popcount(b);
                    if (c < nxt[t]) nxt[t] = c;
                }
            }
            int *tmp = cur; cur = nxt; nxt = tmp;
        }
        if (cur[s0 / 2] < best) best = cur[s0 / 2];
    }
    printf("%d\n", best);
}

static void trap(int N, int A) {
    int x0 = A - 5, x1 = A + 2 * N + 2;
    if (x0 & 1) x0--;
    short *cur = malloc(sizeof(short) * NS), *nxt = malloc(sizeof(short) * NS);
    for (int i = 0; i < NS; i++) cur[i] = 0;
    for (int x = x0; x < x1; x++) {
        for (int i = 0; i < NS; i++) nxt[i] = 30000;
        for (int s = 0; s < NS; s++) {
            if (cur[s] >= 30000) continue;
            for (int b = 0; b < (1 << K); b++) {
                int cost = 0;
                int t = step(s, ((x % 2) + 2) % 2, b, &cost, x, N, A);
                if (t < 0) continue;
                int c = cur[s] + cost;
                if (c < nxt[t]) nxt[t] = (short)c;
            }
        }
        short *tmp = cur; cur = nxt; nxt = tmp;
    }
    int best = 30000;
    for (int i = 0; i < NS; i++) if (cur[i] < best) best = cur[i];
    printf("%d\n", best);
}

int main(int argc, char **argv) {
    if (argc < 3) return 2;
    K = atoi(argv[2]);
    if (K < 1 || K > 9) return 2;
    pw[0] = 1;
    for (int i = 1; i <= K; i++) pw[i] = pw[i - 1] * 7;
    NS = pw[K];
    if (!strcmp(argv[1], "lower") && argc == 5) return lower(atol(argv[3]), atol(argv[4]));
    if (!strcmp(argv[1], "cycle") && argc == 4) { cycle(atoi(argv[3])); return 0; }
    if (!strcmp(argv[1], "trap") && argc == 5) { trap(atoi(argv[3]), atoi(argv[4])); return 0; }
    return 2;
}
