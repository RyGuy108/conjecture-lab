// picount.c: count primes in intervals (lo, hi] ("lo hi" per line, 64-bit) using a sieve
// table pi(x) for x <= 2^T and, above it, Meissel's formula
//   pi(x) = phi(x, a) + a - 1 - sum_{a < i <= pi(sqrt x)} (pi(x/p_i) - i + 1),  a = pi(x^(1/3)),
// valid while x^(2/3) <= 2^T. phi(y, b) by Legendre recursion with a primorial wheel for
// b <= 6 and the closed form 1 + pi(y) - b once p_(b+1)^2 > y (y in the table).
// Short intervals (length <= SHORT) are sieved directly. All arithmetic is integer.
// Build: gcc -O2 -o picount picount.c -lm     Usage: picount FILE [T] [SHORT] [cap]
// With the fourth argument "cap", each interval is cut to (lo, min(hi, 2^T)] and counted
// from the table only (an exact count of a subset, used for lower bounds).
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>

static uint64_t TAB; static uint64_t *obits; static uint64_t *ocum;
static uint64_t isqrt64(uint64_t x) { uint64_t r = (uint64_t)sqrtl((long double)x); while (r * r > x) r--; while ((r + 1) * (r + 1) <= x) r++; return r; }
static uint64_t icbrt64(uint64_t x) { uint64_t r = (uint64_t)cbrtl((long double)x); while (r * r * r > x) r--; while ((r + 1) * (r + 1) * (r + 1) <= x) r++; return r; }
static void build(void) {
    uint64_t nw = TAB / 128 + 2; obits = malloc(nw * 8); ocum = malloc(nw * 8);
    memset(obits, 0xff, nw * 8); obits[0] &= ~1ull;
    uint64_t r = isqrt64(TAB + 256) + 1;
    for (uint64_t p = 3; p <= r; p += 2) {
        if (!((obits[p >> 7] >> ((p >> 1) & 63)) & 1)) continue;
        for (uint64_t m = p * p; m <= TAB + 128; m += 2 * p) obits[m >> 7] &= ~(1ull << ((m >> 1) & 63));
    }
    uint64_t c = 0; for (uint64_t w = 0; w < nw; w++) { ocum[w] = c; c += __builtin_popcountll(obits[w]); }
}
static uint64_t pi_tab(uint64_t x) {
    if (x < 2) return 0;
    uint64_t j = (x - 1) >> 1, w = j >> 6, b = j & 63;
    uint64_t mask = (b == 63) ? ~0ull : ((1ull << (b + 1)) - 1);
    return 1 + ocum[w] + __builtin_popcountll(obits[w] & mask);
}
static uint32_t *P; static long NP; // P[1] = 2, P[2] = 3, ...
static int64_t wheel[30030 + 1]; static const uint64_t PR6 = 30030, PHI6 = 5760;
static int64_t phi(uint64_t y, long b) {
    if (b <= 6) {
        if (b == 6) return (int64_t)((y / PR6) * PHI6) + wheel[y % PR6];
        // tiny b: direct inclusion-exclusion
        if (b == 0) return (int64_t)y;
        return phi(y, b - 1) - phi(y / P[b], b - 1);
    }
    if (y < P[b + 1]) return 1;
    if (y <= TAB && (uint64_t)P[b + 1] * P[b + 1] > y) return 1 + (int64_t)pi_tab(y) - b;
    int64_t s = phi(y, 6);
    for (long i = 7; i <= b; i++) {
        uint64_t yi = y / P[i];
        if (yi < P[i]) { s -= (b - i + 1); break; } // remaining terms are all phi = 1
        s -= phi(yi, i - 1);
    }
    return s;
}
static uint64_t pi_big(uint64_t x) {
    if (x <= TAB) return pi_tab(x);
    uint64_t c = icbrt64(x), r = isqrt64(x);
    if ((x / c) > TAB) { fprintf(stderr, "x too large for table: %llu\n", (unsigned long long)x); exit(2); }
    long a = (long)pi_tab(c), bb = (long)pi_tab(r);
    int64_t res = phi(x, a) + a - 1;
    for (long i = a + 1; i <= bb; i++) res -= (int64_t)pi_tab(x / P[i]) - (i - 1);
    return (uint64_t)res;
}
static uint64_t seg_count(uint64_t lo, uint64_t hi) { // primes in (lo, hi], odd-only byte sieve
    uint64_t a = lo + 1, cnt = 0; if (hi < a) return 0;
    if (a <= 2 && hi >= 2) cnt++;
    if (!(a & 1)) a++; if (a < 3) a = 3; if (a > hi) return cnt;
    const uint64_t B = 1 << 22; char *seg = malloc(B); // seg[i] <-> L + 2i
    for (uint64_t L = a; L <= hi; L += 2 * B) {
        uint64_t R = L + 2 * (B - 1); if (R > hi) R = hi; if (!(R & 1)) R--; if (R < L) break;
        uint64_t n = (R - L) / 2 + 1; memset(seg, 1, n);
        uint64_t rr = isqrt64(R);
        for (long i = 2; i < NP && P[i] <= rr; i++) {
            uint64_t p = P[i]; uint64_t st = (L + p - 1) / p * p; if (st < p * p) st = p * p; if (!(st & 1)) st += p;
            for (uint64_t m = st; m <= R; m += 2 * p) seg[(m - L) / 2] = 0;
        }
        for (uint64_t i = 0; i < n; i++) cnt += seg[i];
    }
    free(seg); return cnt;
}
int main(int argc, char **argv) {
    if (argc < 2) { fprintf(stderr, "usage: picount FILE [T] [SHORT]\n"); return 1; }
    int T = argc > 2 ? atoi(argv[2]) : 32; TAB = 1ull << T;
    uint64_t SHORT = argc > 3 ? strtoull(argv[3], 0, 10) : 50000000ull;
    int CAPMODE = argc > 4 && !strcmp(argv[4], "cap");
    build();
    uint64_t plim = 1ull << 27; if (plim > TAB) plim = TAB; // primes up to 1.3e8 (sqrt of 1.8e16)
    P = malloc(sizeof(uint32_t) * (pi_tab(plim) + 4)); NP = 1;
    P[NP++] = 2; for (uint64_t x = 3; x <= plim; x += 2) if (pi_tab(x) != pi_tab(x - 1)) P[NP++] = (uint32_t)x;
    P[NP] = 0xffffffffu;
    for (uint64_t y = 0; y <= PR6; y++) { int64_t c = 0; for (uint64_t z = 1; z <= y; z++) if (z % 2 && z % 3 && z % 5 && z % 7 && z % 11 && z % 13) c++; wheel[y] = c; }
    FILE *f = fopen(argv[1], "r"); if (!f) return 1;
    char a[256], b[256]; unsigned __int128 tot = 0; long n = 0;
    while (fscanf(f, "%255s %255s", a, b) == 2) {
        if (!strcmp(a, "S0") || strlen(b) > 19) { fprintf(stderr, "unsupported line: %s %s\n", a, b); return 2; }
        uint64_t l = strtoull(a, 0, 10), h = strtoull(b, 0, 10), c;
        if (CAPMODE) { uint64_t hh = h < TAB ? h : TAB; c = (l < hh) ? pi_tab(hh) - pi_tab(l) : 0; }
        else if (h - l <= SHORT && h > TAB) c = seg_count(l, h); else c = pi_big(h) - pi_big(l);
        tot += c; n++;
        printf("%llu %llu %llu\n", (unsigned long long)l, (unsigned long long)h, (unsigned long long)c);
    }
    char buf[64]; int k = 0; if (!tot) buf[k++] = '0'; while (tot) { buf[k++] = '0' + (int)(tot % 10); tot /= 10; }
    printf("TOTAL intervals=%ld count=", n); while (k) putchar(buf[--k]); putchar('\n');
    return 0;
}
