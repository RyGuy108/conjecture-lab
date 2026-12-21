// Exhaustive search for linear r-identifying codes of dimension k in F_2^n (search only;
// verify.py re-checks any code it prints).
//
// usage: linear n r k [maxprint]
//
// Every k-dimensional linear code of length n has a k x n generator matrix whose columns are
// a multiset of vectors of F_2^k. Up to GL(k,2) (which does not change the code) and a
// permutation of coordinates (which preserves identification), a code of full rank k has the
// k unit vectors among its columns, so it is enough to try generator matrices
// [I_k | c_1 ... c_{n-k}] with c_1 <= ... <= c_{n-k} (as integers in [0, 2^k)). For each,
// the 2^k codewords are listed; the code is skipped if two codewords coincide (cannot happen
// with I_k present) and tested by computing, for every x in F_2^n, the bitmask of codewords
// within distance r, and checking that all masks are nonzero and pairwise distinct.
// Prints the number of generator matrices tried, the number of identifying codes found, and
// up to maxprint codes (as sorted codeword lists).
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

static int n, r, k, K, N;
static int cols[32];
static int words[64];
static uint32_t gen = 0;
#define HB 16
static uint64_t hkey[1 << HB]; static uint32_t hgen[1 << HB];
static long tried = 0, found = 0, maxprint = 3;

static int check(void) {
    // codewords
    for (int a = 0; a < K; a++) {
        int w = 0;
        for (int j = 0; j < n; j++) if (__builtin_parity((unsigned)(a & cols[j]))) w |= 1 << j;
        words[a] = w;
    }
    gen++;
    for (int x = 0; x < N; x++) {
        uint64_t s = 0;
        for (int a = 0; a < K; a++) if (__builtin_popcount((unsigned)(x ^ words[a])) <= r) s |= 1ULL << a;
        if (s == 0) return 0;
        uint32_t h = (uint32_t)((s * 0x9E3779B97F4A7C15ULL) >> (64 - HB));
        while (hgen[h] == gen) { if (hkey[h] == s) return 0; h = (h + 1) & ((1 << HB) - 1); }
        hgen[h] = gen; hkey[h] = s;
    }
    return 1;
}

static void rec(int pos, int minv) {
    if (pos == n) {
        tried++;
        if (check()) {
            found++;
            if (found <= maxprint) {
                int s[64]; memcpy(s, words, sizeof(int) * K);
                for (int i = 0; i < K; i++) for (int j = i + 1; j < K; j++) if (s[j] < s[i]) { int t = s[i]; s[i] = s[j]; s[j] = t; }
                printf("CODE n=%d r=%d k=%d cols=", n, r, k);
                for (int j = 0; j < n; j++) printf("%d%s", cols[j], j + 1 < n ? "," : "");
                printf(" words=");
                for (int i = 0; i < K; i++) printf("%d%s", s[i], i + 1 < K ? "," : "\n");
                fflush(stdout);
            }
        }
        return;
    }
    for (int v = minv; v < K; v++) { cols[pos] = v; rec(pos + 1, v); }
}

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: linear n r k [maxprint]\n"); return 2; }
    n = atoi(argv[1]); r = atoi(argv[2]); k = atoi(argv[3]);
    if (argc > 4) maxprint = atol(argv[4]);
    if (k < 1 || k > 6 || n < k || n > 16) { fprintf(stderr, "need 1<=k<=6, k<=n<=16\n"); return 2; }
    K = 1 << k; N = 1 << n;
    for (int i = 0; i < k; i++) cols[i] = 1 << i;
    rec(k, 0);
    printf("SUMMARY n=%d r=%d k=%d tried=%ld identifying=%ld\n", n, r, k, tried, found);
    return 0;
}
