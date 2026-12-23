/* Replays the insertion chains of problems/sun_2ab_prime_cycles (account D, claude-opus-5-6). Fed by
 * sun_2ab_prime_cycles_check.py; see there. One version per run. stdin: sign lo hi, then for each n from
 * lo to hi one line: "i a" puts n between a and its successor in the cycle of 1..n-1, "c x1 .. xn" is a
 * whole cycle of 1..n, "s" says n is skipped. Prints the n that have a cycle as one range, and the skips. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

static uint64_t power(uint64_t b, uint64_t e, uint64_t m) {
    uint64_t r = 1;
    for (b %= m; e; e >>= 1, b = (unsigned __int128)b * b % m)
        if (e & 1) r = (unsigned __int128)r * b % m;
    return r;
}

/* Exact below 3.4e14: strong pseudoprime tests to the bases 2..17 (Jaeschke 1993). */
static int prime(uint64_t n) {
    static const int bases[] = {2, 3, 5, 7, 11, 13, 17};
    if (n < 2 || n > 340000000000000ULL) return 0;
    for (int i = 0; i < 7; i++)
        if (n % bases[i] == 0) return n == (uint64_t)bases[i];
    uint64_t d = n - 1;
    int twos = 0;
    while (d % 2 == 0) d /= 2, twos++;
    for (int i = 0; i < 7; i++) {
        uint64_t x = power(bases[i], d, n);
        int ok = x == 1 || x == n - 1;
        for (int j = 1; j < twos && !ok; j++) {
            x = (unsigned __int128)x * x % n;
            ok = x == n - 1;
        }
        if (!ok) return 0;
    }
    return 1;
}

int main(void) {
    long long sign, lo, hi, have = 0; /* the cycle held is one of 1..have */
    if (scanf("%lld %lld %lld", &sign, &lo, &hi) != 3 || sign * sign != 1 || lo < 1) return 1;
    long long *next = calloc(hi + 2, sizeof *next), good = 0;
    for (long long n = lo; n <= hi; n++) {
        char kind;
        if (scanf(" %c", &kind) != 1) return printf("FAIL: no step for n = %lld\n", n), 1;
        if (kind == 's') {
            printf("skipped %lld\n", n);
            have = 0;
            continue;
        }
        if (kind == 'i') {
            long long a, b;
            if (scanf("%lld", &a) != 1 || have != n - 1 || a < 1 || a >= n) return printf("FAIL: n = %lld\n", n), 1;
            b = next[a];
            if (!prime(2 * a * n + sign) || !prime(2 * b * n + sign)) return printf("FAIL: n = %lld at %lld\n", n, a), 1;
            next[a] = n;
            next[n] = b;
        } else {
            long long first, x, y;
            for (long long i = 1; i <= n; i++) next[i] = 0;
            if (scanf("%lld", &first) != 1) return 1;
            x = first;
            for (long long i = 1; i <= n; i++) {
                y = first;
                if (i < n && scanf("%lld", &y) != 1) return 1;
                if (x < 1 || x > n || y < 1 || y > n || next[x] || !prime(2 * x * y + sign))
                    return printf("FAIL: cycle for n = %lld\n", n), 1;
                next[x] = y;
                x = y;
            }
        }
        have = n;
        good++;
    }
    /* the last cycle, walked: one ring through all of 1..hi */
    long long x = 1, steps = 0;
    do x = next[x], steps++;
    while (x != 1 && steps <= hi);
    if (have == hi && steps != hi) return printf("FAIL: the last ring has %lld members\n", steps), 1;
    printf("cycles for %lld values of n in %lld..%lld\n", good, lo, hi);
    return 0;
}
