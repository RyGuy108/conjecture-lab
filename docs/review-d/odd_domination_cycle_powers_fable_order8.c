/* Task J2a, item 2: the bound g(G) + g(co-G) <= 2n - 3 for even n, checked for ALL graphs of order 6 and 8.
 *
 * g(G) = least size of a set D with |N[v] & D| odd for all v, found by going through all 2^n subsets D
 * (Gray code; s = XOR of the closed neighbourhoods of the members of D; D is odd dominating iff s = all ones).
 * Integer arithmetic only.
 *
 * Order 8: every graph is isomorphic to one in which the neighbours of vertex 0 are 1..d for some d, so only
 * these 8 * 2^21 labelled graphs are gone through.  Order 6 is done both ways (all 2^15 graphs, and the reduced
 * list) and the two maxima must agree; order 4 all graphs.
 *
 * Build and run:  cc -O2 -o p2b_order8 p2b_order8.c && ./p2b_order8
 */
#include <stdio.h>

static int g_of(const unsigned *closed, int n) {
    unsigned full = (1u << n) - 1, s = 0, D = 0;
    int best = 99;
    for (unsigned i = 0; i < (1u << n); i++) {
        if (i) {
            int b = __builtin_ctz(i);
            D ^= 1u << b;
            s ^= closed[b];
        }
        if (s == full) {
            int c = __builtin_popcount(D);
            if (c < best) best = c;
        }
    }
    return best;
}

/* largest sum over graphs of order n; reduced != 0: only graphs with N(0) = {1..d} */
static int largest(int n, int reduced, long *count, long *attained) {
    int pu[32], pv[32], np = 0, best = 0;
    for (int u = reduced ? 1 : 0; u < n; u++)
        for (int v = u + 1; v < n; v++) { pu[np] = u; pv[np] = v; np++; }
    *count = 0; *attained = 0;
    for (int d = 0; d <= (reduced ? n - 1 : 0); d++) {
        for (unsigned long code = 0; code < (1ul << np); code++) {
            unsigned a[8] = {0}, c[8], cc[8], full = (1u << n) - 1;
            if (reduced)
                for (int v = 1; v <= d; v++) { a[0] |= 1u << v; a[v] |= 1u; }
            for (int i = 0; i < np; i++)
                if (code >> i & 1) { a[pu[i]] |= 1u << pv[i]; a[pv[i]] |= 1u << pu[i]; }
            for (int v = 0; v < n; v++) {
                c[v] = a[v] | 1u << v;          /* closed neighbourhood in G */
                cc[v] = (full ^ a[v]);          /* closed neighbourhood in co-G (contains v) */
            }
            int g1 = g_of(c, n), g2 = g_of(cc, n);
            if (g1 > n || g2 > n) { printf("FAIL: a graph without an odd dominating set\n"); return -1; }
            (*count)++;
            if (g1 + g2 > best) { best = g1 + g2; *attained = 0; }
            if (g1 + g2 == best) (*attained)++;
        }
    }
    return best;
}

int main(void) {
    long cnt, att;
    int ok = 1;
    int m4 = largest(4, 0, &cnt, &att);
    printf("order 4, all %ld labelled graphs: largest sum %d (2n - 3 = 5)\n", cnt, m4);
    ok &= (m4 == 6);
    int m6 = largest(6, 0, &cnt, &att);
    printf("order 6, all %ld labelled graphs: largest sum %d (2n - 3 = 9), attained by %ld labelled graphs\n", cnt, m6, att);
    int m6r = largest(6, 1, &cnt, &att);
    printf("order 6, reduced list of %ld graphs: largest sum %d\n", cnt, m6r);
    ok &= (m6 == 9 && m6r == 9);
    int m8 = largest(8, 1, &cnt, &att);
    printf("order 8, reduced list of %ld graphs (every graph up to isomorphism): largest sum %d (2n - 3 = 13), attained by %ld of them\n", cnt, m8, att);
    ok &= (m8 == 13);
    printf(ok ? "OK\n" : "FAIL\n");
    return ok ? 0 : 1;
}
