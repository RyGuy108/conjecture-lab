/* Periodic sieve for OEIS A113257, a(n) = sum_{k=1}^n (n+1-k)^(2k^2) (k = n-i+1).
   Usage: a113257_sieve LO HI m1 m2 ...   (each m a prime power; m1, m2 form the wheel)
   For each m: lambda = exponent of (Z/m)^*, e = least period of k -> 2k^2 mod lambda,
   K = least k >= 1 with 2k^2 >= t (m = p^t), P = lcm(m, e). For k >= K the term depends only on
   (n+1-k) mod m and k mod e, so a(n+P) = a(n) + C(n mod m) (mod m) for n >= K-1 and a(n) mod m is
   periodic in n with period T = P * m / gcd(m, C(0..m-1)). Builds kill[n mod T] (1 = a(n) mod m is
   not a square mod m), then lists every n in [LO, HI] that no modulus kills.
   Prints per modulus: m T kill_count, then per stage the survivor count, then survivors (<= 20). */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
typedef uint64_t u64;
static u64 pw(u64 b, u64 e, u64 m) { u64 r = 1 % m; b %= m; while (e) { if (e & 1) r = r * b % m; b = b * b % m; e >>= 1; } return r; }
static u64 gcd(u64 a, u64 b) { while (b) { u64 t = a % b; a = b; b = t; } return a; }

static u64 build(u64 m, unsigned char **out, u64 *nbout) {
    u64 p = 0, t = 0, x = m;
    for (u64 d = 2; d <= m; d++) if (x % d == 0) { p = d; break; }
    while (x % p == 0) { x /= p; t++; }
    if (x != 1) { fprintf(stderr, "%llu is not a prime power\n", (unsigned long long)m); exit(2); }
    u64 lam = 1;
    for (u64 b = 1; b < m; b++) if (b % p) { u64 o = 1, y = b; while (y != 1) { y = y * b % m; o++; } lam = lam / gcd(lam, o) * o; }
    u64 e = lam;
    for (u64 d = 1; d <= lam; d++) {
        if (lam % d) continue;
        int ok = 1;
        for (u64 k = 0; k < lam && ok; k++) { u64 a = (k + d) % lam; if ((2 * a * a) % lam != (2 * k * k) % lam) ok = 0; }
        if (ok) { e = d; break; }
    }
    u64 K = 1; while (2 * K * K < t) K++;
    u64 X0 = lam; while (X0 < t) X0 += lam;            /* exponent >= t, = 2k^2 mod lam */
    u64 P = m / gcd(m, e) * e, nb = K > 1 ? K - 1 : 1, N = nb + P;
    u64 *A = malloc(sizeof(u64) * (N + 1)), *C = malloc(sizeof(u64) * m), g = m;
    for (u64 r = 0; r < m; r++) {
        u64 s = 0, b = r % m;                          /* b = (r+1-k) mod m */
        for (u64 k = 1; k <= N; k++) {
            u64 ex = (k < K) ? 2 * k * k : (2 * (k % lam) * (k % lam)) % lam + X0;
            s = (s + pw(b, ex, m)) % m; b = b ? b - 1 : m - 1;
            if (k % m == r) A[k] = s;
        }
    }
    for (u64 r = 0; r < m; r++) {
        u64 s = 0;
        for (u64 k = K; k < K + P; k++) { u64 ex = (2 * (k % lam) * (k % lam)) % lam + X0; s = (s + pw((r + 1 + m * (k / m + 1) - k) % m, ex, m)) % m; }
        C[r] = s; g = gcd(g, s);
    }
    u64 T = P * (m / g);
    unsigned char *sq = calloc(m, 1), *mk = malloc(T);
    for (u64 y = 0; y < m; y++) sq[y * y % m] = 1;
    for (u64 n = nb; n < nb + T; n++) { u64 j = (n - nb) / P, n0 = nb + (n - nb) % P; mk[n % T] = !sq[(A[n0] + (j % m) * C[n0 % m]) % m]; }
    free(A); free(C); free(sq); *out = mk; *nbout = nb; return T;
}

int main(int argc, char **argv) {
    if (argc < 5) { fprintf(stderr, "usage: LO HI m1 m2 ...\n"); return 2; }
    u64 lo = strtoull(argv[1], 0, 10), hi = strtoull(argv[2], 0, 10); int r = argc - 3;
    u64 *T = malloc(sizeof(u64) * r), nb, *alive = calloc(r + 1, sizeof(u64)); unsigned char **M = malloc(sizeof(void *) * r);
    for (int i = 0; i < r; i++) {
        T[i] = build(strtoull(argv[3 + i], 0, 10), &M[i], &nb);
        if (nb > lo) { fprintf(stderr, "LO below validity start\n"); return 2; }
        u64 k = 0; for (u64 j = 0; j < T[i]; j++) k += M[i][j];
        printf("modulus %s T %llu killed %llu\n", argv[3 + i], (unsigned long long)T[i], (unsigned long long)k);
    }
    u64 W = T[0] / gcd(T[0], T[1]) * T[1], nr = 0, *res = malloc(sizeof(u64) * W);
    for (u64 x = 0; x < W; x++) if (!M[0][x % T[0]] && !M[1][x % T[1]]) res[nr++] = x;
    u64 cnt = 0;
    for (u64 base = lo - lo % W; base <= hi; base += W)
        for (u64 j = 0; j < nr; j++) {
            u64 n = base + res[j]; if (n < lo || n > hi) continue;
            int i; for (i = 2; i < r; i++) { alive[i]++; if (M[i][n % T[i]]) break; }
            if (i == r) { alive[r]++; if (cnt < 20) printf("survivor %llu\n", (unsigned long long)n); cnt++; }
        }
    for (int i = 2; i <= r; i++) printf("alive_before %d %llu\n", i, (unsigned long long)alive[i]);
    printf("range %llu %llu survivors %llu\n", (unsigned long long)lo, (unsigned long long)hi, (unsigned long long)cnt);
    return cnt != 0;
}
