/* Non-square certificates for OEIS A113257, a(n) = sum_{i=1}^n (i^2)^((n-i+1)^2).
   Usage: a113257_cert LO HI QMAX
   For each n in [LO, HI] prints "n m r": the first modulus m in 4, 3, 5, 7, ... (odd primes < QMAX)
   with r = a(n) mod m a non-square mod m, or "n 0 0" if none. Exponents are reduced mod q-1
   (Fermat) for odd primes; for m = 4 the term is 1 for odd i and 0 for even i. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>

static uint64_t powmod(uint64_t b, uint64_t e, uint64_t m) {
    uint64_t r = 1 % m; b %= m;
    while (e) { if (e & 1) r = r * b % m; b = b * b % m; e >>= 1; }
    return r;
}

static uint64_t amod_prime(uint64_t n, uint64_t q) {
    uint64_t s = 0;
    for (uint64_t i = 1; i <= n; i++) {
        uint64_t b = i % q;
        if (b == 0) continue;
        uint64_t k = (n - i + 1) % (q - 1);
        uint64_t e = k * k % (q - 1);
        s += powmod(b * b % q, e, q);
        if (s >= q) s -= q;
    }
    return s;
}

static int is_qnr(uint64_t r, uint64_t q) { return r != 0 && powmod(r, (q - 1) / 2, q) == q - 1; }

int main(int argc, char **argv) {
    if (argc != 4) { fprintf(stderr, "usage: LO HI QMAX\n"); return 2; }
    uint64_t lo = strtoull(argv[1], 0, 10), hi = strtoull(argv[2], 0, 10), qmax = strtoull(argv[3], 0, 10);
    char *comp = calloc(qmax + 1, 1);
    for (uint64_t p = 2; p * p <= qmax; p++) if (!comp[p]) for (uint64_t j = p * p; j <= qmax; j += p) comp[j] = 1;
    for (uint64_t n = lo; n <= hi; n++) {
        uint64_t m4 = ((n + 1) / 2) % 4; /* number of odd i in [1, n], mod 4 */
        if (m4 == 2 || m4 == 3) { printf("%llu 4 %llu\n", (unsigned long long)n, (unsigned long long)m4); continue; }
        int done = 0;
        for (uint64_t q = 3; q < qmax && !done; q += 2) {
            if (comp[q]) continue;
            uint64_t r = amod_prime(n, q);
            if (is_qnr(r, q)) { printf("%llu %llu %llu\n", (unsigned long long)n, (unsigned long long)q, (unsigned long long)r); done = 1; }
        }
        if (!done) printf("%llu 0 0\n", (unsigned long long)n);
    }
    return 0;
}
