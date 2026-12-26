/* Reviewer's check of the existence part of problems/boxes_by_cubes (account D, model claude-fable-5-2, 2026-12-26).
 *
 *   cc -O2 -o build boxes_by_cubes_fable_build.c
 *   ./build < input
 *
 * Input (numbers separated by white space):
 *   size largest_cube count          then count pinwheels  h y z a b c d
 *   then any number of questions:
 *     R lo hi      are all boxes x <= y <= z with lo <= x and z <= hi built?
 *     F h lo hi    are all boxes h x y x z with lo <= y <= z <= hi built?
 *     D volume     print every built box x <= y <= z with x y z <= volume
 *
 * A box is "built" if it is a cube of prime side at most largest_cube, or it is cut by a plane into two built boxes,
 * or it is the box h x y x z of a pinwheel whose five parts are built. The five parts are painted on the y x z grid,
 * cell by cell, from the five rectangles of PROOF.md, section 4, and must cover every cell once.
 * Boxes are visited once, in the order of their sorted sides: the parts of a cut and of a pinwheel come earlier in it.
 * Written from PROOF.md, section 4; it shares no code with the programs in problems/.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAX 260
static unsigned char built[MAX][MAX][MAX];
static int (*wheel)[7], wheels, size, largest;
static unsigned char paint[MAX * MAX];

static int is_built(int a, int b, int c) {
    int t;
    if (a > b) { t = a; a = b; b = t; }
    if (b > c) { t = b; b = c; c = t; }
    if (a > b) { t = a; a = b; b = t; }
    if (a < 1 || c > size) return 0;
    return built[a][b][c];
}

static int prime(int n) {
    if (n < 2) return 0;
    for (int k = 2; k * k <= n; k++)
        if (n % k == 0) return 0;
    return 1;
}

/* 1 if the record is a pinwheel for a box with these sorted sides and its five parts are built */
static int by_pinwheel(const int *p, int x, int y, int z) {
    int h = p[0], Y = p[1], Z = p[2], a = p[3], b = p[4], c = p[5], d = p[6];
    int s[3] = {h, Y, Z}, t;
    if (s[0] > s[1]) { t = s[0]; s[0] = s[1]; s[1] = t; }
    if (s[1] > s[2]) { t = s[1]; s[1] = s[2]; s[2] = t; }
    if (s[0] > s[1]) { t = s[0]; s[0] = s[1]; s[1] = t; }
    if (s[0] != x || s[1] != y || s[2] != z) return 0;
    if (!(0 < a && a < d && d < Y && 0 < c && c < b && b < Z)) return 0;
    int r[5][4] = {{0, a, 0, b}, {a, Y, 0, c}, {d, Y, c, Z}, {0, d, b, Z}, {a, d, c, b}};
    memset(paint, 0, (size_t)Y * Z);
    for (int k = 0; k < 5; k++)
        for (int i = r[k][0]; i < r[k][1]; i++)
            for (int j = r[k][2]; j < r[k][3]; j++)
                paint[i * Z + j]++;
    for (int i = 0; i < Y * Z; i++)
        if (paint[i] != 1) return 0;
    for (int k = 0; k < 5; k++)
        if (!is_built(h, r[k][1] - r[k][0], r[k][3] - r[k][2])) return 0;
    return 1;
}

int main(void) {
    if (scanf("%d %d %d", &size, &largest, &wheels) != 3 || size < 2 || size >= MAX || wheels < 0) return 2;
    wheel = malloc(sizeof(int[7]) * (wheels + 1));
    for (int w = 0; w < wheels; w++)
        for (int k = 0; k < 7; k++)
            if (scanf("%d", &wheel[w][k]) != 1 || wheel[w][k] < 1 || wheel[w][k] >= MAX) return 2;
    long cubes = 0, cuts = 0, used = 0, total = 0;
    for (int x = 1; x <= size; x++)
        for (int y = x; y <= size; y++)
            for (int z = y; z <= size; z++) {
                int ok = 0, how = 0;
                if (x == z && x <= largest && prime(x)) { ok = 1; how = 1; }
                for (int k = 1; !ok && 2 * k <= x; k++) ok = is_built(k, y, z) && is_built(x - k, y, z);
                for (int k = 1; !ok && 2 * k <= y; k++) ok = is_built(x, k, z) && is_built(x, y - k, z);
                for (int k = 1; !ok && 2 * k <= z; k++) ok = is_built(x, y, k) && is_built(x, y, z - k);
                if (ok && !how) how = 2;
                for (int w = 0; !ok && w < wheels; w++)
                    if (by_pinwheel(wheel[w], x, y, z)) { ok = 1; how = 3; }
                built[x][y][z] = (unsigned char)ok;
                total += ok; cubes += how == 1; cuts += how == 2; used += how == 3;
            }
    printf("built %ld boxes with sides up to %d: %ld cubes, %ld by a cut, %ld by a pinwheel\n", total, size, cubes, cuts, used);
    char what[8];
    int bad = 0;
    while (scanf("%7s", what) == 1) {
        if (what[0] == 'R') {
            int lo, hi; long missing = 0, count = 0;
            if (scanf("%d %d", &lo, &hi) != 2) return 2;
            for (int x = lo; x <= hi; x++) for (int y = x; y <= hi; y++) for (int z = y; z <= hi; z++) {
                count++;
                if (!is_built(x, y, z)) { if (missing < 20) printf("missing %d %d %d\n", x, y, z); missing++; }
            }
            printf("R %d %d: %ld boxes, %ld missing\n", lo, hi, count, missing); bad |= missing > 0;
        } else if (what[0] == 'F') {
            int h, lo, hi; long missing = 0, count = 0;
            if (scanf("%d %d %d", &h, &lo, &hi) != 3) return 2;
            for (int y = lo; y <= hi; y++) for (int z = y; z <= hi; z++) {
                count++;
                if (!is_built(h, y, z)) { if (missing < 20) printf("missing %d %d %d\n", h, y, z); missing++; }
            }
            printf("F %d %d %d: %ld boxes, %ld missing\n", h, lo, hi, count, missing); bad |= missing > 0;
        } else if (what[0] == 'D') {
            int volume;
            if (scanf("%d", &volume) != 1) return 2;
            for (int x = 1; x <= size; x++) for (int y = x; y <= size; y++) for (int z = y; z <= size; z++)
                if ((long)x * y * z <= volume) printf("B %d %d %d %d\n", x, y, z, built[x][y][z]);
        } else return 2;
    }
    return bad;
}
