/* Account D's exhaustive search for problems/bh_ramsey_small (review of 2026-12-23).

   Question: can {1..n} be written as a union of at most k pairwise disjoint B_h sets?
   (S is B_h if its h-multisets, repetition allowed, have pairwise distinct sums.)

   Build and run from the repo root:
       cc -O2 -o /tmp/bh_search docs/review-d/bh_ramsey_small_search.c
       /tmp/bh_search table        least n with no partition, for h = 3, 4 with k = 1..5 and h = 2 with k = 1..4
       /tmp/bh_search H N K        one instance; prints PARTITION ... or NO_PARTITION ...

   Written from the definition; it shares no code with problems/bh_ramsey_small. A run
   that prints NO_PARTITION is computational evidence, not a certificate.

   Method. Numbers 1, 2, ..., n are placed in order; a number goes into a class already in
   use or into the first unused class (classes are unlabelled, so numbering them by least
   element loses no partition). For a class C, S[j] is the set of sums of j-multisets of
   C, kept as a 128-bit mask (bit s set iff s is such a sum; S[0] = {0}).

   Lemma. Let C be B_h and y not in C. Then C + {y} is B_h iff for all 1 <= t <= m <= h
   the sets t*y + S[m-t] and S[m] are disjoint.
   Proof. If t*y + a = b with a the sum of an (m-t)-multiset A of C and b the sum of an
   m-multiset B of C, then A + t copies of y and B are different m-multisets of C + {y}
   (only one contains y) with equal sums; adding h - m copies of one fixed element to
   both gives two different h-multisets with equal sums. Conversely take two different
   h-multisets of C + {y} with equal sums and remove their common elements: what is left
   are two disjoint multisets of equal size m >= 1 and equal sum. If neither contains y,
   then C is not B_m, hence not B_h (pad again), a contradiction. So exactly one contains
   y, say t >= 1 times, which is an equation t*y + a = b as above.

   Every partition found is checked again from the literal definition (all h-multisets of
   each class listed) before it is printed. */

#include <stdio.h>
#include <stdlib.h>

typedef unsigned __int128 bits;

enum { MAXK = 16, MAXH = 4, MAXN = 126 };

static int h, n, k;
static bits S[MAXK][MAXH + 1];
static int cls[MAXN + 1];
static unsigned long long nodes;

static int fits(int c, int y) {
    for (int m = 1; m <= h; m++)
        for (int t = 1; t <= m; t++)
            if ((S[c][m - t] << (t * y)) & S[c][m]) return 0;
    return 1;
}

static int place(int y, int used) {
    nodes++;
    if (y > n) return 1;
    int lim = used + 1 < k ? used + 1 : k;
    for (int c = 0; c < lim; c++) {
        if (!fits(c, y)) continue;
        bits saved[MAXH + 1];
        for (int j = 1; j <= h; j++) {
            saved[j] = S[c][j];
            S[c][j] |= S[c][j - 1] << y; /* j-multisets that contain y: y plus a (j-1)-multiset of C + {y} */
        }
        cls[y] = c;
        if (place(y + 1, c + 1 > used ? c + 1 : used)) return 1;
        for (int j = 1; j <= h; j++) S[c][j] = saved[j];
    }
    return 0;
}

/* literal definition: list every h-multiset of the class, no sum may repeat */
static int class_is_bh(const int *e, int len) {
    static char seen[MAXH * MAXN + 1];
    for (int s = 0; s <= h * n; s++) seen[s] = 0;
    int idx[MAXH] = {0};
    if (len == 0) return 1;
    for (;;) {
        int s = 0;
        for (int j = 0; j < h; j++) s += e[idx[j]];
        if (seen[s]) return 0;
        seen[s] = 1;
        int j = h - 1; /* next non-decreasing index tuple */
        while (j >= 0 && idx[j] == len - 1) j--;
        if (j < 0) return 1;
        int v = idx[j] + 1;
        for (; j < h; j++) idx[j] = v;
    }
}

/* 1 if a partition exists (left in cls), 0 if none */
static int solve(int hh, int nn, int kk) {
    h = hh, n = nn, k = kk;
    if (h < 2 || h > MAXH || k < 1 || k > MAXK || n < 1 || h * n > 127) {
        fprintf(stderr, "out of range: need 2 <= h <= 4, 1 <= k <= 16, h * n <= 127\n");
        exit(2);
    }
    for (int c = 0; c < k; c++) {
        S[c][0] = 1;
        for (int j = 1; j <= h; j++) S[c][j] = 0;
    }
    nodes = 0;
    if (!place(1, 0)) return 0;
    for (int c = 0; c < k; c++) {
        int e[MAXN], len = 0;
        for (int y = 1; y <= n; y++)
            if (cls[y] == c) e[len++] = y;
        if (!class_is_bh(e, len)) {
            fprintf(stderr, "BUG: class %d of the partition found is not B_%d\n", c, h);
            exit(3);
        }
    }
    return 1;
}

int main(int argc, char **argv) {
    if (argc == 2 && argv[1][0] == 't') {
        for (int hh = 2; hh <= 4; hh++)
            for (int kk = 1; kk <= (hh == 2 ? 4 : 5); kk++) { /* SR(5) = 36 is out of reach of this search */
                int nn = 1;
                while (solve(hh, nn, kk)) nn++;
                printf("BR_%d(%d) = %d (no partition of [1, %d]: %llu nodes)\n", hh, kk, nn, nn, nodes);
                fflush(stdout);
            }
        return 0;
    }
    if (argc != 4) {
        fprintf(stderr, "usage: %s table | H N K\n", argv[0]);
        return 2;
    }
    if (solve(atoi(argv[1]), atoi(argv[2]), atoi(argv[3]))) {
        printf("PARTITION h=%d n=%d k=%d nodes=%llu:", h, n, k, nodes);
        for (int c = 0; c < k; c++) {
            printf(" [");
            for (int y = 1, first = 1; y <= n; y++)
                if (cls[y] == c) printf(first ? "%d" : " %d", y), first = 0;
            printf("]");
        }
        printf("\n");
    } else {
        printf("NO_PARTITION h=%d n=%d k=%d nodes=%llu\n", h, n, k, nodes);
    }
    return 0;
}
