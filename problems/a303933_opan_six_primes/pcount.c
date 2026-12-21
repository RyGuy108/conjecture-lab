// pcount.c: count primes in half-open intervals (lo, hi], one "lo hi" pair per input line
// (64-bit). Short intervals: segmented sieve of the interval with base primes <= sqrt(hi).
// Long intervals: pi(hi) - pi(lo) with the Lucy_Hedgehog recursion
//   S(v, p) = S(v, p-1) - [S(v/p, p-1) - S(p-1, p-1)] over v in {floor(x/k)},
// exact integer arithmetic, O(x^(3/4)) time per call. Prints the total.
// Build: gcc -O2 -o pcount pcount.c -lm     Usage: pcount FILE [SHORTLEN]
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>

static uint64_t isqrt64(uint64_t x) { uint64_t r = (uint64_t)sqrtl((long double)x); while (r * r > x) r--; while ((r + 1) * (r + 1) <= x) r++; return r; }

static uint64_t lucy_pi(uint64_t x) {
    if (x < 2) return 0;
    uint64_t r = isqrt64(x);
    // values v = x/k for k = 1..r (large) and v = 1..r (small)
    uint64_t *lo = malloc((r + 2) * 8), *hi = malloc((r + 2) * 8); // lo[v] = S(v), hi[k] = S(x/k)
    for (uint64_t v = 1; v <= r; v++) lo[v] = v - 1;
    for (uint64_t k = 1; k <= r; k++) hi[k] = x / k - 1;
    for (uint64_t p = 2; p <= r; p++) {
        if (lo[p] == lo[p - 1]) continue; // p not prime
        uint64_t sp = lo[p - 1], p2 = p * p;
        uint64_t kmax = r; if (x / p2 < kmax) kmax = x / p2;
        for (uint64_t k = 1; k <= kmax; k++) {
            uint64_t d = k * p;
            uint64_t sv = (d <= r) ? hi[d] : lo[x / d];
            hi[k] -= sv - sp;
        }
        for (uint64_t v = r; v >= p2; v--) lo[v] -= lo[v / p] - sp;
    }
    uint64_t res = hi[1]; free(lo); free(hi); return res;
}

static uint32_t *bp; static long nbp;
static void base_primes(uint64_t lim) {
    char *s = calloc(lim + 1, 1); bp = malloc(sizeof(uint32_t) * (lim / 2 + 10)); nbp = 0;
    for (uint64_t i = 2; i <= lim; i++) if (!s[i]) { bp[nbp++] = (uint32_t)i; for (uint64_t m = i * i; m <= lim; m += i) s[m] = 1; }
    free(s);
}
static uint64_t seg_count(uint64_t lo, uint64_t hi) { // primes in (lo, hi]
    uint64_t a = lo + 1, cnt = 0; if (hi < a) return 0;
    const uint64_t B = 1 << 24; char *seg = malloc(B);
    for (uint64_t L = a; L <= hi; L += B) {
        uint64_t R = L + B - 1; if (R > hi) R = hi; uint64_t n = R - L + 1;
        memset(seg, 1, n);
        uint64_t rr = isqrt64(R);
        for (long i = 0; i < nbp && bp[i] <= rr; i++) {
            uint64_t p = bp[i]; uint64_t st = (L + p - 1) / p * p; if (st < p * p) st = p * p;
            for (uint64_t m = st; m <= R; m += p) seg[m - L] = 0;
        }
        for (uint64_t i = 0; i < n; i++) if (seg[i] && L + i >= 2) cnt++;
    }
    free(seg); return cnt;
}

int main(int argc, char **argv) {
    if (argc < 2) { fprintf(stderr, "usage: pcount FILE [SHORTLEN]\n"); return 1; }
    uint64_t SHORT = argc > 2 ? strtoull(argv[2], 0, 10) : 200000000ull;
    FILE *f = fopen(argv[1], "r"); if (!f) return 1;
    char a[256], b[256]; unsigned __int128 tot = 0; long n = 0; uint64_t maxhi = 0;
    // first pass: max hi for base primes
    while (fscanf(f, "%255s %255s", a, b) == 2) { if (!strcmp(a, "S0")) { fprintf(stderr, "S0 line not handled\n"); return 2; }
        if (strlen(b) > 19) { fprintf(stderr, "value too large\n"); return 2; } uint64_t h = strtoull(b, 0, 10); if (h > maxhi) maxhi = h; }
    if (maxhi > 4000000000000000000ull) { fprintf(stderr, "hi too large\n"); return 2; }
    base_primes(isqrt64(maxhi) + 2);
    rewind(f);
    while (fscanf(f, "%255s %255s", a, b) == 2) {
        uint64_t l = strtoull(a, 0, 10), h = strtoull(b, 0, 10); uint64_t c;
        if (h - l <= SHORT) c = seg_count(l, h); else c = lucy_pi(h) - lucy_pi(l);
        tot += c; n++;
        printf("%llu %llu %llu\n", (unsigned long long)l, (unsigned long long)h, (unsigned long long)c);
    }
    char buf[64]; int k = 0; if (!tot) buf[k++] = '0'; while (tot) { buf[k++] = '0' + (int)(tot % 10); tot /= 10; }
    printf("TOTAL intervals=%ld count=", n); while (k) putchar(buf[--k]); putchar('\n');
    return 0;
}
