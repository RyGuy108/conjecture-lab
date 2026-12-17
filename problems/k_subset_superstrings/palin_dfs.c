/* Randomized DFS for linear P_k^n-covers of length L with a reversal symmetry:
 * s[L-1-i] = g(s[i]) for an involution g. Window p and window L-k-p then cover S and g(S), so
 * only the first half is searched; it must reach every <g>-orbit of k-subsets.
 * Usage: palin_dfs n k L seed node_limit restarts g0 ... g_{n-1}
 * Prints the cover on success. Search heuristic only; verify.py re-checks every output. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

static int n, k, L, H, norb, npairs;
static int g[16], s[8192], orbit_of[1 << 13];
static unsigned char used[1 << 13];
static long long nodes, node_limit;
static uint64_t rs;
static uint64_t rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static int gm(int x) { int y = 0; for (int i = 0; i < n; i++) if (x >> i & 1) y |= 1 << g[i]; return y; }
static int sym(int q) { return q < H ? s[q] : g[s[L - 1 - q]]; }

/* checked windows so far: p = 0..p_done-1 */
static int dfs(int q, int covered, int pairs_used) {
    if (++nodes > node_limit) return -1;
    if (q == H) {
        int lastp = (L - k) / 2; /* windows p <= lastp are the representatives */
        int marked[64], nm = 0, cov = covered;
        for (int p = H - k + 1; p <= lastp; p++) {
            if (p < 0) continue;
            int mk = 0, inj = 1;
            for (int j = 0; j < k; j++) { int b = 1 << sym(p + j); if (mk & b) inj = 0; mk |= b; }
            if (inj && !used[orbit_of[mk]]) { used[orbit_of[mk]] = 1; marked[nm++] = orbit_of[mk]; cov++; }
        }
        for (int i = 0; i < nm; i++) used[marked[i]] = 0;
        return cov == norb;
    }
    /* pruning: orbits left <= representative windows left */
    int lastp = (L - k) / 2;
    int windows_left = lastp - (q - k + 1) + 1; /* windows p >= q-k+1 not yet placed */
    if (q < k - 1) windows_left = lastp + 1;
    if (norb - covered > windows_left) return 0;
    int cand[16];
    for (int a = 0; a < n; a++) cand[a] = a;
    for (int i = n - 1; i > 0; i--) { int j = rnd() % (i + 1); int t = cand[i]; cand[i] = cand[j]; cand[j] = t; }
    int pass;
    for (pass = 0; pass < 2; pass++) {
        for (int ci = 0; ci < n; ci++) {
            int a = cand[ci];
            if ((L & 1) && q == H - 1 && g[a] != a) continue; /* middle symbol fixed by g */
            s[q] = a;
            if (q >= k - 1) {
                int mk = 0, inj = 1;
                for (int j = 0; j < k; j++) { int b = 1 << s[q - j]; if (mk & b) inj = 0; mk |= b; }
                int good = inj && !used[orbit_of[mk]];
                if (pass == 0 && !good) continue;
                if (pass == 1 && good) continue;
                if (good) {
                    used[orbit_of[mk]] = 1;
                    int r = dfs(q + 1, covered + 1, pairs_used + 1);
                    if (r) return r;
                    used[orbit_of[mk]] = 0;
                } else {
                    int r = dfs(q + 1, covered, pairs_used + 1);
                    if (r) return r;
                }
            } else {
                if (pass == 1) continue;
                int bad = 0;
                for (int j = 1; j <= q; j++) if (s[q - j] == a) bad = 1;
                if (bad) continue;
                int r = dfs(q + 1, covered, pairs_used);
                if (r) return r;
            }
        }
    }
    return 0;
}

int main(int argc, char **argv) {
    n = atoi(argv[1]); k = atoi(argv[2]); L = atoi(argv[3]);
    rs = strtoull(argv[4], 0, 10) * 2654435761ULL + 88172645463325252ULL;
    node_limit = atoll(argv[5]); long long restarts = atoll(argv[6]);
    for (int i = 0; i < n; i++) g[i] = atoi(argv[7 + i]);
    for (int i = 0; i < n; i++) if (g[g[i]] != i) { fprintf(stderr, "g is not an involution\n"); return 2; }
    H = (L + 1) / 2;
    memset(orbit_of, -1, sizeof orbit_of); norb = 0;
    int self = 0;
    for (int x = 0; x < (1 << n); x++) if (__builtin_popcount(x) == k && orbit_of[x] < 0) {
        orbit_of[x] = norb; int y = gm(x); if (y == x) self++; orbit_of[y] = norb; norb++;
    }
    fprintf(stderr, "n=%d k=%d L=%d orbits=%d (self-paired %d), representative windows=%d\n", n, k, L, norb, self, (L - k) / 2 + 1);
    for (long long r = 0; r < restarts; r++) {
        memset(used, 0, sizeof used); nodes = 0;
        int res = dfs(0, 0, 0);
        if (res == 1) {
            fprintf(stderr, "found after %lld restarts\n", r);
            for (int i = 0; i < L; i++) { int v = sym(i); putchar(v < 10 ? '0' + v : 'a' + v - 10); }
            putchar('\n'); return 0;
        }
        if (res == 0) { fprintf(stderr, "exhausted\n"); return 1; }
    }
    fprintf(stderr, "not found\n"); return 1;
}
