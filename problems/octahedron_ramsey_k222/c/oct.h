/* Exact counting of K_{2,2,2} copies in graphs on <= 32 vertices (bitmask rows). */
#ifndef OCT_H
#define OCT_H
#include <stdint.h>
typedef uint32_t row_t;
static inline int pc(row_t x) { return __builtin_popcount(x); }

/* Number of copies (6-set plus its 3-pair split) of K_{2,2,2} in graph g on n vertices.
   For each part {a,a'}, N = common neighbourhood; the other two parts form a 4-cycle in N.
   Sum over pairs {b,b'} in N of C(|N cap N(b) cap N(b')|, 2) counts each (A,{B,C}) twice,
   and each copy is counted once per choice of A among its 3 parts: divide by 6. */
static long long oct_count(const row_t *g, int n) {
    long long s = 0;
    for (int a = 0; a < n; a++)
        for (int a2 = a + 1; a2 < n; a2++) {
            row_t N = g[a] & g[a2];
            row_t M = N;
            while (M) {
                int b = __builtin_ctz(M); M &= M - 1;
                row_t R = M;
                while (R) {
                    int b2 = __builtin_ctz(R); R &= R - 1;
                    long long m = pc(N & g[b] & g[b2]);
                    s += m * (m - 1) / 2;
                }
            }
        }
    return s / 6;
}

/* Copies of K_{2,2,2} that use edge uv, in graph g with uv treated as an edge (whether or
   not bit v is set in g[u]). u in one part with partner u2, v in another with partner v2;
   u2 ~ v, v2 ~ u, u2 ~ v2; the third part is any pair in the common neighbourhood of all four. */
static long long oct_through(const row_t *g, int u, int v) {
    row_t bu = (row_t)1 << u, bv = (row_t)1 << v;
    row_t Nu = g[u] & ~bv & ~bu, Nv = g[v] & ~bu & ~bv;
    row_t C0 = Nu & Nv;
    long long s = 0;
    row_t U2 = Nv;                 /* candidates for u's partner: adjacent to v */
    while (U2) {
        int u2 = __builtin_ctz(U2); U2 &= U2 - 1;
        row_t C1 = C0 & g[u2];
        row_t V2 = Nu & g[u2] & ~((row_t)1 << u2);
        while (V2) {
            int v2 = __builtin_ctz(V2); V2 &= V2 - 1;
            long long m = pc(C1 & g[v2] & ~((row_t)1 << u2) & ~((row_t)1 << v2));
            s += m * (m - 1) / 2;
        }
    }
    return s;
}
#endif
