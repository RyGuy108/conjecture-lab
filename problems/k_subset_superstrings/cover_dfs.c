/* Randomized DFS for linear P_k^n-covers of length C(n,k)+k-1+W: a string starting with
 * 0..k-1 in which at most W windows are "wasted" (repeat a symbol or repeat a covered subset).
 * Usage: cover_dfs n k W seed node_limit restarts
 * Prints the cover on success. Search heuristic only; verify.py re-checks every output. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

static int n, k, W, L, total;
static int s[8192];
static unsigned char used[1 << 13];
static int need[16]; /* uncovered subsets containing each letter */
static long long nodes, node_limit;
static uint64_t rs;
static uint64_t rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }

static int dfs(int p, int covered, int waste) {
    if (covered == total) return 1;
    if (++nodes > node_limit) return -1;
    if (p >= L) return 0;
    if (total - covered > L - p) return 0;
    /* letter bound: each letter a needs need[a] more windows containing it; a future
       occurrence lies in <= k windows, and the last k-1 placed symbols still lie in some. */
    int rem = L - p;
    for (int a = 0; a < n; a++) {
        if (!need[a]) continue;
        int carry = 0;
        for (int j = 1; j < k && p - j >= 0; j++) if (s[p - j] == a) { carry = k - j; break; }
        if (need[a] > carry + k * ((rem + 0) / 1) ) return 0; /* weak */
    }
    int cand[16], cov[16], nc = 0, ncov = 0;
    int order[16];
    for (int a = 0; a < n; a++) order[a] = a;
    for (int i = n - 1; i > 0; i--) { int j = rnd() % (i + 1); int t = order[i]; order[i] = order[j]; order[j] = t; }
    /* covering moves first, then wasting moves */
    for (int ii = 0; ii < n; ii++) {
        int a = order[ii];
        int mk = 1 << a, inj = 1;
        for (int j = 1; j < k; j++) { int b = s[p - j]; if (mk >> b & 1) { inj = 0; } mk |= 1 << b; }
        if (inj && !used[mk]) cov[ncov++] = a; else cand[nc++] = a;
    }
    for (int i = 0; i < ncov; i++) {
        int a = cov[i]; s[p] = a;
        int mk = 0; for (int j = 0; j < k; j++) mk |= 1 << s[p - j];
        used[mk] = 1;
        for (int j = 0; j < n; j++) if (mk >> j & 1) need[j]--;
        int r = dfs(p + 1, covered + 1, waste);
        if (r) return r;
        used[mk] = 0;
        for (int j = 0; j < n; j++) if (mk >> j & 1) need[j]++;
    }
    if (waste < W) {
        for (int i = 0; i < nc; i++) {
            s[p] = cand[i];
            int r = dfs(p + 1, covered, waste + 1);
            if (r) return r;
        }
    }
    return 0;
}

int main(int argc, char **argv) {
    n = atoi(argv[1]); k = atoi(argv[2]); W = atoi(argv[3]);
    rs = strtoull(argv[4], 0, 10) * 2654435761ULL + 88172645463325252ULL;
    node_limit = atoll(argv[5]); long long restarts = atoll(argv[6]);
    total = 0; for (int x = 0; x < (1 << n); x++) if (__builtin_popcount(x) == k) total++;
    L = total + k - 1 + W;
    for (long long r = 0; r < restarts; r++) {
        memset(used, 0, sizeof used);
        for (int a = 0; a < n; a++) need[a] = 0;
        for (int x = 0; x < (1 << n); x++) if (__builtin_popcount(x) == k) for (int a = 0; a < n; a++) if (x >> a & 1) need[a]++;
        for (int i = 0; i < k; i++) s[i] = i;
        used[(1 << k) - 1] = 1; for (int a = 0; a < k; a++) need[a]--;
        nodes = 0;
        int res = dfs(k, 1, 0);
        if (res == 1) {
            fprintf(stderr, "found after %lld restarts, L=%d\n", r, L);
            for (int i = 0; i < L; i++) putchar(s[i] < 10 ? '0' + s[i] : 'a' + s[i] - 10);
            putchar('\n'); return 0;
        }
        if (res == 0) { fprintf(stderr, "exhausted (complete search) at restart %lld\n", r); return 1; }
    }
    fprintf(stderr, "not found\n"); return 1;
}
