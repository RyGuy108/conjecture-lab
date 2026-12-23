/* Separate check of problems/a113257_no_square (account D, claude-opus-5-6): for every n with
 * 2 <= n <= N, a(n) = sum_{i=1..n} (i^2)^((n-i+1)^2) is not a square, because it is a non-residue
 * modulo some odd prime p. The recorded sieve uses 64, 729, 25, 49 and the primes 11..131; this one
 * uses only odd primes, from 3 up, and needs no record.
 *
 * Mod p a term is f(i, s) = i^(2 s^2) with s = n+1-i: 0 if p | i, and otherwise it depends on i mod p
 * and s mod p-1. Let T = p(p-1). In any T consecutive i the pair (i mod p, n+1-i mod p-1) takes every
 * value once, since gcd(p, p-1) = 1. So the T terms i = 1..T add up to a constant B, the terms left are
 * those of a(n-T) (shift i by T; s = n+1-i goes with n), and a(n) = a(n-T) + B, hence with n = qT + r
 * a(n) = a(r) + qB (mod p), of period pT in n. a(r) is summed term by term for r < T.
 *
 *   cc -O2 -pthread -o CHECK docs/review-d/a113257_no_square_check.c && ./CHECK 10000000000
 *   ./CHECK 200 brute     compares a(n) mod p with modular powers taken term by term
 *   ./CHECK 10000000000 square N0    treats N0 as a square everywhere: must end in FAIL */
#include <pthread.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

enum { MAXP = 110, THREADS = 6, BLOCK = 1 << 18 };
static int primes[MAXP], count;
static uint8_t *residue_or_not[MAXP]; /* 1 if a(n) is a non-residue, by n mod period */
static int64_t period[MAXP], last_n, planted = -1;
static int64_t next_block = 0, open_total = 0, worst = 0;
static pthread_mutex_t lock = PTHREAD_MUTEX_INITIALIZER;

static int64_t power(int64_t b, int64_t e, int64_t m) {
    int64_t r = 1 % m;
    for (b %= m; e; e >>= 1, b = b * b % m)
        if (e & 1) r = r * b % m;
    return r;
}

static int build(int k, int p) {
    int64_t T = (int64_t)p * (p - 1), B = 0;
    int *f = malloc(sizeof(int) * T), *a = calloc(T, sizeof(int));
    char *square = calloc(p, 1);
    for (int x = 0; x < p; x++) square[(int64_t)x * x % p] = 1;
    for (int i = 0; i < p; i++)
        for (int s = 0; s < p - 1; s++) {
            f[i * (p - 1) + s] = i ? (int)power(i, 2 * ((int64_t)s * s % (p - 1)), p) : 0;
            B += f[i * (p - 1) + s];
        }
    for (int64_t r = 1; r < T; r++) {
        int64_t sum = 0;
        int im = 1 % p, sm = r % (p - 1);
        for (int64_t i = 1; i <= r; i++) {
            sum += f[im * (p - 1) + sm];
            if (++im == p) im = 0;
            if (--sm < 0) sm = p - 2;
        }
        a[r] = sum % p;
    }
    primes[k] = p;
    period[k] = T * p;
    residue_or_not[k] = malloc(period[k]);
    for (int64_t n = 0; n < period[k]; n++) residue_or_not[k][n] = !square[(a[n % T] + n / T * (B % p)) % p];
    free(f); free(a); free(square);
    return 0;
}

static void *work(void *unused) {
    static __thread int32_t left[BLOCK];
    (void)unused;
    for (;;) {
        pthread_mutex_lock(&lock);
        int64_t start = 2 + next_block++ * BLOCK;
        pthread_mutex_unlock(&lock);
        if (start > last_n) return 0;
        int size = 0, deepest = 0;
        for (int64_t n = start; n < start + BLOCK && n <= last_n; n++) left[size++] = (int32_t)(n - start);
        for (int k = 0; k < count && size; k++) {
            uint32_t base = start % period[k], P = period[k];
            int kept = 0;
            for (int j = 0; j < size; j++) {
                if (!residue_or_not[k][(base + left[j]) % P] || start + left[j] == planted) left[kept++] = left[j];
            }
            size = kept;
            deepest = k;
        }
        pthread_mutex_lock(&lock);
        open_total += size;
        if (deepest > worst) worst = deepest;
        if (size) printf("not shown: n = %lld\n", (long long)(start + left[0]));
        pthread_mutex_unlock(&lock);
    }
}

int main(int argc, char **argv) {
    last_n = argc > 1 ? atoll(argv[1]) : 100000;
    int largest = 199;
    for (int p = 3; p <= largest; p += 2) {
        int prime = 1;
        for (int d = 3; d * d <= p; d += 2) prime &= p % d != 0;
        if (prime) build(count++, p);
    }
    if (argc > 2 && !strcmp(argv[2], "brute")) {
        for (int k = 0; k < count; k++) {
            int p = primes[k];
            for (int64_t n = 1; n <= last_n; n++) {
                int64_t sum = 0;
                for (int64_t i = 1; i <= n; i++) sum += power(i, 2 * (n - i + 1) * (n - i + 1), p);
                int residue = 0;
                for (int64_t x = 0; x < p; x++) residue |= x * x % p == sum % p;
                if (residue == residue_or_not[k][n % period[k]]) {
                    printf("FAIL: p = %d, n = %lld\n", p, (long long)n);
                    return 1;
                }
            }
        }
        printf("OK: the tables agree with term-by-term sums for n <= %lld and %d primes\n", (long long)last_n, count);
        return 0;
    }
    if (argc > 3) planted = atoll(argv[3]);
    pthread_t threads[THREADS];
    for (int i = 0; i < THREADS; i++) pthread_create(&threads[i], 0, work, 0);
    for (int i = 0; i < THREADS; i++) pthread_join(threads[i], 0);
    if (open_total) {
        printf("FAIL: %lld values of n not shown\n", (long long)open_total);
        return 1;
    }
    printf("OK: a(n) is not a square for 2 <= n <= %lld; primes used 3..%d\n", (long long)last_n, primes[worst]);
    return 0;
}
