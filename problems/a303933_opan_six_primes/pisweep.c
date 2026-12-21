// pisweep.c: number of primes in each interval (lo, hi] of a file ("lo hi" per line, 64-bit),
// answered together. Endpoints <= 2^T come from a sieve table. Larger endpoints are sorted;
// pi at an endpoint is either Meissel's formula (as in picount.c, with the extra exact leaf
// phi(y, b) = pi(y) - b + 1 + P2(y, b) when p_(b+1)^3 > y and y is in the table) or, when the
// previous endpoint is within GAP, pi(previous) plus a segmented-sieve count of the gap.
// All arithmetic is integer.  Build: gcc -O2 -o pisweep pisweep.c -lm
// Usage: pisweep FILE [T] [GAP]  (GAP 0 or omitted: x/5000)      pisweep --check [T]   (pi(10^k) against known values)
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <time.h>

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
    if (y <= TAB && (uint64_t)P[b + 1] * P[b + 1] * P[b + 1] > y) { // phi = pi(y) - b + 1 + P2(y, b)
        int64_t s2 = 1 + (int64_t)pi_tab(y) - b; long top = (long)pi_tab(isqrt64(y));
        for (long i = b + 1; i <= top; i++) s2 += (int64_t)pi_tab(y / P[i]) - (i - 1);
        return s2;
    }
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
        if (rr > P[NP - 1]) { fprintf(stderr, "seg_count: sieving primes too short for %llu\n", (unsigned long long)R); exit(2); }
        for (long i = 2; i < NP && P[i] <= rr; i++) {
            uint64_t p = P[i]; uint64_t st = (L + p - 1) / p * p; if (st < p * p) st = p * p; if (!(st & 1)) st += p;
            for (uint64_t m = st; m <= R; m += 2 * p) seg[(m - L) / 2] = 0;
        }
        for (uint64_t i = 0; i < n; i++) cnt += seg[i];
    }
    free(seg); return cnt;
}

static int cmpu(const void *a, const void *b) { uint64_t x = *(const uint64_t *)a, y = *(const uint64_t *)b; return x < y ? -1 : x > y; }
static uint64_t *EX, *EP; static long NE;
static uint64_t lookup(uint64_t x) {
    if (x <= TAB) return pi_tab(x);
    long a = 0, b = NE - 1; while (a < b) { long c = (a + b) / 2; if (EX[c] >= x) b = c; else a = c + 1; }
    if (EX[a] != x) { fprintf(stderr, "lookup miss\n"); exit(2); }
    return EP[a];
}
static void setup(int T) {
    TAB = 1ull << T; build();
    uint64_t plim = 1ull << 27; if (plim > TAB) plim = TAB;
    P = malloc(sizeof(uint32_t) * (pi_tab(plim) + 4)); NP = 1;
    P[NP++] = 2; for (uint64_t x = 3; x <= plim; x += 2) if (pi_tab(x) != pi_tab(x - 1)) P[NP++] = (uint32_t)x;
    P[NP] = 0xffffffffu;
    for (uint64_t y = 0; y <= PR6; y++) { int64_t c = 0; for (uint64_t z = 1; z <= y; z++) if (z % 2 && z % 3 && z % 5 && z % 7 && z % 11 && z % 13) c++; wheel[y] = c; }
}
int main(int argc, char **argv) {
    if (argc < 2) { fprintf(stderr, "usage: pisweep FILE [T] [GAP] | pisweep --check [T]\n"); return 1; }
    int T = argc > 2 ? atoi(argv[2]) : 32;
    clock_t t0 = clock();
    setup(T);
    fprintf(stderr, "table 2^%d built cpu=%.1f\n", T, (double)(clock() - t0) / CLOCKS_PER_SEC);
    if (!strcmp(argv[1], "--check")) {
        static const uint64_t known[] = {0, 4, 25, 168, 1229, 9592, 78498, 664579, 5761455, 50847534, 455052511ull, 4118054813ull,
            37607912018ull, 346065536839ull, 3204941750802ull, 29844570422669ull, 279238341033925ull};
        int bad = 0; uint64_t x = 1;
        for (int k = 0; k <= 16; k++, x *= 10) {
            if (x / icbrt64(x) > TAB) break;
            clock_t a = clock(); uint64_t v = pi_big(x);
            printf("pi(10^%d) = %llu %s (%.2fs)\n", k, (unsigned long long)v, v == known[k] ? "ok" : "WRONG", (double)(clock() - a) / CLOCKS_PER_SEC);
            if (v != known[k]) bad = 1;
            if (x > TAB && x - 1000000 > TAB) { // sieve difference check just below 10^k
                uint64_t d = pi_big(x) - pi_big(x - 1000000), s = seg_count(x - 1000000, x);
                printf("  sieve check (10^%d - 10^6, 10^%d]: %llu %s\n", k, k, (unsigned long long)s, s == d ? "ok" : "WRONG"); if (s != d) bad = 1;
            }
        }
        return bad;
    }
    uint64_t GAP = argc > 3 ? strtoull(argv[3], 0, 10) : 0;
    FILE *f = fopen(argv[1], "r"); if (!f) return 1;
    long cap = 1 << 20, n = 0; uint64_t *L = malloc(cap * 8), *H = malloc(cap * 8);
    char a[256], b[256];
    while (fscanf(f, "%255s %255s", a, b) == 2) {
        if (!strcmp(a, "S0") || strlen(b) > 19) { fprintf(stderr, "unsupported line: %s %s\n", a, b); return 2; }
        if (n == cap) { cap *= 2; L = realloc(L, cap * 8); H = realloc(H, cap * 8); }
        L[n] = strtoull(a, 0, 10); H[n] = strtoull(b, 0, 10); n++;
    }
    EX = malloc(2 * n * 8 + 8); NE = 0;
    for (long i = 0; i < n; i++) { if (L[i] > TAB) EX[NE++] = L[i]; if (H[i] > TAB) EX[NE++] = H[i]; }
    qsort(EX, NE, 8, cmpu);
    long u = 0; for (long i = 0; i < NE; i++) if (!u || EX[i] != EX[u - 1]) EX[u++] = EX[i]; NE = u;
    EP = malloc(NE * 8 + 8);
    uint64_t prev = TAB, pprev = pi_tab(TAB); long nmeis = 0, nsieve = 0; unsigned __int128 sieved = 0;
    for (long i = 0; i < NE; i++) {
        uint64_t x = EX[i];
        uint64_t gap = GAP ? GAP : x / 5000;   // GAP = 0: adaptive, about the cost of one Meissel evaluation
        if (x - prev <= gap) { pprev += seg_count(prev, x); nsieve++; sieved += x - prev; }
        else { pprev = pi_big(x); nmeis++; }
        prev = x; EP[i] = pprev;
        if ((i & 1023) == 0) fprintf(stderr, "endpoint %ld/%ld x=%llu meissel=%ld sieved=%ld cpu=%.0f\n", i, NE, (unsigned long long)x, nmeis, nsieve, (double)(clock() - t0) / CLOCKS_PER_SEC);
    }
    unsigned __int128 tot = 0;
    for (long i = 0; i < n; i++) {
        uint64_t c = H[i] > L[i] ? lookup(H[i]) - lookup(L[i]) : 0; tot += c;
        printf("%llu %llu %llu\n", (unsigned long long)L[i], (unsigned long long)H[i], (unsigned long long)c);
    }
    char buf[64]; int k = 0; if (!tot) buf[k++] = '0'; while (tot) { buf[k++] = '0' + (int)(tot % 10); tot /= 10; }
    printf("TOTAL intervals=%ld count=", n); while (k) putchar(buf[--k]);
    printf(" endpoints=%ld meissel=%ld sieved=%ld cpu=%.1fs\n", NE, nmeis, nsieve, (double)(clock() - t0) / CLOCKS_PER_SEC);
    return 0;
}
