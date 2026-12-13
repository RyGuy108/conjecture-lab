/* gen_subset.c: write CNF(S(a)) in DIMACS, byte for byte as subset_sat.py writes it, with
 * memory linear in N(a) (a bitmap of S) instead of Python objects per solution.
 *
 * Build:  gcc -O2 -o gen_subset gen_subset.c
 * Usage:  ./gen_subset a out.cnf [r]        (r = residue, default 1)
 * Prints "integers clauses" on stdout.
 *
 * S = {1} with every x <= N = a^3 + a^2 + 23a + 1 that is r (mod a) or 0 (mod 11). Clause
 * order (as subset_clauses in subset_sat.py): "i has a colour" for i in S increasing; then for
 * x = 11, 22, ... <= max S (step = a*x/11), for y in S increasing with z = y + step <= max S
 * and z in S, for colours 0, 1, 2 the clause "not all of the distinct members of {x, y, z}
 * (increasing) have that colour"; then the unit clause "1 has colour 0". Variable
 * 3(i - 1) + c + 1 is "i has colour c". Two passes: count, then write.
 * Only for a coprime to 11 (then every solution of a*x + 11y = 11z has x = 11k, z = y + ak).
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef long long i64;
static FILE *out;
static char obuf[1 << 16];
static size_t olen;

static void flush_out(void) {
    if (olen && fwrite(obuf, 1, olen, out) != olen) { perror("write"); exit(1); }
    olen = 0;
}
static void put_int(i64 v) {
    char tmp[24];
    int n = 0, neg = v < 0;
    unsigned long long u = neg ? -(unsigned long long)v : (unsigned long long)v;
    do { tmp[n++] = (char)('0' + u % 10); u /= 10; } while (u);
    if (olen + 26 > sizeof obuf) flush_out();
    if (neg) obuf[olen++] = '-';
    while (n) obuf[olen++] = tmp[--n];
}
static void put_ch(char c) {
    if (olen + 1 > sizeof obuf) flush_out();
    obuf[olen++] = c;
}
static i64 var(i64 i, int c) { return 3 * (i - 1) + c + 1; }

int main(int argc, char **argv) {
    if (argc < 3 || argc > 4) { fprintf(stderr, "usage: gen_subset a out.cnf [r]\n"); return 2; }
    i64 a = atoll(argv[1]), r = argc == 4 ? atoll(argv[3]) : 1;
    if (a < 12 || a % 11 == 0 || r < 0 || r >= a) { fprintf(stderr, "bad a or r\n"); return 2; }
    i64 n = a * a * a + a * a + 23 * a + 1;
    uint8_t *in = calloc((size_t)n + 1, 1);
    i64 *mem = malloc(((size_t)n + 1) * sizeof *mem), m = 0;
    if (!in || !mem) { fprintf(stderr, "out of memory\n"); return 1; }
    for (i64 x = 1; x <= n; x++)
        if (x == 1 || x % a == r || x % 11 == 0) { in[x] = 1; mem[m++] = x; }
    i64 mx = mem[m - 1];

    /* pass 1: count solutions */
    i64 sols = 0;
    for (i64 x = 11; x <= mx; x += 11) {
        i64 step = a * (x / 11);
        for (i64 j = 0; j < m && mem[j] + step <= mx; j++)
            if (in[mem[j] + step]) sols++;
    }
    i64 count = m + 3 * sols + 1;

    out = fopen(argv[2], "wb");
    if (!out) { perror("open"); return 1; }
    memcpy(obuf, "p cnf ", 6); olen = 6;
    put_int(3 * mx); put_ch(' '); put_int(count); put_ch('\n');
    for (i64 j = 0; j < m; j++) {
        for (int c = 0; c < 3; c++) { put_int(var(mem[j], c)); put_ch(' '); }
        put_ch('0'); put_ch('\n');
    }
    i64 written = 0;
    for (i64 x = 11; x <= mx; x += 11) {
        i64 step = a * (x / 11);
        for (i64 j = 0; j < m && mem[j] + step <= mx; j++) {
            i64 y = mem[j], z = y + step;
            if (!in[z]) continue;
            /* distinct members of {x, y, z} in increasing order (y < z always) */
            i64 t[3]; int k = 0;
            if (x < y) { t[k++] = x; t[k++] = y; t[k++] = z; }
            else if (x == y) { t[k++] = y; t[k++] = z; }
            else if (x < z) { t[k++] = y; t[k++] = x; t[k++] = z; }
            else if (x == z) { t[k++] = y; t[k++] = z; }
            else { t[k++] = y; t[k++] = z; t[k++] = x; }
            for (int c = 0; c < 3; c++) {
                for (int q = 0; q < k; q++) { put_int(-var(t[q], c)); put_ch(' '); }
                put_ch('0'); put_ch('\n');
            }
            written++;
        }
    }
    put_int(var(1, 0)); put_ch(' '); put_ch('0'); put_ch('\n');
    flush_out();
    if (fclose(out)) { perror("close"); return 1; }
    if (written != sols) { fprintf(stderr, "internal: %lld != %lld\n", written, sols); return 1; }
    printf("%lld %lld\n", m, count);
    return 0;
}
