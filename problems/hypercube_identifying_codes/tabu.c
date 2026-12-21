// Conflict-directed incremental tabu search + LNS for r-identifying codes in F_2^n.
// Search only; verify.py independently re-checks all recorded codes with exact integer arithmetic.
//
// Usage:
//   tabu n r K seconds seed [outfile] [bestfile] [mode] [initfile]
//     mode: 0 = general (default), 1 = antipodal pairs {c, ~c} (requires even K)
//     outfile: written when cost == 0 (one integer codeword per line, sorted)
//     bestfile: written with best code found (even if cost > 0), for SAT-LNS warm start
//     initfile: optional initial code file (one integer codeword per line)
//
// Automatically uses the dual radius r' = n - r - 1 when 2*r >= n (since I_r(~C; x) is the
// complement of I_{n-r-1}(C; x)), cutting |B_r| by up to 6x. Verifies cost == 0 exactly before
// exiting.

#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>

static int n, r, r_eff, dual, K, N, mask_all;
static int *ball, bs;
static uint64_t *key, *sig;
static uint16_t *deg;
static uint8_t *inC;
static int bad_deg;

// Compact open-addressing hash table sized 8*N (fits in L1/L2 cache for n <= 12).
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

// Exact verification in primal coordinates (zero hashing assumptions).
static int exact_verify_primal(const int *code_eff) {
    int primal[512];
    for (int i = 0; i < K; i++) primal[i] = dual ? (code_eff[i] ^ mask_all) : code_eff[i];
    // For K <= 256, store up to 4 uint64_t bitmasks per vertex.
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
    // Sort indices by bitmask to verify pairwise distinctness in O(N log N).
    int *ord = malloc((size_t)N * sizeof(int));
    for (int i = 0; i < N; i++) ord[i] = i;
    // Simple radix/shell/qsort via mergesort-free insertion? Use qsort_r or simple heapsort.
    // Heapsort over ord:
    for (int start = N / 2 - 1; start >= 0; start--) {
        int root = start;
        while (2 * root + 1 < N) {
            int child = 2 * root + 1;
            if (child + 1 < N) {
                int cmp = memcmp(masks + (size_t)ord[child] * words64,
                                 masks + (size_t)ord[child + 1] * words64,
                                 (size_t)words64 * sizeof(uint64_t));
                if (cmp < 0) child++;
            }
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
            if (child + 1 < end) {
                int cmp = memcmp(masks + (size_t)ord[child] * words64,
                                 masks + (size_t)ord[child + 1] * words64,
                                 (size_t)words64 * sizeof(uint64_t));
                if (cmp < 0) child++;
            }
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

// Collect active conflicts: uncovered vertices and colliding pairs (u, v).
#define MAX_CONF 64
static int uncov_list[MAX_CONF], n_uncov;
static int coll_u[MAX_CONF], coll_v[MAX_CONF], n_coll;

// Quick auxiliary map from hash slot -> first vertex seen during conflict scan.
static int *slot_first;
static uint32_t *slot_gen;
static uint32_t scan_gen = 0;

static void collect_conflicts(void) {
    n_uncov = 0;
    n_coll = 0;
    scan_gen++;
    // Start scan at a random vertex so we don't bias toward low vertices when capped at MAX_CONF.
    int start = (int)(xr() & (uint64_t)mask_all);
    for (int t = 0; t < N; t++) {
        int v = (start + t) & mask_all;
        if (deg[v] == bad_deg) {
            if (n_uncov < MAX_CONF) uncov_list[n_uncov++] = v;
            continue;
        }
        uint32_t h = hfind_slot(sig[v]);
        if (hc[h] > 1) {
            if (slot_gen[h] == scan_gen) {
                if (n_coll < MAX_CONF) {
                    coll_u[n_coll] = slot_first[h];
                    coll_v[n_coll] = v;
                    n_coll++;
                }
            } else {
                slot_gen[h] = scan_gen;
                slot_first[h] = v;
            }
        }
        if (n_uncov >= MAX_CONF && n_coll >= MAX_CONF) break;
    }
}

// Sample candidate words b that separate colliding pair (u, v) or cover uncovered u.
static int sample_conflict_adds(int *cands, int max_cands, int mode_antipodal) {
    int nc = 0;
    if (n_uncov > 0 && !dual) {
        int u = uncov_list[xr() % (uint64_t)n_uncov];
        for (int t = 0; t < 32 && nc < max_cands; t++) {
            int b = u ^ ball[xr() % (uint64_t)bs];
            if (mode_antipodal && b >= N / 2) b ^= mask_all;
            if (!inC[b]) cands[nc++] = b;
        }
    }
    if (n_coll > 0) {
        int num_pairs = n_coll < 4 ? n_coll : 4;
        for (int p = 0; p < num_pairs && nc < max_cands; p++) {
            int idx = (int)(xr() % (uint64_t)n_coll);
            int u = coll_u[idx], v = coll_v[idx];
            int tries = 0;
            int target = max_cands / (num_pairs + 1);
            if (target < 8) target = 8;
            int added = 0;
            while (added < target && tries < target * 4 && nc < max_cands) {
                tries++;
                int base = (xr() & 1) ? u : v;
                int other = (base == u) ? v : u;
                int b = base ^ ball[xr() % (uint64_t)bs];
                if (__builtin_popcount((unsigned)(b ^ other)) <= r_eff) continue;
                if (mode_antipodal) {
                    int b2 = b ^ mask_all;
                    // For antipodal pair {b, ~b}, ensure parity of hitting {u,v} separates them.
                    int hu = (__builtin_popcount((unsigned)(b ^ u)) <= r_eff) ^
                             (__builtin_popcount((unsigned)(b2 ^ u)) <= r_eff);
                    int hv = (__builtin_popcount((unsigned)(b ^ v)) <= r_eff) ^
                             (__builtin_popcount((unsigned)(b2 ^ v)) <= r_eff);
                    if (hu == hv) continue;
                    if (b >= N / 2) b = b2;
                }
                if (!inC[b]) {
                    cands[nc++] = b;
                    added++;
                }
            }
        }
    }
    // Also mix in some random words for diversification.
    while (nc < max_cands) {
        int b = (int)(xr() & (uint64_t)mask_all);
        if (mode_antipodal && b >= N / 2) b ^= mask_all;
        if (!inC[b]) cands[nc++] = b;
    }
    return nc;
}

int main(int argc, char **argv) {
    if (argc < 6) {
        fprintf(stderr, "usage: tabu n r K seconds seed [outfile] [bestfile] [mode] [initfile]\n");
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
    const char *initfile = (argc > 9 && argv[9][0] && strcmp(argv[9], "-") != 0) ? argv[9] : NULL;

    if (n < 3 || n > 13 || r < 1 || r >= n || K < 1 || K >= (1 << n)) {
        fprintf(stderr, "invalid parameters n=%d r=%d K=%d\n", n, r, K);
        return 2;
    }
    if (mode == 1 && (K & 1)) {
        fprintf(stderr, "antipodal mode requires even K\n");
        return 2;
    }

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

    // Hash table size = 8 * N (power of 2)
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

    int P = (mode == 1) ? (K / 2) : K; // number of independent units (words or antipodal pairs)
    int *code = malloc((size_t)K * sizeof(int));
    int *best_code = malloc((size_t)K * sizeof(int));

    int loaded = 0;
    if (initfile) {
        FILE *f = fopen(initfile, "r");
        if (f) {
            int w;
            while (loaded < K && fscanf(f, "%d", &w) == 1) {
                if (w >= 0 && w < N) {
                    int we = dual ? (w ^ mask_all) : w;
                    if (!inC[we]) {
                        code[loaded++] = we;
                        add_word(we);
                    }
                }
            }
            fclose(f);
        }
    }
    if (loaded < K) {
        if (mode == 1) {
            // Reset and fill antipodal pairs
            while (loaded > 0) rem_word(code[--loaded]);
            for (int i = 0; i < P; i++) {
                int c;
                do { c = (int)(xr() % (uint64_t)(N / 2)); } while (inC[c]);
                code[2 * i] = c;
                code[2 * i + 1] = c ^ mask_all;
                add_word(c);
                add_word(c ^ mask_all);
            }
        } else {
            for (int i = loaded; i < K; i++) {
                int c;
                do { c = (int)(xr() & (uint64_t)mask_all); } while (inC[c]);
                code[i] = c;
                add_word(c);
            }
        }
    }

    long best_cost = cur_cost();
    memcpy(best_code, code, (size_t)K * sizeof(int));
    if (bestfile) save_code(bestfile, best_code);

    long *tabu_add = calloc((size_t)N, sizeof(long));
    long *tabu_rem = calloc((size_t)N, sizeof(long));
    long *rem_cost = malloc((size_t)P * sizeof(long));
    int *order = malloc((size_t)P * sizeof(int));
    int *cands = malloc(256 * sizeof(int));

    // Tune candidate widths to keep every step fast even for larger |B_r|.
    int top_rem = (bs <= 64) ? 6 : (bs <= 256 ? 4 : 3);
    if (top_rem > P) top_rem = P;
    int n_cands = (bs <= 64) ? 64 : (bs <= 256 ? 36 : (bs <= 600 ? 24 : 16));

    double t0 = now_sec();
    long step = 0;
    long last_improve = 0;
    long restarts = 0;
    long stagnate_limit = (bs <= 64) ? 1200 : (bs <= 256 ? 600 : 300);

    while (1) {
        if (cur_cost() == 0) {
            if (exact_verify_primal(code)) {
                best_cost = 0;
                memcpy(best_code, code, (size_t)K * sizeof(int));
                break;
            }
        }
        step++;
        if ((step & 63) == 0) {
            if (now_sec() - t0 >= max_sec) break;
        }

        // Collect active conflicts for focused candidate generation.
        collect_conflicts();

        // Phase 1: evaluate removing each unit i in 0..P-1.
        long base_cost = cur_cost();
        // If P is large (> 40), evaluate a random subset of 28 units to keep steps fast.
        int eval_p = P;
        for (int i = 0; i < P; i++) order[i] = i;
        if (P > 36) {
            eval_p = 28;
            for (int i = 0; i < eval_p; i++) {
                int j = i + (int)(xr() % (uint64_t)(P - i));
                int tmp = order[i]; order[i] = order[j]; order[j] = tmp;
            }
        }
        for (int idx = 0; idx < eval_p; idx++) {
            int i = order[idx];
            if (mode == 1) {
                int a = code[2 * i], a2 = code[2 * i + 1];
                rem_word(a); rem_word(a2);
                rem_cost[i] = cur_cost();
                add_word(a2); add_word(a);
            } else {
                int a = code[i];
                rem_word(a);
                rem_cost[i] = cur_cost();
                add_word(a);
            }
        }
        // Partial selection sort: bring top_rem smallest rem_cost to front of order[].
        for (int k = 0; k < top_rem; k++) {
            int best_j = k;
            for (int j = k + 1; j < eval_p; j++) {
                if (rem_cost[order[j]] < rem_cost[order[best_j]]) best_j = j;
            }
            int tmp = order[k]; order[k] = order[best_j]; order[best_j] = tmp;
        }
        // Also add 1 random unit for diversity if available.
        int n_try_rem = top_rem;
        if (eval_p > top_rem) {
            int rj = top_rem + (int)(xr() % (uint64_t)(eval_p - top_rem));
            int tmp = order[top_rem]; order[top_rem] = order[rj]; order[rj] = tmp;
            n_try_rem++;
        }

        // Sample candidate additions focused on active conflicts.
        int nc = sample_conflict_adds(cands, n_cands, mode == 1);

        long best_move_cost = (1L << 60);
        int best_i = -1, best_b = -1;
        int best_ties = 0;

        for (int ri = 0; ri < n_try_rem; ri++) {
            int i = order[ri];
            int a = (mode == 1) ? code[2 * i] : code[i];
            int a2 = (mode == 1) ? code[2 * i + 1] : -1;
            int a_tabu = (tabu_rem[a] > step);

            if (mode == 1) { rem_word(a); rem_word(a2); }
            else { rem_word(a); }

            // Also include a few Hamming-distance-1 neighbors of a!
            int local_cands[16];
            int nl = 0;
            int h_tries = (bs <= 256) ? 6 : 4;
            for (int t = 0; t < h_tries; t++) {
                int bit = (int)(xr() % (uint64_t)n);
                int nb = a ^ (1 << bit);
                if (mode == 1 && nb >= N / 2) nb ^= mask_all;
                if (!inC[nb] && nb != a) local_cands[nl++] = nb;
            }

            int total_b = nc + nl;
            for (int bi = 0; bi < total_b; bi++) {
                int b = (bi < nc) ? cands[bi] : local_cands[bi - nc];
                if (inC[b] || b == a) continue;
                int is_tabu = a_tabu || (tabu_add[b] > step);

                if (mode == 1) { add_word(b); add_word(b ^ mask_all); }
                else { add_word(b); }

                long c = cur_cost();

                if (mode == 1) { rem_word(b ^ mask_all); rem_word(b); }
                else { rem_word(b); }

                // Aspiration: override tabu if strictly improving global best.
                if (is_tabu && c >= best_cost) continue;

                if (c < best_move_cost) {
                    best_move_cost = c;
                    best_i = i;
                    best_b = b;
                    best_ties = 1;
                } else if (c == best_move_cost) {
                    best_ties++;
                    if ((xr() % (uint64_t)best_ties) == 0) {
                        best_i = i;
                        best_b = b;
                    }
                }
                if (c == 0) break;
            }

            if (mode == 1) { add_word(a2); add_word(a); }
            else { add_word(a); }

            if (best_move_cost == 0) break;
        }

        if (best_i >= 0) {
            int a = (mode == 1) ? code[2 * best_i] : code[best_i];
            int a2 = (mode == 1) ? code[2 * best_i + 1] : -1;
            if (mode == 1) {
                rem_word(a); rem_word(a2);
                add_word(best_b); add_word(best_b ^ mask_all);
                code[2 * best_i] = best_b;
                code[2 * best_i + 1] = best_b ^ mask_all;
            } else {
                rem_word(a);
                add_word(best_b);
                code[best_i] = best_b;
            }
            int ten = 7 + (int)(xr() % 11);
            tabu_add[a] = step + ten;
            tabu_rem[best_b] = step + (ten / 2 + 2);

            long cnow = cur_cost();
            if (cnow < best_cost) {
                if (cnow == 0 && !exact_verify_primal(code)) {
                    // Hash collision (vanishingly rare); ignore false 0.
                } else {
                    best_cost = cnow;
                    memcpy(best_code, code, (size_t)K * sizeof(int));
                    last_improve = step;
                    if (bestfile) save_code(bestfile, best_code);
                    if (best_cost == 0) break;
                }
            }
        }

        // Adaptive LNS kick / restart on stagnation.
        if (step - last_improve >= stagnate_limit) {
            restarts++;
            // Every 4th stagnation, reload best_code before kicking; otherwise kick current.
            if ((restarts & 3) == 0) {
                for (int i = 0; i < K; i++) rem_word(code[i]);
                memcpy(code, best_code, (size_t)K * sizeof(int));
                for (int i = 0; i < K; i++) add_word(code[i]);
            }
            // Kick L units (2 to 4, or 5 on bigger kicks) with greedy conflict-aware reinsertion.
            int L = 2 + (int)(restarts % 4);
            if (L >= P) L = P > 1 ? P - 1 : 1;
            int kicked[8];
            for (int t = 0; t < L; t++) {
                int idx = (int)(xr() % (uint64_t)P);
                int dup = 0;
                for (int j = 0; j < t; j++) if (kicked[j] == idx) { dup = 1; break; }
                if (dup) { t--; continue; }
                kicked[t] = idx;
            }
            for (int t = 0; t < L; t++) {
                int idx = kicked[t];
                if (mode == 1) {
                    rem_word(code[2 * idx]);
                    rem_word(code[2 * idx + 1]);
                } else {
                    rem_word(code[idx]);
                }
            }
            for (int t = 0; t < L; t++) {
                int idx = kicked[t];
                collect_conflicts();
                int nc2 = sample_conflict_adds(cands, n_cands, mode == 1);
                long bc = (1L << 60);
                int bb = cands[0];
                for (int j = 0; j < nc2; j++) {
                    int b = cands[j];
                    if (inC[b]) continue;
                    if (mode == 1) { add_word(b); add_word(b ^ mask_all); }
                    else { add_word(b); }
                    long c = cur_cost();
                    if (mode == 1) { rem_word(b ^ mask_all); rem_word(b); }
                    else { rem_word(b); }
                    if (c < bc) { bc = c; bb = b; }
                }
                if (mode == 1) {
                    add_word(bb); add_word(bb ^ mask_all);
                    code[2 * idx] = bb;
                    code[2 * idx + 1] = bb ^ mask_all;
                } else {
                    add_word(bb);
                    code[idx] = bb;
                }
            }
            // Clear tabu briefly on kick
            memset(tabu_add, 0, (size_t)N * sizeof(long));
            memset(tabu_rem, 0, (size_t)N * sizeof(long));
            last_improve = step;
            (void)base_cost;
        }
    }

    double elapsed = now_sec() - t0;
    printf("n=%d r=%d K=%d mode=%d dual=%d best=%ld steps=%ld kicks=%ld sec=%.2f\n",
           n, r, K, mode, dual, best_cost, step, restarts, elapsed);
    fflush(stdout);

    if (best_cost == 0 && outfile) {
        save_code(outfile, best_code);
    }
    if (bestfile) {
        save_code(bestfile, best_code);
    }

    free(cands); free(order); free(rem_cost); free(tabu_rem); free(tabu_add);
    free(best_code); free(code); free(ball); free(inC); free(deg); free(sig); free(key);
    free(slot_gen); free(slot_first); free(hc); free(hk);
    return best_cost == 0 ? 0 : 1;
}
