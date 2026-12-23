/* Reviewer's whole-graph walk for problems/girth_five_chromatic (account D, 2026-12-22).
 *
 * Own code, integer arithmetic only, companion of girth_five_chromatic_check.py.
 * Builds the Cayley graph of H(F_q)^* / F_q^* (the quaternion algebra over F_q modulo scalars,
 * isomorphic to PGL(2,q)) with the p+1 integer quaternions of norm p (a0 > 0 odd, a1, a2, a3 even)
 * as generators, walks the whole component of the identity and prints
 *   - the number of vertices reached, to compare with q(q^2-1)/2 (connected on PSL(2,q)),
 *   - the layer sizes (so the eccentricity of the identity = the diameter, by vertex-transitivity),
 *   - the exact girth: min over vertices x at depth d of 2d if x has two neighbours at depth d-1,
 *     2d+1 if x has a neighbour at depth d,
 *   - whether some edge joins two vertices of the same depth (an odd cycle: not bipartite),
 *   - whether every vertex has exactly p+1 different neighbours.
 * A projective class is the 4-tuple scaled so that its first nonzero entry is 1; index:
 *   (1,b,c,d) -> b q^2 + c q + d;  (0,1,c,d) -> q^3 + c q + d;  (0,0,1,d) -> q^3 + q^2 + d;
 *   (0,0,0,1) -> q^3 + q^2 + q.
 *
 * Build and run:
 *   cc -O2 -o /tmp/g5c_full docs/review-d/girth_five_chromatic_full.c && /tmp/g5c_full 41 113
 * Works for any odd prime q not equal to p (no square root of -1 is needed in this model).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static long q;
static long *inv;
static long gen[512][4];
static int ngen;

static long idx_of(const long *x) {
    if (x[0]) {
        long u = inv[x[0]];
        return ((x[1] * u % q) * q + (x[2] * u % q)) * q + (x[3] * u % q);
    }
    if (x[1]) {
        long u = inv[x[1]];
        return q * q * q + (x[2] * u % q) * q + (x[3] * u % q);
    }
    if (x[2]) return q * q * q + q * q + (x[3] * inv[x[2]] % q);
    if (x[3]) return q * q * q + q * q + q;
    fprintf(stderr, "zero quaternion\n");
    exit(2);
}

static void tuple_of(long id, long *x) {
    long q3 = q * q * q;
    if (id < q3) { x[0] = 1; x[1] = id / (q * q); x[2] = (id / q) % q; x[3] = id % q; return; }
    id -= q3;
    if (id < q * q) { x[0] = 0; x[1] = 1; x[2] = id / q; x[3] = id % q; return; }
    id -= q * q;
    if (id < q) { x[0] = 0; x[1] = 0; x[2] = 1; x[3] = id; return; }
    x[0] = x[1] = x[2] = 0; x[3] = 1;
}

static long step(long id, int j) {
    long a[4], c[4];
    const long *b = gen[j];
    tuple_of(id, a);
    c[0] = ((a[0] * b[0] - a[1] * b[1] - a[2] * b[2] - a[3] * b[3]) % q + q) % q;
    c[1] = ((a[0] * b[1] + a[1] * b[0] + a[2] * b[3] - a[3] * b[2]) % q + q) % q;
    c[2] = ((a[0] * b[2] - a[1] * b[3] + a[2] * b[0] + a[3] * b[1]) % q + q) % q;
    c[3] = ((a[0] * b[3] + a[1] * b[2] - a[2] * b[1] + a[3] * b[0]) % q + q) % q;
    return idx_of(c);
}

int main(int argc, char **argv) {
    if (argc != 3) { fprintf(stderr, "usage: %s p q\n", argv[0]); return 2; }
    long p = atol(argv[1]);
    q = atol(argv[2]);
    if (p < 3 || p > 509 || q < 3 || q > 1000 || p == q) { fprintf(stderr, "p or q out of range\n"); return 2; }
    inv = calloc((size_t)q, sizeof(long));
    for (long x = 1; x < q; x++)
        for (long y = 1; y < q; y++)
            if (x * y % q == 1) inv[x] = y;
    ngen = 0;
    for (long a0 = 1; a0 * a0 <= p; a0 += 2)
        for (long a1 = -40; a1 <= 40; a1 += 2)
            for (long a2 = -40; a2 <= 40; a2 += 2)
                for (long a3 = -40; a3 <= 40; a3 += 2)
                    if (a0 * a0 + a1 * a1 + a2 * a2 + a3 * a3 == p) {
                        gen[ngen][0] = a0 % q;
                        gen[ngen][1] = ((a1 % q) + q) % q;
                        gen[ngen][2] = ((a2 % q) + q) % q;
                        gen[ngen][3] = ((a3 % q) + q) % q;
                        ngen++;
                    }
    printf("p = %ld, q = %ld: %d generators (p+1 = %ld)\n", p, q, ngen, p + 1);
    if (ngen != p + 1) return 1;

    long total = q * q * q + q * q + q + 1;
    unsigned char *depth = malloc((size_t)total);
    memset(depth, 255, (size_t)total);
    unsigned int *queue = malloc((size_t)total * sizeof(unsigned int));
    long unit[4] = {1, 0, 0, 0};
    long e = idx_of(unit);
    long head = 0, tail = 0;
    depth[e] = 0;
    queue[tail++] = (unsigned int)e;
    long layer[256];
    memset(layer, 0, sizeof layer);
    layer[0] = 1;
    while (head < tail) {
        long x = queue[head++];
        for (int j = 0; j < ngen; j++) {
            long y = step(x, j);
            if (depth[y] == 255) {
                depth[y] = (unsigned char)(depth[x] + 1);
                layer[depth[y]]++;
                queue[tail++] = (unsigned int)y;
            }
        }
    }
    long girth = -1, same_edges = 0, bad_degree = 0;
    long nb[512];
    for (long t = 0; t < tail; t++) {
        long x = queue[t];
        int dx = depth[x], up = 0, same = 0;
        for (int j = 0; j < ngen; j++) {
            long y = step(x, j);
            nb[j] = y;
            if (depth[y] == dx - 1) up++;
            else if (depth[y] == dx) same++;
            if (y == x) bad_degree++;
        }
        for (int j = 0; j < ngen && t < 2000; j++)          /* distinct neighbours: sample of 2000 vertices */
            for (int l = j + 1; l < ngen; l++)
                if (nb[j] == nb[l]) bad_degree++;
        same_edges += same;
        if (up >= 2 && (girth < 0 || 2 * dx < girth)) girth = 2 * dx;
        if (same >= 1 && (girth < 0 || 2 * dx + 1 < girth)) girth = 2 * dx + 1;
    }
    long psl = q * (q * q - 1) / 2;
    printf("reached %ld vertices; q(q^2-1)/2 = %ld; q(q^2-1) = %ld\n", tail, psl, 2 * psl);
    printf("layers:");
    for (int d = 0; d < 256 && layer[d]; d++) printf(" %ld", layer[d]);
    printf("\ngirth = %ld; edges inside a layer = %ld (%s); loops or repeated neighbours found = %ld\n",
           girth, same_edges / 2, same_edges ? "odd cycle exists, not bipartite" : "bipartite", bad_degree);
    return (tail == psl || tail == 2 * psl) ? 0 : 1;
}
