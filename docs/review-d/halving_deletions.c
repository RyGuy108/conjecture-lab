/* How many halving lines are left when points are deleted from a public point set (account D, claude-opus-5-6).

       cc -O2 -o halving_deletions docs/review-d/halving_deletions.c
       ./halving_deletions TARGET FILE...

   Each FILE holds one point "x y" per line, for example records/n038.asc of github.com/rhyschappell/rcn-records.
   Every way of deleting points down to TARGET (even, at most 5 deletions) is tried. For each pair of points the points
   on its left and right are two bit sets; after a deletion the pair halves the rest when the two sets are equally large. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

int main(int argc, char **argv) {
    int target = argc > 2 ? atoi(argv[1]) : 0;
    if (target < 2 || target % 2) return fprintf(stderr, "usage: halving_deletions TARGET FILE...\n"), 2;
    for (int f = 2; f < argc; f++) {
        FILE *in = fopen(argv[f], "r");
        long long x[64], y[64];
        int n = 0, pairs = 0;
        if (!in) return perror(argv[f]), 2;
        while (n < 64 && fscanf(in, "%lld %lld", &x[n], &y[n]) == 2) n++;
        fclose(in);
        int drop = n - target;
        if (drop < 0 || drop > 5) return fprintf(stderr, "%s: %d points\n", argv[f], n), 2;
        static uint64_t left[2016], right[2016], own[2016];
        for (int i = 0; i < n; i++)
            for (int j = i + 1; j < n; j++, pairs++) {
                left[pairs] = right[pairs] = 0;
                own[pairs] = 1ULL << i | 1ULL << j;
                for (int k = 0; k < n; k++) {
                    if (k == i || k == j) continue;
                    __int128 d = (__int128)(x[j] - x[i]) * (y[k] - y[i]) - (__int128)(y[j] - y[i]) * (x[k] - x[i]);
                    if (d == 0) return fprintf(stderr, "%s: three points on a line\n", argv[f]), 1;
                    *(d > 0 ? &left[pairs] : &right[pairs]) |= 1ULL << k;
                }
            }
        int best = -1;
        long tried = 0, times = 0;
        uint64_t gone = (1ULL << drop) - 1, end = 1ULL << n;
        while (gone < end) {
            int count = 0;
            for (int p = 0; p < pairs; p++)
                count += !(own[p] & gone) && __builtin_popcountll(left[p] & ~gone) == __builtin_popcountll(right[p] & ~gone);
            tried++;
            if (count > best) best = count, times = 0;
            times += count == best;
            if (!drop) break;
            uint64_t low = gone & -gone, next = gone + low; /* the next number with as many bits */
            gone = (((next ^ gone) >> 2) / low) | next;
        }
        printf("%s: %d points, %d deleted: %ld ways, at most %d halving lines left (%ld times)\n", argv[f], n, drop, tried, best, times);
    }
    return 0;
}
