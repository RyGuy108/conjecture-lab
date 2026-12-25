/* Alpha-critical filter by clique cover, written for the second pass.
 *
 * Reads graph6 lines of one fixed order n <= 16 and prints the alpha-critical graphs.
 * No theorem about alpha-critical graphs is used. With a = alpha(G):
 *   for an independent set T of size a-1 let F(T) be the set of vertices outside T with no
 *   neighbour in T. Two non-adjacent vertices of F(T) would give an independent set of size
 *   a+1, so F(T) is a clique; and alpha(G - xy) = a+1 exactly when x, y both lie in some
 *   F(T). So G is alpha-critical iff the cliques F(T) cover every edge.
 * Isolated vertices are allowed by the definition; feed connected graphs to avoid them.
 * Output: graph6, edges, alpha.   stderr: "read R critical K".
 */
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
typedef uint64_t u64; typedef uint32_t u32;
static int n, len; static u32 A[16], C[16]; static int best, target;
static u64 T[32][64][4];                 /* contribution of character p with value v to 16-bit rows */
static void init(void) {
    int i, j, p = 0, v;
    for (j = 1; j < n; j++) for (i = 0; i < j; i++, p++)
        for (v = 0; v < 64; v++) if (v >> (5 - p % 6) & 1) {
            T[p / 6][v][i / 4] |= (u64)1 << (16 * (i % 4) + j);
            T[p / 6][v][j / 4] |= (u64)1 << (16 * (j % 4) + i);
        }
    len = (p + 5) / 6;
}
/* cand: vertices larger than the last chosen one that are still free */
static void size(u32 cand, int k) {
    if (k > best) best = k;
    if (k + __builtin_popcount(cand) <= best) return;
    while (cand) { int v = __builtin_ctz(cand); cand &= cand - 1; size(cand & ~A[v], k + 1); }
}
static void cover(u32 cand, u32 fr, int k) {
    if (k == target) { u32 q = fr; while (q) { int v = __builtin_ctz(q); q &= q - 1; C[v] |= fr; } return; }
    while (cand) {
        int v = __builtin_ctz(cand); cand &= cand - 1;
        cover(cand & ~A[v], fr & ~A[v] & ~(1u << v), k + 1);
    }
}
int main(void) {
    static char s[4096]; long R = 0, K = 0; u32 all = 0;
    while (fgets(s, sizeof s, stdin)) {
        if (s[0] == '>') continue;
        if (!n) { n = s[0] - 63; if (n < 1 || n > 16) return 2; init(); all = (1u << n) - 1; }
        if (s[0] - 63 != n || s[1 + len] != '\n') { fprintf(stderr, "bad line %s", s); return 2; }
        u64 r[4] = {0, 0, 0, 0}; int p, v, ok = 1, m = 0;
        for (p = 0; p < len; p++) { const u64 *t = T[p][s[1 + p] - 63]; r[0] |= t[0]; r[1] |= t[1]; r[2] |= t[2]; r[3] |= t[3]; }
        for (v = 0; v < n; v++) { A[v] = r[v / 4] >> (16 * (v % 4)) & 0xffff; C[v] = 0; m += __builtin_popcount(A[v]); }
        R++; best = 0; size(all, 0); target = best - 1; cover(all, all, 0);
        for (v = 0; v < n; v++) if (A[v] & ~C[v]) { ok = 0; break; }
        if (ok) { K++; s[1 + len] = 0; printf("%s %d %d\n", s, m / 2, best); }
    }
    fprintf(stderr, "read %ld critical %ld\n", R, K);
    return 0;
}
