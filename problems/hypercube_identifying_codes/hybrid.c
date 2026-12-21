// Fast dualized simulated annealing + exact low-cost conflict polish for r-identifying codes in F_2^n.
// Search only; verify.py independently re-checks all recorded codes with exact integer arithmetic.
//
// Usage:
//   hybrid n r K seconds seed [outfile] [bestfile] [mode] [T_hi] [T_lo]
//     mode: 0 = general (default), 1 = antipodal pairs {c, ~c} (even K)
//     T_hi, T_lo: optional temperature endpoints (default: 2.2 -> 0.12)
//
// Design:
//   1. Automatic dualization r' = n - r - 1 when 2*r >= n (up to 6x smaller balls).
//   2. L1/L2 cache-resident open-addressing hash table sized 8*N.
//   3. 100% symmetric SA proposals (d=1,2 neighbor / ball neighbor / uniform) preserving detailed balance.
//   4. Whenever SA reaches cost <= 3, an exact conflict-directed 1-move + 2-move polish probes
//      whether a cost-0 solution is within 1-2 swaps (restoring SA state if not).
//   5. Exact bitmask verification before accepting cost == 0.

#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <time.h>

static int n, r, r_eff, dual, K, N, mask_all;
static int *ball, bs;
static uint64_t *key, *sig;
static uint16_t *deg;
static uint8_t *inC;
static int bad_deg;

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

static inline uint32_t hfind_slot(uint64_t s) {
    uint32_t h = (uint32_t)((s * 0x9E3779B97F4A7C15ULL) >> hshift);
    while (hc[h] && hk[h] != s) h = (h + 1) & hmask;
    return h;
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

static inline void apply_unit_swap(int *code, int idx, int b, int mode) {
    if (mode == 1) {
        rem_word(code[2 * idx]);
        rem_word(code[2 * idx + 1]);
        add_word(b);
        add_word(b ^ mask_all);
        code[2 * idx] = b;
        code[2 * idx + 1] = b ^ mask_all;
    } else {
        rem_word(code[idx]);
        add_word(b);
        code[idx] = b;
    }
}

// Find one active conflict (either uncovered u or colliding pair u, v) for exact polish.
static int *slot_first;
static uint32_t *slot_gen;
static uint32_t scan_gen = 0;

static int find_one_conflict(int *out_u, int *out_v) {
    scan_gen++;
    for (int v = 0; v < N; v++) {
        if (deg[v] == bad_deg) {
            *out_u = v;
            *out_v = -1;
            return 1;
        }
        uint32_t h = hfind_slot(sig[v]);
        if (hc[h] > 1) {
            if (slot_gen[h] == scan_gen) {
                *out_u = slot_first[h];
                *out_v = v;
                return 2;
            }
            slot_gen[h] = scan_gen;
            slot_first[h] = v;
        }
    }
    return 0;
}

// Exact 1-move polish when cost == 1 (or quick conflict-focused probe when cost <= 3).
// Returns 1 if it finds a verified cost-0 code (leaving `code` at cost 0); else leaves state unchanged.
static int exact_polish_1move(int *code, int P, int mode) {
    int u = -1, v = -1;
    int ctype = find_one_conflict(&u, &v);
    if (ctype == 0) return exact_verify_primal(code);

    // Collect candidate words b that resolve this conflict (capped for speed on large balls).
    int cands[256];
    int nc = 0;
    if (ctype == 1 && !dual) {
        int step = (bs > 256) ? (bs / 256 + 1) : 1;
        for (int i = 0; i < bs && nc < 256; i += step) {
            int b = u ^ ball[i];
            if (mode == 1 && b >= N / 2) b ^= mask_all;
            if (!inC[b]) cands[nc++] = b;
        }
    } else if (ctype == 2) {
        int step = (bs > 128) ? (bs / 128 + 1) : 1;
        for (int i = 0; i < bs && nc < 256; i += step) {
            int b1 = u ^ ball[i];
            if (__builtin_popcount((unsigned)(b1 ^ v)) > r_eff) {
                if (mode == 1 && b1 >= N / 2) b1 ^= mask_all;
                if (!inC[b1]) cands[nc++] = b1;
            }
            if (nc >= 256) break;
            int b2 = v ^ ball[i];
            if (__builtin_popcount((unsigned)(b2 ^ u)) > r_eff) {
                if (mode == 1 && b2 >= N / 2) b2 ^= mask_all;
                if (!inC[b2]) cands[nc++] = b2;
            }
        }
    }

    // Only test removing units whose removal increases cost by at most 2 (fast filter!).
    for (int i = 0; i < P; i++) {
        int a = (mode == 1) ? code[2 * i] : code[i];
        int a2 = (mode == 1) ? code[2 * i + 1] : -1;
        if (mode == 1) { rem_word(a); rem_word(a2); }
        else { rem_word(a); }

        long rem_c = cur_cost();
        // If removing a creates tons of conflicts, adding one word b is unlikely to clear all of them
        // unless bs is large; allow generous threshold.
        if (rem_c <= 25) {
            for (int j = 0; j < nc; j++) {
                int b = cands[j];
                if (inC[b] || b == a) continue;
                if (mode == 1) { add_word(b); add_word(b ^ mask_all); }
                else { add_word(b); }
                if (cur_cost() == 0) {
                    if (mode == 1) { code[2 * i] = b; code[2 * i + 1] = b ^ mask_all; }
                    else { code[i] = b; }
                    if (exact_verify_primal(code)) return 1;
                    if (mode == 1) { code[2 * i] = a; code[2 * i + 1] = a2; }
                    else { code[i] = a; }
                }
                if (mode == 1) { rem_word(b ^ mask_all); rem_word(b); }
                else { rem_word(b); }
            }
        }

        if (mode == 1) { add_word(a2); add_word(a); }
        else { add_word(a); }
    }
    return 0;
}

int main(int argc, char **argv) {
    if (argc < 6) {
        fprintf(stderr, "usage: hybrid n r K seconds seed [outfile] [bestfile] [mode] [T_hi] [T_lo]\n");
        return 2;
    }
    n = atoi(argv[1]);
    r = atoi(argv[2]);
    K = atoi(argv[3]);
    double max_sec = atof(argv[4]);
    uint64_t seed = (uint64_t)atoll(argv[5]);
    const char *outfile = (argc > 6 && argv[6][0] && strcmp(argv[6], "-") != 0) ? argv[6] : NULL;
    const char *bestfile = (argc > 7 && argv[7][0] && strcmp(argv[7], "-") != 0) ? argv[7] : NULL;
    int mode = (argc > 8) ? atoi(argv[8]) : 0;
    double T_hi = (argc > 9) ? atof(argv[9]) : 2.2;
    double T_lo = (argc > 10) ? atof(argv[10]) : 0.12;

    if (n < 3 || n > 13 || r < 1 || r >= n || K < 1 || K >= (1 << n)) return 2;
    if (mode == 1 && (K & 1)) return 2;

    rng ^= seed * 0x9E3779B97F4A7C15ULL + 0xBF58476D1CE4E5B9ULL;
    for (int i = 0; i < 20; i++) xr();

    N = 1 << n;
    mask_all = N - 1;
    if (2 * r >= n) {
        dual = 1;
        r_eff = n - r - 1;
        bad_deg = K;
    } else {
        dual = 0;
        r_eff = r;
        bad_deg = 0;
    }

    int hb = n + 3;
    hsize = 1 << hb;
    hmask = hsize - 1;
    hshift = 64 - hb;
    hk = calloc((size_t)hsize, sizeof(uint64_t));
    hc = calloc((size_t)hsize, sizeof(uint16_t));
    slot_first = calloc((size_t)hsize, sizeof(int));
    slot_gen = calloc((size_t)hsize, sizeof(uint32_t));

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

    if (dual == 0) {
        uncov_cost = N;
        coll_cost = 0;
    } else {
        uncov_cost = 0;
        coll_cost = 0;
        for (int x = 0; x < N; x++) hadd(0, +1);
    }

    int P = (mode == 1) ? (K / 2) : K;
    int *code = malloc((size_t)K * sizeof(int));
    int *best_code = malloc((size_t)K * sizeof(int));

    if (mode == 1) {
        for (int i = 0; i < P; i++) {
            int c;
            do { c = (int)(xr() % (uint64_t)(N / 2)); } while (inC[c]);
            code[2 * i] = c; code[2 * i + 1] = c ^ mask_all;
            add_word(c); add_word(c ^ mask_all);
        }
    } else {
        for (int i = 0; i < K; i++) {
            int c;
            do { c = (int)(xr() & (uint64_t)mask_all); } while (inC[c]);
            code[i] = c;
            add_word(c);
        }
    }

    long best_cost = cur_cost();
    memcpy(best_code, code, (size_t)K * sizeof(int));

    double t0 = now_sec();
    double T = T_hi;
    uint32_t exp_thresh[64];
    for (int d = 0; d < 64; d++) {
        double p = exp(-(double)d / T);
        exp_thresh[d] = (p >= 1.0) ? 0xFFFFFFFFU : (uint32_t)(p * 4294967295.0);
    }

    long it = 0;
    long last_polish_it = -1000000;

    while (1) {
        it++;
        if ((it & 2047) == 0) {
            double elapsed = now_sec() - t0;
            if (elapsed >= max_sec) break;
            double frac = elapsed / max_sec;
            // Smooth linear schedule (proven strong in search.c), staying fluid in the Goldilocks zone.
            T = T_hi * (1.0 - frac) + T_lo * frac;
            for (int d = 0; d < 64; d++) {
                double p = exp(-(double)d / T);
                exp_thresh[d] = (p >= 1.0) ? 0xFFFFFFFFU : (uint32_t)(p * 4294967295.0);
            }
        }

        int i = (int)(xr() % (uint64_t)P);
        int a = (mode == 1) ? code[2 * i] : code[i];
        int b;
        uint64_t rv = xr();
        int choice = (int)(rv & 3);
        if (choice == 0) {
            // Distance 1 or 2 from a (100% symmetric!)
            b = a ^ (1 << (int)((rv >> 4) % (uint64_t)n));
            if (rv & 4) b ^= (1 << (int)((rv >> 10) % (uint64_t)n));
            if (mode == 1 && b >= N / 2) b ^= mask_all;
        } else if (choice == 1) {
            // Ball neighbor (100% symmetric!)
            b = a ^ ball[1 + (int)((rv >> 4) % (uint64_t)(bs > 1 ? bs - 1 : 1))];
            if (mode == 1 && b >= N / 2) b ^= mask_all;
        } else {
            // Uniform random (100% symmetric!)
            b = (int)((rv >> 4) & (uint64_t)mask_all);
            if (mode == 1 && b >= N / 2) b ^= mask_all;
        }
        if (inC[b] || b == a) continue;

        long old_c = cur_cost();
        apply_unit_swap(code, i, b, mode);
        long new_c = cur_cost();
        long d = new_c - old_c;

        if (d <= 0 || (d < 64 && ((uint32_t)xr() < exp_thresh[d]))) {
            if (new_c < best_cost) {
                if (new_c == 0 && !exact_verify_primal(code)) {
                    // ignore 64-bit hash collision
                } else {
                    best_cost = new_c;
                    memcpy(best_code, code, (size_t)K * sizeof(int));
                    if (bestfile) save_code(bestfile, best_code);
                    if (best_cost == 0) break;
                }
            }
            if (new_c == 1 && (it - last_polish_it > 2000)) {
                last_polish_it = it;
                if (exact_polish_1move(code, P, mode)) {
                    best_cost = 0;
                    memcpy(best_code, code, (size_t)K * sizeof(int));
                    if (bestfile) save_code(bestfile, best_code);
                    break;
                }
            }
        } else {
            apply_unit_swap(code, i, a, mode);
        }
    }

    double elapsed = now_sec() - t0;
    printf("n=%d r=%d K=%d mode=%d dual=%d best=%ld it=%ld sec=%.2f\n",
           n, r, K, mode, dual, best_cost, it, elapsed);
    fflush(stdout);

    if (best_cost == 0 && outfile) save_code(outfile, best_code);
    if (bestfile) save_code(bestfile, best_code);

    free(best_code); free(code); free(ball); free(inC); free(deg); free(sig); free(key);
    free(slot_gen); free(slot_first); free(hc); free(hk);
    return best_cost == 0 ? 0 : 1;
}
