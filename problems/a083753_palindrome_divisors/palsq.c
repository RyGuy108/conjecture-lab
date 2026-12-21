/* Palindromic squares below 10^LMAX (LMAX <= 32), for OEIS A083753 at odd n (tau(P) odd iff P
   is a square). Usage: palsq LMIN LMAX
   Length L < 14: every root x with 10^(L-1) <= x^2 < 10^L. Length L >= 14: for each 7-digit
   prefix A of P, the last 7 digits of P are A reversed, so x^2 = rev(A) (mod 10^7); the roots
   x mod 10^7 come from a table, and x runs over that class inside the interval of roots whose
   squares start with A. Prints "sq L x P tau" for every palindromic square (tau = prod(2e+1)
   over the factorisation of x), then "count L N" per length. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <math.h>
typedef unsigned __int128 u128; typedef uint64_t u64; typedef uint32_t u32;

static u64 mulmod(u64 a, u64 b, u64 m) { return (u128)a * b % m; }
static u64 powmod(u64 a, u64 e, u64 m) { u64 r = 1 % m; a %= m; while (e) { if (e & 1) r = mulmod(r, a, m); a = mulmod(a, a, m); e >>= 1; } return r; }
static int isprime64(u64 n) {
    static const u64 sp[] = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37};
    if (n < 2) return 0;
    for (int i = 0; i < 12; i++) if (n % sp[i] == 0) return n == sp[i];
    u64 d = n - 1; int s = 0; while (!(d & 1)) { d >>= 1; s++; }
    for (int i = 0; i < 12; i++) {
        u64 x = powmod(sp[i], d, n); if (x == 1 || x == n - 1) continue;
        int ok = 0; for (int r = 1; r < s; r++) { x = mulmod(x, x, n); if (x == n - 1) { ok = 1; break; } }
        if (!ok) return 0;
    }
    return 1;
}
static u64 gcd64(u64 a, u64 b) { while (b) { u64 t = a % b; a = b; b = t; } return a; }
static u64 rho(u64 n) {
    if (n % 2 == 0) return 2;
    for (u64 c = 1;; c++) {
        u64 x = 2, y = 2, d = 1;
        while (d == 1) { x = (mulmod(x, x, n) + c) % n; y = (mulmod(y, y, n) + c) % n; y = (mulmod(y, y, n) + c) % n; d = gcd64(x > y ? x - y : y - x, n); }
        if (d != n) return d;
    }
}
static u64 fs[128]; static int nf;
static void fac(u64 n) { if (n == 1) return; if (isprime64(n)) { fs[nf++] = n; return; } u64 d = rho(n); fac(d); fac(n / d); }
static u64 tausq(u64 x) {   /* tau(x^2) */
    u64 t = 1;
    for (u64 p = 2; p < 1000; p++) if (x % p == 0) { int e = 0; while (x % p == 0) { x /= p; e++; } t *= 2 * e + 1; }
    nf = 0; fac(x);
    for (int i = 0; i < nf; i++) { if (!fs[i]) continue; int e = 1; for (int j = i + 1; j < nf; j++) if (fs[j] == fs[i]) { e++; fs[j] = 0; } t *= 2 * e + 1; }
    return t;
}
static void print128(u128 x) { char b[64]; int i = 63; b[i] = 0; if (!x) b[--i] = '0'; while (x) { b[--i] = '0' + (int)(x % 10); x /= 10; } fputs(b + i, stdout); }
static int ispal(u128 x) {
    char b[48]; int n = 0; u64 lo = (u64)(x % 10000000000000000000ULL), hi = (u64)(x / 10000000000000000000ULL);
    if (hi) { for (int i = 0; i < 19; i++) { b[n++] = (char)(lo % 10); lo /= 10; } while (hi) { b[n++] = (char)(hi % 10); hi /= 10; } }
    else while (lo) { b[n++] = (char)(lo % 10); lo /= 10; }
    for (int i = 0; i < n / 2; i++) if (b[i] != b[n - 1 - i]) return 0;
    return 1;
}
static u64 isqrt128(u128 n) {   /* floor sqrt, n < 10^38 */
    u64 r = (u64)sqrtl((long double)n);
    while ((u128)r * r > n) r--;
    while ((u128)(r + 1) * (r + 1) <= n) r++;
    return r;
}
static u64 found;
static void report(int L, u64 x) { u128 P = (u128)x * x; found++; printf("sq %d %llu ", L, (unsigned long long)x); print128(P); printf(" %llu\n", (unsigned long long)tausq(x)); }

int main(int argc, char **argv) {
    if (argc != 3) { fprintf(stderr, "usage: palsq LMIN LMAX\n"); return 2; }
    int lmin = atoi(argv[1]), lmax = atoi(argv[2]);
    if (lmax > 32) { fprintf(stderr, "LMAX <= 32\n"); return 2; }
    const u64 K = 10000000;   /* 10^7 */
    u32 *cntr = calloc(K + 1, sizeof(u32)), *roots = malloc(K * sizeof(u32));
    for (u64 x = 0; x < K; x++) cntr[x * x % K + 1]++;
    for (u64 i = 1; i <= K; i++) cntr[i] += cntr[i - 1];
    u32 *pos = malloc(K * sizeof(u32)); for (u64 i = 0; i < K; i++) pos[i] = cntr[i];
    for (u64 x = 0; x < K; x++) roots[pos[x * x % K]++] = (u32)x;
    free(pos);
    u128 p10[40]; p10[0] = 1; for (int i = 1; i < 40; i++) p10[i] = p10[i - 1] * 10;
    for (int L = lmin; L <= lmax; L++) {
        found = 0;
        if (L < 14 || getenv("PALSQ_BRUTE")) {
            u64 xlo = isqrt128(p10[L - 1] - 1) + 1, xhi = isqrt128(p10[L] - 1);
            if (L == 1) xlo = 1;
            for (u64 x = xlo; x <= xhi; x++) if (ispal((u128)x * x)) report(L, x);
        } else {
            for (u64 A = 1000000; A < K; A++) {
                u64 d0 = A / 1000000;   /* leading digit = last digit of a square */
                if (!(d0 == 1 || d0 == 4 || d0 == 5 || d0 == 6 || d0 == 9)) { A += 999999; continue; }
                u64 B = 0, y = A; for (int i = 0; i < 7; i++) { B = B * 10 + y % 10; y /= 10; }
                u128 plo = (u128)A * p10[L - 7], phi = (u128)(A + 1) * p10[L - 7] - 1;
                u64 xlo = isqrt128(plo - 1) + 1, xhi = isqrt128(phi);
                if (xlo > xhi) continue;
                for (u32 i = cntr[B]; i < cntr[B + 1]; i++) {
                    u64 r = roots[i];
                    u64 x = xlo + (r + K - xlo % K) % K;
                    for (; x <= xhi; x += K) if (ispal((u128)x * x)) report(L, x);
                }
            }
        }
        printf("count %d %llu\n", L, (unsigned long long)found); fflush(stdout);
    }
    return 0;
}
