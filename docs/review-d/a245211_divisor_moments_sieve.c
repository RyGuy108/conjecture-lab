/* Review helper for a245211_divisor_moments (account D).  Own code, written without
 * reference to problems/a245211_divisor_moments/divmom_sieve.c's method: that file finds
 * exponents by marking multiples of p^k; this one strips primes from a running cofactor by
 * division.  Exact integer arithmetic (uint64 / unsigned __int128), no floats.
 *
 * For lo <= n <= hi computes tau(n), sigma(n), F(n) = sum_{d|n} d*tau(d) from the prime
 * factorisation, then tests the three equations from the OEIS definitions
 *     a(n) = F(n) - n*tau(n)          (A245211: sum over proper divisors d of d*tau(d))
 *     b(n) = n*tau(n) - a(n)          (A245212)
 *   Q1: a(n) == n        Q2: b(n) == sigma(n), n not a power of 2        Q3: b(n) == 0
 * and prints every hit plus  sum_n (F + 3*tau + 7*sigma) mod 2^64  (the quantity the
 * repository's record stores for its runs, so the two computations can be compared).
 *
 * Usage: a245211_sieve lo hi       (1 <= lo <= hi <= 10^12)
 * Size bound used: for n <= 10^12, tau(n) <= 6720 and F(n) < n*tau(n)*n/phi(n) < 2^63.
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>

typedef unsigned __int128 u128;
typedef __int128 i128;
#define BLOCK 65536u

int main(int argc, char **argv) {
    if (argc != 3) { fprintf(stderr, "usage: %s lo hi\n", argv[0]); return 2; }
    uint64_t lo = strtoull(argv[1], 0, 10), hi = strtoull(argv[2], 0, 10);
    if (lo < 1 || hi < lo || hi > 1000000000000ULL) { fprintf(stderr, "bad range\n"); return 2; }

    /* primes up to floor(sqrt(hi)) by a plain sieve */
    uint64_t root = 0;
    while ((root + 1) * (root + 1) <= hi) root++;
    unsigned char *mark = calloc(root + 2, 1);
    uint32_t *primes = malloc(sizeof(uint32_t) * (root + 2));
    size_t nprimes = 0;
    if (!mark || !primes) { fprintf(stderr, "no memory\n"); return 2; }
    for (uint64_t i = 2; i <= root; i++) {
        if (mark[i]) continue;
        primes[nprimes++] = (uint32_t)i;
        for (uint64_t j = i * i; j <= root; j += i) mark[j] = 1;
    }

    static uint64_t cof[BLOCK], Fv[BLOCK], Sv[BLOCK];
    static uint32_t Tv[BLOCK];
    uint64_t checksum = 0, hits1 = 0, hits2 = 0, hits3 = 0;

    for (uint64_t base = lo; ; base += BLOCK) {
        uint64_t top = base + BLOCK - 1;
        if (top > hi || top < base) top = hi;
        uint32_t len = (uint32_t)(top - base + 1);
        for (uint32_t i = 0; i < len; i++) { cof[i] = base + i; Fv[i] = 1; Sv[i] = 1; Tv[i] = 1; }

        for (size_t k = 0; k < nprimes; k++) {
            uint64_t p = primes[k];
            if (p * p > top) break;
            uint64_t m = base % p ? base + (p - base % p) : base;
            for (; m <= top; m += p) {
                uint32_t i = (uint32_t)(m - base);
                uint64_t c = cof[i];
                /* strip p: afterwards pw = p^e, f = sum_{j<=e} (j+1) p^j, s = sum_{j<=e} p^j */
                uint64_t pw = 1, f = 1, s = 1;
                uint32_t e = 0;
                do {
                    c /= p; e++; pw *= p;
                    f += (uint64_t)(e + 1) * pw;
                    s += pw;
                } while (c % p == 0);
                cof[i] = c;
                Fv[i] *= f; Sv[i] *= s; Tv[i] *= e + 1;
            }
        }

        for (uint32_t i = 0; i < len; i++) {
            uint64_t n = base + i, f = Fv[i], s = Sv[i], c = cof[i];
            uint64_t t = Tv[i];
            if (c > 1) {            /* one prime factor above sqrt(n), to the first power */
                f *= 2 * c + 1; s *= c + 1; t *= 2;
            }
            checksum += f + 3 * t + 7 * s;
            i128 a = (i128)f - (i128)((u128)n * t);      /* A245211(n) */
            i128 b = (i128)((u128)n * t) - a;            /* A245212(n) */
            if (a == (i128)n) { hits1++; printf("Q1 %llu\n", (unsigned long long)n); }
            if (b == (i128)s && (n & (n - 1)) != 0) { hits2++; printf("Q2 %llu\n", (unsigned long long)n); }
            if (b == 0) { hits3++; printf("Q3 %llu\n", (unsigned long long)n); }
        }
        if (top == hi) break;
    }
    printf("DONE lo=%llu hi=%llu q1=%llu q2_nonpow2=%llu q3=%llu checksum=%llu\n",
           (unsigned long long)lo, (unsigned long long)hi, (unsigned long long)hits1,
           (unsigned long long)hits2, (unsigned long long)hits3, (unsigned long long)checksum);
    return 0;
}
