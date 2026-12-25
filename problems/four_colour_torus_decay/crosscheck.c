/* Cross-check of the colouring counts used by verify.py, by separately written code and other routes.
 *
 * Part A (widths W = 2..8): Z(W,8) and Z(W,16) as the squared Frobenius norms of T^4 and T^8. Every
 *   proper colouring of the cycle C_W is used as a starting row (no symmetry at all), and rows are
 *   added site by site over tables of mixed rows.
 * Part B (h = 3, 5, 7): the colourings of C_16 x P_h with rows of length 16, as |T_16^((h-1)/2) 1|^2.
 *   verify.py reads the same graph the other way, as the trace of the 16th power of a path matrix.
 * Part C (h = 2..7): the colourings of C_8 x P_h as 1^T T_8^(h-1) 1, printed for comparison.
 *
 * All sums are taken modulo three primes just below 2^62; the output is one line per residue.
 * search.py combines the residues. Build and run: gcc -O3 -march=native -o crosscheck crosscheck.c
 * && ./crosscheck > crosscheck_output.txt . Memory about 1.3 GB (part B), one core.
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef uint64_t u64;
typedef unsigned __int128 u128;

static u64 P;
static u64 addmod(u64 a, u64 b) { a += b; return a >= P ? a - P : a; }
static u64 mulmod(u64 a, u64 b) { return (u64)((u128)a * b % P); }
static u64 reduce3(u64 s) { if (s >= P) s -= P; if (s >= P) s -= P; return s; } /* s < 3P < 2^64 */

static u64 powmod(u64 a, u64 e) {
    u64 r = 1;
    for (; e; e >>= 1, a = mulmod(a, a)) if (e & 1) r = mulmod(r, a);
    return r;
}
/* Miller-Rabin with the first 12 primes as bases: exact for every n < 2^64. */
static int is_prime(u64 n) {
    static const u64 bases[12] = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37};
    u64 save = P, d = n - 1;
    int s = 0, ok = 1;
    P = n;
    while (!(d & 1)) { d >>= 1; s++; }
    for (int i = 0; i < 12 && ok; i++) {
        u64 x = powmod(bases[i], d);
        int pass = x == 1 || x == n - 1;
        for (int j = 1; j < s && !pass; j++) { x = mulmod(x, x); pass = x == n - 1; }
        ok = pass;
    }
    P = save;
    return ok;
}

/* ---------- Part A and C: mixed rows of width W <= 8, coded in base 4 ---------- */
#define FULL 65536
#define LANES 8
static int pow4(int k) { return 1 << (2 * k); }
static int digit(int c, int i) { return (c >> (2 * i)) & 3; }

static int listed[9][FULL], count[9], where[9][FULL]; /* the mixed rows after i new sites */
static int from[9][FULL][3], nfrom[9][FULL];

/* Mixed row after i sites: sites 0..i-1 new, sites i..W-1 old. New neighbours differ and old
 * neighbours differ; between site i-1 (new) and i (old) there is no condition. For i = 0 the old row,
 * for i = W the new row, is also closed up (site W-1 differs from site 0). */
static int allowed(int c, int i, int W) {
    for (int k = 0; k + 1 < W; k++)
        if (k + 1 != i && digit(c, k) == digit(c, k + 1)) return 0;
    if ((i == 0 || i == W) && digit(c, 0) == digit(c, W - 1)) return 0;
    return 1;
}
static void tables(int W) {
    for (int i = 0; i <= W; i++) {
        count[i] = 0;
        for (int c = 0; c < pow4(W); c++)
            if (allowed(c, i, W)) { where[i][c] = count[i]; listed[i][count[i]++] = c; }
            else where[i][c] = -1;
    }
    for (int i = 1; i <= W; i++)
        for (int k = 0; k < count[i]; k++) {
            int c = listed[i][k], s = i - 1;
            nfrom[i][k] = 0;
            for (int old = 0; old < 4; old++) {
                if (old == digit(c, s)) continue;
                int before = (c & ~(3 << (2 * s))) | (old << (2 * s));
                if (where[i - 1][before] >= 0) from[i][k][nfrom[i][k]++] = where[i - 1][before];
            }
        }
}
static u64 va[FULL][LANES], vb[FULL][LANES];
static void one_row(int W) { /* va: vector on old rows -> vector on new rows */
    for (int i = 1; i <= W; i++) {
        for (int k = 0; k < count[i]; k++) {
            u64 s[LANES] = {0};
            for (int j = 0; j < nfrom[i][k]; j++)
                for (int l = 0; l < LANES; l++) s[l] += va[from[i][k][j]][l];
            for (int l = 0; l < LANES; l++) vb[k][l] = reduce3(s[l]);
        }
        memcpy(va, vb, sizeof(vb[0]) * (size_t)count[i]);
    }
}
static u64 norm(int n) {
    u64 t = 0;
    for (int k = 0; k < n; k++) for (int l = 0; l < LANES; l++) t = addmod(t, mulmod(va[k][l], va[k][l]));
    return t;
}
static void part_a(int W) {
    tables(W);
    int n = count[0];
    u64 z8 = 0, z16 = 0;
    for (int first = 0; first < n; first += LANES) {
        memset(va, 0, sizeof(va[0]) * (size_t)n);
        for (int l = 0; l < LANES && first + l < n; l++) va[first + l][l] = 1;
        for (int step = 1; step <= 8; step++) {
            one_row(W);
            if (step == 4) z8 = addmod(z8, norm(n));
        }
        z16 = addmod(z16, norm(n));
    }
    printf("Z %d 8 %llu %llu\nZ %d 16 %llu %llu\n", W, (unsigned long long)P, (unsigned long long)z8, W,
           (unsigned long long)P, (unsigned long long)z16);
    fflush(stdout);
}
static void part_c(void) {
    tables(8);
    memset(va, 0, sizeof(va));
    for (int k = 0; k < count[0]; k++) va[k][0] = 1;
    for (int h = 2; h <= 7; h++) {
        one_row(8);
        u64 t = 0;
        for (int k = 0; k < count[8]; k++) t = addmod(t, va[k][0]);
        printf("N8 %d %llu %llu\n", h, (unsigned long long)P, (unsigned long long)t);
    }
    fflush(stdout);
}

/* ---------- Part B: rows of length 16 ----------
 * A path-proper word x_0 x_1 ... is coded as ((x_0 * 3 + e_1) * 3 + e_2) ..., x_k = x_{k-1} + 1 + e_k
 * mod 4. The new prefix is read from site 0, the old suffix from site 15 backwards, so the same
 * code serves both. The vectors T^k 1 do not change when a row is reversed, so the vector indexed
 * by complete new rows can be used directly as the vector indexed by complete (reversed) old rows. */
#define N16 16
static uint8_t *lastc; /* last colour of a coded word, by length: offset[len] + code */
static size_t pow3(int k) { size_t r = 1; while (k--) r *= 3; return r; }
static size_t words(int len) { return len == 0 ? 1 : 4 * pow3(len - 1); }
static size_t offset_[18];

static void row16(u64 *x, u64 *y) {
    for (int i = 0; i < N16; i++) { /* replace old site i by new site i */
        int m = N16 - 1 - i;        /* old sites i+1 .. 15 */
        size_t A = words(i), B = words(m);
        const uint8_t *la = lastc + offset_[i], *lb = lastc + offset_[m];
        size_t oldrows = m ? 3 * B : 4; /* codes of the old suffix from site i */
        int fan = i ? 3 : 4;
#pragma GCC ivdep
        for (size_t a = 0; a < A; a++) {
            const u64 *in = x + a * oldrows;
            for (int e = 0; e < fan; e++) {
                int c = i ? (la[a] + 1 + e) & 3 : e; /* colour of the new site */
                u64 *out = y + (a * (size_t)fan + (size_t)e) * B;
                if (m == 0) {
                    u64 s = 0;
                    for (int d = 0; d < 4; d++) if (d != c) s += in[d];
                    out[0] = reduce3(s);
                } else
                    for (size_t b = 0; b < B; b++) {
                        int skip = (c - lb[b] - 1) & 3; /* old colour lb+1+d equals c when d = skip */
                        u64 s = in[3 * b] + in[3 * b + 1] + in[3 * b + 2];
                        if (skip < 3) s -= in[3 * b + (size_t)skip];
                        out[b] = reduce3(s);
                    }
            }
        }
        u64 *t = x; x = y; y = t;
    }
    /* 16 swaps: the result is back in the caller's x. Close the row: site 15 differs from site 0. */
    size_t each = words(N16) / 4;
    const uint8_t *l = lastc + offset_[N16];
    for (size_t w = 0; w < words(N16); w++) if (l[w] == w / each) x[w] = 0;
}
static void part_b(void) {
    size_t n = words(N16), mixed = 0;
    for (int i = 0; i <= N16; i++) if (words(i) * words(N16 - i) > mixed) mixed = words(i) * words(N16 - i);
    u64 *x = malloc(mixed * 8), *y = malloc(mixed * 8);
    if (!x || !y) { fprintf(stderr, "out of memory\n"); exit(1); }
    size_t each = n / 4;
    const uint8_t *l = lastc + offset_[N16];
    for (size_t w = 0; w < n; w++) x[w] = l[w] != w / each;
    for (int k = 1; k <= 3; k++) {
        row16(x, y);
        u64 t = 0;
        for (size_t w = 0; w < n; w++) t = addmod(t, mulmod(x[w], x[w]));
        printf("N16 %d %llu %llu\n", 2 * k + 1, (unsigned long long)P, (unsigned long long)t);
        fflush(stdout);
    }
    free(x);
    free(y);
}

int main(void) {
    size_t total = 0;
    for (int len = 0; len <= N16; len++) { offset_[len] = total; total += words(len); }
    lastc = malloc(total);
    if (!lastc) return 1;
    lastc[0] = 0;
    for (int c = 0; c < 4; c++) lastc[offset_[1] + (size_t)c] = (uint8_t)c;
    for (int len = 2; len <= N16; len++)
        for (size_t w = 0; w < words(len); w++)
            lastc[offset_[len] + w] = (lastc[offset_[len - 1] + w / 3] + 1 + w % 3) & 3;
    u64 candidate = ((u64)1 << 62) - 1;
    for (int found = 0; found < 3; candidate -= 2) {
        if (!is_prime(candidate)) continue;
        found++;
        P = candidate;
        for (int W = 2; W <= 8; W++) part_a(W);
        part_c();
        part_b();
    }
    return 0;
}
