/* Alpha-critical graphs of order n + 1 from all graphs P of order n, by adding one vertex.
 *
 * Reads graph6 lines of one order n <= 15 (all graphs, connected or not). Let a = alpha(P) and M
 * the independent a-sets of P. With v a new vertex with neighbourhood N, P + v is alpha-critical
 * with alpha = a iff (PROOF.md, section 7)
 *   (1) every set of M meets N;
 *   (2) every x in N is the only element of N in some set of M;
 *   (3) every edge xy of P is critical in P, or lies in an a-set that spans only xy and misses N.
 * Every connected alpha-critical graph of order n + 1 arises. Repeats up to isomorphism are left
 * in, and so are some disconnected graphs: pipe the output through nauty-labelg and sort -u.
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef uint32_t u32;
enum { MAXSETS = 20000, MAXEDGES = 128, MAXWIT = 4096 };

static int n, a, best, nM, ne;
static u32 A[16], M[MAXSETS];
static u32 W[MAXEDGES][MAXWIT]; /* sets of condition (3) for one edge */
static int nW[MAXEDGES];        /* their number, or -1 if the edge is critical in P */
static long found, parents;

static void grow(u32 free, int k) {
    if (k > best) best = k;
    if (k + __builtin_popcount(free) <= best) return;
    while (free) {
        int v = __builtin_ctz(free);
        free &= free - 1;
        grow(free & ~A[v], k + 1);
    }
}

static int alpha(u32 inside) {
    best = 0;
    grow(inside, 0);
    return best;
}

/* all independent sets of `more` further vertices from `free`, each joined with `set` */
static void list(u32 free, u32 set, int more, u32 *out, int *count, int room) {
    if (!more) {
        if (*count == room) { fprintf(stderr, "table full\n"); exit(2); }
        out[(*count)++] = set;
        return;
    }
    while (free) {
        int v = __builtin_ctz(free);
        free &= free - 1;
        list(free & ~A[v], set | 1u << v, more - 1, out, count, room);
    }
}

static void emit(u32 N) {
    int i, j, bits = 0, x = 0;
    putchar(63 + n + 1);
    for (j = 1; j <= n; j++)
        for (i = 0; i < j; i++) {
            x = 2 * x + ((j == n ? N : A[j]) >> i & 1);
            if (++bits == 6) { putchar(63 + x); bits = x = 0; }
        }
    if (bits) putchar(63 + (x << (6 - bits)));
    putchar('\n');
    found++;
}

/* N so far; vertices in `never` are decided to stay out. Growing N can only lose (2) and (3). */
static void extend(u32 N, u32 never) {
    u32 alone = 0, choices = 0;
    int e, i, fewest = 99;
    for (e = 0; e < ne; e++) {
        if (nW[e] < 0) continue;
        for (i = 0; i < nW[e] && (W[e][i] & N); i++) {}
        if (i == nW[e]) return;
    }
    for (i = 0; i < nM; i++) {
        u32 hit = M[i] & N;
        if (!hit) {
            u32 c = M[i] & ~never;
            if (!c) return;
            if (__builtin_popcount(c) < fewest) { fewest = __builtin_popcount(c); choices = c; }
        } else if (!(hit & (hit - 1))) {
            alone |= hit;
        }
    }
    if (alone != N) return;
    if (!choices) { emit(N); return; }
    while (choices) {
        u32 x = choices & -choices;
        choices ^= x;
        extend(N | x, never);
        never |= x;
    }
}

int main(void) {
    char s[256];
    long lines = 0;
    while (fgets(s, sizeof s, stdin)) {
        int i, j, p = 0, ok = 1;
        u32 all;
        if (s[0] == '>') continue;
        n = s[0] - 63;
        if (n < 1 || n > 15) return 2;
        lines++;
        memset(A, 0, sizeof A);
        for (j = 1; j < n; j++)
            for (i = 0; i < j; i++, p++)
                if ((s[1 + p / 6] - 63) >> (5 - p % 6) & 1) { A[i] |= 1u << j; A[j] |= 1u << i; }
        all = (1u << n) - 1;
        a = alpha(all);
        ne = 0;
        for (j = 1; j < n && ok; j++)
            for (i = 0; i < j && ok; i++) {
                u32 rest = all & ~(A[i] | A[j]);
                int size;
                if (!(A[i] >> j & 1)) continue;
                size = 2 + alpha(rest);
                if (size < a) { ok = 0; break; }
                nW[ne] = size > a ? -1 : 0;
                if (size == a) list(rest, 1u << i | 1u << j, a - 2, W[ne], &nW[ne], MAXWIT);
                ne++;
            }
        if (!ok) continue;
        parents++;
        nM = 0;
        list(all, 0, a, M, &nM, MAXSETS);
        extend(0, 0);
    }
    fprintf(stderr, "read %ld parents %ld extensions %ld\n", lines, parents, found);
    return 0;
}
