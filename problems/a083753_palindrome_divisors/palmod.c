/* Palindromes divisible by M = q^e, for OEIS A083753.
   Usage: palmod q e LMIN LMAX t1 t2 ...
   For each digit length L in [LMIN, LMAX] lists every palindrome P of length L with q^e | P,
   factors it (P = q^v * c; c by trial division to 10^4, Miller-Rabin bases 2..37 and Pollard
   rho once it fits in 64 bits) and computes tau(P). Prints
     hit L t P      the least palindrome of length L with tau = t, for each listed target t
     count L N U    N = palindromes of length L divisible by q^e, U = those whose cofactor
                    could not be fully factored (printed as "unresolved L P")
   Enumeration: P = sum_i d_i w_i over the h = ceil(L/2) free digits (w_i = 10^i + 10^(L-1-i),
   or 10^i for the middle digit). Meet in the middle: outer digits i < s against inner digits
   i >= s, matched on residues mod M; for q = 2 or 5 the outer digits are pruned digit by digit
   (P mod q^j depends only on d_0..d_(j-1) for j <= s since 10^s | w_i for i >= s and L >= 2s).
   For q prime to 10 the default is a prefix scan: the first j digits A fix the last j digits
   rev(A), hence k mod 10^j for P = k*M. When M is large, multiples k*M are scanned instead. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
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
static int primes[1300], npr;
/* tau of c (any size up to 2^128); returns 0 if a cofactor >= 2^64 with no factor < 10^4 is left */
static u64 tau128(u128 c) {
    u64 t = 1;
    for (int i = 0; i < npr; i++) {
        u64 p = primes[i];
        if ((u128)p * p > c) break;
        if (c % p == 0) { int e = 0; while (c % p == 0) { c /= p; e++; } t *= e + 1; }
    }
    if (c == 1) return t;
    if (c >> 64) return 0;
    u64 m = (u64)c;
    if ((u128)primes[npr - 1] * primes[npr - 1] > m) return t * 2;   /* m prime */
    nf = 0; fac(m);
    for (int i = 0; i < nf; i++) { if (!fs[i]) continue; int e = 1; for (int j = i + 1; j < nf; j++) if (fs[j] == fs[i]) { e++; fs[j] = 0; } t *= e + 1; }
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

static u64 q, e; static u128 M; static int ntg; static u64 tg[64];
static u128 best[64]; static u64 cnt, unres;
static void process(int L, u128 P) {
    cnt++;
    u64 v = 0; u128 c = P; while (c % q == 0) { c /= q; v++; }
    u64 t = tau128(c);
    if (!t) { unres++; printf("unresolved %d ", L); print128(P); printf("\n"); return; }
    t *= v + 1;
    for (int i = 0; i < ntg; i++) if (tg[i] == t && (best[i] == 0 || P < best[i])) best[i] = P;
}

typedef struct { u64 key; u32 idx; } ent;
static int cmpent(const void *a, const void *b) { u64 x = ((const ent *)a)->key, y = ((const ent *)b)->key; return x < y ? -1 : x > y; }

int main(int argc, char **argv) {
    if (argc < 6) { fprintf(stderr, "usage: palmod q e LMIN LMAX t1 [t2 ...]\n"); return 2; }
    q = strtoull(argv[1], 0, 10); e = strtoull(argv[2], 0, 10);
    int lmin = atoi(argv[3]), lmax = atoi(argv[4]);
    ntg = argc - 5; for (int i = 0; i < ntg; i++) tg[i] = strtoull(argv[5 + i], 0, 10);
    for (int p = 2; p < 10000; p++) { int ok = 1; for (int d = 2; d * d <= p; d++) if (p % d == 0) { ok = 0; break; } if (ok) primes[npr++] = p; }
    M = 1; for (u64 i = 0; i < e; i++) { M *= q; if (M > (u128)1e38) { fprintf(stderr, "M too large\n"); return 2; } }
    u128 pw10[40]; pw10[0] = 1; for (int i = 1; i < 40; i++) pw10[i] = pw10[i - 1] * 10;
    if (lmax > 38) { fprintf(stderr, "L <= 38\n"); return 2; }
    for (int L = lmin; L <= lmax; L++) {
        memset(best, 0, sizeof best); cnt = unres = 0;
        int h = (L + 1) / 2;
        u128 w[20];
        for (int i = 0; i < h; i++) w[i] = (i == L - 1 - i) ? pw10[i] : pw10[i] + pw10[L - 1 - i];
        if (M < pw10[L]) {
            u128 kmin = (pw10[L - 1] + M - 1) / M, kmax = (pw10[L] - 1) / M, nmult = kmax - kmin + 1;
            int pr = (q == 2 || q == 5);
            int s = h - 7; if (s < 1) s = 1; if (s > h) s = h;
            /* outer cost: 5^s (q = 2), 2^s (q = 5) or 10^s; inner 10^(h-s) */
            double oc = 1; for (int i = 0; i < s; i++) oc *= pr ? (q == 2 ? 5 : 2) : 10;
            double inner = 1; for (int i = s; i < h; i++) inner *= 10;
            double mitm = oc + inner;
            if (getenv("PALMOD_BRUTE")) {   /* test mode: every palindrome of length L (h <= 9) */
                u64 lo = 1; for (int i = 1; i < h; i++) lo *= 10;
                for (u64 f = lo; f < lo * 10; f++) {
                    u128 P = 0; u64 y = f; for (int i = h - 1; i >= 0; i--) { P += w[i] * (y % 10); y /= 10; }
                    if (P % M == 0) process(L, P);
                }
            } else if (q % 2 && q % 5 && !getenv("PALMOD_MULT") && !getenv("PALMOD_MITM")) {
                /* q prime to 10: the last j digits of P are its first j digits A reversed (R),
                   so k = R * M^-1 (mod 10^j) for P = k*M; k runs over that class in A's interval */
                int j = 1; double bc = 1e300;
                for (int jj = 1; jj <= L && jj <= 18; jj++) { double c = 9 * (double)pw10[jj - 1] + (double)(pw10[L - jj] / M) + 1; if (c < bc) { bc = c; j = jj; } }
                u64 mod = (u64)pw10[j], mr = (u64)(M % mod);
                long long r0 = (long long)mr, r1 = (long long)mod; __int128 s0 = 1, s1 = 0;   /* extended Euclid */
                while (r1) { long long qq = r0 / r1, t = r0 - qq * r1; r0 = r1; r1 = t; __int128 ts = s0 - (__int128)qq * s1; s0 = s1; s1 = ts; }
                u64 minv = (u64)(((s0 % (__int128)mod) + mod) % mod);
                for (u64 A = (u64)pw10[j - 1]; A < (u64)pw10[j]; A++) {
                    u64 R = 0, y = A; for (int i = 0; i < j; i++) { R = R * 10 + y % 10; y /= 10; }
                    u64 k0 = (u64)((u128)R * minv % mod);
                    u128 plo = (u128)A * pw10[L - j], phi = (u128)(A + 1) * pw10[L - j] - 1;
                    u128 k = (plo + M - 1) / M; k += ((u128)k0 + mod - (u64)(k % mod)) % mod;
                    for (; k * M <= phi; k += mod) if (ispal(k * M)) process(L, k * M);
                }
            } else if ((double)nmult < mitm || h == 1 || getenv("PALMOD_MULT")) {
                for (u128 k = kmin; k <= kmax; k++) { u128 P = k * M; if (ispal(P)) process(L, P); }
            } else {
                int ni = h - s; u64 nin = 1; for (int i = 0; i < ni; i++) nin *= 10;
                ent *T = malloc(sizeof(ent) * nin);
                for (u64 x = 0; x < nin; x++) {   /* digits d_s..d_(h-1) are the base-10 digits of x */
                    u128 I = 0; u64 y = x; for (int i = s; i < h; i++) { I += w[i] * (y % 10); y /= 10; }
                    T[x].key = (u64)(I % M); T[x].idx = (u32)x;
                }
                qsort(T, nin, sizeof(ent), cmpent);
                /* DFS over outer digits d_0..d_(s-1), d_0 in 1..9 */
                int dg[20]; u128 O[21]; O[0] = 0; int j = 0; dg[0] = 0;
                u128 qp[21]; qp[0] = 1; for (int i = 1; i <= 20; i++) qp[i] = (i <= (int)e) ? qp[i - 1] * q : qp[i - 1];
                while (j >= 0) {
                    dg[j]++;
                    if (dg[j] > 9) { j--; continue; }
                    O[j + 1] = O[j] + w[j] * dg[j];
                    if (pr && (j + 1) <= (int)e && 2 * (j + 1) <= L && O[j + 1] % qp[j + 1] != 0) continue;
                    if (j + 1 < s) { j++; dg[j] = -1; continue; }
                    u64 tk = (u64)((M - O[s] % M) % M);
                    long lo = 0, hi = (long)nin;
                    while (lo < hi) { long mid = (lo + hi) / 2; if (T[mid].key < tk) lo = mid + 1; else hi = mid; }
                    for (long a = lo; a < (long)nin && T[a].key == tk; a++) {
                        u128 I = 0; u64 y = T[a].idx; for (int i = s; i < h; i++) { I += w[i] * (y % 10); y /= 10; }
                        u128 P = O[s] + I;
                        if (P % M == 0) process(L, P);
                    }
                }
                free(T);
            }
        }
        for (int i = 0; i < ntg; i++) if (best[i]) { printf("hit %d %llu ", L, (unsigned long long)tg[i]); print128(best[i]); printf("\n"); }
        printf("count %d %llu %llu\n", L, (unsigned long long)cnt, (unsigned long long)unres); fflush(stdout);
    }
    return 0;
}
