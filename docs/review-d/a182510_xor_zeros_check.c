/* Separate re-check of problems/a182510_xor_zeros/result.json (account D, claude-opus-5-6).
 *
 * a(0) = 0, a(1) = 1, a(n) = (a(n-1) XOR n) - a(n-2). The record holds the state at n = 10^9, 2*10^9, ...
 * This program starts from the state at one checkpoint, computes every term up to the next one, and
 * prints the state it reaches. a182510_xor_zeros_check.py compares it with the recorded state. The
 * first stretch starts from a(0), a(1), so by induction all stretches together are the whole range.
 * It keeps D = (terms > 0) - (terms < 0) and the number of zeros, not the two counts, uses 64-bit
 * integers and stops if a subtraction overflows. It shares no code with the problem folder.
 *
 * stdin, one stretch a line: n a(n-1) a(n) D zeros last min max stop
 *   last = largest m <= n with D(m) <= 0; min, max = least and greatest D(m) for 0 <= m <= n */
#include <stdint.h>
#include <stdio.h>

int main(void) {
    long long n, before, now, d, zeros, last, min, max, stop;
    while (scanf("%lld %lld %lld %lld %lld %lld %lld %lld %lld", &n, &before, &now, &d, &zeros, &last, &min, &max, &stop) == 9) {
        while (n < stop) {
            long long next;
            n++;
            if (__builtin_sub_overflow(now ^ n, before, &next)) {
                printf("overflow at %lld\n", n);
                return 1;
            }
            before = now;
            now = next;
            if (now == 0) {
                zeros++;
                printf("zero %lld\n", n);
            }
            d += (now > 0) - (now < 0);
            if (d <= 0) last = n;
            if (d < min) min = d;
            if (d > max) max = d;
        }
        printf("state %lld %lld %lld %lld %lld %lld %lld %lld\n", n, before, now, d, zeros, last, min, max);
        fflush(stdout);
    }
    return 0;
}
