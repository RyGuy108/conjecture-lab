/* Every palindromic square with LMIN..LMAX digits (LMAX <= 44), for OEIS A083753 at odd n.
   Usage: palsq2 LMIN LMAX
   Prints "sq L x P" for each palindromic square P = x^2 with L digits, then "count L N nodes".
   The root's factorisation is left to search.py (roots reach 10^22, beyond 64 bits).

   Method (depth-first on the root's low digits): let r = x mod 10^j. Then P mod 10^j = r^2 mod
   10^j, so the last j digits of P are known, and since P is a palindrome its first j digits A
   are those digits reversed. Then A*10^(L-j) <= x^2 < (A+1)*10^(L-j), an interval I(r) for x.
   A residue r with no x = r (mod 10^j) in I(r) is pruned (its children have smaller intervals
   and finer classes). Once I(r) holds at most a few members of the class, each is tested
   exactly (x^2 in base 10^11 limbs, then a digit-by-digit palindrome check). The intervals are
   computed in long double and widened by a margin far above its rounding error, so they are
   supersets of the true intervals; every candidate is tested exactly, so widening costs time
   only. The work is about 10^(L/4) nodes for L digits.

   The new digit at depth j: with C = floor(r^2 / 10^j) and r' = r + d*10^j,
   floor(r'^2 / 10^j) = C + 2*r*d + d^2*10^j; its last digit is digit j of P and the rest,
   divided by 10, is the next C. All of it is below 100 * 10^j, so 64 bits suffice for j <= 16. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <math.h>
typedef unsigned __int128 u128; typedef uint64_t u64;

static int L, JMAX;
static u64 p10[20];
static long double xmin_f, xmax_f;   /* loose bounds for x with L-digit x^2 (exact length is tested) */
static u64 found, nodes;
static const u64 E = 100000000000ULL;   /* 10^11 */

static void print128(u128 x) { char b[64]; int i = 63; b[i] = 0; if (!x) b[--i] = '0'; while (x) { b[--i] = '0' + (int)(x % 10); x /= 10; } fputs(b + i, stdout); }

/* Quick necessary test for L >= 30: the last 15 digits of P (exact, 64-bit arithmetic) must be
   the first 15 digits reversed. The first 15 are floor(x^2 / 10^(L-15)) in long double; when
   rounding could change that floor the test passes the candidate on to the exact test. */
static long double inv15;   /* 10^-(L-15) */
static int quick_ok(u128 x, int j) {
    u64 xl = (u64)(x % 1000000000000000ULL), xh = xl / 100000000ULL, xq = xl % 100000000ULL;
    u64 B = ((2 * xh * xq) % 10000000ULL) * 100000000ULL + xq * xq;   /* x^2 mod 10^15, below 2*10^15 */
    B %= 1000000000000000ULL;
    long double v = (long double)x * (long double)x * inv15;
    u64 t1 = (u64)(v - 0.01L), t2 = (u64)(v + 0.01L);
    if (t1 != t2) return 1;
    for (int i = j; i < 15; i++) if ((B / p10[i]) % 10 != (t1 / p10[14 - i]) % 10) return 0;
    return 1;
}

static void test(u128 x) {
    u64 a = (u64)(x / E), b = (u64)(x % E);
    u128 b2 = (u128)b * b, ab2 = (u128)a * b * 2, a2 = (u128)a * a, t;
    u64 limb[4];
    limb[0] = (u64)(b2 % E); t = ab2 + b2 / E;
    limb[1] = (u64)(t % E); t = a2 + t / E;
    limb[2] = (u64)(t % E); limb[3] = (u64)(t / E);
    char d[48]; int n = 0;
    for (int k = 0; k < 4; k++) { u64 v = limb[k]; for (int i = 0; i < 11; i++) { d[n++] = (char)(v % 10); v /= 10; } }
    while (n > 0 && d[n - 1] == 0) n--;
    if (n != L) return;
    for (int i = 0; i < n / 2; i++) if (d[i] != d[n - 1 - i]) return;
    found++;
    printf("sq %d ", L); print128(x); putchar(' ');
    for (int i = n - 1; i >= 0; i--) putchar('0' + d[i]);
    putchar('\n');
}

static double sqpd[50];   /* sqrt(10^(L-j)) in double */
static int T_LEAF = 8;

/* Node at depth j: r = x mod 10^j, A = first j digits of P (as a number), C = floor(r^2 / 10^j).
   Its interval is known to hold members of the class. Each child r' = r + d*10^j has prefix
   A' = 10A + (digit j of P); its interval is [sqrt(A' 10^(L-j-1)), sqrt((A'+1) 10^(L-j-1))]
   widened by marg. The double rounding error of these endpoints is a few units in the last
   place (relative 1e-15 at most), far below marg = 1e-13 * hi + 4. */
static void node(int j, u64 r, u64 A, u64 C) {
    nodes++;
    double sq[11];
    for (int e = 0; e <= 10; e++) sq[e] = sqrt((double)(10 * A + e)) * sqpd[j + 1];
    u64 M = p10[j], M1 = p10[j + 1];
    double invM1 = 1.0 / (double)M1;
    for (u64 d = (j == 0 ? 1 : 0); d < 10; d++) {
        u64 v = C + 2 * r * d + d * d * M;
        u64 dig = v % 10;
        if (j == 0 && dig == 0) continue;   /* P's last digit is its first digit, nonzero */
        u64 r1 = r + d * M;
        double lo = sq[dig], hi = sq[dig + 1], marg = hi * 1e-13 + 4;
        lo -= marg; hi += marg;
        if (lo < xmin_f) lo = xmin_f;
        if (hi > xmax_f) hi = xmax_f;
        if (hi < (double)r1) continue;
        /* members r1 + k*M1 with k in [klo, khi]; the slack covers the rounding of the division */
        double kh_f = (hi - (double)r1) * invM1, kl_f = (lo - (double)r1) * invM1;
        kh_f += kh_f * 1e-12 + 1e-6; kl_f -= (kl_f > 0 ? kl_f : -kl_f) * 1e-12 + 1e-6;
        if (kh_f - kl_f > 1e15) { node(j + 1, r1, A * 10 + dig, v / 10); continue; }
        u64 kh = (u64)kh_f, kl = kl_f > 0 ? (u64)kl_f : 0;   /* floor of each (both >= 0) */
        if (kl_f > 0 && (double)kl < kl_f) kl++;               /* ceil of the lower end */
        if (kl > kh) continue;                                 /* no member: prune */
        if (kh - kl < (u64)T_LEAF || j + 1 == JMAX) {
            for (u64 kk = kl; kk <= kh; kk++) {
                u128 x = (u128)r1 + (u128)kk * M1;
                if (L < 30 || quick_ok(x, j + 1)) test(x);
            }
        } else node(j + 1, r1, A * 10 + dig, v / 10);
    }
}

int main(int argc, char **argv) {
    if (argc == 2 && argv[1][0] == '-') {   /* self-test: "x" per line on stdin -> "x quick full" */
        p10[0] = 1; for (int i = 1; i < 20; i++) p10[i] = p10[i - 1] * 10;
        char buf[64];
        while (scanf("%63s", buf) == 1) {
            u128 x = 0; for (char *c = buf; *c; c++) x = x * 10 + (u128)(*c - '0');
            long double v = (long double)x * (long double)x; L = 1; while (v >= 10.0L) { v /= 10.0L; L++; }
            inv15 = powl(10.0L, (long double)(15 - L));
            u64 f0 = found; int q = L < 30 || quick_ok(x, 0); test(x);
            fprintf(stderr, "%s %d %d\n", buf, q, (int)(found - f0));
        }
        return 0;
    }
    if (argc != 3) { fprintf(stderr, "usage: palsq2 LMIN LMAX\n"); return 2; }
    int lmin = atoi(argv[1]), lmax = atoi(argv[2]);
    if (lmin < 1 || lmax > 44) { fprintf(stderr, "1 <= LMIN, LMAX <= 44\n"); return 2; }
    p10[0] = 1; for (int i = 1; i < 20; i++) p10[i] = p10[i - 1] * 10;
    for (L = lmin; L <= lmax; L++) {
        found = nodes = 0;
        JMAX = L / 2 < 16 ? L / 2 : 16;
        for (int j = 0; j <= L; j++) sqpd[j] = sqrt(pow(10.0, (double)(L - j)));
        if (getenv("PALSQ_T")) T_LEAF = atoi(getenv("PALSQ_T"));
        xmin_f = sqrtl(powl(10.0L, (long double)(L - 1))) - 2;
        xmax_f = sqrtl(powl(10.0L, (long double)L)) + 2;
        inv15 = powl(10.0L, (long double)(15 - L));
        if (L <= 2) { for (u128 x = 1; x <= 10; x++) test(x); }   /* JMAX = 1 is too shallow */
        else node(0, 0, 0, 0);
        printf("count %d %llu %llu\n", L, (unsigned long long)found, (unsigned long long)nodes);
        fflush(stdout);
    }
    return 0;
}
