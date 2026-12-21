// Parallel Tempering (Replica Exchange) + exact low-cost polish for r-identifying codes in F_2^n.
// Single-threaded (1 CPU core), cache-resident, dualized for 2*r >= n, deterministic for a given seed.
// Search only; verify.py independently re-checks all recorded codes with exact integer arithmetic.
//
// Usage:
//   pt n r K seconds seed [outfile] [bestfile] [n_rep] [T_min] [T_max] [initfile]
//
// Each replica maintains its own compact 8*N open-addressing hash table and runs 100% symmetric
// Metropolis moves (d=1/2 neighbor, ball neighbor, or uniform). Adjacent replicas exchange
// temperatures periodically via the exact parallel-tempering acceptance rule.

#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <time.h>

#define MAX_REP 12

static int n, r, r_eff, dual, K, N, mask_all, bad_deg;
static int *ball, bs;
static uint64_t *key;
static int hshift, hmask, hsize;

typedef struct {
    uint64_t *sig;
    uint16_t *deg;
    uint8_t *inC;
    uint64_t *hk;
    uint16_t *hc;
    int *code;
    long coll_cost;
    long uncov_cost;
    double T;
    uint32_t exp_thresh[64];
} Replica;

static Replica reps[MAX_REP];
static int n_rep = 6;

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

static void update_thresh(Replica *rp) {
    for (int d = 0; d < 64; d++) {
        double p = exp(-(double)d / rp->T);
        rp->exp_thresh[d] = (p >= 1.0) ? 0xFFFFFFFFU : (uint32_t)(p * 4294967295.0);
    }
}

static inline uint32_t hfind_slot(const Replica *rp, uint64_t s) {
    uint32_t h = (uint32_t)((s * 0x9E3779B97F4A7C15ULL) >> hshift);
    while (rp->hc[h] && rp->hk[h] != s) h = (h + 1) & hmask;
    return h;
}

static inline void hadd(Replica *rp, uint64_t s, int d) {
    uint64_t *hk = rp->hk;
    uint16_t *hc = rp->hc;
    uint32_t h = (uint32_t)((s * 0x9E3779B97F4A7C15ULL) >> hshift);
    while (hc[h] && hk[h] != s) h = (h + 1) & hmask;
    if (d > 0) {
        rp->coll_cost += hc[h];
        if (!hc[h]) hk[h] = s;
        hc[h]++;
    } else {
        hc[h]--;
        rp->coll_cost -= hc[h];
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

static inline void add_word(Replica *rp, int c) {
    uint64_t kc = key[c];
    uint16_t *deg = rp->deg;
    uint64_t *sig = rp->sig;
    for (int i = 0; i < bs; i++) {
        int v = c ^ ball[i];
        int d0 = deg[v];
        if (d0 == bad_deg) rp->uncov_cost--;
        else hadd(rp, sig[v], -1);
        int d1 = d0 + 1;
        deg[v] = (uint16_t)d1;
        uint64_t s1 = sig[v] ^ kc;
        sig[v] = s1;
        if (d1 == bad_deg) rp->uncov_cost++;
        else hadd(rp, s1, +1);
    }
    rp->inC[c] = 1;
}

static inline void rem_word(Replica *rp, int c) {
    uint64_t kc = key[c];
    uint16_t *deg = rp->deg;
    uint64_t *sig = rp->sig;
    for (int i = 0; i < bs; i++) {
        int v = c ^ ball[i];
        int d0 = deg[v];
        if (d0 == bad_deg) rp->uncov_cost--;
        else hadd(rp, sig[v], -1);
        int d1 = d0 - 1;
        deg[v] = (uint16_t)d1;
        uint64_t s1 = sig[v] ^ kc;
        sig[v] = s1;
        if (d1 == bad_deg) rp->uncov_cost++;
        else hadd(rp, s1, +1);
    }
    rp->inC[c] = 0;
}

static inline long cur_cost(const Replica *rp) {
    return rp->uncov_cost + rp->coll_cost;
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

static int *slot_first;
static uint32_t *slot_gen;
static uint32_t scan_gen = 0;

static int find_one_conflict(const Replica *rp, int *out_u, int *out_v) {
    scan_gen++;
    for (int v = 0; v < N; v++) {
        if (rp->deg[v] == bad_deg) {
            *out_u = v; *out_v = -1;
            return 1;
        }
        uint32_t h = hfind_slot(rp, rp->sig[v]);
        if (rp->hc[h] > 1) {
            if (slot_gen[h] == scan_gen) {
                *out_u = slot_first[h]; *out_v = v;
                return 2;
            }
            slot_gen[h] = scan_gen;
            slot_first[h] = v;
        }
    }
    return 0;
}

static int exact_polish_1move(Replica *rp) {
    int u = -1, v = -1;
    int ctype = find_one_conflict(rp, &u, &v);
    if (ctype == 0) return exact_verify_primal(rp->code);

    int cands[512];
    int nc = 0;
    if (ctype == 1 && !dual) {
        int step = (bs > 512) ? (bs / 512 + 1) : 1;
        for (int i = 0; i < bs && nc < 512; i += step) {
            int b = u ^ ball[i];
            if (!rp->inC[b]) cands[nc++] = b;
        }
    } else if (ctype == 2) {
        int step = (bs > 256) ? (bs / 256 + 1) : 1;
        for (int i = 0; i < bs && nc < 512; i += step) {
            int b1 = u ^ ball[i];
            if (__builtin_popcount((unsigned)(b1 ^ v)) > r_eff && !rp->inC[b1]) cands[nc++] = b1;
            if (nc >= 512) break;
            int b2 = v ^ ball[i];
            if (__builtin_popcount((unsigned)(b2 ^ u)) > r_eff && !rp->inC[b2]) cands[nc++] = b2;
        }
    }
    for (int i = 0; i < K; i++) {
        int a = rp->code[i];
        rem_word(rp, a);
        if (cur_cost(rp) <= 25) {
            for (int j = 0; j < nc; j++) {
                int b = cands[j];
                if (rp->inC[b] || b == a) continue;
                add_word(rp, b);
                if (cur_cost(rp) == 0) {
                    rp->code[i] = b;
                    if (exact_verify_primal(rp->code)) return 1;
                    rp->code[i] = a;
                }
                rem_word(rp, b);
            }
        }
        add_word(rp, a);
    }
    return 0;
}

static void init_replica(Replica *rp, double T, const int *init_words, int n_init) {
    rp->sig = calloc((size_t)N, sizeof(uint64_t));
    rp->deg = calloc((size_t)N, sizeof(uint16_t));
    rp->inC = calloc((size_t)N, sizeof(uint8_t));
    rp->hk = calloc((size_t)hsize, sizeof(uint64_t));
    rp->hc = calloc((size_t)hsize, sizeof(uint16_t));
    rp->code = malloc((size_t)K * sizeof(int));
    rp->T = T;
    update_thresh(rp);
    if (dual == 0) {
        rp->uncov_cost = N;
        rp->coll_cost = 0;
    } else {
        rp->uncov_cost = 0;
        rp->coll_cost = 0;
        for (int x = 0; x < N; x++) hadd(rp, 0, +1);
    }
    int loaded = 0;
    for (int i = 0; i < n_init && loaded < K; i++) {
        int we = dual ? (init_words[i] ^ mask_all) : init_words[i];
        if (!rp->inC[we]) { rp->code[loaded++] = we; add_word(rp, we); }
    }
    for (int i = loaded; i < K; i++) {
        int c;
        do { c = (int)(xr() & (uint64_t)mask_all); } while (rp->inC[c]);
        rp->code[i] = c;
        add_word(rp, c);
    }
}

int main(int argc, char **argv) {
    if (argc < 6) {
        fprintf(stderr, "usage: pt n r K seconds seed [outfile] [bestfile] [n_rep] [T_min] [T_max] [initfile]\n");
        return 2;
    }
    n = atoi(argv[1]);
    r = atoi(argv[2]);
    K = atoi(argv[3]);
    double max_sec = atof(argv[4]);
    uint64_t seed = (uint64_t)atoll(argv[5]);
    const char *outfile = (argc > 6 && argv[6][0] && strcmp(argv[6], "-") != 0) ? argv[6] : NULL;
    const char *bestfile = (argc > 7 && argv[7][0] && strcmp(argv[7], "-") != 0) ? argv[7] : NULL;
    n_rep = (argc > 8) ? atoi(argv[8]) : 6;
    if (n_rep < 2) n_rep = 2;
    if (n_rep > MAX_REP) n_rep = MAX_REP;
    double T_min = (argc > 9) ? atof(argv[9]) : 0.16;
    double T_max = (argc > 10) ? atof(argv[10]) : 1.40;
    const char *initfile = (argc > 11 && argv[11][0] && strcmp(argv[11], "-") != 0) ? argv[11] : NULL;

    if (n < 3 || n > 13 || r < 1 || r >= n || K < 1 || K >= (1 << n)) return 2;

    rng ^= seed * 0x9E3779B97F4A7C15ULL + 0xBF58476D1CE4E5B9ULL;
    for (int i = 0; i < 20; i++) xr();

    N = 1 << n;
    mask_all = N - 1;
    if (2 * r >= n) {
        dual = 1; r_eff = n - r - 1; bad_deg = K;
    } else {
        dual = 0; r_eff = r; bad_deg = 0;
    }

    int hb = n + 3;
    hsize = 1 << hb;
    hmask = hsize - 1;
    hshift = 64 - hb;
    slot_first = calloc((size_t)hsize, sizeof(int));
    slot_gen = calloc((size_t)hsize, sizeof(uint32_t));

    key = malloc((size_t)N * sizeof(uint64_t));
    ball = malloc((size_t)N * sizeof(int));
    bs = 0;
    for (int x = 0; x < N; x++) {
        if (__builtin_popcount((unsigned)x) <= r_eff) ball[bs++] = x;
        key[x] = xr() | 1ULL;
    }

    int init_words[512];
    int n_init = 0;
    if (initfile) {
        FILE *f = fopen(initfile, "r");
        if (f) {
            int w;
            while (n_init < K && fscanf(f, "%d", &w) == 1) {
                if (w >= 0 && w < N) init_words[n_init++] = w;
            }
            fclose(f);
        }
    }

    double temps[MAX_REP];
    int rep_at_t[MAX_REP];
    for (int t = 0; t < n_rep; t++) {
        double frac = (double)t / (double)(n_rep - 1);
        temps[t] = T_min * pow(T_max / T_min, frac);
        rep_at_t[t] = t;
        // Warm-start half the replicas if initfile provided, random-start the rest
        init_replica(&reps[t], temps[t], (t < n_rep / 2) ? init_words : NULL, (t < n_rep / 2) ? n_init : 0);
    }

    int *best_code = malloc((size_t)K * sizeof(int));
    long best_cost = (1L << 60);
    for (int t = 0; t < n_rep; t++) {
        long c = cur_cost(&reps[t]);
        if (c < best_cost) {
            best_cost = c;
            memcpy(best_code, reps[t].code, (size_t)K * sizeof(int));
        }
    }

    double t0 = now_sec();
    long total_it = 0;
    long swaps_ok = 0, swaps_try = 0;
    int sweep_len = (bs <= 64) ? 2048 : (bs <= 256 ? 1024 : 512);
    long round = 0;
    long last_polish_round = -100;

    while (best_cost > 0) {
        round++;
        if (now_sec() - t0 >= max_sec) break;

        for (int t = 0; t < n_rep; t++) {
            Replica *rp = &reps[rep_at_t[t]];
            for (int s = 0; s < sweep_len; s++) {
                total_it++;
                int i = (int)(xr() % (uint64_t)K);
                int a = rp->code[i];
                int b;
                uint64_t rv = xr();
                int ch = (int)(rv & 3);
                if (ch == 0) {
                    b = a ^ (1 << (int)((rv >> 4) % (uint64_t)n));
                    if (rv & 4) b ^= (1 << (int)((rv >> 10) % (uint64_t)n));
                } else if (ch == 1) {
                    b = a ^ ball[1 + (int)((rv >> 4) % (uint64_t)(bs > 1 ? bs - 1 : 1))];
                } else {
                    b = (int)((rv >> 4) & (uint64_t)mask_all);
                }
                if (rp->inC[b] || b == a) continue;

                long old_c = cur_cost(rp);
                rem_word(rp, a);
                add_word(rp, b);
                long new_c = cur_cost(rp);
                long d = new_c - old_c;

                if (d <= 0 || (d < 64 && ((uint32_t)xr() < rp->exp_thresh[d]))) {
                    rp->code[i] = b;
                    if (new_c < best_cost) {
                        if (new_c == 0 && !exact_verify_primal(rp->code)) {
                            // hash collision
                        } else {
                            best_cost = new_c;
                            memcpy(best_code, rp->code, (size_t)K * sizeof(int));
                            if (bestfile) save_code(bestfile, best_code);
                            if (best_cost == 0) goto done;
                        }
                    }
                    if (new_c == 1 && (round - last_polish_round >= 3)) {
                        last_polish_round = round;
                        if (exact_polish_1move(rp)) {
                            best_cost = 0;
                            memcpy(best_code, rp->code, (size_t)K * sizeof(int));
                            if (bestfile) save_code(bestfile, best_code);
                            goto done;
                        }
                    }
                } else {
                    rem_word(rp, b);
                    add_word(rp, a);
                }
            }
        }

        // Replica exchange (even/odd alternating pairs)
        int start_p = (int)(round & 1);
        for (int t = start_p; t + 1 < n_rep; t += 2) {
            swaps_try++;
            Replica *r1 = &reps[rep_at_t[t]];
            Replica *r2 = &reps[rep_at_t[t + 1]];
            long E1 = cur_cost(r1);
            long E2 = cur_cost(r2);
            double beta1 = 1.0 / temps[t];
            double beta2 = 1.0 / temps[t + 1];
            double delta = (beta1 - beta2) * (double)(E2 - E1);
            if (delta <= 0.0 || ((double)(xr() >> 11) * (1.0 / 9007199254740992.0) < exp(-delta))) {
                int tmp = rep_at_t[t];
                rep_at_t[t] = rep_at_t[t + 1];
                rep_at_t[t + 1] = tmp;
                reps[rep_at_t[t]].T = temps[t];
                reps[rep_at_t[t + 1]].T = temps[t + 1];
                update_thresh(&reps[rep_at_t[t]]);
                update_thresh(&reps[rep_at_t[t + 1]]);
                swaps_ok++;
            }
        }
    }

done:;
    double elapsed = now_sec() - t0;
    printf("PT n=%d r=%d K=%d dual=%d best=%ld it=%ld swaps=%ld/%ld sec=%.2f\n",
           n, r, K, dual, best_cost, total_it, swaps_ok, swaps_try, elapsed);
    fflush(stdout);

    if (best_cost == 0 && outfile) save_code(outfile, best_code);
    if (bestfile) save_code(bestfile, best_code);

    for (int t = 0; t < n_rep; t++) {
        free(reps[t].sig); free(reps[t].deg); free(reps[t].inC);
        free(reps[t].hk); free(reps[t].hc); free(reps[t].code);
    }
    free(best_code); free(ball); free(key); free(slot_gen); free(slot_first);
    return best_cost == 0 ? 0 : 1;
}
