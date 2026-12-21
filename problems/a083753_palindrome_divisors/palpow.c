/* Every palindromic k-th power x^k (3 <= k <= 9) with LMIN..LMAX digits, LMAX <= 150 and
   x < 10^20. Usage: palpow K LMIN LMAX
   For OEIS A083753 at n = 49 and 91: a palindrome P with tau(P) in {49, 91} is a 6th power
   (exponent patterns 48, (6,6), 90, (12,6)), so "no palindromic 6th power x^6 > 1 below 10^L"
   gives a(49), a(91) > 10^L or 0.
   Prints "pow K L x" for each hit, then "count L N nodes".

   Method (as palsq2.c, for k-th powers): r = x mod 10^j fixes x^k mod 10^j, hence the last j
   digits of P and, P being a palindrome, its first j digits A; so
   (A 10^(L-j))^(1/k) <= x < ((A+1) 10^(L-j))^(1/k). Residues whose interval (long double,
   widened far beyond its rounding error) holds no x = r (mod 10^j) are pruned; once an interval
   holds few members of the class each is tested exactly (x^k in base-10^9 limbs, all digits
   compared). Work is about 10^(L/(2k)) nodes. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <math.h>
typedef unsigned __int128 u128; typedef uint64_t u64; typedef uint32_t u32;

static int K, L, JMAX, T_LEAF = 8;
static u64 p10[20];
static long double xmin_f, xmax_f;
static u64 found, nodes;
static long double p10l[160];

static u64 powmod(u64 x, int k, u64 m) {   /* x^k mod m, m <= 10^19 */
    u64 r = 1 % m; x %= m;
    for (int i = 0; i < k; i++) r = (u64)((u128)r * x % m);
    return r;
}

static void print128(u128 x) { char b[64]; int i = 63; b[i] = 0; if (!x) b[--i] = '0'; while (x) { b[--i] = '0' + (int)(x % 10); x /= 10; } fputs(b + i, stdout); }

/* exact: is x^K a palindrome with exactly L digits */
static void test(u128 x) {
    u32 X[4]; int nx = 0; u128 y = x;
    while (y) { X[nx++] = (u32)(y % 1000000000u); y /= 1000000000u; }
    u32 a[40] = {0}, t[40]; int na = nx;
    for (int i = 0; i < nx; i++) a[i] = X[i];
    for (int e = 1; e < K; e++) {
        u64 acc[44] = {0};
        for (int i = 0; i < na; i++) for (int k2 = 0; k2 < nx; k2++) acc[i + k2] += (u64)a[i] * X[k2] % 1000000000u, acc[i + k2 + 1] += (u64)a[i] * X[k2] / 1000000000u;
        int n = na + nx + 1; u64 c = 0;
        for (int i = 0; i < n; i++) { u64 v = acc[i] + c; t[i] = (u32)(v % 1000000000u); c = v / 1000000000u; }
        while (n > 1 && t[n - 1] == 0) n--;
        for (int i = 0; i < n; i++) a[i] = t[i];
        na = n;
    }
    char d[400]; int n = 0;
    for (int i = 0; i < na; i++) { u32 v = a[i]; for (int q = 0; q < 9; q++) { d[n++] = (char)(v % 10); v /= 10; } }
    while (n > 0 && d[n - 1] == 0) n--;
    if (n != L) return;
    for (int i = 0; i < n / 2; i++) if (d[i] != d[n - 1 - i]) return;
    found++;
    printf("pow %d %d ", K, L); print128(x); putchar('\n');
}

/* necessary condition (L >= 24): the last 12 digits of x^K (exact) are the first 12 reversed.
   The first 12 are floor(x^K / 10^(L-12)), from logarithms in long double (relative error
   below 1e-15 here); when that error could change the floor the candidate is passed on. */
static int quick_ok(u128 x) {
    u64 B = powmod((u64)(x % 1000000000000ULL), K, 1000000000000ULL);
    long double v = powl(10.0L, (long double)K * log10l((long double)x) - (long double)(L - 12));
    u64 t1 = (u64)(v * (1 - 1e-14L)), t2 = (u64)(v * (1 + 1e-14L));
    if (t1 != t2) return 1;
    for (int i = 0; i < 12; i++) if ((B / p10[i]) % 10 != (t1 / p10[11 - i]) % 10) return 0;
    return 1;
}

static long double root_of(long double A, int e) {   /* (A * 10^e)^(1/K); 10^e is exact enough in long double */
    long double v = A * p10l[e];
    return K == 6 ? sqrtl(cbrtl(v)) : powl(v, 1.0L / (long double)K);
}

/* r = x mod 10^j, A = first j digits of P. For j >= 1 and r1 = r + d 10^j,
   r1^K = r^K + K r^(K-1) d 10^j (mod 10^(j+1)), so digit j of r1^K is
   (digit j of r^K + K * (r^(K-1) mod 10) * d) mod 10. The 11 interval endpoints
   (10A + e) 10^(L-j-1))^(1/K), e = 0..10, are shared by the children. */
static void node(int j, u64 r, u64 A) {
    nodes++;
    u64 M = p10[j], M1 = p10[j + 1];
    long double ends[11];
    for (int e = 0; e <= 10; e++) ends[e] = root_of((long double)(10 * A + (u64)e), L - j - 1);
    u64 dj = 0, c = 0;
    if (j >= 1) { dj = powmod(r, K, M1) / M; c = (u64)K * powmod(r % 10, K - 1, 10) % 10; }
    for (u64 d = (j == 0 ? 1 : 0); d < 10; d++) {
        u64 r1 = r + d * M;
        u64 dig = j == 0 ? powmod(d, K, 10) : (dj + c * d) % 10;   /* digit j of x^K */
        if (j == 0 && dig == 0) continue;
        u64 A1 = A * 10 + dig;
        long double lo = ends[dig], hi = ends[dig + 1];
        long double marg = hi * 1e-15L + 4;
        lo -= marg; hi += marg;
        if (lo < xmin_f) lo = xmin_f;
        if (hi > xmax_f) hi = xmax_f;
        if (hi < (long double)r1) continue;
        long double kh_f = (hi - (long double)r1) / (long double)M1, kl_f = (lo - (long double)r1) / (long double)M1;
        kh_f += kh_f * 1e-15L + 1e-6L; kl_f -= (kl_f > 0 ? kl_f : -kl_f) * 1e-15L + 1e-6L;
        if (kh_f - kl_f > 1e15L) { node(j + 1, r1, A1); continue; }
        u64 kh = (u64)kh_f, kl = kl_f > 0 ? (u64)kl_f : 0;
        if (kl_f > 0 && (long double)kl < kl_f) kl++;
        if (kl > kh) continue;
        if (kh - kl < (u64)T_LEAF || j + 1 == JMAX) {
            for (u64 kk = kl; kk <= kh; kk++) {
                u128 x = (u128)r1 + (u128)kk * M1;
                if (L < 24 || quick_ok(x)) test(x);
            }
        } else node(j + 1, r1, A1);
    }
}

int main(int argc, char **argv) {
    if (argc != 4) { fprintf(stderr, "usage: palpow K LMIN LMAX\n"); return 2; }
    K = atoi(argv[1]); int lmin = atoi(argv[2]), lmax = atoi(argv[3]);
    if (K < 3 || K > 9 || lmin < 1 || lmax > 150 || lmax > 20 * K) { fprintf(stderr, "bad range\n"); return 2; }
    p10[0] = 1; for (int i = 1; i < 20; i++) p10[i] = p10[i - 1] * 10;
    p10l[0] = 1; for (int i = 1; i < 160; i++) p10l[i] = p10l[i - 1] * 10;
    for (L = lmin; L <= lmax; L++) {
        found = nodes = 0;
        JMAX = L / 2 < 17 ? L / 2 : 17;
        xmin_f = powl(10.0L, (long double)(L - 1) / K) - 2;
        if (xmin_f < 1) xmin_f = 1;
        xmax_f = powl(10.0L, (long double)L / K) + 2;
        if (L <= 2 * K) { for (u128 x = 1; (long double)x <= xmax_f; x++) test(x); }
        else node(0, 0, 0);
        printf("count %d %llu %llu\n", L, (unsigned long long)found, (unsigned long long)nodes);
        fflush(stdout);
    }
    return 0;
}
