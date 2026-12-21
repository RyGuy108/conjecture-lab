/* euler_orient.c: Fast Tabu Search on the quotient (k-1)-tuple graph Q = D(n,k)/<g>
 * + Hierholzer's algorithm for g-invariant universal cycles of k-subsets of [n] (n <= 31, k <= 5).
 *
 * At each step, picks an imbalanced vertex v (bal[v] != 0) and evaluates EVERY move that
 * reduces |bal[v]|:
 *   - if bal[v] > 0: all (o, j) in adj_out[v], plus re-orienting any currently active in-edge of v;
 *   - if bal[v] < 0: all (o, j) in adj_in[v], plus re-orienting any currently active out-edge of v.
 * Applies the best non-tabu move (with aspiration if imb + d == 0).
 * When imb == 0, checks connectivity (1 component) and gcd(monodromy, t) == 1; if so,
 * runs Hierholzer's algorithm, independently verifies the block B, and prints g' and B.
 *
 * Usage: euler_orient n k seed max_iters tabu_base tabu_rand g0 g1 ... g_{n-1}
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

static int n, k, t, m, norb;
static int g[32], g_pow[64][32];
static long long binom[33][33];
static int *orbit_of;
static uint32_t *orb_rep;

#define HT_BITS 20
#define HT_SIZE (1 << HT_BITS)
#define HT_MASK (HT_SIZE - 1)
static uint64_t ht_key[HT_SIZE];
static int ht_val[HT_SIZE];
static uint64_t *v_rep;
static int V = 0, V_cap = 0;

typedef struct {
    int u, v;
    int delta;
} Edge;

typedef struct {
    int o, j;
} OJ;

static Edge *color_edges;
static int *color_deg;
static int max_deg;

static OJ *adj_out_buf, *adj_in_buf;
static int *adj_out_off, *adj_out_cnt;
static int *adj_in_off, *adj_in_cnt;

static uint64_t rs;
static inline uint64_t rnd(void) {
    rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17;
    return rs;
}
static int igcd(int a, int b) { while (b) { int r = a % b; a = b; b = r; } return a; }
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
static inline uint64_t pack_tuple(const int *a, int len) {
    uint64_t key = 0;
    for (int i = 0; i < len; i++) key = (key << 5) | (uint64_t)a[i];
    return key + 1ULL;
}
static int ht_get_or_add(uint64_t key) {
    uint64_t h = (key * 11400714819323198485ULL) >> (64 - HT_BITS);
    while (ht_key[h] != 0) {
        if (ht_key[h] == key) return ht_val[h];
        h = (h + 1) & HT_MASK;
    }
    if (V == V_cap) {
        V_cap = V_cap ? V_cap * 2 : 4096;
        v_rep = realloc(v_rep, sizeof(uint64_t) * V_cap);
    }
    int id = V++;
    v_rep[id] = key;
    ht_key[h] = key;
    ht_val[h] = id;
    return id;
}
static int canon_tuple(const int *a, int *out_v, int *out_phi) {
    int cur[8];
    uint64_t best = UINT64_MAX;
    int best_r = 0;
    uint64_t start_key = pack_tuple(a, k - 1);
    for (int r = 0; r < t; r++) {
        for (int i = 0; i < k - 1; i++) cur[i] = g_pow[r][a[i]];
        uint64_t key = pack_tuple(cur, k - 1);
        if (r > 0 && key == start_key) return 0;
        if (key < best) { best = key; best_r = r; }
    }
    *out_v = ht_get_or_add(best);
    *out_phi = (t - best_r) % t;
    return 1;
}

static int perm_buf[8];
static void gen_perms(int o, int depth) {
    if (depth == k) {
        int u, v, phi_u, phi_v;
        if (!canon_tuple(perm_buf, &u, &phi_u)) return;
        if (!canon_tuple(perm_buf + 1, &v, &phi_v)) return;
        int d = (phi_v - phi_u + t) % t;
        int idx = color_deg[o]++;
        color_edges[(long long)o * max_deg + idx] = (Edge){ u, v, d };
        return;
    }
    for (int i = depth; i < k; i++) {
        int tmp = perm_buf[depth]; perm_buf[depth] = perm_buf[i]; perm_buf[i] = tmp;
        gen_perms(o, depth + 1);
        tmp = perm_buf[depth]; perm_buf[depth] = perm_buf[i]; perm_buf[i] = tmp;
    }
}

/* Dynamic state + active edge lists per vertex (doubly linked list of colors) */
static int *pick, *bal, *deg_tot, *uf_p;
static int *imb_verts, *imb_pos, n_imb;
static int *out_head, *out_prev, *out_next; /* colors whose active edge starts at u */
static int *in_head, *in_prev, *in_next;    /* colors whose active edge ends at v */
static int imb, total_shift;

static inline void list_add(int *head, int *prev, int *next, int v, int o) {
    int h = head[v];
    prev[o] = -1; next[o] = h;
    if (h >= 0) prev[h] = o;
    head[v] = o;
}
static inline void list_rem(int *head, int *prev, int *next, int v, int o) {
    int p = prev[o], nx = next[o];
    if (p >= 0) next[p] = nx; else head[v] = nx;
    if (nx >= 0) prev[nx] = p;
    prev[o] = next[o] = -1;
}

static inline void sync_imb_vert(int v) {
    int pos = imb_pos[v];
    if (bal[v] != 0) {
        if (pos < 0) { imb_pos[v] = n_imb; imb_verts[n_imb++] = v; }
    } else {
        if (pos >= 0) {
            int last = imb_verts[--n_imb];
            imb_verts[pos] = last; imb_pos[last] = pos; imb_pos[v] = -1;
        }
    }
}

static inline void apply_switch(int o, int nj) {
    int oj = pick[o];
    if (oj == nj) return;
    Edge e0 = color_edges[(long long)o * max_deg + oj];
    Edge e1 = color_edges[(long long)o * max_deg + nj];
    list_rem(out_head, out_prev, out_next, e0.u, o);
    list_rem(in_head, in_prev, in_next, e0.v, o);
    if (e0.u != e0.v) {
        imb -= abs(bal[e0.u]) + abs(bal[e0.v]);
        bal[e0.u]++; bal[e0.v]--;
        imb += abs(bal[e0.u]) + abs(bal[e0.v]);
        sync_imb_vert(e0.u); sync_imb_vert(e0.v);
    }
    deg_tot[e0.u]--; deg_tot[e0.v]--;
    list_add(out_head, out_prev, out_next, e1.u, o);
    list_add(in_head, in_prev, in_next, e1.v, o);
    if (e1.u != e1.v) {
        imb -= abs(bal[e1.u]) + abs(bal[e1.v]);
        bal[e1.u]--; bal[e1.v]++;
        imb += abs(bal[e1.u]) + abs(bal[e1.v]);
        sync_imb_vert(e1.u); sync_imb_vert(e1.v);
    }
    deg_tot[e1.u]++; deg_tot[e1.v]++;
    total_shift = (total_shift - e0.delta + e1.delta + t) % t;
    pick[o] = nj;
}

static inline int delta_switch(int o, int nj) {
    int oj = pick[o];
    if (oj == nj) return 0;
    Edge e0 = color_edges[(long long)o * max_deg + oj];
    Edge e1 = color_edges[(long long)o * max_deg + nj];
    int d = 0;
    if (e0.u != e0.v) {
        d += abs(bal[e0.u] + 1) - abs(bal[e0.u]) + abs(bal[e0.v] - 1) - abs(bal[e0.v]);
        bal[e0.u]++; bal[e0.v]--;
    }
    if (e1.u != e1.v) {
        d += abs(bal[e1.u] - 1) - abs(bal[e1.u]) + abs(bal[e1.v] + 1) - abs(bal[e1.v]);
    }
    if (e0.u != e0.v) { bal[e0.u]--; bal[e0.v]++; }
    return d;
}

static int uf_find(int x) {
    while (uf_p[x] != x) { uf_p[x] = uf_p[uf_p[x]]; x = uf_p[x]; }
    return x;
}

static int count_components(int *out_small_comp_color) {
    for (int i = 0; i < V; i++) uf_p[i] = i;
    for (int o = 0; o < norb; o++) {
        Edge e = color_edges[(long long)o * max_deg + pick[o]];
        int ru = uf_find(e.u), rv = uf_find(e.v);
        if (ru != rv) uf_p[ru] = rv;
    }
    int comps = 0, first_root = -1;
    for (int i = 0; i < V; i++) {
        if (deg_tot[i] > 0 && uf_find(i) == i) {
            comps++;
            if (first_root < 0) first_root = i;
        }
    }
    if (out_small_comp_color && comps > 1) {
        *out_small_comp_color = -1;
        for (int o = 0; o < norb; o++) {
            Edge e = color_edges[(long long)o * max_deg + pick[o]];
            if (uf_find(e.u) != first_root) { *out_small_comp_color = o; break; }
        }
    }
    return comps;
}

static int build_and_verify_tour(int R) {
    int *head = malloc(sizeof(int) * V);
    int *next = malloc(sizeof(int) * norb);
    int *to_v = malloc(sizeof(int) * norb);
    int *ed_d = malloc(sizeof(int) * norb);
    for (int i = 0; i < V; i++) head[i] = -1;
    int start_v = -1;
    for (int o = 0; o < norb; o++) {
        Edge e = color_edges[(long long)o * max_deg + pick[o]];
        to_v[o] = e.v; ed_d[o] = e.delta; next[o] = head[e.u]; head[e.u] = o;
        if (start_v < 0) start_v = e.u;
    }
    int *st_v = malloc(sizeof(int) * (norb + 2));
    int *st_e = malloc(sizeof(int) * (norb + 2));
    int *tour_v = malloc(sizeof(int) * (norb + 2));
    int *tour_d = malloc(sizeof(int) * (norb + 2));
    int sp = 0, tp = 0;
    st_v[sp] = start_v; st_e[sp] = -1; sp++;
    while (sp > 0) {
        int u = st_v[sp - 1], e = head[u];
        if (e >= 0) { head[u] = next[e]; st_v[sp] = to_v[e]; st_e[sp] = e; sp++; }
        else { sp--; if (sp > 0) { tour_v[tp] = st_v[sp - 1]; tour_d[tp] = ed_d[st_e[sp]]; tp++; } }
    }
    if (tp != norb) { fprintf(stderr, "Hierholzer length %d != %d\n", tp, norb); return 0; }
    int *B = malloc(sizeof(int) * norb);
    int P = 0;
    for (int i = 0; i < norb; i++) {
        int v = tour_v[norb - 1 - i], d = tour_d[norb - 1 - i];
        uint64_t key = v_rep[v] - 1ULL;
        int first_sym = (int)((key >> (5 * (k - 2))) & 31ULL);
        B[i] = g_pow[P][first_sym];
        P = (P + d) % t;
    }
    int gp[32];
    for (int i = 0; i < n; i++) gp[i] = g_pow[R][i];
    unsigned char *seen = calloc(norb, 1);
    int ok = 1;
    for (int p = 0; p < norb; p++) {
        uint32_t mk = 0;
        for (int j = 0; j < k; j++) {
            int q = p + j;
            int sym = (q < norb) ? B[q] : gp[B[q - norb]];
            uint32_t bit = 1u << sym;
            if (mk & bit) { ok = 0; break; }
            mk |= bit;
        }
        if (!ok) break;
        int o = orbit_of[rank_of(mk)];
        if (seen[o]) { ok = 0; break; }
        seen[o] = 1;
    }
    if (!ok) { fprintf(stderr, "ERROR: verify failed!\n"); return 0; }
    for (int i = 0; i < n; i++) printf("%s%d", i ? " " : "", gp[i]);
    putchar('\n');
    for (int i = 0; i < norb; i++) putchar(B[i] < 10 ? '0' + B[i] : 'a' + B[i] - 10);
    putchar('\n');
    free(head); free(next); free(to_v); free(ed_d);
    free(st_v); free(st_e); free(tour_v); free(tour_d); free(B); free(seen);
    return 1;
}

int main(int argc, char **argv) {
    if (argc < 8) {
        fprintf(stderr, "usage: euler_orient n k seed max_iters tabu_base tabu_rand g0..g_{n-1}\n");
        return 2;
    }
    n = atoi(argv[1]); k = atoi(argv[2]);
    uint64_t seed = strtoull(argv[3], 0, 10);
    long long max_iters = atoll(argv[4]);
    int tabu_base = atoi(argv[5]), tabu_rand = atoi(argv[6]);
    if (argc != 7 + n) { fprintf(stderr, "need %d entries of g\n", n); return 2; }
    for (int i = 0; i < n; i++) g[i] = atoi(argv[7 + i]);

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
    orb_rep = malloc(sizeof(uint32_t) * (total / t + 1));
    for (uint32_t x = (1u << k) - 1; x < (1u << n) || (n == 31 && x); ) {
        long long r = rank_of(x);
        if (orbit_of[r] < 0) {
            uint32_t y = x; int sz = 0;
            do { orbit_of[rank_of(y)] = norb; y = gmask(y); sz++; } while (y != x);
            if (sz != t) { fprintf(stderr, "g not free (sz=%d t=%d)\n", sz, t); return 2; }
            orb_rep[norb++] = x;
        }
        uint32_t c = x & -x, rr = x + c;
        if (rr == 0 || rr >= (1u << n)) break;
        x = (((rr ^ x) >> 2) / c) | rr;
    }
    m = norb;
    max_deg = 1;
    for (int i = 2; i <= k; i++) max_deg *= i;
    color_edges = malloc(sizeof(Edge) * (long long)norb * max_deg);
    color_deg = calloc(norb, sizeof(int));

    for (int o = 0; o < norb; o++) {
        uint32_t x = orb_rep[o];
        int p = 0;
        for (int i = 0; i < n; i++) if ((x >> i) & 1u) perm_buf[p++] = i;
        gen_perms(o, 0);
        if (color_deg[o] == 0) { fprintf(stderr, "color %d has 0 free edges!\n", o); return 2; }
    }

    adj_out_cnt = calloc(V, sizeof(int));
    adj_in_cnt = calloc(V, sizeof(int));
    long long tot_e = 0;
    for (int o = 0; o < norb; o++) {
        for (int j = 0; j < color_deg[o]; j++) {
            Edge e = color_edges[(long long)o * max_deg + j];
            if (e.u != e.v) { adj_out_cnt[e.u]++; adj_in_cnt[e.v]++; tot_e++; }
        }
    }
    adj_out_off = malloc(sizeof(int) * (V + 1));
    adj_in_off = malloc(sizeof(int) * (V + 1));
    adj_out_off[0] = adj_in_off[0] = 0;
    for (int i = 0; i < V; i++) {
        adj_out_off[i + 1] = adj_out_off[i] + adj_out_cnt[i];
        adj_in_off[i + 1] = adj_in_off[i] + adj_in_cnt[i];
    }
    adj_out_buf = malloc(sizeof(OJ) * (tot_e + 1));
    adj_in_buf = malloc(sizeof(OJ) * (tot_e + 1));
    memset(adj_out_cnt, 0, sizeof(int) * V);
    memset(adj_in_cnt, 0, sizeof(int) * V);
    for (int o = 0; o < norb; o++) {
        for (int j = 0; j < color_deg[o]; j++) {
            Edge e = color_edges[(long long)o * max_deg + j];
            if (e.u != e.v) {
                adj_out_buf[adj_out_off[e.u] + adj_out_cnt[e.u]++] = (OJ){ o, j };
                adj_in_buf[adj_in_off[e.v] + adj_in_cnt[e.v]++] = (OJ){ o, j };
            }
        }
    }
    fprintf(stderr, "euler_orient(tabu) n=%d k=%d t=%d m=%d V=%d tabu=%d+%d\n",
            n, k, t, m, V, tabu_base, tabu_rand);

    pick = malloc(sizeof(int) * norb);
    bal = calloc(V, sizeof(int));
    deg_tot = calloc(V, sizeof(int));
    uf_p = malloc(sizeof(int) * V);
    imb_verts = malloc(sizeof(int) * V);
    imb_pos = malloc(sizeof(int) * V);
    out_head = malloc(sizeof(int) * V);
    in_head = malloc(sizeof(int) * V);
    out_prev = malloc(sizeof(int) * norb);
    out_next = malloc(sizeof(int) * norb);
    in_prev = malloc(sizeof(int) * norb);
    in_next = malloc(sizeof(int) * norb);
    for (int i = 0; i < V; i++) { imb_pos[i] = -1; out_head[i] = in_head[i] = -1; }
    n_imb = 0;

    rs = seed * 2654435761ULL + 88172645463325252ULL;
    imb = 0; total_shift = 0;
    for (int o = 0; o < norb; o++) {
        pick[o] = (int)(rnd() % color_deg[o]);
        Edge e = color_edges[(long long)o * max_deg + pick[o]];
        bal[e.u]--; bal[e.v]++;
        deg_tot[e.u]++; deg_tot[e.v]++;
        list_add(out_head, out_prev, out_next, e.u, o);
        list_add(in_head, in_prev, in_next, e.v, o);
        total_shift = (total_shift + e.delta) % t;
    }
    for (int i = 0; i < V; i++) { imb += abs(bal[i]); sync_imb_vert(i); }

    int best_imb = imb, euler_hits = 0;
    long long *tabu = calloc(norb, sizeof(long long));

    for (long long it = 0; it < max_iters; it++) {
        if (imb == 0) {
            euler_hits++;
            int small_c = -1;
            int comps = count_components(&small_c);
            if (comps == 1 && igcd(total_shift, t) == 1) {
                fprintf(stderr, "SOLVED at it=%lld (euler_hits=%d, R=%d)!\n", it, euler_hits, total_shift);
                if (build_and_verify_tour(total_shift)) return 0;
                return 1;
            }
            if (comps > 1 && small_c >= 0) {
                /* Find a bridge edge from small_c's component to another component and lock it! */
                int root_s = uf_find(color_edges[(long long)small_c * max_deg + pick[small_c]].u);
                int bridge_o = -1, bridge_j = -1;
                for (int tries = 0; tries < 200 && bridge_o < 0; tries++) {
                    int o = (tries == 0) ? small_c : (int)(rnd() % norb);
                    Edge e0 = color_edges[(long long)o * max_deg + pick[o]];
                    if (uf_find(e0.u) != root_s) continue;
                    for (int j = 0; j < color_deg[o]; j++) {
                        Edge e1 = color_edges[(long long)o * max_deg + j];
                        int ru = uf_find(e1.u), rv = uf_find(e1.v);
                        if ((ru == root_s && rv != root_s) || (rv == root_s && ru != root_s)) {
                            bridge_o = o; bridge_j = j; break;
                        }
                    }
                }
                if (bridge_o >= 0) {
                    apply_switch(bridge_o, bridge_j);
                    tabu[bridge_o] = it + 80;
                    continue;
                }
            }
            /* Fallback kick: 2 colors */
            for (int kk = 0; kk < 2; kk++) {
                int o = (kk == 0 && small_c >= 0) ? small_c : (int)(rnd() % norb);
                int nj = (int)(rnd() % color_deg[o]);
                apply_switch(o, nj);
                tabu[o] = it + tabu_base + 5;
            }
            continue;
        }

        if (it > 0 && (it % 500000) == 0) {
            fprintf(stderr, "  it=%lld imb=%d best_imb=%d euler_hits=%d n_imb=%d\n",
                    it, imb, best_imb, euler_hits, n_imb);
            fflush(stderr);
        }

        /* Scan imbalanced vertices in random cyclic order; early-exit on any d <= -2 move! */
        int scan_n = (n_imb <= 40) ? n_imb : 8;
        int start_i = (int)(rnd() % n_imb);
        int best_d = 1000000;
        int ties_o[256], ties_j[256], nties = 0;

        for (int si = 0; si < scan_n; si++) {
            int v = imb_verts[(start_i + si) % n_imb];
            if (bal[v] > 0) {
                int off = adj_out_off[v], cnt_v = adj_out_cnt[v];
                for (int i = 0; i < cnt_v; i++) {
                    OJ oj = adj_out_buf[off + i];
                    if (pick[oj.o] == oj.j) continue;
                    int d = delta_switch(oj.o, oj.j);
                    if (tabu[oj.o] > it && imb + d > 0) continue;
                    if (d < best_d) { best_d = d; nties = 0; ties_o[nties] = oj.o; ties_j[nties] = oj.j; nties++; }
                    else if (d == best_d && nties < 256) { ties_o[nties] = oj.o; ties_j[nties] = oj.j; nties++; }
                }
                for (int o = in_head[v]; o >= 0; o = in_next[o]) {
                    int deg_o = color_deg[o];
                    for (int j = 0; j < deg_o; j++) {
                        if (j == pick[o]) continue;
                        int d = delta_switch(o, j);
                        if (tabu[o] > it && imb + d > 0) continue;
                        if (d < best_d) { best_d = d; nties = 0; ties_o[nties] = o; ties_j[nties] = j; nties++; }
                        else if (d == best_d && nties < 256) { ties_o[nties] = o; ties_j[nties] = j; nties++; }
                    }
                }
            } else {
                int off = adj_in_off[v], cnt_v = adj_in_cnt[v];
                for (int i = 0; i < cnt_v; i++) {
                    OJ oj = adj_in_buf[off + i];
                    if (pick[oj.o] == oj.j) continue;
                    int d = delta_switch(oj.o, oj.j);
                    if (tabu[oj.o] > it && imb + d > 0) continue;
                    if (d < best_d) { best_d = d; nties = 0; ties_o[nties] = oj.o; ties_j[nties] = oj.j; nties++; }
                    else if (d == best_d && nties < 256) { ties_o[nties] = oj.o; ties_j[nties] = oj.j; nties++; }
                }
                for (int o = out_head[v]; o >= 0; o = out_next[o]) {
                    int deg_o = color_deg[o];
                    for (int j = 0; j < deg_o; j++) {
                        if (j == pick[o]) continue;
                        int d = delta_switch(o, j);
                        if (tabu[o] > it && imb + d > 0) continue;
                        if (d < best_d) { best_d = d; nties = 0; ties_o[nties] = o; ties_j[nties] = j; nties++; }
                        else if (d == best_d && nties < 256) { ties_o[nties] = o; ties_j[nties] = j; nties++; }
                    }
                }
            }
            if (best_d <= -2 && imb > 4) break;
        }

        if (nties > 0) {
            int idx = (int)(rnd() % nties);
            int co = ties_o[idx], cj = ties_j[idx];
            apply_switch(co, cj);
            tabu[co] = it + tabu_base + (tabu_rand > 0 ? (long long)(rnd() % tabu_rand) : 0);
        } else {
            int o = (int)(rnd() % norb);
            int nj = (int)(rnd() % color_deg[o]);
            apply_switch(o, nj);
        }
        if (imb < best_imb) best_imb = imb;
    }
    fprintf(stderr, "not found (best_imb=%d, euler_hits=%d)\n", best_imb, euler_hits);
    return 1;
}
