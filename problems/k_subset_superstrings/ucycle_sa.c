/* ucycle_sa.c: Fast simulated annealing + conflict-directed local search + deterministic
 * full-neighborhood 2-opt+twist polish for g-invariant universal cycles of k-subsets of [n].
 *
 * Cycle = B g(B) g^2(B) ... g^{t-1}(B), t = ord(g), m = |B| = C(n,k)/t.
 * Exact g-cycle letter counts are preserved as an invariant on every move!
 *
 * Moves:
 *  1. Conflict-directed / random within-g-cycle single-symbol change
 *  2. 2-symbol swap (across or within g-cycles; preserves exact counts)
 *  3. Subsegment reverse + g^r twist (O(k) boundary eval; preserves exact counts)
 *  4. Subsegment pure g^r twist (O(k) boundary eval; preserves exact counts)
 *  5. 3-opt block swap X Y Z -> X Z Y' (with optional reverse & g^r twist on Y; O(k) eval)
 *  6. Periodic exact cyclic rotation B -> B[1..] + g(B[0]) to move the 0/m seam
 *  7. Deterministic polish scan (all 1-sym, 2-swap, reverse+twist, pure-twist anchored at bad windows)
 *     triggered whenever a new low unreached <= 6 is hit.
 *
 * Usage: ucycle_sa n k seed max_iters T0 T1 restarts g0 g1 ... g_{n-1}
 *   Env: REHEATS=K (default 1: single cooling; >1: K sawtooth cycles per restart)
 * Prints B on stdout on success (exit 0). Search heuristic only; verify.py re-checks output.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>

static int n, k, t, m, norb;
static int g[32], g_pow[64][32];
static int cls[32], ncls, cneed[32], csize[32], cmem[32][32];
static long long binom[33][33];
static int *orbit_of;
static int B[4096], tmpB[4096];
static int win_orb[4096];
static int cnt[4096];
static int unreached, invalid;
static uint64_t rs;

static inline uint64_t rnd(void) {
    rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17;
    return rs;
}
static inline double urand(void) {
    return (rnd() >> 11) * (1.0 / 9007199254740992.0);
}
static inline uint32_t gmask(uint32_t x) {
    uint32_t y = 0;
    for (int i = 0; i < n; i++) if ((x >> i) & 1u) y |= 1u << g[i];
    return y;
}
static inline long long rank_of(uint32_t x) {
    long long r = 0; int j = 1;
    for (int i = 0; i < n; i++) if ((x >> i) & 1u) { r += binom[i][j]; j++; }
    return r;
}
static inline int sym_arr(const int *arr, int q) {
    if (q < m) return arr[q];
    int wrap = q / m;
    return g_pow[wrap % t][arr[q - wrap * m]];
}
static inline int eval_win_arr(const int *arr, int p) {
    uint32_t mk = 0;
    for (int j = 0; j < k; j++) {
        uint32_t b = 1u << sym_arr(arr, p + j);
        if (mk & b) return -1;
        mk |= b;
    }
    return orbit_of[rank_of(mk)];
}
static inline int eval_win_seq(const int *seq) {
    uint32_t mk = 0;
    for (int j = 0; j < k; j++) {
        uint32_t b = 1u << seq[j];
        if (mk & b) return -1;
        mk |= b;
    }
    return orbit_of[rank_of(mk)];
}

static void full_recompute(void) {
    memset(cnt, 0, sizeof(int) * norb);
    unreached = norb;
    invalid = 0;
    for (int p = 0; p < m; p++) {
        int o = eval_win_arr(B, p);
        win_orb[p] = o;
        if (o < 0) invalid++;
        else if (cnt[o]++ == 0) unreached--;
    }
}

static int verify_full(void) {
    static int chk[4096];
    memset(chk, 0, sizeof(int) * norb);
    for (int p = 0; p < m; p++) {
        int o = eval_win_arr(B, p);
        if (o < 0 || chk[o]) return 0;
        chk[o] = 1;
    }
    return 1;
}

static int old_orbs[128], new_orbs[128], n_chg;

static inline int delta_from_lists(void) {
    int u0 = unreached, inv0 = invalid;
    for (int i = 0; i < n_chg; i++) {
        int o = old_orbs[i];
        if (o < 0) invalid--;
        else if (--cnt[o] == 0) unreached++;
    }
    for (int i = 0; i < n_chg; i++) {
        int o = new_orbs[i];
        if (o < 0) invalid++;
        else if (cnt[o]++ == 0) unreached--;
    }
    return (unreached * 2 + invalid) - (u0 * 2 + inv0);
}

static inline void rollback_lists(void) {
    for (int i = 0; i < n_chg; i++) {
        int o = new_orbs[i];
        if (o < 0) invalid--;
        else if (--cnt[o] == 0) unreached++;
    }
    for (int i = 0; i < n_chg; i++) {
        int o = old_orbs[i];
        if (o < 0) invalid++;
        else if (cnt[o]++ == 0) unreached--;
    }
}

/* Initialize B with EXACT g-cycle letter counts, greedily avoiding repeats & duplicate orbits */
static void greedy_init(void) {
    int rem[32];
    for (int c = 0; c < ncls; c++) rem[c] = cneed[c];
    /* First assign each position a g-cycle class with exact counts, trying to space out small cycles */
    int pos_cls[4096];
    int idx = 0;
    for (int c = 0; c < ncls; c++)
        for (int j = 0; j < cneed[c]; j++) pos_cls[idx++] = c;
    for (int i = m - 1; i > 0; i--) {
        int j = (int)(rnd() % (i + 1));
        int tmp = pos_cls[i]; pos_cls[i] = pos_cls[j]; pos_cls[j] = tmp;
    }
    /* Space out fixed points / size-1 cycles so they don't collide within distance k-1 */
    for (int pass = 0; pass < 4; pass++) {
        for (int p = 0; p < m; p++) {
            int c = pos_cls[p];
            if (csize[c] > 1) continue;
            int conflict = 0;
            for (int d = 1; d < k; d++) if (pos_cls[(p + d) % m] == c || pos_cls[(p - d + m) % m] == c) { conflict = 1; break; }
            if (conflict) {
                for (int tries = 0; tries < 20; tries++) {
                    int q = (int)(rnd() % m);
                    if (pos_cls[q] == c) continue;
                    int ok = 1;
                    for (int d = 1; d < k; d++) if (pos_cls[(q + d) % m] == c || pos_cls[(q - d + m) % m] == c) { ok = 0; break; }
                    if (ok) { int tmp = pos_cls[p]; pos_cls[p] = pos_cls[q]; pos_cls[q] = tmp; break; }
                }
            }
        }
    }
    static unsigned char used[4096];
    memset(used, 0, norb);
    for (int p = 0; p < m; p++) {
        int c = pos_cls[p];
        int cand[32], nc = 0, best_c[32], nb = 0;
        for (int ci = 0; ci < csize[c]; ci++) {
            int a = cmem[c][ci];
            int ok = 1;
            for (int j = 1; j < k && p - j >= 0; j++) if (B[p - j] == a) { ok = 0; break; }
            if (!ok) continue;
            cand[nc++] = a;
            if (p >= k - 1) {
                uint32_t mk = 1u << a;
                for (int j = 1; j < k; j++) mk |= 1u << B[p - j];
                if (!used[orbit_of[rank_of(mk)]]) best_c[nb++] = a;
            }
        }
        if (nb > 0) B[p] = best_c[rnd() % nb];
        else if (nc > 0) B[p] = cand[rnd() % nc];
        else B[p] = cmem[c][rnd() % csize[c]];
        if (p >= k - 1) {
            uint32_t mk = 0; int bad = 0;
            for (int j = 0; j < k; j++) {
                uint32_t b = 1u << B[p - j];
                if (mk & b) { bad = 1; break; }
                mk |= b;
            }
            if (!bad) used[orbit_of[rank_of(mk)]] = 1;
        }
    }
    (void)rem;
    full_recompute();
}

static int pick_conflict_pos(void) {
    int start = (int)(rnd() % m);
    for (int i = 0; i < m; i++) {
        int p = (start + i) % m;
        int o = win_orb[p];
        if (o < 0 || cnt[o] >= 2) {
            return (p + (int)(rnd() % k)) % m;
        }
    }
    return (int)(rnd() % m);
}

static void rotate_block(int shift) {
    shift %= m;
    if (shift == 0) return;
    for (int i = 0; i < m; i++) tmpB[i] = sym_arr(B, i + shift);
    memcpy(B, tmpB, sizeof(int) * m);
    static int tmpW[4096];
    for (int i = 0; i < m; i++) tmpW[i] = win_orb[(i + shift) % m];
    memcpy(win_orb, tmpW, sizeof(int) * m);
}

static int mark_stamp = 0;
static int mark[4096];
static int wlist[128];

/* Deterministic steepest-descent polish over all single-symbol changes, 2-swaps,
 * and reverse+twist / pure-twist moves anchored at conflicting windows! */
static void polish_descent(void) {
    int improved = 1;
    while (improved && (unreached > 0 || invalid > 0)) {
        improved = 0;
        /* Collect bad windows */
        int badp[64], nbad = 0;
        for (int p = 0; p < m && nbad < 64; p++) {
            int o = win_orb[p];
            if (o < 0 || cnt[o] >= 2) badp[nbad++] = p;
        }
        if (nbad == 0) break;

        /* 1. Try all within-class single-symbol changes at positions of bad windows */
        for (int bi = 0; bi < nbad && !improved; bi++) {
            for (int off = 0; off < k && !improved; off++) {
                int q = (badp[bi] + off) % m;
                int c = cls[B[q]];
                if (csize[c] <= 1) continue;
                int old_sym = B[q];
                n_chg = 0;
                if (++mark_stamp == 0) { memset(mark, 0, sizeof(int) * m); mark_stamp = 1; }
                for (int d = 0; d < k; d++) {
                    int p = q - d; if (p < 0) p += m;
                    if (mark[p] != mark_stamp) { mark[p] = mark_stamp; wlist[n_chg] = p; old_orbs[n_chg] = win_orb[p]; n_chg++; }
                }
                for (int ci = 0; ci < csize[c]; ci++) {
                    int a = cmem[c][ci];
                    if (a == old_sym) continue;
                    B[q] = a;
                    for (int i = 0; i < n_chg; i++) new_orbs[i] = eval_win_arr(B, wlist[i]);
                    int d = delta_from_lists();
                    if (d < 0) {
                        for (int i = 0; i < n_chg; i++) win_orb[wlist[i]] = new_orbs[i];
                        improved = 1;
                        break;
                    }
                    rollback_lists();
                }
                if (!improved) B[q] = old_sym;
            }
        }
        if (improved) continue;

        /* 2. Try all reverse+twist and pure-twist moves anchored at each bad window */
        for (int bi = 0; bi < nbad && !improved; bi++) {
            int anchor = (badp[bi] + k / 2) % m;
            for (int other = 0; other < m && !improved; other++) {
                if (other == anchor) continue;
                int a = anchor < other ? anchor : other;
                int b = anchor < other ? other : anchor;
                int len = b - a + 1;
                if (len < k) continue;
                n_chg = 0;
                if (++mark_stamp == 0) { memset(mark, 0, sizeof(int) * m); mark_stamp = 1; }
                for (int d = 1; d < k; d++) {
                    int p = a - d; if (p < 0) p += m;
                    if (mark[p] != mark_stamp) { mark[p] = mark_stamp; wlist[n_chg] = p; old_orbs[n_chg] = win_orb[p]; n_chg++; }
                }
                for (int d = 0; d < k - 1; d++) {
                    int p = b - d; if (p < 0) p += m;
                    if (mark[p] != mark_stamp) { mark[p] = mark_stamp; wlist[n_chg] = p; old_orbs[n_chg] = win_orb[p]; n_chg++; }
                }
                for (int do_rev = 0; do_rev <= 1 && !improved; do_rev++) {
                    for (int tw = (do_rev ? 0 : 1); tw < t; tw++) {
                        int seq[32];
                        for (int i = 0; i < n_chg; i++) {
                            int p = wlist[i];
                            for (int j = 0; j < k; j++) {
                                int q = p + j;
                                int wrap = q / m;
                                int idx = q - wrap * m;
                                if (idx >= a && idx <= b) {
                                    int src = do_rev ? (a + b - idx) : idx;
                                    seq[j] = g_pow[(tw + wrap) % t][B[src]];
                                } else {
                                    seq[j] = g_pow[wrap % t][B[idx]];
                                }
                            }
                            new_orbs[i] = eval_win_seq(seq);
                        }
                        int d = delta_from_lists();
                        if (d < 0) {
                            if (do_rev) {
                                for (int i = 0; i < len / 2; i++) {
                                    int x = B[a + i], y = B[b - i];
                                    B[a + i] = g_pow[tw][y];
                                    B[b - i] = g_pow[tw][x];
                                }
                                if (len & 1) B[a + len / 2] = g_pow[tw][B[a + len / 2]];
                                int wlen = len - k + 1;
                                for (int i = 0; i < wlen / 2; i++) {
                                    int tmp = win_orb[a + i];
                                    win_orb[a + i] = win_orb[a + wlen - 1 - i];
                                    win_orb[a + wlen - 1 - i] = tmp;
                                }
                            } else {
                                for (int i = a; i <= b; i++) B[i] = g_pow[tw][B[i]];
                            }
                            for (int i = 0; i < n_chg; i++) win_orb[wlist[i]] = new_orbs[i];
                            improved = 1;
                            break;
                        }
                        rollback_lists();
                    }
                }
            }
        }
    }
}

int main(int argc, char **argv) {
    if (argc < 9) {
        fprintf(stderr, "usage: ucycle_sa n k seed max_iters T0 T1 restarts g0..g_{n-1}\n");
        return 2;
    }
    n = atoi(argv[1]); k = atoi(argv[2]);
    uint64_t seed = strtoull(argv[3], 0, 10);
    long long max_iters = atoll(argv[4]);
    double T0 = atof(argv[5]), T1 = atof(argv[6]);
    int restarts = atoi(argv[7]);
    if (argc != 8 + n) { fprintf(stderr, "need %d entries of g\n", n); return 2; }
    for (int i = 0; i < n; i++) g[i] = atoi(argv[8 + i]);

    int reheats = 1;
    { char *e = getenv("REHEATS"); if (e) reheats = atoi(e); if (reheats < 1) reheats = 1; }

    for (int i = 0; i <= 32; i++) for (int j = 0; j <= 32; j++)
        binom[i][j] = j == 0 ? 1 : (i == 0 ? 0 : binom[i - 1][j - 1] + binom[i - 1][j]);
    long long total = binom[n][k];
    orbit_of = malloc(sizeof(int) * total);
    for (long long i = 0; i < total; i++) orbit_of[i] = -1;

    for (int i = 0; i < n; i++) g_pow[0][i] = i;
    t = 0;
    do {
        for (int i = 0; i < n; i++) g_pow[t + 1][i] = g[g_pow[t][i]];
        t++;
    } while (memcmp(g_pow[t], g_pow[0], sizeof(int) * n) != 0);

    norb = 0;
    for (uint32_t x = (1u << k) - 1; x < (1u << n) || (n == 31 && x); ) {
        long long r = rank_of(x);
        if (orbit_of[r] < 0) {
            uint32_t y = x; int sz = 0;
            do { orbit_of[rank_of(y)] = norb; y = gmask(y); sz++; } while (y != x);
            if (sz != t) { fprintf(stderr, "g not free (sz=%d t=%d)\n", sz, t); return 2; }
            norb++;
        }
        uint32_t c = x & -x, rr = x + c;
        if (rr == 0 || rr >= (1u << n)) break;
        x = (((rr ^ x) >> 2) / c) | rr;
    }
    m = norb;

    /* Compute exact g-cycle letter counts */
    long long occ = total / n;
    int seen[32] = {0};
    ncls = 0;
    for (int i = 0; i < n; i++) if (!seen[i]) {
        int z = 0, y = i;
        do { seen[y] = 1; cls[y] = ncls; cmem[ncls][z++] = y; y = g[y]; } while (y != i);
        csize[ncls] = z;
        int per = t / z;
        if (occ % per != 0) { fprintf(stderr, "g fails exact letter-count divisibility!\n"); return 2; }
        cneed[ncls] = (int)(occ / per);
        ncls++;
    }

    fprintf(stderr, "ucycle_sa n=%d k=%d t=%d m=%d ncls=%d iters=%lld T=[%.3f,%.3f] reheats=%d restarts=%d\n",
            n, k, t, m, ncls, max_iters, T0, T1, reheats, restarts);

    int global_best = norb;
    rs = seed * 2654435761ULL + 88172645463325252ULL;

    for (int rest = 0; rest < restarts; rest++) {
        greedy_init();
        int best_u = unreached;
        if (best_u < global_best) global_best = best_u;
        long long cycle_len = max_iters / reheats;
        if (cycle_len < 1) cycle_len = 1;
        double log_ratio = log(T1 / T0);
        double inv_cyc = 1.0 / (double)cycle_len;
        int last_polish_u = 1000000;

        for (long long it = 0; it < max_iters; it++) {
            if (unreached == 0 && invalid == 0) {
                if (verify_full()) {
                    fprintf(stderr, "FOUND at restart=%d it=%lld!\n", rest, it);
                    for (int i = 0; i < m; i++) putchar(B[i] < 10 ? '0' + B[i] : 'a' + B[i] - 10);
                    putchar('\n');
                    return 0;
                } else {
                    full_recompute();
                }
            }
            if ((it & 4095) == 0 && it > 0) {
                rotate_block((int)(rnd() % m));
            }
            long long pos_in_cyc = it % cycle_len;
            double T = T0 * exp(log_ratio * (double)pos_in_cyc * inv_cyc);
            uint64_t rmove = rnd() % 100;

            if (rmove < 40) {
                /* Move 1: within-g-cycle single-symbol change (preserves exact counts!) */
                int q = (rnd() % 4) ? pick_conflict_pos() : (int)(rnd() % m);
                int c = cls[B[q]];
                if (csize[c] <= 1) continue;
                int old_sym = B[q];
                int new_sym = cmem[c][rnd() % csize[c]];
                if (new_sym == old_sym) continue;
                n_chg = 0;
                if (++mark_stamp == 0) { memset(mark, 0, sizeof(int) * m); mark_stamp = 1; }
                for (int d = 0; d < k; d++) {
                    int p = q - d; if (p < 0) p += m;
                    if (mark[p] != mark_stamp) {
                        mark[p] = mark_stamp;
                        wlist[n_chg] = p;
                        old_orbs[n_chg] = win_orb[p];
                        n_chg++;
                    }
                }
                B[q] = new_sym;
                for (int i = 0; i < n_chg; i++) new_orbs[i] = eval_win_arr(B, wlist[i]);
                int d = delta_from_lists();
                if (d <= 0 || urand() < exp(-(double)d / T)) {
                    for (int i = 0; i < n_chg; i++) win_orb[wlist[i]] = new_orbs[i];
                } else {
                    rollback_lists();
                    B[q] = old_sym;
                }
            } else if (rmove < 60) {
                /* Move 2: 2-symbol swap (moves fixed points / across classes, preserves exact counts!) */
                int q1 = pick_conflict_pos();
                int q2 = (rnd() % 2) ? pick_conflict_pos() : (int)(rnd() % m);
                if (q1 == q2 || B[q1] == B[q2]) continue;
                n_chg = 0;
                if (++mark_stamp == 0) { memset(mark, 0, sizeof(int) * m); mark_stamp = 1; }
                for (int d = 0; d < k; d++) {
                    int p = q1 - d; if (p < 0) p += m;
                    if (mark[p] != mark_stamp) { mark[p] = mark_stamp; wlist[n_chg] = p; old_orbs[n_chg] = win_orb[p]; n_chg++; }
                }
                for (int d = 0; d < k; d++) {
                    int p = q2 - d; if (p < 0) p += m;
                    if (mark[p] != mark_stamp) { mark[p] = mark_stamp; wlist[n_chg] = p; old_orbs[n_chg] = win_orb[p]; n_chg++; }
                }
                int tmp = B[q1]; B[q1] = B[q2]; B[q2] = tmp;
                for (int i = 0; i < n_chg; i++) new_orbs[i] = eval_win_arr(B, wlist[i]);
                int d = delta_from_lists();
                if (d <= 0 || urand() < exp(-(double)d / T)) {
                    for (int i = 0; i < n_chg; i++) win_orb[wlist[i]] = new_orbs[i];
                } else {
                    rollback_lists();
                    tmp = B[q1]; B[q1] = B[q2]; B[q2] = tmp;
                }
            } else if (rmove < 85) {
                /* Move 3/4: Subsegment [a..b] reverse and/or g^r twist */
                int a, b;
                if (rnd() % 2) {
                    int c = pick_conflict_pos();
                    int other = (int)(rnd() % m);
                    a = c < other ? c : other;
                    b = c < other ? other : c;
                } else {
                    a = (int)(rnd() % m); b = (int)(rnd() % m);
                    if (a > b) { int tmp = a; a = b; b = tmp; }
                }
                int do_rev = (int)(rnd() % 2);
                int tw = (int)(rnd() % t);
                if (!do_rev && tw == 0) tw = 1 + (int)(rnd() % (t - 1));
                int len = b - a + 1;
                if (len < 2 && tw == 0) continue;

                n_chg = 0;
                if (++mark_stamp == 0) { memset(mark, 0, sizeof(int) * m); mark_stamp = 1; }
                if (len < k) {
                    for (int j = a; j <= b; j++) {
                        for (int d = 0; d < k; d++) {
                            int p = j - d; if (p < 0) p += m;
                            if (mark[p] != mark_stamp) { mark[p] = mark_stamp; wlist[n_chg] = p; old_orbs[n_chg] = win_orb[p]; n_chg++; }
                        }
                    }
                } else {
                    for (int d = 1; d < k; d++) {
                        int p = a - d; if (p < 0) p += m;
                        if (mark[p] != mark_stamp) { mark[p] = mark_stamp; wlist[n_chg] = p; old_orbs[n_chg] = win_orb[p]; n_chg++; }
                    }
                    for (int d = 0; d < k - 1; d++) {
                        int p = b - d; if (p < 0) p += m;
                        if (mark[p] != mark_stamp) { mark[p] = mark_stamp; wlist[n_chg] = p; old_orbs[n_chg] = win_orb[p]; n_chg++; }
                    }
                }
                int seq[32];
                for (int i = 0; i < n_chg; i++) {
                    int p = wlist[i];
                    for (int j = 0; j < k; j++) {
                        int q = p + j;
                        int wrap = q / m;
                        int idx = q - wrap * m;
                        if (idx >= a && idx <= b) {
                            int src = do_rev ? (a + b - idx) : idx;
                            seq[j] = g_pow[(tw + wrap) % t][B[src]];
                        } else {
                            seq[j] = g_pow[wrap % t][B[idx]];
                        }
                    }
                    new_orbs[i] = eval_win_seq(seq);
                }
                int d = delta_from_lists();
                if (d <= 0 || urand() < exp(-(double)d / T)) {
                    if (do_rev) {
                        for (int i = 0; i < len / 2; i++) {
                            int x = B[a + i], y = B[b - i];
                            B[a + i] = g_pow[tw][y];
                            B[b - i] = g_pow[tw][x];
                        }
                        if (len & 1) B[a + len / 2] = g_pow[tw][B[a + len / 2]];
                        if (len >= k) {
                            int wlen = len - k + 1;
                            for (int i = 0; i < wlen / 2; i++) {
                                int tmp = win_orb[a + i];
                                win_orb[a + i] = win_orb[a + wlen - 1 - i];
                                win_orb[a + wlen - 1 - i] = tmp;
                            }
                        }
                    } else {
                        for (int i = a; i <= b; i++) B[i] = g_pow[tw][B[i]];
                    }
                    for (int i = 0; i < n_chg; i++) win_orb[wlist[i]] = new_orbs[i];
                } else {
                    rollback_lists();
                }
            } else {
                /* Move 5: 3-opt swap X|Y|Z -> X|Z|Y' */
                if (m < 3 * k) continue;
                int L1 = (k - 1) + (int)(rnd() % (m - 3 * (k - 1) + 1));
                int rem = m - L1;
                if (rem < 2 * (k - 1)) continue;
                int L2 = (k - 1) + (int)(rnd() % (rem - 2 * (k - 1) + 1));
                int L3 = m - L1 - L2;
                if (L3 < k - 1) continue;
                int do_rev = (int)(rnd() % 2);
                int tw = (int)(rnd() % t);

                n_chg = 0;
                for (int d = 1; d < k; d++) old_orbs[n_chg++] = win_orb[L1 - d];
                for (int d = 1; d < k; d++) old_orbs[n_chg++] = win_orb[L1 + L2 - d];
                for (int d = 1; d < k; d++) old_orbs[n_chg++] = win_orb[m - d];

                int idx_out = 0;
                int seams[3] = { L1, L1 + L3, m };
                int seq[32];
                for (int si = 0; si < 3; si++) {
                    int s_pos = seams[si];
                    for (int d = 1; d < k; d++) {
                        int p = s_pos - d;
                        for (int j = 0; j < k; j++) {
                            int q = p + j;
                            int wrap = q / m;
                            int ix = q - wrap * m;
                            int v;
                            if (ix < L1) v = g_pow[wrap % t][B[ix]];
                            else if (ix < L1 + L3) v = g_pow[wrap % t][B[L1 + L2 + (ix - L1)]];
                            else {
                                int off = ix - (L1 + L3);
                                int src = do_rev ? (L1 + L2 - 1 - off) : (L1 + off);
                                v = g_pow[(tw + wrap) % t][B[src]];
                            }
                            seq[j] = v;
                        }
                        new_orbs[idx_out++] = eval_win_seq(seq);
                    }
                }
                int d = delta_from_lists();
                if (d <= 0 || urand() < exp(-(double)d / T)) {
                    for (int i = 0; i < L1; i++) tmpB[i] = B[i];
                    for (int i = 0; i < L3; i++) tmpB[L1 + i] = B[L1 + L2 + i];
                    for (int i = 0; i < L2; i++) {
                        int src = do_rev ? (L1 + L2 - 1 - i) : (L1 + i);
                        tmpB[L1 + L3 + i] = g_pow[tw][B[src]];
                    }
                    memcpy(B, tmpB, sizeof(int) * m);
                    full_recompute();
                } else {
                    rollback_lists();
                }
            }

            if (unreached < best_u) {
                best_u = unreached;
                if (best_u <= 6 && best_u < last_polish_u) {
                    last_polish_u = best_u;
                    polish_descent();
                    if (unreached < best_u) best_u = unreached;
                }
                if (best_u < global_best) global_best = best_u;
            }
            if (pos_in_cyc == 0 && it > 0) last_polish_u = 1000000;
        }
        /* Final deterministic polish at end of restart */
        polish_descent();
        if (unreached == 0 && invalid == 0 && verify_full()) {
            fprintf(stderr, "FOUND at restart=%d after polish!\n", rest);
            for (int i = 0; i < m; i++) putchar(B[i] < 10 ? '0' + B[i] : 'a' + B[i] - 10);
            putchar('\n');
            return 0;
        }
        if (unreached < best_u) best_u = unreached;
        if (best_u < global_best) global_best = best_u;
        fprintf(stderr, "  restart %d: best_u=%d (global_best=%d)\n", rest, best_u, global_best);
    }
    fprintf(stderr, "not found (global_best=%d)\n", global_best);
    return 1;
}
