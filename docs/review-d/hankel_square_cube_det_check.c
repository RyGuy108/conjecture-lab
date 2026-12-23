/* Reviewer's helper for hankel_square_cube_det (account D review). Own code, no code shared with
 * problems/hankel_square_cube_det. Exact arithmetic modulo a prime P < 2^31 (64-bit integers).
 *
 * What it computes. A_n(i,j) = [i + j is a K-th power], i, j = 1..n (K = 2 or 3). For a given
 * K0 with det A_K0 != 0 (mod P), it forms the Schur complement
 *     S = D - B^T A_K0^{-1} B        (A_N = [[A_K0, B], [B^T, D]])
 * and runs symmetric Gaussian elimination WITHOUT pivoting on S. For n = K0 + c the c-th
 * leading principal block of S is the Schur complement of A_K0 in A_n, so
 *     det A_n = det A_K0 * (pivot_1 * ... * pivot_c)   (mod P).
 * Hence: all pivots nonzero  <=>  det A_n != 0 (mod P) for every K0 < n <= N.
 * No Hankel structure, no linear-complexity lemma and no Berlekamp-Massey is used.
 *
 * Usage: prog K N K0 [P]
 * Output: "P <p>", "K0 <k0> <det A_K0 mod P>", "D <n> <det A_n mod P>" for n <= 400, for n a
 * multiple of 500 and for n = N, then either "ZERO <n>" (first zero pivot; exit 3) or
 * "ALLNONZERO <K0+1> <N>" and "DONE <N>" (exit 0).
 * Compile: cc -O2 -o hankel_check hankel_square_cube_det_check.c
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

typedef uint64_t u64;
typedef uint32_t u32;
static u64 P = 2147483647ull;

static u64 powm(u64 a, u64 e) {
    u64 r = 1;
    a %= P;
    while (e) {
        if (e & 1) r = r * a % P;
        a = a * a % P;
        e >>= 1;
    }
    return r;
}

static int is_prime_u64(u64 p) {
    if (p < 2) return 0;
    for (u64 d = 2; d * d <= p; d++)
        if (p % d == 0) return 0;
    return 1;
}

int main(int argc, char **argv) {
    if (argc < 4) {
        fprintf(stderr, "usage: %s K N K0 [P]\n", argv[0]);
        return 2;
    }
    int K = atoi(argv[1]), N = atoi(argv[2]), K0 = atoi(argv[3]);
    if (argc > 4) P = strtoull(argv[4], NULL, 10);
    if ((K != 2 && K != 3) || N < 2 || K0 < 1 || K0 >= N || P >= (1ull << 31) || !is_prime_u64(P)) {
        fprintf(stderr, "bad arguments\n");
        return 2;
    }
    /* table of K-th powers, integers only: pw[v] = 1 iff v = c^K for some c >= 0, v <= 2N */
    int maxv = 2 * N + 2;
    unsigned char *pw = calloc(maxv + 1, 1);
    for (long long c = 0;; c++) {
        long long w = (K == 2) ? c * c : c * c * c;
        if (w > maxv) break;
        pw[w] = 1;
    }
#define ENT(i, j) (pw[(i) + (j) + 2]) /* zero-based i, j: one-based sum is i + j + 2 */
    int m = N - K0;
    printf("P %llu\n", (unsigned long long)P);

    /* Gauss-Jordan on [A_K0 | B], K0 x N, with row pivoting inside the block: gives det A_K0 and
     * X = A_K0^{-1} B in columns K0..N-1. */
    u64 *G = malloc((size_t)K0 * N * sizeof(u64));
    for (int i = 0; i < K0; i++)
        for (int j = 0; j < N; j++) G[(size_t)i * N + j] = ENT(i, j);
    u64 detk = 1;
    for (int c = 0; c < K0; c++) {
        int piv = -1;
        for (int r = c; r < K0; r++)
            if (G[(size_t)r * N + c]) { piv = r; break; }
        if (piv < 0) {
            printf("K0SINGULAR %d\n", K0);
            return 4;
        }
        if (piv != c) {
            for (int t = 0; t < N; t++) {
                u64 q = G[(size_t)piv * N + t];
                G[(size_t)piv * N + t] = G[(size_t)c * N + t];
                G[(size_t)c * N + t] = q;
            }
            detk = (P - detk) % P;
        }
        u64 pv = G[(size_t)c * N + c];
        detk = detk * pv % P;
        u64 iv = powm(pv, P - 2);
        for (int t = 0; t < N; t++) G[(size_t)c * N + t] = G[(size_t)c * N + t] * iv % P;
        for (int r = 0; r < K0; r++) {
            if (r == c) continue;
            u64 f = G[(size_t)r * N + c];
            if (!f) continue;
            u64 g = P - f;
            for (int t = 0; t < N; t++)
                G[(size_t)r * N + t] = (G[(size_t)r * N + t] + g * G[(size_t)c * N + t]) % P;
        }
    }
    printf("K0 %d %llu\n", K0, (unsigned long long)detk);

    /* S (lower triangle, packed): S[a][c] = D[a][c] - sum_{j < K0, ENT(K0+a, j) = 1} X[j][c] */
    size_t tri = (size_t)m * (m + 1) / 2;
    u32 *S = malloc(tri * sizeof(u32));
    if (!S) {
        fprintf(stderr, "out of memory\n");
        return 5;
    }
    int *ones = malloc((size_t)K0 * sizeof(int));
    for (int a = 0; a < m; a++) {
        int no = 0;
        for (int j = 0; j < K0; j++)
            if (ENT(K0 + a, j)) ones[no++] = j;
        u32 *row = S + (size_t)a * (a + 1) / 2;
        for (int c = 0; c <= a; c++) {
            u64 acc = 0;
            for (int t = 0; t < no; t++) acc += G[(size_t)ones[t] * N + K0 + c]; /* < K0 * 2^31 */
            acc %= P;
            row[c] = (u32)((ENT(K0 + a, K0 + c) + P - acc) % P);
        }
    }
    free(G);

    /* symmetric elimination without pivoting */
    u32 *col = malloc((size_t)m * sizeof(u32));
    u64 det = detk;
    for (int c = 0; c < m; c++) {
        int n = K0 + c + 1;
        u64 pv = S[(size_t)c * (c + 1) / 2 + c];
        if (pv == 0) {
            printf("ZERO %d\n", n);
            return 3;
        }
        det = det * pv % P;
        if (n <= 400 || n % 500 == 0 || n == N) printf("D %d %llu\n", n, (unsigned long long)det);
        u64 iv = powm(pv, P - 2);
        for (int j = c + 1; j < m; j++) col[j] = S[(size_t)j * (j + 1) / 2 + c];
        for (int i = c + 1; i < m; i++) {
            u64 f = (u64)col[i] * iv % P;
            if (!f) continue;
            u64 g = P - f;
            u32 *row = S + (size_t)i * (i + 1) / 2;
            for (int j = c + 1; j <= i; j++) row[j] = (u32)((row[j] + g * col[j]) % P);
        }
    }
    printf("ALLNONZERO %d %d\n", K0 + 1, N);
    printf("DONE %d\n", N);
    return 0;
}
