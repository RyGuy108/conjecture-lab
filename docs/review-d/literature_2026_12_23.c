/* Ranto (Des. Codes Cryptogr. 60 (2011), Theorem 16, p. 89) states M_5(9) <= 15 and M_5(10) <= 15, "by
   removing the all zero word" from a linear code. This program goes through every binary linear [n,k]
   code up to the order of the coordinates (generator matrix [I_k | c_1 <= ... <= c_{n-k}]) and counts
   those that are r-identifying, and those that stay so without the zero word. In a linear code every
   word is as good as the zero word.
     cc -O2 -o minus_word docs/review-d/literature_2026_12_23.c
     ./minus_word 9 5 4      15504 codes, 150 identifying, 0 without one word
     ./minus_word 10 5 4     54264 codes, 175 identifying, 0 without one word
     ./minus_word 9 4 4      15504 codes, 312 identifying, 312 without one word (positive control)
   n <= 12, k <= 5. */
#include <stdio.h>
#include <stdlib.h>

static int n, r, k;
static unsigned column[32], seen[1 << 12];
static long codes, good, still;

static int compare(const void *a, const void *b) {
    unsigned x = *(const unsigned *)a, y = *(const unsigned *)b;
    return (x > y) - (x < y);
}

static int identifying(const unsigned *code, int size) {
    int points = 1 << n;
    for (int x = 0; x < points; x++) {
        unsigned s = 0;
        for (int i = 0; i < size; i++)
            if (__builtin_popcount((unsigned)x ^ code[i]) <= r) s |= 1u << i;
        if (!s) return 0;
        seen[x] = s;
    }
    qsort(seen, points, sizeof *seen, compare);
    for (int x = 1; x < points; x++)
        if (seen[x] == seen[x - 1]) return 0;
    return 1;
}

static void search(int j, unsigned from) {
    if (j < n - k) {
        for (unsigned c = from; c < 1u << k; c++) {
            column[j] = c;
            search(j + 1, c);
        }
        return;
    }
    unsigned code[32];
    for (unsigned u = 0; u < 1u << k; u++) {
        code[u] = u;
        for (int i = 0; i < n - k; i++) code[u] |= (unsigned)(__builtin_popcount(u & column[i]) & 1) << (k + i);
    }
    codes++;
    if (identifying(code, 1 << k)) {
        good++;
        still += identifying(code + 1, (1 << k) - 1); /* code[0] is the zero word */
    }
}

int main(int argc, char **argv) {
    if (argc != 4) return 2;
    n = atoi(argv[1]), r = atoi(argv[2]), k = atoi(argv[3]);
    if (n > 12 || k > 5 || k >= n || k < 1) return 2;
    search(0, 0);
    printf("n = %d, r = %d, k = %d: %ld codes, %ld identifying, %ld still identifying without one word\n", n, r, k, codes, good, still);
    return 0;
}
