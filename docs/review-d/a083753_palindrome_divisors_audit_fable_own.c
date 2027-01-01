/* Audit program (account D, 2027-01-01), own code: candidates for palindromic K-th powers x^K
   with LMIN..LMAX digits, found with exact integer decisions only.

   Usage: prog K LMIN LMAX [first-digit set, e.g. 12345]      (compile: cc -O2 -DNL=4 for K = 2)
   Prints "c L x" for every x >= 1 such that x^K has exactly L digits and the first m digits of
   x^K are the last m digits reversed, m = min(18, floor(L/2)); the caller tests these few x in
   full. Then "stat L nodes pruned leaves emitted maxsteps".

   Method. Let r = x mod 10^j. Then the last j digits of x^K are known, so for a palindrome the
   first j digits A are known, and A*10^(L-j) <= x^K < (A+1)*10^(L-j). For a child class
   x = r1 + k*10^(j+1) (k >= 0) the set of k that satisfy the two inequalities is an interval
   [kl, kh), because x^K increases with x. kl and kh are found from a floating-point guess and
   then FIXED BY EXACT COMPARISONS of x^K with A*10^e in multi-word integers (first_true): the
   guess only decides where the stepping starts, never the answer. A class with kl = kh is
   dropped (proved empty), a class with few members is tested member by member, any other class
   is split by the next digit. No floating-point value decides anything.

   Words: NL 64-bit words; every product is checked for overflow and the program stops if one
   overflows. -DCHECK compares the digit recurrence with a direct modular power at every child.
   Environment MF=m (test mode): emit every x whose K-th power has its first m digits equal to its
   last m digits reversed, so that the search has many objects to find even where no palindromic
   power exists (K = 6).
   -DPLANT=1 drops digit 7 at depth 2 on purpose (a wrong variant that the tests must catch);
   -DPLANT=2 replaces the exact fix-up of kl by the bare floating-point guess plus one. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
typedef unsigned __int128 u128; typedef uint64_t u64;
#ifndef NL
#define NL 6
#endif
typedef struct { u64 w[NL]; } big;

static int K, L, JMAX, MFULL;
static u64 TL = 4;
static u64 p10[20];
static big P10[200]; static int np10;
static double rootT[200], invK;
static u64 nodes, pruned, leaves, emitted, maxsteps;
static int dallow[10];

static void die(const char *s) { fprintf(stderr, "FATAL: %s\n", s); exit(3); }

static inline void mulw(big *a, u64 m) {
    u64 c = 0;
    for (int i = 0; i < NL; i++) { u128 t = (u128)a->w[i] * m + c; a->w[i] = (u64)t; c = (u64)(t >> 64); }
    if (c) die("overflow in mulw");
}
static inline void powK(u128 x, big *o) {   /* o = x^K exactly */
    u64 x0 = (u64)x, x1 = (u64)(x >> 64);
    memset(o, 0, sizeof *o); o->w[0] = x0; o->w[1] = x1;
    for (int e = 1; e < K; e++) {
        if (!x1) mulw(o, x0);
        else {
            big t = *o; mulw(o, x0); mulw(&t, x1);
            u64 c = 0;
            for (int i = 1; i < NL; i++) { u128 s = (u128)o->w[i] + t.w[i - 1] + c; o->w[i] = (u64)s; c = (u64)(s >> 64); }
            if (c || t.w[NL - 1]) die("overflow in powK");
        }
    }
}
static inline int ge(u128 x, const big *N) {   /* x^K >= N */
    big y; powK(x, &y);
    for (int i = NL - 1; i >= 0; i--) if (y.w[i] != N->w[i]) return y.w[i] > N->w[i];
    return 1;
}
static u64 powmod(u64 x, int k, u64 m) { u64 r = 1 % m; x %= m; for (int i = 0; i < k; i++) r = (u64)((u128)r * x % m); return r; }

/* least k >= 0 with (r1 + k*M1)^K >= N; gx is a guess for the K-th root of N */
static inline u128 first_true(u64 r1, u64 M1, const big *N, double gx) {
    double kg = ceil((gx - (double)r1) / (double)M1);
    u128 k = kg > 0 ? (u128)kg : 0;
#if PLANT == 2
    return k + 1;
#endif
    u64 st = 0;
    while (k > 0 && ge((u128)r1 + (k - 1) * M1, N)) { k--; st++; }
    while (!ge((u128)r1 + k * M1, N)) { k++; st++; }
    if (st > maxsteps) maxsteps = st;
    return k;
}

static inline int in_prefix(u128 x, u64 A, int e) {   /* A*10^e <= x^K < (A+1)*10^e */
    big N = P10[e]; mulw(&N, A);
    if (!ge(x, &N)) return 0;
    N = P10[e]; mulw(&N, A + 1);
    return !ge(x, &N);
}

/* x = r1 + k*M1, M1 = 10^jd; the first jd digits of x^K are A = its last jd digits reversed */
static void leaf(u64 r1, u64 M1, u128 k, int jd, u64 A) {
    u128 x = (u128)r1 + k * M1;
    leaves++;
    if (MFULL > jd) {
        const u64 E18 = 1000000000000000000ULL;
        u64 kq = p10[18 - jd];   /* x mod 10^18 = r1 + (k mod 10^(18-jd)) * 10^jd, as r1 < 10^jd */
        u64 xm = r1 + ((k >> 64) ? (u64)(k % kq) : (u64)k % kq) * M1, low;
        if (K == 2) { u64 a = xm / 1000000000ULL, b = xm % 1000000000ULL; low = (b * b + ((2 * a * b) % 1000000000ULL) * 1000000000ULL) % E18; }
        else low = powmod(xm, K, E18);
        int m1 = jd + 3 < MFULL ? jd + 3 : MFULL;
        u64 t = low / p10[jd], A2 = A;
        for (int i = jd; i < m1; i++) { A2 = A2 * 10 + t % 10; t /= 10; }
        if (!in_prefix(x, A2, L - m1)) return;
        if (MFULL > m1) {
            for (int i = m1; i < MFULL; i++) { A2 = A2 * 10 + t % 10; t /= 10; }
            if (!in_prefix(x, A2, L - MFULL)) return;
        }
    }
    emitted++;
    char b[64]; int i = 63; b[i] = 0; u128 y = x; while (y) { b[--i] = (char)('0' + (int)(y % 10)); y /= 10; }
    printf("c %d %s\n", L, b + i);
}

static void node(int j, u64 r, u64 A) {   /* r = x mod 10^j; A = first j digits of x^K */
    nodes++;
    u64 M = p10[j], M1 = p10[j + 1];
    int e = L - j - 1;
    u64 dj = 0, c = 0;
    if (j >= 1) { dj = powmod(r, K, M1) / M; c = ((u64)K * powmod(r % 10, K - 1, 10)) % 10; }
    double g[11];
    for (int i = 0; i <= 10; i++) { double a = (double)(10 * A + (u64)i); g[i] = (K == 2 ? sqrt(a) : pow(a, invK)) * rootT[j + 1]; }
    for (u64 d = (j == 0 ? 1 : 0); d < 10; d++) {
        if (j == 0 && !dallow[d]) continue;
#if PLANT == 1
        if (j == 2 && d == 7) continue;
#endif
        u64 r1 = r + d * M;
        u64 dig = j == 0 ? powmod(d, K, 10) : (dj + c * d) % 10;   /* digit j of x^K */
#ifdef CHECK
        if (dig != powmod(r1, K, M1) / M) die("digit recurrence");
#endif
        if (j == 0 && dig == 0) continue;
        u64 A1 = A * 10 + dig;
        big N = P10[e]; mulw(&N, A1);
        u128 kl = first_true(r1, M1, &N, g[dig]);
        N = P10[e]; mulw(&N, A1 + 1);
        u128 kh = first_true(r1, M1, &N, g[dig + 1]);
        if (kh <= kl) { pruned++; continue; }
        if (kh - kl <= TL || j + 1 == JMAX) { for (u128 k = kl; k < kh; k++) leaf(r1, M1, k, j + 1, A1); }
        else node(j + 1, r1, A1);
    }
}

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: prog K LMIN LMAX [digits]\n"); return 2; }
    K = atoi(argv[1]); int lmin = atoi(argv[2]), lmax = atoi(argv[3]);
    if (K < 2 || K > 9 || lmin < 2 || lmax > 150) die("bad arguments");
    for (int d = 0; d < 10; d++) dallow[d] = argc < 5;
    if (argc >= 5) for (char *s = argv[4]; *s; s++) dallow[*s - '0'] = 1;
    if (getenv("TL")) TL = (u64)atoll(getenv("TL"));
    p10[0] = 1; for (int i = 1; i < 20; i++) p10[i] = p10[i - 1] * 10;
    memset(P10, 0, sizeof P10); P10[0].w[0] = 1;
    for (np10 = 1; np10 <= lmax + 1; np10++) { P10[np10] = P10[np10 - 1]; mulw(&P10[np10], 10); }   /* stops if 10^(LMAX+1) does not fit */
    invK = 1.0 / K;
    for (L = lmin; L <= lmax; L++) {
        nodes = pruned = leaves = emitted = maxsteps = 0;
        JMAX = L / 2 < 17 ? L / 2 : 17;
        MFULL = L / 2 < 18 ? L / 2 : 18;
        if (getenv("MF")) {   /* test mode: only the first MF digits must mirror the last MF */
            int mf = atoi(getenv("MF"));
            if (MFULL > mf) MFULL = mf;
            if (JMAX > mf) JMAX = mf;
        }
        for (int i = 0; i <= L; i++) rootT[i] = pow(10.0, (double)(L - i) / K);
        node(0, 0, 0);
        printf("stat %d %llu %llu %llu %llu %llu\n", L, (unsigned long long)nodes, (unsigned long long)pruned,
               (unsigned long long)leaves, (unsigned long long)emitted, (unsigned long long)maxsteps);
        fflush(stdout);
    }
    return 0;
}
