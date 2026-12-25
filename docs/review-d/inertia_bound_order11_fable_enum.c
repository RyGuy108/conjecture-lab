/* Review by account D (model claude-fable-5-2) of problems/inertia_bound_order11.
 *
 * Independent enumeration, written for this review; nothing is taken from the problem folder
 * and no nauty is used.
 *
 *   enum OUTDIR   1. generate ALL graphs of order 1..10 up to isomorphism (vertex extension by a
 *                    vertex of largest degree, own canonical form, hash set); the counts must be
 *                    1, 2, 4, 11, 34, 156, 1044, 12346, 274668, 12005168 (OEIS A000088);
 *                 2. for every order n <= 10 test EVERY graph: connected and alpha-critical;
 *                 3. for n = 2..11 take every graph P of order n - 1 and every non-empty
 *                    neighbourhood N of a new vertex v, and test P + v from the definition.
 *                    A connected graph G of order n minus any vertex is some P, so this finds
 *                    every connected alpha-critical graph of order n. No lemma of PROOF.md
 *                    (in particular not Lemma 7.1) is used. For n <= 10 the result is compared
 *                    with step 2.
 *                 Every graph reported is confirmed by a brute-force test from the definition
 *                 (alpha = largest independent subset over all 2^n subsets; an edge is critical
 *                 if deleting it raises alpha). The fast tests are compared with the brute-force
 *                 one on all graphs of order <= 8 (direct) and all (P, N) with |P| <= 6.
 *                 Files: OUTDIR/crit_<n>.txt (graph6 alpha edges), OUTDIR/all_<n>.g6,
 *                 OUTDIR/conn_<n>.g6 for n <= 10.
 *   canon         reads graph6 lines, prints "canonical-code graph6".
 *
 * Build: cc -O2 -o enum inertia_bound_order11_fable_enum.c
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef uint64_t u64;
typedef uint32_t u32;
#define ctz __builtin_ctz
#define popc __builtin_popcount

/* ---------- canonical form: largest adjacency code over the leaves of an invariant tree ---------- */
static u32 ADJ[12];
static u64 BEST;

static int refine(u32 *cells, int nc) {
restart:
    for (int i = 0; i < nc; i++) {
        u32 sp = cells[i];
        for (int j = 0; j < nc; j++) {
            u32 c = cells[j];
            if (!(c & (c - 1))) continue;
            u32 frag[12] = {0};
            int mn = 99, mx = -1;
            for (u32 t = c; t; t &= t - 1) {
                int v = ctz(t), k = popc(ADJ[v] & sp);
                frag[k] |= 1u << v;
                if (k < mn) mn = k;
                if (k > mx) mx = k;
            }
            if (mn == mx) continue;
            int cnt = 0;
            for (int k = mn; k <= mx; k++) if (frag[k]) cnt++;
            memmove(&cells[j + cnt], &cells[j + 1], (size_t)(nc - j - 1) * sizeof(u32));
            int p = j;
            for (int k = mn; k <= mx; k++) if (frag[k]) cells[p++] = frag[k];
            nc += cnt - 1;
            goto restart;
        }
    }
    return nc;
}

static void search(const u32 *in, int nc, int n) {
    u32 cells[12];
    memcpy(cells, in, (size_t)nc * sizeof(u32));
    nc = refine(cells, nc);
    if (nc == n) {
        int vv[12];
        u64 code = 0;
        for (int i = 0; i < n; i++) vv[i] = ctz(cells[i]);
        for (int i = 1; i < n; i++)
            for (int j = 0; j < i; j++)
                if (ADJ[vv[i]] >> vv[j] & 1) code |= 1ULL << (i * (i - 1) / 2 + j);
        if (code > BEST) BEST = code;
        return;
    }
    int t = -1, bs = 99;
    for (int i = 0; i < nc; i++) {
        int s = popc(cells[i]);
        if (s > 1 && s < bs) { bs = s; t = i; }
    }
    u32 c = cells[t], tried = 0;
    for (u32 q = c; q; q &= q - 1) {
        int v = ctz(q), skip = 0;
        /* u, v in one cell with the same neighbours apart from each other: the transposition
           (u v) is an automorphism fixing the partition, so the subtree of v repeats that of u */
        for (u32 tt = tried; tt; tt &= tt - 1) {
            int u = ctz(tt);
            if ((ADJ[u] & ~(1u << v)) == (ADJ[v] & ~(1u << u))) { skip = 1; break; }
        }
        if (skip) continue;
        tried |= 1u << v;
        u32 next[12];
        memcpy(next, cells, (size_t)t * sizeof(u32));
        next[t] = 1u << v;
        next[t + 1] = c & ~(1u << v);
        memcpy(&next[t + 2], &cells[t + 1], (size_t)(nc - t - 1) * sizeof(u32));
        search(next, nc + 1, n);
    }
}

static u64 canon(int n, const u32 *adj) {
    u32 cells[12];
    memcpy(ADJ, adj, (size_t)n * sizeof(u32));
    BEST = 0;
    cells[0] = (1u << n) - 1;
    search(cells, 1, n);
    return BEST;
}

static void decode(int n, u64 code, u32 *adj) {
    memset(adj, 0, (size_t)n * sizeof(u32));
    for (int i = 1; i < n; i++)
        for (int j = 0; j < i; j++)
            if (code >> (i * (i - 1) / 2 + j) & 1) { adj[i] |= 1u << j; adj[j] |= 1u << i; }
}

static void g6(int n, u64 code, char *out) {
    int m = n * (n - 1) / 2, len = (m + 5) / 6;
    out[0] = (char)(63 + n);
    for (int p = 0; p < len; p++) {
        int x = 0;
        for (int b = 0; b < 6; b++) {
            int idx = 6 * p + b;
            x = 2 * x + (idx < m ? (int)(code >> idx & 1) : 0);
        }
        out[1 + p] = (char)(63 + x);
    }
    out[1 + len] = 0;
}

static int read_g6(const char *s, u32 *adj) {
    int n = s[0] - 63, p = 0;
    if (n < 1 || n > 11) return -1;
    memset(adj, 0, (size_t)n * sizeof(u32));
    for (int i = 1; i < n; i++)
        for (int j = 0; j < i; j++, p++)
            if ((s[1 + p / 6] - 63) >> (5 - p % 6) & 1) { adj[i] |= 1u << j; adj[j] |= 1u << i; }
    return n;
}

/* ---------- hash set of codes ---------- */
typedef struct { u64 *tab; u64 cap, cnt; } Set;
static void set_init(Set *s, u64 cap) {
    s->tab = calloc(cap, sizeof(u64));
    if (!s->tab) { fprintf(stderr, "no memory\n"); exit(2); }
    s->cap = cap; s->cnt = 0;
}
static int set_add(Set *s, u64 code) {
    u64 key = code + 1, h = (key * 0x9E3779B97F4A7C15ULL) >> 20 & (s->cap - 1);
    while (s->tab[h]) {
        if (s->tab[h] == key) return 0;
        h = (h + 1) & (s->cap - 1);
    }
    s->tab[h] = key;
    if (++s->cnt * 10 > s->cap * 8) { fprintf(stderr, "hash table too full\n"); exit(2); }
    return 1;
}
static int cmp64(const void *a, const void *b) {
    u64 x = *(const u64 *)a, y = *(const u64 *)b;
    return x < y ? -1 : x > y;
}
static u64 *set_sorted(Set *s) {
    u64 *out = malloc((s->cnt + 1) * sizeof(u64)), k = 0;
    for (u64 i = 0; i < s->cap; i++) if (s->tab[i]) out[k++] = s->tab[i] - 1;
    qsort(out, k, sizeof(u64), cmp64);
    return out;
}

/* ---------- graph properties ---------- */
static int connected(int n, const u32 *adj) {
    u32 seen = 1, fr = 1;
    while (fr) {
        int v = ctz(fr);
        fr &= fr - 1;
        u32 nw = adj[v] & ~seen;
        seen |= nw; fr |= nw;
    }
    return seen == (1u << n) - 1;
}

/* from the definition: all subsets */
static int alpha_bf(int n, const u32 *adj) {
    int best = 0;
    for (u32 m = 0; m < (1u << n); m++) {
        int ok = 1;
        for (u32 t = m; t; t &= t - 1) if (adj[ctz(t)] & m) { ok = 0; break; }
        if (ok && popc(m) > best) best = popc(m);
    }
    return best;
}
static int crit_bf(int n, const u32 *in, int *alpha_out) {
    u32 adj[12];
    memcpy(adj, in, (size_t)n * sizeof(u32));
    int a = alpha_bf(n, adj);
    if (alpha_out) *alpha_out = a;
    for (int i = 1; i < n; i++)
        for (int j = 0; j < i; j++)
            if (adj[i] >> j & 1) {
                adj[i] ^= 1u << j; adj[j] ^= 1u << i;
                int b = alpha_bf(n, adj);
                adj[i] ^= 1u << j; adj[j] ^= 1u << i;
                if (b <= a) return 0;
            }
    return 1;
}

/* AS[mask] = independence number of the subgraph induced on mask */
static unsigned char AS[2048];
static void build_as(int n, const u32 *adj) {
    AS[0] = 0;
    for (u32 m = 1; m < (1u << n); m++) {
        int v = ctz(m);
        u32 rest = m & (m - 1);
        unsigned char a = AS[rest], b = (unsigned char)(1 + AS[rest & ~adj[v]]);
        AS[m] = a > b ? a : b;
    }
}
/* needs build_as(n, adj): an edge xy is critical iff some independent set of G - xy has
   alpha + 1 vertices; such a set holds x and y and otherwise common non-neighbours */
static int crit_fast(int n, const u32 *adj) {
    u32 full = (1u << n) - 1;
    int a = AS[full];
    for (int i = 1; i < n; i++)
        for (u32 t = adj[i] & ((1u << i) - 1); t; t &= t - 1) {
            int j = ctz(t);
            if (2 + AS[full & ~(adj[i] | adj[j])] < a + 1) return 0;
        }
    return 1;
}
/* needs build_as(m, adj) for P of order m: is P + v, N(v) = N, alpha-critical? */
static int ext_fast(int m, const u32 *adj, u32 N) {
    u32 full = (1u << m) - 1, out = full & ~N;
    int a = AS[full], b = 1 + AS[out];
    if (b > a) a = b;
    for (u32 t = N; t; t &= t - 1) {
        int x = ctz(t);
        if (2 + AS[out & ~adj[x]] < a + 1) return 0;
    }
    for (int i = 1; i < m; i++)
        for (u32 t = adj[i] & ((1u << i) - 1); t; t &= t - 1) {
            int j = ctz(t);
            u32 R = full & ~(adj[i] | adj[j]);
            if (2 + AS[R] >= a + 1) continue;
            if (!(N >> i & 1) && !(N >> j & 1) && 3 + AS[R & ~N] >= a + 1) continue;
            return 0;
        }
    return 1;
}

static const u64 A000088[11] = {0, 1, 2, 4, 11, 34, 156, 1044, 12346, 274668, 12005168};
static const u64 A001349[11] = {0, 1, 1, 2, 6, 21, 112, 853, 11117, 261080, 11716571};

static int run_enum(const char *dir) {
    u64 *lev[11], cnt[12];
    char name[1024], line[64];
    long bf_checked = 0, bf_pairs = 0;
    lev[1] = malloc(sizeof(u64)); lev[1][0] = 0; cnt[1] = 1;
    for (int n = 1; n <= 11; n++) {
        Set ext;      /* connected alpha-critical graphs of order n found by extension */
        u64 nconn = 0, ndirect = 0, mtf = 0, byalpha[12] = {0};
        u64 *direct = NULL;
        set_init(&ext, 1u << 16);
        if (n >= 2 && n <= 10) {            /* step 1: all graphs of order n */
            Set all;
            set_init(&all, n == 10 ? 1u << 25 : 1u << 21);
            for (u64 g = 0; g < cnt[n - 1]; g++) {
                u32 adj[12], ch[12];
                int deg[12], D = 0, m = n - 1;
                decode(m, lev[n - 1][g], adj);
                for (int i = 0; i < m; i++) { deg[i] = popc(adj[i]); if (deg[i] > D) D = deg[i]; }
                for (u32 N = 0; N < (1u << m); N++) {
                    int k = popc(N), ok = k >= D;
                    for (u32 t = N; t && ok; t &= t - 1) if (deg[ctz(t)] >= k) ok = 0;
                    if (!ok) continue;      /* the new vertex is to have largest degree */
                    for (int i = 0; i < m; i++) ch[i] = adj[i] | (N >> i & 1) << m;
                    ch[m] = N;
                    set_add(&all, canon(n, ch));
                }
            }
            cnt[n] = all.cnt;
            lev[n] = set_sorted(&all);
            free(all.tab);
            if (cnt[n] != A000088[n]) { printf("FAIL: %llu graphs of order %d\n", (unsigned long long)cnt[n], n); return 1; }
        }
        if (n <= 10) {                      /* step 2: test every graph of order n */
            FILE *fa, *fc;
            direct = malloc(100000 * sizeof(u64));
            snprintf(name, sizeof name, "%s/all_%d.g6", dir, n); fa = fopen(name, "w");
            snprintf(name, sizeof name, "%s/conn_%d.g6", dir, n); fc = fopen(name, "w");
            if (!fa || !fc) { fprintf(stderr, "cannot write to %s\n", dir); return 2; }
            for (u64 g = 0; g < cnt[n]; g++) {
                u32 adj[12];
                decode(n, lev[n][g], adj);
                int conn = connected(n, adj);
                g6(n, lev[n][g], line);
                fprintf(fa, "%s\n", line);
                if (conn) { fprintf(fc, "%s\n", line); nconn++; }
                build_as(n, adj);
                int cr = crit_fast(n, adj);
                if (n <= 8) {
                    int a;
                    if (cr != crit_bf(n, adj, &a) || a != AS[(1u << n) - 1]) { printf("FAIL: fast and brute-force tests differ\n"); return 1; }
                    bf_checked++;
                }
                if (cr && AS[(1u << n) - 1] == 2) mtf++;
                if (cr && conn) direct[ndirect++] = lev[n][g];
            }
            fclose(fa); fclose(fc);
            if (nconn != A001349[n]) { printf("FAIL: %llu connected graphs of order %d\n", (unsigned long long)nconn, n); return 1; }
        }
        if (n >= 2) {                       /* step 3: P + v for every P of order n - 1, every N */
            int m = n - 1;
            for (u64 g = 0; g < cnt[m]; g++) {
                u32 adj[12], ch[12];
                decode(m, lev[m][g], adj);
                build_as(m, adj);
                for (u32 N = 1; N < (1u << m); N++) {
                    int f = ext_fast(m, adj, N);
                    if (!f && m > 6) continue;
                    for (int i = 0; i < m; i++) ch[i] = adj[i] | (N >> i & 1) << m;
                    ch[m] = N;
                    if (m <= 6) {
                        if (f != crit_bf(n, ch, NULL)) { printf("FAIL: extension test differs from brute force\n"); return 1; }
                        bf_pairs++;
                        if (!f) continue;
                    }
                    if (connected(n, ch)) set_add(&ext, canon(n, ch));
                }
            }
        } else {
            set_add(&ext, 0);
        }
        u64 *found = set_sorted(&ext);
        if (n <= 10) {
            if (ext.cnt != ndirect || memcmp(found, direct, ndirect * sizeof(u64))) {
                printf("FAIL: order %d: extension gives %llu, direct test %llu\n", n, (unsigned long long)ext.cnt, (unsigned long long)ndirect);
                return 1;
            }
        }
        snprintf(name, sizeof name, "%s/crit_%d.txt", dir, n);
        FILE *f = fopen(name, "w");
        for (u64 g = 0; g < ext.cnt; g++) {
            u32 adj[12];
            int a, e = 0;
            decode(n, found[g], adj);
            if (!crit_bf(n, adj, &a) || !connected(n, adj)) { printf("FAIL: a reported graph fails the definition\n"); return 1; }
            for (int i = 0; i < n; i++) e += popc(adj[i]);
            byalpha[a]++;
            g6(n, found[g], line);
            fprintf(f, "%s %d %d\n", line, a, e / 2);
        }
        fclose(f);
        printf("order %d: ", n);
        if (n <= 10) printf("%llu graphs, %llu connected; alpha-critical with alpha = 2 (connected or not): %llu; ",
                            (unsigned long long)cnt[n], (unsigned long long)nconn, (unsigned long long)mtf);
        printf("connected alpha-critical: %llu%s; by alpha 1..:", (unsigned long long)ext.cnt,
               n <= 10 ? " (direct test of every graph = extension)" : " (extension of all graphs of order 10 by all 1023 neighbourhoods)");
        for (int a = 1; a <= n; a++) if (byalpha[a]) printf(" %d:%llu", a, (unsigned long long)byalpha[a]);
        printf("\n");
        fflush(stdout);
        free(found); free(ext.tab); free(direct);
    }
    printf("brute-force comparisons: %ld graphs of order <= 8, %ld pairs (P, N) with |P| <= 6\n", bf_checked, bf_pairs);
    printf("DONE\n");
    return 0;
}

int main(int argc, char **argv) {
    if (argc == 3 && !strcmp(argv[1], "enum")) return run_enum(argv[2]);
    if (argc == 2 && !strcmp(argv[1], "canon")) {
        char s[256];
        while (fgets(s, sizeof s, stdin)) {
            u32 adj[12];
            int n = read_g6(s, adj);
            if (n < 0) return 2;
            s[strcspn(s, " \n")] = 0;
            printf("%llu %s\n", (unsigned long long)canon(n, adj), s);
        }
        return 0;
    }
    fprintf(stderr, "usage: enum OUTDIR | canon < graph6\n");
    return 2;
}
