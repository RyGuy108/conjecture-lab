/* Separate check of t_3(4) >= 91 (account D, claude-fable-5-2, 2026-12-24).

   Written from STATEMENT.md and the facts below, after reading problems/choice_threshold_k7n/verify_exact.py,
   but with other methods: no isomorphism invariants and no counting formula. Nothing from problems/ is loaded.

       cc -O2 -o k7n_fable docs/review-d/choice_threshold_k7n_fable_exact.c
       ./k7n_fable count M L            labelled admissible families, by plain depth-first search
       ./k7n_fable gen M L BOUND        classes up to permuting the lists, one line each
       ./k7n_fable canon M L < rows     the same line for each row of hex masks read from stdin

   Setting. M lists of L colours on the small side of K_{M,n}; a family is given, up to names of colours,
   by the multiset of masks S (|S| >= 2) of the colours that lie in two or more lists; every list is
   filled up to L colours with colours of its own. A family is admissible if no L - 1 colours meet
   every list. (If L - 1 colours do, colour the small side with them: no L-list on the large side is
   used up, so the graph is coloured whatever the large side is.) For an admissible family the large
   side blocks every colouring exactly when every inclusion-minimal hitting set T of the lists
   contains a large-side list, so the least n is the least number cov of L-sets such that every
   minimal hitting set contains one.

   Bound A: cov >= sum over minimal hitting sets T of L^(L-|T|).
   Bound B: cov >= F + sum over the minimal hitting sets T with |T| > L of 1 / max deg(C), the maximum
   over the L-subsets C of T, where F is the number of minimal hitting sets of size L and deg(C) the
   number of minimal hitting sets of size > L that contain C.
   Both were checked by hand (RESULT.md, review of 2026-12-24); this program only evaluates them.

   count: every multiset of masks with at most L colours in each list, visited once as a
   non-decreasing sequence; a child is kept if it is admissible. Removing a shared colour keeps a
   family admissible, so nothing admissible is cut off. Admissibility of a child is decided from
   the unions of at most L - 2 masks of the parent.
   gen: the same search, but a sequence is kept only if it is the least, as a sorted sequence, of its
   5040 (M!) images under renaming the lists; the test tries every renaming and uses no invariant.
   A prefix of a least sequence is least, so every class is reached. Admissibility is tested here
   straight from the definition, over all sets of L - 1 masks. The number of renamings that fix
   the sequence is its automorphism count.
   Output of gen and canon, per class:
       hex  aut  A*L^(M-L)  [F  number of T with |T| > L  d:count ...]
   where the part in brackets is printed only if bound A is at most BOUND, and d:count says that
   count of the larger hitting sets have max deg = d. Integers only. */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef unsigned __int128 u128;
typedef unsigned long long u64;

static int M, L, FULL, BOUND;
static int masks[128], nmasks;          /* masks of size >= 2, increasing */
static u128 HAS[7];                     /* bit r of HAS[j] is set iff mask r contains list j */
static u64 pw[9];

static int popc(unsigned x) { return __builtin_popcount(x); }

/* ---------- count: labelled families ---------- */

static u64 hist[16][16][16];
static u64 total;

static void count_rec(int last, int *seq, int len, int *deg) {
    total++;
    int n[5] = {0, 0, 0, 0, 0};
    for (int i = 0; i < len; i++) { int s = popc(seq[i]); n[s > 4 ? 4 : s]++; }
    hist[n[2]][n[3]][n[4]]++;
    /* masks present: the shared ones and a one-list colour for every list that is not full */
    int present[40], np = 0;
    for (int i = 0; i < len; i++) present[np++] = seq[i];
    for (int v = 0; v < M; v++) if (deg[v] < L) present[np++] = 1 << v;
    u128 unions = (u128)1;              /* union of no mask */
    if (L >= 3) for (int i = 0; i < np; i++) unions |= (u128)1 << present[i];
    if (L >= 4) for (int i = 0; i < np; i++) for (int j = i + 1; j < np; j++) unions |= (u128)1 << (present[i] | present[j]);
    if (L >= 5) { fprintf(stderr, "L <= 4 only\n"); exit(2); }
    for (int j = 0; j < M; j++) unions |= (unions & HAS[j]) >> (1 << j);   /* all subsets of the unions */
    for (int k = last; k < nmasks; k++) {
        int s = masks[k], ok = 1;
        for (int v = 0; v < M; v++) if ((s >> v & 1) && deg[v] >= L) ok = 0;
        if (!ok) continue;
        if (unions >> (FULL & ~s) & 1) continue;   /* s and at most L - 2 others meet every list */
        for (int v = 0; v < M; v++) deg[v] += s >> v & 1;
        seq[len] = s;
        count_rec(k, seq, len + 1, deg);
        for (int v = 0; v < M; v++) deg[v] -= s >> v & 1;
    }
}

/* ---------- renamings of the lists ---------- */

static unsigned char (*perm_table)[128];
static int nperms;

static void build_perms(void) {
    int p[7], n = 1;
    for (int i = 2; i <= M; i++) n *= i;
    perm_table = malloc((size_t)n * 128);
    for (int i = 0; i < M; i++) p[i] = i;
    nperms = 0;
    for (;;) {
        for (int r = 0; r < 128; r++) {
            int image = 0;
            for (int v = 0; v < M; v++) if (r >> v & 1) image |= 1 << p[v];
            perm_table[nperms][r] = (unsigned char)image;
        }
        nperms++;
        int i = M - 2;                  /* next permutation in lexicographic order */
        while (i >= 0 && p[i] > p[i + 1]) i--;
        if (i < 0) break;
        int j = M - 1;
        while (p[j] < p[i]) j--;
        int t = p[i]; p[i] = p[j]; p[j] = t;
        for (int a = i + 1, b = M - 1; a < b; a++, b--) { t = p[a]; p[a] = p[b]; p[b] = t; }
    }
    if (nperms != n) { fprintf(stderr, "permutation count\n"); exit(2); }
}

/* compares the sorted image of seq under renaming q with the sorted sequence ref: -1, 0, 1 */
static int compare_image(const int *seq, int len, int q, const int *ref) {
    int image[32];
    for (int i = 0; i < len; i++) {
        int x = perm_table[q][seq[i]], j = i;
        while (j > 0 && image[j - 1] > x) { image[j] = image[j - 1]; j--; }
        image[j] = x;
    }
    for (int i = 0; i < len; i++) if (image[i] != ref[i]) return image[i] < ref[i] ? -1 : 1;
    return 0;
}

/* ---------- one class: admissibility by the definition, hitting sets, bounds ---------- */

static int admissible_by_definition(const int *seq, int len) {
    int deg[7] = {0}, present[40], np = 0;
    for (int i = 0; i < len; i++) { present[np++] = seq[i]; for (int v = 0; v < M; v++) deg[v] += seq[i] >> v & 1; }
    for (int v = 0; v < M; v++) { if (deg[v] > L) return 0; if (deg[v] < L) present[np++] = 1 << v; }
    for (int a = 0; a < np; a++) {
        if (L >= 2 && present[a] == FULL) return 0;
        for (int b = a; b < np; b++) {
            if (L >= 3 && (present[a] | present[b]) == FULL) return 0;
            for (int c = b; c < np; c++) if (L >= 4 && (present[a] | present[b] | present[c]) == FULL) return 0;
        }
    }
    return 1;
}

static unsigned lists[7], leaves[1 << 14], colour_of[7][4];
static int nleaves;

static void hit(int i, unsigned have) {
    while (i < M && (have & lists[i])) i++;
    if (i == M) { leaves[nleaves++] = have; return; }
    for (int c = 0; c < L; c++) hit(i + 1, have | 1u << colour_of[i][c]);
}

static int cmp_unsigned(const void *a, const void *b) {
    unsigned x = *(const unsigned *)a, y = *(const unsigned *)b;
    return x < y ? -1 : x > y;
}

static unsigned subsets[600000];

static void report(const int *seq, int len, int aut) {
    int fill[7] = {0}, colour = 0;
    memset(lists, 0, sizeof lists);
    for (int i = 0; i < len; i++, colour++)
        for (int v = 0; v < M; v++) if (seq[i] >> v & 1) { lists[v] |= 1u << colour; colour_of[v][fill[v]++] = colour; }
    for (int v = 0; v < M; v++) while (fill[v] < L) { lists[v] |= 1u << colour; colour_of[v][fill[v]++] = colour++; }
    if (colour > 32) { fprintf(stderr, "too many colours\n"); exit(2); }
    nleaves = 0;
    hit(0, 0);
    qsort(leaves, nleaves, sizeof *leaves, cmp_unsigned);
    int n = 0;
    for (int i = 0; i < nleaves; i++) {
        unsigned t = leaves[i];
        if (i && t == leaves[i - 1]) continue;
        int minimal = 1;                /* every colour of t is the only one of t in some list */
        for (unsigned rest = t; rest && minimal; rest &= rest - 1) {
            unsigned c = rest & -rest;
            int alone = 0;
            for (int v = 0; v < M; v++) if ((t & lists[v]) == c) alone = 1;
            minimal = alone;
        }
        if (minimal) leaves[n++] = t;
    }
    u64 a = 0;
    int forced = 0;
    for (int i = 0; i < n; i++) {
        int size = popc(leaves[i]);
        if (size < L || size > M) { fprintf(stderr, "a minimal hitting set of size %d\n", size); exit(2); }
        a += pw[M - size];
        forced += size == L;
    }
    for (int i = 0; i < len; i++) printf("%02x", seq[i]);
    printf("%s %d %llu", len ? "" : "-", aut, a);
    if (a <= (u64)BOUND * pw[M - L]) {
        int ns = 0;
        for (int i = 0; i < n; i++) {
            unsigned t = leaves[i];
            if (popc(t) == L) continue;
            for (unsigned sub = t; sub; sub = (sub - 1) & t) if (popc(sub) == L) subsets[ns++] = sub;
        }
        qsort(subsets, ns, sizeof *subsets, cmp_unsigned);
        int by_degree[(1 << 14) + 1];
        memset(by_degree, 0, sizeof by_degree);
        int top = 0;
        for (int i = 0; i < n; i++) {
            unsigned t = leaves[i];
            if (popc(t) == L) continue;
            int most = 0;
            for (unsigned sub = t; sub; sub = (sub - 1) & t) {
                if (popc(sub) != L) continue;
                unsigned *first = bsearch(&sub, subsets, ns, sizeof *subsets, cmp_unsigned);
                while (first > subsets && first[-1] == sub) first--;
                int d = 0;
                while (first + d < subsets + ns && first[d] == sub) d++;
                if (d > most) most = d;
            }
            by_degree[most]++;
            if (most > top) top = most;
        }
        printf(" %d %d", forced, n - forced);
        for (int d = 1; d <= top; d++) if (by_degree[d]) printf(" %d:%d", d, by_degree[d]);
    }
    printf("\n");
}

/* ---------- gen: classes ---------- */

static u64 classes, labelled;

static void gen_rec(int last, int *seq, int len, int *deg) {
    int aut = 0;
    for (int q = 0; q < nperms; q++) {
        int c = compare_image(seq, len, q, seq);
        if (c < 0) return;              /* another labelling is smaller: not the representative */
        aut += c == 0;
    }
    classes++;
    labelled += (u64)nperms / aut;
    report(seq, len, aut);
    for (int k = last; k < nmasks; k++) {
        int s = masks[k], ok = 1;
        for (int v = 0; v < M; v++) if ((s >> v & 1) && deg[v] >= L) ok = 0;
        if (!ok) continue;
        seq[len] = s;
        if (!admissible_by_definition(seq, len + 1)) continue;
        for (int v = 0; v < M; v++) deg[v] += s >> v & 1;
        gen_rec(k, seq, len + 1, deg);
        for (int v = 0; v < M; v++) deg[v] -= s >> v & 1;
    }
}

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: count M L | gen M L BOUND | canon M L BOUND\n"); return 2; }
    M = atoi(argv[2]); L = atoi(argv[3]); BOUND = argc > 4 ? atoi(argv[4]) : 0;
    if (M < 2 || M > 7 || L < 2 || L > 4) { fprintf(stderr, "2 <= M <= 7 and 2 <= L <= 4 only\n"); return 2; }
    FULL = (1 << M) - 1;
    pw[0] = 1;
    for (int i = 1; i < 9; i++) pw[i] = pw[i - 1] * L;
    for (int r = 0; r <= FULL; r++) if (popc(r) >= 2) masks[nmasks++] = r;
    for (int j = 0; j < 7; j++) for (int r = 0; r < 128; r++) if (r >> j & 1) HAS[j] |= (u128)1 << r;
    int seq[40], deg[7] = {0};
    if (!strcmp(argv[1], "count")) {
        count_rec(0, seq, 0, deg);
        printf("labelled %llu\n", total);
        for (int a = 0; a < 16; a++) for (int b = 0; b < 16; b++) for (int c = 0; c < 16; c++)
            if (hist[a][b][c]) printf("hist %d %d %d %llu\n", a, b, c, hist[a][b][c]);
        return 0;
    }
    build_perms();
    if (!strcmp(argv[1], "gen")) {
        gen_rec(0, seq, 0, deg);
        fprintf(stderr, "classes %llu labelled %llu\n", classes, labelled);
        return 0;
    }
    if (!strcmp(argv[1], "canon")) {
        char line[256];
        while (fgets(line, sizeof line, stdin)) {
            int len = 0, best[40];
            for (char *p = line; p[0] && p[1] && p[0] != '\n' && p[0] != '-'; p += 2) {
                unsigned x;
                if (sscanf(p, "%2x", &x) != 1 || (int)x > FULL || popc(x) < 2) { fprintf(stderr, "bad row %s", line); return 1; }
                seq[len++] = (int)x;
            }
            if (!admissible_by_definition(seq, len)) { fprintf(stderr, "not admissible: %s", line); return 1; }
            for (int i = 0; i < len; i++) {    /* sort, then look for the least image */
                int x = seq[i], j = i;
                while (j > 0 && best[j - 1] > x) { best[j] = best[j - 1]; j--; }
                best[j] = x;
            }
            for (int q = 0; q < nperms; q++)
                if (compare_image(seq, len, q, best) < 0) {
                    int image[40];
                    for (int i = 0; i < len; i++) {
                        int x = perm_table[q][seq[i]], j = i;
                        while (j > 0 && image[j - 1] > x) { image[j] = image[j - 1]; j--; }
                        image[j] = x;
                    }
                    memcpy(best, image, sizeof(int) * len);
                }
            int aut = 0;
            for (int q = 0; q < nperms; q++) aut += compare_image(best, len, q, best) == 0;
            report(best, len, aut);
        }
        return 0;
    }
    fprintf(stderr, "unknown mode\n");
    return 2;
}
