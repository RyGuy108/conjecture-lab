/* Segmented sieve for F(n) = sum_{d|n} d*tau(d), tau(n), sigma(n), lo <= n <= hi.
 * Reports every n with
 *   Q1: F(n) == n*(tau(n)+1)          (A245211(n) == n)
 *   Q2: F(n) + sigma(n) == 2*n*tau(n) (A245212(n) == sigma(n)), n not a power of 2
 *   Q3: F(n) == 2*n*tau(n)            (A245212(n) == 0)
 * and a checksum: sum over n of (F + 3*tau + 7*sigma) mod 2^64.
 * Usage: divmom_sieve lo hi      (1 <= lo <= hi <= 4e12)
 * Exponents are found without division: pass k marks multiples of p^k. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

typedef unsigned __int128 u128;
#define SEG (1u << 18)

int main(int argc, char **argv) {
    if (argc != 3) { fprintf(stderr, "usage: %s lo hi\n", argv[0]); return 2; }
    uint64_t lo = strtoull(argv[1], 0, 10), hi = strtoull(argv[2], 0, 10);
    if (lo < 1 || hi < lo || hi > 4000000000000ULL) { fprintf(stderr, "bad range\n"); return 2; }
    uint64_t r = 1; while ((r + 1) * (r + 1) <= hi) r++;
    char *comp = calloc(r + 1, 1);
    uint32_t *pr = malloc(sizeof(uint32_t) * (r + 1)); size_t np = 0;
    for (uint64_t i = 2; i <= r; i++) if (!comp[i]) { pr[np++] = (uint32_t)i; for (uint64_t j = i * i; j <= r; j += i) comp[j] = 1; }
    uint64_t *F = malloc(8 * SEG), *S = malloc(8 * SEG), *P = malloc(8 * SEG);
    uint32_t *T = malloc(4 * SEG); uint8_t *E = calloc(SEG, 1);
    uint64_t chk = 0, n1 = 0, n2 = 0, n3 = 0;
    for (uint64_t L = lo; L <= hi; L += SEG) {
        uint64_t H = L + SEG - 1; if (H > hi) H = hi; uint32_t len = (uint32_t)(H - L + 1);
        for (uint32_t i = 0; i < len; i++) { F[i] = 1; S[i] = 1; P[i] = 1; T[i] = 1; }
        for (size_t k = 0; k < np; k++) {
            uint64_t p = pr[k]; if (p * p > H) break;
            uint64_t first = ((L + p - 1) / p) * p; if (first > H) continue;
            for (uint64_t pk = p;; pk *= p) {           /* E[i] = v_p(L+i) */
                uint64_t s = ((L + pk - 1) / pk) * pk; if (s > H) break;
                for (uint64_t m = s; m <= H; m += pk) E[m - L]++;
                if (pk > H / p) break;
            }
            uint64_t fe[64], se[64], pe[64]; int maxe = 0;
            fe[0] = 1; se[0] = 1; pe[0] = 1;
            for (uint64_t m = first; m <= H; m += p) {
                uint32_t i = (uint32_t)(m - L); int e = E[i]; E[i] = 0;
                while (maxe < e) { maxe++; pe[maxe] = pe[maxe - 1] * p;
                    fe[maxe] = fe[maxe - 1] + (uint64_t)(maxe + 1) * pe[maxe];
                    se[maxe] = se[maxe - 1] + pe[maxe]; }
                F[i] *= fe[e]; S[i] *= se[e]; P[i] *= pe[e]; T[i] *= (uint32_t)(e + 1);
            }
        }
        for (uint32_t i = 0; i < len; i++) {
            uint64_t n = L + i, q = n / P[i];
            uint64_t f = F[i], s = S[i]; uint32_t t = T[i];
            if (q > 1) { f *= 1 + 2 * q; s *= 1 + q; t *= 2; }
            chk += f + 3 * (uint64_t)t + 7 * s;
            u128 nt = (u128)n * t;
            if ((u128)f == nt + n) { n1++; printf("Q1 %llu\n", (unsigned long long)n); }
            if ((u128)f == 2 * nt) { n3++; printf("Q3 %llu\n", (unsigned long long)n); }
            if ((u128)f + s == 2 * nt && (n & (n - 1))) { n2++; printf("Q2 %llu\n", (unsigned long long)n); }
        }
        if (H == hi) break;
    }
    printf("RANGE %llu %llu Q1 %llu Q2nonpow2 %llu Q3 %llu CHK %llu\n", (unsigned long long)lo,
           (unsigned long long)hi, (unsigned long long)n1, (unsigned long long)n2,
           (unsigned long long)n3, (unsigned long long)chk);
    return 0;
}
