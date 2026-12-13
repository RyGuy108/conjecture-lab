/* Leading principal minors of the 0/1 Hankel matrices H_n(i,j) = [i+j is a k-th power]
 * (i, j = 1..n, k = 2 squares or 3 cubes), modulo a prime P < 2^31 fixed at compile time.
 *
 * Usage: hankel_minors MODE K N
 *   MODE = bm  : Berlekamp-Massey on s_t = [t+2 is a K-th power], t = 0..2N-2; prints every
 *                n <= N with L(s_0..s_{2n-2}) != n, i.e. det H_n == 0 (mod P).
 *   MODE = inv : generic bordered inverse with Schur look-ahead (no Hankel theory): keeps
 *                A_k^{-1} for the last nonsingular k and tests det of the Schur complement of
 *                A_k in A_n; prints every n <= N with det H_n == 0 (mod P).
 * Output: "P <p>", one "Z <n>" line per singular n, then "DONE <N>".
 * Compile: gcc -O2 -DPRIME=2147483647 -o hankel_minors hankel_minors.c
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>

#ifndef PRIME
#define PRIME 2147483647u
#endif
typedef uint64_t u64;
typedef uint32_t u32;
static const u64 P = PRIME;

static u64 mulm(u64 a, u64 b) { return (a * b) % P; }
static u64 powm(u64 a, u64 e) { u64 r = 1; a %= P; while (e) { if (e & 1) r = mulm(r, a); a = mulm(a, a); e >>= 1; } return r; }
static u64 invm(u64 a) { return powm(a, P - 2); }

static int is_power(long long v, int k) {
    if (v < 0) return 0;
    long long r = (long long)llround(k == 2 ? sqrt((double)v) : cbrt((double)v));
    for (long long c = r - 2; c <= r + 2; c++) {
        if (c < 0) continue;
        long long w = (k == 2) ? c * c : c * c * c;
        if (w == v) return 1;
    }
    return 0;
}

static int run_bm(int K, int N) {
    int M = 2 * N - 1;
    unsigned char *s = malloc(M);
    for (int t = 0; t < M; t++) s[t] = (unsigned char)is_power(t + 2, K);
    u64 *C = calloc(N + 2 + M, sizeof(u64)), *B = calloc(N + 2 + M, sizeof(u64)), *T = calloc(N + 2 + M, sizeof(u64));
    int cap = N + 1 + M;
    C[0] = 1; B[0] = 1;
    int L = 0, m = 1; u64 b = 1;
    /* Lk[k] = linear complexity after k terms */
    int *Lk = malloc((M + 1) * sizeof(int)); Lk[0] = 0;
    for (int k = 0; k < M; k++) {
        u64 d = s[k];
        for (int i = 1; i <= L; i++) if (C[i] && s[k - i]) d += C[i];
        d %= P;
        if (d == 0) { m++; }
        else if (2 * L <= k) {
            memcpy(T, C, sizeof(u64) * cap);
            u64 coef = mulm(d, invm(b));
            for (int i = 0; i + m < cap; i++) if (B[i]) C[i + m] = (C[i + m] + P - mulm(coef, B[i])) % P;
            L = k + 1 - L; memcpy(B, T, sizeof(u64) * cap); b = d; m = 1;
        } else {
            u64 coef = mulm(d, invm(b));
            for (int i = 0; i + m < cap; i++) if (B[i]) C[i + m] = (C[i + m] + P - mulm(coef, B[i])) % P;
            m++;
        }
        Lk[k + 1] = L;
    }
    printf("P %llu\n", (unsigned long long)P);
    for (int n = 1; n <= N; n++) if (Lk[2 * n - 1] != n) printf("Z %d\n", n);
    printf("DONE %d\n", N);
    return 0;
}

/* Generic method. Ainv: k x k inverse of A_k (row-major, stride N). */
static int run_inv(int K, int N) {
    u32 *Ainv = malloc((size_t)N * N * sizeof(u32));
    unsigned char *pw = malloc(2 * N + 3);
    for (int v = 0; v <= 2 * N + 2; v++) pw[v] = (unsigned char)is_power(v, K);
#define A(i, j) (pw[(i) + (j) + 2]) /* zero-based i, j */
    int k = 0;
    printf("P %llu\n", (unsigned long long)P);
    int rmax = 0;
    u64 *X = NULL; size_t Xcap = 0;   /* X = Ainv * B, k x r, column-major by r */
    u64 *S = NULL;
    for (int n = 1; n <= N; n++) {
        int r = n - k;
        if (r > rmax) rmax = r;
        if ((size_t)k * r > Xcap) { Xcap = (size_t)k * r * 2 + 16; X = realloc(X, Xcap * sizeof(u64)); }
        S = realloc(S, (size_t)r * r * sizeof(u64));
        /* X[:, c] = Ainv * B[:, c], B[:, c] = column k+c of A restricted to rows 0..k-1 (0/1 sparse) */
        for (int c = 0; c < r; c++) {
            u64 *x = X + (size_t)c * k;
            for (int i = 0; i < k; i++) x[i] = 0;
            int col = k + c;
            for (int j = 0; j < k; j++) if (A(j, col)) {
                u32 *row = Ainv + (size_t)j * N; /* Ainv symmetric: column j == row j */
                for (int i = 0; i < k; i++) x[i] += row[i];
            }
            for (int i = 0; i < k; i++) x[i] %= P;
        }
        /* S = D - B^T X */
        for (int a = 0; a < r; a++) for (int c = 0; c < r; c++) {
            u64 acc = 0; int ra = k + a;
            u64 *x = X + (size_t)c * k;
            for (int j = 0; j < k; j++) if (A(ra, j)) acc += x[j];
            acc %= P;
            S[(size_t)a * r + c] = (A(ra, k + c) + P - acc) % P;
        }
        /* det S mod P and S^{-1} via Gauss-Jordan on a copy */
        u64 *G = malloc((size_t)r * 2 * r * sizeof(u64));
        for (int a = 0; a < r; a++) for (int c = 0; c < 2 * r; c++)
            G[(size_t)a * 2 * r + c] = c < r ? S[(size_t)a * r + c] : (c - r == a);
        int ok = 1;
        for (int c = 0; c < r && ok; c++) {
            int piv = -1;
            for (int a = c; a < r; a++) if (G[(size_t)a * 2 * r + c]) { piv = a; break; }
            if (piv < 0) { ok = 0; break; }
            if (piv != c) for (int t = 0; t < 2 * r; t++) { u64 q = G[(size_t)piv * 2 * r + t]; G[(size_t)piv * 2 * r + t] = G[(size_t)c * 2 * r + t]; G[(size_t)c * 2 * r + t] = q; }
            u64 iv = invm(G[(size_t)c * 2 * r + c]);
            for (int t = 0; t < 2 * r; t++) G[(size_t)c * 2 * r + t] = mulm(G[(size_t)c * 2 * r + t], iv);
            for (int a = 0; a < r; a++) if (a != c && G[(size_t)a * 2 * r + c]) {
                u64 f = G[(size_t)a * 2 * r + c];
                for (int t = 0; t < 2 * r; t++) G[(size_t)a * 2 * r + t] = (G[(size_t)a * 2 * r + t] + P - mulm(f, G[(size_t)c * 2 * r + t])) % P;
            }
        }
        if (!ok) { printf("Z %d\n", n); free(G); continue; }
        /* Sinv = G[:, r:2r]. New inverse:
           [Ainv + X Sinv X^T, -X Sinv; -Sinv X^T, Sinv] (S symmetric, X = Ainv B). */
        u64 *W = malloc((size_t)k * r * sizeof(u64) + 8); /* W = X Sinv, k x r row-major */
        for (int i = 0; i < k; i++) for (int c = 0; c < r; c++) {
            u64 acc = 0;
            for (int t = 0; t < r; t++) acc = (acc + mulm(X[(size_t)t * k + i], G[(size_t)t * 2 * r + r + c])) % P;
            W[(size_t)i * r + c] = acc;
        }
        for (int i = 0; i < k; i++) {
            u32 *row = Ainv + (size_t)i * N;
            for (int j = 0; j <= i; j++) {
                u64 acc = row[j];
                for (int t = 0; t < r; t++) acc += mulm(W[(size_t)i * r + t], X[(size_t)t * k + j]);
                acc %= P;
                row[j] = (u32)acc; Ainv[(size_t)j * N + i] = (u32)acc;
            }
        }
        for (int i = 0; i < k; i++) for (int c = 0; c < r; c++) {
            u32 v = (u32)((P - W[(size_t)i * r + c]) % P);
            Ainv[(size_t)i * N + k + c] = v; Ainv[(size_t)(k + c) * N + i] = v;
        }
        for (int a = 0; a < r; a++) for (int c = 0; c < r; c++)
            Ainv[(size_t)(k + a) * N + k + c] = (u32)G[(size_t)a * 2 * r + r + c];
        free(W); free(G);
        k = n;
    }
    printf("DONE %d\n", N);
    fprintf(stderr, "max look-ahead %d\n", rmax);
    return 0;
}

int main(int argc, char **argv) {
    if (argc != 4) { fprintf(stderr, "usage: %s bm|inv K N\n", argv[0]); return 2; }
    int K = atoi(argv[2]), N = atoi(argv[3]);
    if ((K != 2 && K != 3) || N < 1) return 2;
    if (!strcmp(argv[1], "bm")) return run_bm(K, N);
    if (!strcmp(argv[1], "inv")) return run_inv(K, N);
    return 2;
}
