/* Reviewer's count of neighbour-avoiding walks on the bcc and fcc lattices (account D, 2026-12-25).
 *
 * Written from the STATEMENT.md files of problems/naw_bcc_walks and problems/naw_fcc_walks only; the
 * programs of those folders were not read. One walk is w_0 = 0, w_1, ..., w_n with consecutive points
 * nearest neighbours, all points distinct, and no two non-consecutive points nearest neighbours.
 *
 * Method: plain depth-first search on a cubic array. For every array cell, cnt holds the number of
 * walk points that are nearest neighbours of the cell, plus 100 if the cell is a walk point. A step
 * from the end point c to p is allowed exactly when cnt[p] == 1: p is free and its only neighbour on
 * the walk is c. The last two steps are counted without placing points: after an allowed step to p,
 * a further step to q is allowed exactly when cnt[q] == 0 before p is placed.
 *
 * Modes
 *   plain N           no symmetry at all: the count from the definition of the search above.
 *   sym N P R DEPTH   first step fixed (times the number of neighbours), second steps taken one per
 *                     orbit of the signed coordinate permutations that fix the first step (times the
 *                     orbit size). The walks are cut into tasks at DEPTH further steps; this process
 *                     counts the tasks whose number is R modulo P. The sum over R = 0..P-1 is a(N).
 *
 * Usage: naw_count bcc|fcc plain N        or        naw_count bcc|fcc sym N P R DEPTH
 * Output: one line with the count (an unsigned 64-bit integer; a(N) stays far below 2^63 here).
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAXZ 12
#define OCC 100

static int z;                 /* number of nearest neighbours */
static int vec[MAXZ][3];      /* the neighbour vectors */
static int off[MAXZ];         /* the same as offsets in the array */
static int side;              /* side of the cubic array */
static uint8_t *cnt;
static long tasks_p, tasks_r, task_no;

static int idx(int x, int y, int zc, int o) { return ((x + o) * side + (y + o)) * side + (zc + o); }

static void place(int p) {
    cnt[p] += OCC;
    for (int i = 0; i < z; i++) cnt[p + off[i]]++;
}

static void unplace(int p) {
    cnt[p] -= OCC;
    for (int i = 0; i < z; i++) cnt[p + off[i]]--;
}

/* the number of ways to add `left` steps to the walk that ends at the placed point c */
static uint64_t extend(int c, int left) {
    uint64_t total = 0;
    if (left == 0) return 1;
    if (left == 1) {
        for (int i = 0; i < z; i++) total += cnt[c + off[i]] == 1;
        return total;
    }
    if (left == 2) {
        for (int i = 0; i < z; i++) {
            int p = c + off[i];
            if (cnt[p] != 1) continue;
            for (int j = 0; j < z; j++) total += cnt[p + off[j]] == 0;
        }
        return total;
    }
    for (int i = 0; i < z; i++) {
        int p = c + off[i];
        if (cnt[p] != 1) continue;
        place(p);
        total += extend(p, left - 1);
        unplace(p);
    }
    return total;
}

/* the same, but the first `depth` steps only number the tasks */
static uint64_t split(int c, int left, int depth) {
    uint64_t total = 0;
    if (depth == 0 || left <= 2) {
        long mine = task_no++ % tasks_p == tasks_r;
        return mine ? extend(c, left) : 0;
    }
    for (int i = 0; i < z; i++) {
        int p = c + off[i];
        if (cnt[p] != 1) continue;
        place(p);
        total += split(p, left - 1, depth - 1);
        unplace(p);
    }
    return total;
}

/* the 48 signed permutations of the coordinates */
static void transform(int g, const int *v, int *out) {
    static const int perm[6][3] = {{0, 1, 2}, {0, 2, 1}, {1, 0, 2}, {1, 2, 0}, {2, 0, 1}, {2, 1, 0}};
    int signs = g / 6;
    for (int k = 0; k < 3; k++) out[k] = ((signs >> k) & 1 ? -1 : 1) * v[perm[g % 6][k]];
}

static int same(const int *a, const int *b) { return a[0] == b[0] && a[1] == b[1] && a[2] == b[2]; }

int main(int argc, char **argv) {
    if (argc < 4) return 2;
    int bcc = strcmp(argv[1], "bcc") == 0;
    if (!bcc && strcmp(argv[1], "fcc") != 0) return 2;
    int n = atoi(argv[3]);
    if (n < 0 || n > 40) return 2;
    z = 0;
    for (int x = -1; x <= 1; x++)
        for (int y = -1; y <= 1; y++)
            for (int w = -1; w <= 1; w++) {
                int nonzero = (x != 0) + (y != 0) + (w != 0);
                if (nonzero == (bcc ? 3 : 2)) {
                    vec[z][0] = x; vec[z][1] = y; vec[z][2] = w;
                    z++;
                }
            }
    if (z != (bcc ? 8 : 12)) return 3;
    int o = n + 2;
    side = 2 * n + 5;
    cnt = calloc((size_t)side * side * side, 1);
    if (!cnt) return 3;
    for (int i = 0; i < z; i++) off[i] = (vec[i][0] * side + vec[i][1]) * side + vec[i][2];
    int origin = idx(0, 0, 0, o);
    place(origin);

    if (strcmp(argv[2], "plain") == 0) {
        printf("%llu\n", (unsigned long long)extend(origin, n));
        return 0;
    }
    if (strcmp(argv[2], "sym") != 0 || argc != 7 || n < 2) return 2;
    tasks_p = atol(argv[4]);
    tasks_r = atol(argv[5]);
    int depth = atoi(argv[6]);
    if (tasks_p < 1 || tasks_r < 0 || tasks_r >= tasks_p || depth < 0) return 2;

    int first = origin + off[0];
    place(first);
    /* second steps, one from each orbit of the stabiliser of the first step */
    uint64_t total = 0;
    int done[MAXZ] = {0};
    for (int i = 0; i < z; i++) {
        if (done[i] || cnt[first + off[i]] != 1) continue;
        int orbit = 0;
        for (int j = 0; j < z; j++) {
            int hit = 0;
            for (int g = 0; g < 48 && !hit; g++) {
                int a[3], b[3];
                transform(g, vec[0], a);
                if (!same(a, vec[0])) continue;
                transform(g, vec[i], b);
                hit = same(b, vec[j]);
            }
            if (hit) {
                if (cnt[first + off[j]] != 1) return 4; /* an orbit must be allowed as a whole */
                done[j] = 1;
                orbit++;
            }
        }
        int second = first + off[i];
        place(second);
        total += (uint64_t)orbit * split(second, n - 2, depth);
        unplace(second);
    }
    printf("%llu\n", (unsigned long long)((uint64_t)z * total));
    return 0;
}
