// Coset-union search (C = union of t cosets of a k-dimensional linear subspace L, size t * 2^k)
// using fast dualized simulated annealing over both basis vectors of L and coset representatives A.
// Search only; verify.py independently re-checks all recorded codes with exact integer arithmetic.
//
// Usage:
//   coset n r k t seconds seed [outfile] [bestfile] [T_hi] [T_lo]
//
// Produces a code of size K = t * 2^k that is invariant under translation by L (dim k).
// When t is not a power of 2 (or A is not a subspace), the code is strictly nonlinear.

#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <time.h>

static int n, r, r_eff, dual, k_dim, t_cos, Lsz, K, N, mask_all, bad_deg;
static int *ball, bs;
static uint64_t *key, *sig;
static uint16_t *deg;
static uint8_t *inC;

static int hshift, hmask, hsize;
static uint64_t *hk;
static uint16_t *hc;

static long coll_cost = 0;
static long uncov_cost = 0;

static uint64_t rng = 88172645463325252ULL;
static inline uint64_t xr(void) {
    uint64_t x = rng;
    x ^= x << 13;
    x ^= x >> 7;
    x ^= x << 17;
    rng = x;
    return x;
}

static double now_sec(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (double)ts.tv_sec + (double)ts.tv_nsec * 1e-9;
}

static inline void hadd(uint64_t s, int d) {
    uint32_t h = (uint32_t)((s * 0x9E3779B97F4A7C15ULL) >> hshift);
    while (hc[h] && hk[h] != s) h = (h + 1) & hmask;
    if (d > 0) {
        coll_cost += hc[h];
        if (!hc[h]) hk[h] = s;
        hc[h]++;
    } else {
        hc[h]--;
        coll_cost -= hc[h];
        if (!hc[h]) {
            uint32_t j = (h + 1) & hmask;
            while (hc[j]) {
                uint64_t k2 = hk[j];
                uint16_t c2 = hc[j];
                hc[j] = 0;
                uint32_t h2 = (uint32_t)((k2 * 0x9E3779B97F4A7C15ULL) >> hshift);
                while (hc[h2]) h2 = (h2 + 1) & hmask;
                hk[h2] = k2;
                hc[h2] = c2;
                j = (j + 1) & hmask;
            }
        }
    }
}

static inline void add_word(int c) {
    uint64_t kc = key[c];
    for (int i = 0; i < bs; i++) {
        int v = c ^ ball[i];
        int d0 = deg[v];
        if (d0 == bad_deg) uncov_cost--;
        else hadd(sig[v], -1);
        int d1 = d0 + 1;
        deg[v] = (uint16_t)d1;
        uint64_t s1 = sig[v] ^ kc;
        sig[v] = s1;
        if (d1 == bad_deg) uncov_cost++;
        else hadd(s1, +1);
    }
    inC[c] = 1;
}

static inline void rem_word(int c) {
    uint64_t kc = key[c];
    for (int i = 0; i < bs; i++) {
        int v = c ^ ball[i];
        int d0 = deg[v];
        if (d0 == bad_deg) uncov_cost--;
        else hadd(sig[v], -1);
        int d1 = d0 - 1;
        deg[v] = (uint16_t)d1;
        uint64_t s1 = sig[v] ^ kc;
        sig[v] = s1;
        if (d1 == bad_deg) uncov_cost++;
        else hadd(s1, +1);
    }
    inC[c] = 0;
}

static inline long cur_cost(void) {
    return uncov_cost + coll_cost;
}

static int exact_verify_primal(const int *code_eff) {
    int primal[512];
    for (int i = 0; i < K; i++) primal[i] = dual ? (code_eff[i] ^ mask_all) : code_eff[i];
    int words64 = (K + 63) / 64;
    uint64_t *masks = calloc((size_t)N * (size_t)words64, sizeof(uint64_t));
    if (!masks) return 0;
    for (int x = 0; x < N; x++) {
        uint64_t *m = masks + (size_t)x * (size_t)words64;
        int any = 0;
        for (int i = 0; i < K; i++) {
            if (__builtin_popcount((unsigned)(x ^ primal[i])) <= r) {
                m[i >> 6] |= 1ULL << (i & 63);
                any = 1;
            }
        }
        if (!any) { free(masks); return 0; }
    }
    int *ord = malloc((size_t)N * sizeof(int));
    for (int i = 0; i < N; i++) ord[i] = i;
    for (int start = N / 2 - 1; start >= 0; start--) {
        int root = start;
        while (2 * root + 1 < N) {
            int child = 2 * root + 1;
            if (child + 1 < N &&
                memcmp(masks + (size_t)ord[child] * words64,
                       masks + (size_t)ord[child + 1] * words64,
                       (size_t)words64 * sizeof(uint64_t)) < 0) child++;
            if (memcmp(masks + (size_t)ord[root] * words64,
                       masks + (size_t)ord[child] * words64,
                       (size_t)words64 * sizeof(uint64_t)) < 0) {
                int t = ord[root]; ord[root] = ord[child]; ord[child] = t;
                root = child;
            } else break;
        }
    }
    for (int end = N - 1; end > 0; end--) {
        int t = ord[0]; ord[0] = ord[end]; ord[end] = t;
        int root = 0;
        while (2 * root + 1 < end) {
            int child = 2 * root + 1;
            if (child + 1 < end &&
                memcmp(masks + (size_t)ord[child] * words64,
                       masks + (size_t)ord[child + 1] * words64,
                       (size_t)words64 * sizeof(uint64_t)) < 0) child++;
            if (memcmp(masks + (size_t)ord[root] * words64,
                       masks + (size_t)ord[child] * words64,
                       (size_t)words64 * sizeof(uint64_t)) < 0) {
                int t2 = ord[root]; ord[root] = ord[child]; ord[child] = t2;
                root = child;
            } else break;
        }
    }
    int ok = 1;
    for (int i = 0; i + 1 < N; i++) {
        if (memcmp(masks + (size_t)ord[i] * words64,
                   masks + (size_t)ord[i + 1] * words64,
                   (size_t)words64 * sizeof(uint64_t)) == 0) {
            ok = 0;
            break;
        }
    }
    free(ord);
    free(masks);
    return ok;
}

static void build_L(const int *basis, int *Lvec) {
    Lvec[0] = 0;
    for (int i = 0; i < k_dim; i++) {
        int step = 1 << i;
        int g = basis[i];
        for (int j = 0; j < step; j++) Lvec[step + j] = Lvec[j] ^ g;
    }
}

static int rank_gf2(const int *vecs, int cnt) {
    int piv[16];
    int rnk = 0;
    for (int i = 0; i < cnt; i++) {
        int x = vecs[i];
        for (int j = 0; j < rnk; j++) {
            int b = 31 - __builtin_clz((unsigned)piv[j]);
            if ((x >> b) & 1) x ^= piv[j];
        }
        if (x) {
            // keep sorted descending by highest bit
            int pos = rnk;
            while (pos > 0 && piv[pos - 1] < x) { piv[pos] = piv[pos - 1]; pos--; }
            piv[pos] = x;
            rnk++;
        }
    }
    return rnk;
}

static void flatten_code(const int *Lvec, const int *reps, int *out) {
    int idx = 0;
    for (int i = 0; i < t_cos; i++)
        for (int j = 0; j < Lsz; j++)
            out[idx++] = reps[i] ^ Lvec[j];
}

static void save_code(const char *path, const int *code_eff) {
    int out[512];
    for (int i = 0; i < K; i++) out[i] = dual ? (code_eff[i] ^ mask_all) : code_eff[i];
    for (int i = 0; i < K; i++)
        for (int j = i + 1; j < K; j++)
            if (out[j] < out[i]) { int t = out[i]; out[i] = out[j]; out[j] = t; }
    FILE *f = fopen(path, "w");
    if (!f) return;
    for (int i = 0; i < K; i++) fprintf(f, "%d\n", out[i]);
    fclose(f);
}

int main(int argc, char **argv) {
    if (argc < 7) {
        fprintf(stderr, "usage: coset n r k t seconds seed [outfile] [bestfile] [T_hi] [T_lo]\n");
        return 2;
    }
    n = atoi(argv[1]);
    r = atoi(argv[2]);
    k_dim = atoi(argv[3]);
    t_cos = atoi(argv[4]);
    double max_sec = atof(argv[5]);
    uint64_t seed = (uint64_t)atoll(argv[6]);
    const char *outfile = (argc > 7 && argv[7][0] && strcmp(argv[7], "-") != 0) ? argv[7] : NULL;
    const char *bestfile = (argc > 8 && argv[8][0] && strcmp(argv[8], "-") != 0) ? argv[8] : NULL;
    double T_hi = (argc > 9) ? atof(argv[9]) : (double)(1 << k_dim) * 1.5;
    double T_lo = (argc > 10) ? atof(argv[10]) : (double)(1 << k_dim) * 0.12;

    Lsz = 1 << k_dim;
    K = t_cos * Lsz;
    N = 1 << n;
    mask_all = N - 1;
    if (n < 3 || n > 13 || r < 1 || r >= n || k_dim < 1 || k_dim > 6 || t_cos < 2 || K >= N) {
        fprintf(stderr, "invalid params\n");
        return 2;
    }

    rng ^= seed * 0x9E3779B97F4A7C15ULL + 0xBF58476D1CE4E5B9ULL;
    for (int i = 0; i < 20; i++) xr();

    if (2 * r >= n) { dual = 1; r_eff = n - r - 1; bad_deg = K; }
    else { dual = 0; r_eff = r; bad_deg = 0; }

    int hb = n + 3;
    hsize = 1 << hb;
    hmask = hsize - 1;
    hshift = 64 - hb;
    hk = calloc((size_t)hsize, sizeof(uint64_t));
    hc = calloc((size_t)hsize, sizeof(uint16_t));

    key = malloc((size_t)N * sizeof(uint64_t));
    sig = calloc((size_t)N, sizeof(uint64_t));
    deg = calloc((size_t)N, sizeof(uint16_t));
    inC = calloc((size_t)N, sizeof(uint8_t));
    ball = malloc((size_t)N * sizeof(int));
    bs = 0;
    for (int x = 0; x < N; x++) {
        if (__builtin_popcount((unsigned)x) <= r_eff) ball[bs++] = x;
        key[x] = xr() | 1ULL;
    }

    if (dual == 0) { uncov_cost = N; coll_cost = 0; }
    else { uncov_cost = 0; coll_cost = 0; for (int x = 0; x < N; x++) hadd(0, +1); }

    int basis[16], Lvec[64], new_Lvec[64];
    int reps[64];
    uint8_t inL[8192];

    // Random full-rank basis of L
    do {
        for (int i = 0; i < k_dim; i++) basis[i] = 1 + (int)(xr() % (uint64_t)(N - 1));
    } while (rank_gf2(basis, k_dim) < k_dim);
    build_L(basis, Lvec);

    // Pick t_cos distinct cosets (reps[0] = 0 WLOG)
    reps[0] = 0;
    for (int j = 0; j < Lsz; j++) add_word(Lvec[j]);
    for (int i = 1; i < t_cos; i++) {
        int c;
        do { c = (int)(xr() & (uint64_t)mask_all); } while (inC[c]);
        reps[i] = c;
        for (int j = 0; j < Lsz; j++) add_word(c ^ Lvec[j]);
    }

    int best_code[512], cur_flat[512];
    flatten_code(Lvec, reps, best_code);
    long best_cost = cur_cost();

    double t0 = now_sec();
    double T = T_hi;
    long it = 0;

    while (best_cost > 0) {
        it++;
        if ((it & 255) == 0) {
            double elapsed = now_sec() - t0;
            if (elapsed >= max_sec) break;
            double frac = elapsed / max_sec;
            T = T_hi * pow(T_lo / T_hi, frac);
        }

        uint64_t rv = xr();
        if ((rv & 7) == 0) {
            // Basis move: change one basis vector basis[bi] -> nb
            int bi = (int)((rv >> 4) % (uint64_t)k_dim);
            int old_g = basis[bi];
            int nb;
            if (rv & 8) nb = old_g ^ (1 << (int)((rv >> 12) % (uint64_t)n));
            else nb = 1 + (int)((rv >> 12) % (uint64_t)(N - 1));
            if (nb == 0 || nb == old_g) continue;
            basis[bi] = nb;
            if (rank_gf2(basis, k_dim) < k_dim) { basis[bi] = old_g; continue; }
            build_L(basis, new_Lvec);
            // Check all t_cos cosets remain distinct under new_Lvec
            memset(inL, 0, (size_t)N);
            for (int j = 0; j < Lsz; j++) inL[new_Lvec[j]] = 1;
            int clash = 0;
            for (int i = 0; i < t_cos && !clash; i++)
                for (int j = i + 1; j < t_cos; j++)
                    if (inL[reps[i] ^ reps[j]]) { clash = 1; break; }
            if (clash) { basis[bi] = old_g; continue; }

            long old_c = cur_cost();
            int bit = 1 << bi;
            for (int i = 0; i < t_cos; i++) {
                int ri = reps[i];
                for (int j = 0; j < Lsz; j++) {
                    if (j & bit) {
                        rem_word(ri ^ Lvec[j]);
                        add_word(ri ^ new_Lvec[j]);
                    }
                }
            }
            long new_c = cur_cost();
            long d = new_c - old_c;
            if (d <= 0 || ((double)(xr() >> 11) * (1.0 / 9007199254740992.0) < exp(-(double)d / T))) {
                memcpy(Lvec, new_Lvec, (size_t)Lsz * sizeof(int));
                if (new_c < best_cost) {
                    flatten_code(Lvec, reps, cur_flat);
                    if (new_c == 0 && !exact_verify_primal(cur_flat)) {
                        // ignore collision
                    } else {
                        best_cost = new_c;
                        memcpy(best_code, cur_flat, (size_t)K * sizeof(int));
                        if (bestfile) save_code(bestfile, best_code);
                    }
                }
            } else {
                for (int i = 0; i < t_cos; i++) {
                    int ri = reps[i];
                    for (int j = 0; j < Lsz; j++) {
                        if (j & bit) {
                            rem_word(ri ^ new_Lvec[j]);
                            add_word(ri ^ Lvec[j]);
                        }
                    }
                }
                basis[bi] = old_g;
            }
        } else {
            // Coset rep move: change reps[ci] (ci in 1..t_cos-1) -> b
            int ci = 1 + (int)((rv >> 4) % (uint64_t)(t_cos - 1));
            int a = reps[ci];
            int b;
            if ((rv >> 16) & 1) {
                b = a ^ (1 << (int)((rv >> 20) % (uint64_t)n));
                if ((rv >> 17) & 1) b ^= (1 << (int)((rv >> 26) % (uint64_t)n));
            } else {
                b = (int)((rv >> 20) & (uint64_t)mask_all);
            }
            if (inC[b]) continue;

            long old_c = cur_cost();
            for (int j = 0; j < Lsz; j++) rem_word(a ^ Lvec[j]);
            for (int j = 0; j < Lsz; j++) add_word(b ^ Lvec[j]);
            long new_c = cur_cost();
            long d = new_c - old_c;

            if (d <= 0 || ((double)(xr() >> 11) * (1.0 / 9007199254740992.0) < exp(-(double)d / T))) {
                reps[ci] = b;
                if (new_c < best_cost) {
                    flatten_code(Lvec, reps, cur_flat);
                    if (new_c == 0 && !exact_verify_primal(cur_flat)) {
                        // ignore collision
                    } else {
                        best_cost = new_c;
                        memcpy(best_code, cur_flat, (size_t)K * sizeof(int));
                        if (bestfile) save_code(bestfile, best_code);
                    }
                }
            } else {
                for (int j = 0; j < Lsz; j++) rem_word(b ^ Lvec[j]);
                for (int j = 0; j < Lsz; j++) add_word(a ^ Lvec[j]);
            }
        }
    }

    double elapsed = now_sec() - t0;
    printf("COSET n=%d r=%d k=%d t=%d K=%d dual=%d best=%ld it=%ld sec=%.2f\n",
           n, r, k_dim, t_cos, K, dual, best_cost, it, elapsed);
    fflush(stdout);

    if (best_cost == 0 && outfile) save_code(outfile, best_code);
    if (bestfile) save_code(bestfile, best_code);

    free(ball); free(inC); free(deg); free(sig); free(key); free(hc); free(hk);
    return best_cost == 0 ? 0 : 1;
}
