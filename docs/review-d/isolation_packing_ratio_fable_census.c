/* Reviewer's census for problems/isolation_packing_two_trees/RATIO.md (account D, model claude-fable-5-2, 2026-12-26).
 *
 *   cc -O2 -o census isolation_packing_ratio_fable_census.c
 *   ./census N        (3 <= N <= 24; N = 17 takes about a minute)
 *
 * Goes through every triangulation of the polygon with corners 0, ..., N-1 (one for each way to choose, side after side,
 * the third corner of the triangle on it; there are Catalan(N-2) of them, and the program stops if it finds another number).
 * The graph of a triangulation has the sides and the diagonals as edges. For each graph:
 *   gamma = the least size of a set D such that every closed neighbourhood N[v] meets D,
 *   rho   = the largest size of a set whose closed neighbourhoods are pairwise disjoint,
 * both straight from these definitions, by branching (gamma: some vertex of N[u] must be in D for the first u not yet
 * dominated; rho: the first vertex still allowed is taken or not).
 *
 * Output: a line "T N rho gamma count" for every pair that occurs, and for every triangulation with 2 gamma > 3 rho a line
 * "X N rho gamma" followed by the neighbours of each corner as a bit mask in hexadecimal.
 * Written from the definitions only; it shares nothing with the programs in problems/.
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>

static int n;
static uint32_t full, adj[32], closed[32], conflict[32];
static int lo[64], hi[64];
static unsigned long long tally[32][32], leaves;
static int best;

static int dominate(uint32_t dominated, int left) {
    if (dominated == full) return 1;
    if (left == 0) return 0;
    int u = __builtin_ctz(~dominated & full);
    for (uint32_t rest = closed[u]; rest; rest &= rest - 1)
        if (dominate(dominated | closed[__builtin_ctz(rest)], left - 1)) return 1;
    return 0;
}

static void pack(uint32_t allowed, int size) {
    if (size > best) best = size;
    if (size + __builtin_popcount(allowed) <= best) return;
    int v = __builtin_ctz(allowed);
    pack(allowed & ~conflict[v], size + 1);
    pack(allowed & ~(1u << v), size);
}

static void graph_done(void) {
    leaves++;
    for (int v = 0; v < n; v++) closed[v] = adj[v] | 1u << v;
    for (int v = 0; v < n; v++) {
        conflict[v] = 0;
        for (int w = 0; w < n; w++)
            if (closed[v] & closed[w]) conflict[v] |= 1u << w;
    }
    int gamma = 1;
    while (!dominate(0, gamma)) gamma++;
    best = 0;
    pack(full, 0);
    tally[best][gamma]++;
    if (2 * gamma > 3 * best) {
        printf("X %d %d %d", n, best, gamma);
        for (int v = 0; v < n; v++) printf(" %x", adj[v]);
        printf("\n");
    }
}

/* The sides lo[t]..hi[t], t < open, still need their triangle. On return the list is as it was on entry. */
static void triangulate(int open) {
    if (open == 0) { graph_done(); return; }
    int i = lo[open - 1], j = hi[open - 1];
    open--;
    for (int k = i + 1; k < j; k++) {
        uint32_t ai = adj[i], ak = adj[k], aj = adj[j];
        adj[i] |= 1u << k; adj[k] |= 1u << i | 1u << j; adj[j] |= 1u << k;
        int now = open;
        if (k - i >= 2) { lo[now] = i; hi[now] = k; now++; }
        if (j - k >= 2) { lo[now] = k; hi[now] = j; now++; }
        triangulate(now);
        adj[i] = ai; adj[k] = ak; adj[j] = aj;
    }
    lo[open] = i; hi[open] = j;
}

int main(int argc, char **argv) {
    if (argc != 2 || (n = atoi(argv[1])) < 3 || n > 24) { fprintf(stderr, "usage: census N, 3 <= N <= 24\n"); return 2; }
    full = (n == 32) ? 0xffffffffu : (1u << n) - 1;
    for (int v = 0; v < n; v++) adj[v] = 1u << (v + 1) % n | 1u << (v + n - 1) % n;
    lo[0] = 0; hi[0] = n - 1;
    triangulate(1);
    unsigned long long catalan = 1;
    for (int m = 0; m < n - 2; m++) catalan = catalan * 2 * (2 * m + 1) / (m + 2);
    if (leaves != catalan) { fprintf(stderr, "found %llu triangulations, expected %llu\n", leaves, catalan); return 1; }
    for (int r = 0; r < 32; r++)
        for (int g = 0; g < 32; g++)
            if (tally[r][g]) printf("T %d %d %d %llu\n", n, r, g, tally[r][g]);
    return 0;
}
