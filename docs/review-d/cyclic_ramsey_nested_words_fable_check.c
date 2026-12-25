/* Separate check of problems/cyclic_ramsey_nested_words (account D, claude-fable-5-2, 2026-12-24).
 *
 * Written from STATEMENT.md and the statements of PROOF.md; it shares no code with problems/. Integers only.
 *
 *   cc -O2 -o nested docs/review-d/cyclic_ramsey_nested_words_fable_check.c
 *   ./nested family J R     the word of Section 3 (J = 1 is Theorem 1): M(w), and the largest red nested systems
 *                           that use only the levels q <= D (Lemma 2 and the Claim), only q >= p - D (Lemma 3),
 *                           and only one level q for each D < q < p - D
 *   ./nested word           reads "n" and then n letters (integers) from stdin, prints M(w) and the number of letters
 *   ./nested blow SEED RUNS Lemma 4 on random colourings of K_n, 3 <= n <= 9, blown up by t = 1..4
 *
 * Definition used. Points 0..n-1 on a circle. A red nested system of size m is x_1 < ... < x_m < y_m < ... < y_1
 * < x_1 + n with every chord x_i y_i red. Cutting the circle just before x_1 turns it into pairs (i, j), i < j, of
 * positions 0..n-1 of the cut word that are nested in one another. So for each of the n cuts a table over
 * intervals gives the largest system inside the interval: best(i, j) = max(best(i+1, j), best(i, j-1),
 * best(i+1, j-1) + 1 if the pair (i, j) is red and allowed). M is the largest value over all cuts.
 * For a word of a family, position x of the cut word lies in a run with index s (runs counted along the line,
 * so the run that the cut splits has two indices, s and s + N); the level of a red pair is (s_j - s_i) / r.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int n;
static int *letter;      /* letter of each point (words) */
static int *runof;       /* run index of each point within one period (families), else NULL */
static int nruns, rr;    /* runs in one period, number of letters r */
static unsigned char *red; /* general colouring, n*n, or NULL for a word */

static int is_red(int a, int b) { return red ? red[a * n + b] : letter[a] == letter[b]; }

/* largest red nested system that uses only levels in the mask (bit q), over all cuts; mask < 0 means no test */
static int largest(unsigned long long mask, int any) {
    int *p2 = calloc(n + 1, sizeof(int)), *p1 = calloc(n + 1, sizeof(int)), *cur = calloc(n + 1, sizeof(int));
    int *pt = malloc(n * sizeof(int)), *ri = malloc(n * sizeof(int));
    int best = 0;
    for (int cut = 0; cut < n; cut++) {
        for (int i = 0; i < n; i++) {
            pt[i] = (cut + i) % n;
            if (runof) ri[i] = runof[pt[i]] + ((cut + i >= n) ? nruns : 0);
        }
        if (runof && cut > 0 && runof[cut] == runof[cut - 1])   /* the cut splits a run: its second part comes last */
            for (int i = 0; i < n; i++) if (cut + i >= n && runof[pt[i]] == runof[cut]) ri[i] = runof[cut] + nruns;
        memset(p2, 0, (n + 1) * sizeof(int));
        memset(p1, 0, (n + 1) * sizeof(int));
        for (int len = 2; len <= n; len++) {
            for (int i = 0; i + len <= n; i++) {
                int j = i + len - 1, v = p1[i] > p1[i + 1] ? p1[i] : p1[i + 1];
                if (is_red(pt[i], pt[j])) {
                    int ok = any;
                    if (!any) {
                        int d = ri[j] - ri[i];
                        if (d % rr) { fprintf(stderr, "level is not an integer\n"); exit(3); }
                        ok = (mask >> (d / rr)) & 1ULL;
                    }
                    if (ok && p2[i + 1] + 1 > v) v = p2[i + 1] + 1;
                }
                cur[i] = v;
            }
            int *t = p2; p2 = p1; p1 = cur; cur = t;
        }
        if (p1[0] > best) best = p1[0];
    }
    free(p2); free(p1); free(cur); free(pt); free(ri);
    return best;
}

static int family(int j, int r) {
    int p = j * r + 1, N = r * p, D = 2 * j, L = j == 1 ? 6 : j == 2 ? 11 : 16;
    int *c = malloc(p * sizeof(int));
    for (int a = 0; a < p; a++) c[a] = 1;
    if (j == 1) { c[0] = 7; c[1] = 2; c[r] = 4; }
    if (j == 2) { c[0] = 3; c[1] = 6; c[2] = 8; c[r + 2] = 5; }
    if (j == 3) { c[0] = 8; c[1] = 15; c[2] = 3; c[r + 1] = c[2 * r + 1] = c[2 * r + 2] = 2; }
    n = 0;
    for (int s = 0; s < N; s++) n += c[s % p];
    letter = malloc(n * sizeof(int)); runof = malloc(n * sizeof(int));
    int x = 0;
    for (int s = 0; s < N; s++) for (int e = 0; e < c[s % p]; e++) { letter[x] = s % r; runof[x] = s; x++; }
    nruns = N; rr = r; red = NULL;
    int expect_n = j == 1 ? r * (r + 11) : j == 2 ? r * (2 * r + 19) : r * (3 * r + 27);
    int bound = j == 1 ? r + 8 : j == 2 ? 2 * r + 14 : 3 * r + 20;
    unsigned long long low = 0, high = 0;
    for (int q = 0; q <= D; q++) { low |= 1ULL << q; high |= 1ULL << (p - q); }
    int m = largest(0, 1), lo = largest(low, 0), hi = largest(high, 0), mid = 0;
    for (int q = D + 1; q < p - D; q++) { int g = largest(1ULL << q, 0); if (g > mid) mid = g; }
    int ok = n == expect_n && m <= bound && lo <= L && hi <= L && mid <= 1;
    printf("family %d, r = %d: n = %d (formula %d), M(w) = %d (bound %d), levels 0..%d: %d, levels %d..%d: %d (bound %d each), "
           "one level between: at most %d (bound 1): %s\n", j, r, n, expect_n, m, bound, D, lo, p - D, p, hi, L, mid, ok ? "OK" : "FAIL");
    return ok ? 0 : 1;
}

static int word(void) {
    if (scanf("%d", &n) != 1 || n < 1) return 2;
    letter = malloc(n * sizeof(int));
    int seen[4096] = {0}, letters = 0;
    for (int i = 0; i < n; i++) {
        if (scanf("%d", &letter[i]) != 1 || letter[i] < 0 || letter[i] >= 4096) return 2;
        if (!seen[letter[i]]++) letters++;
    }
    runof = NULL; red = NULL;
    printf("n = %d, letters = %d, M(w) = %d\n", n, letters, largest(0, 1));
    return 0;
}

static unsigned long long state;
static unsigned rnd(void) { state = state * 6364136223846793005ULL + 1442695040888963407ULL; return (unsigned)(state >> 33); }

static int blow(long seed, int runs) {
    state = (unsigned long long)seed;
    int worst = -100, tight = 0;
    for (int run = 0; run < runs; run++) {
        int n0 = 3 + rnd() % 7, dens = 1 + rnd() % 5;
        unsigned char *base = calloc(n0 * n0, 1);
        for (int a = 0; a < n0; a++) for (int b = a + 1; b < n0; b++) base[a * n0 + b] = base[b * n0 + a] = (rnd() % 6) < (unsigned)dens;
        n = n0; red = base; runof = NULL;
        int m1 = largest(0, 1);
        for (int t = 1; t <= 4; t++) {
            n = n0 * t;
            unsigned char *big = calloc(n * n, 1);
            for (int a = 0; a < n; a++) for (int b = 0; b < n; b++)
                if (a != b) big[a * n + b] = (a / t == b / t) ? 1 : base[(a / t) * n0 + (b / t)];
            red = big;
            int mt = largest(0, 1), bound = t * m1 + 2 * (t / 2);
            if (mt > bound) { printf("FAIL: n = %d, t = %d: M = %d > %d\n", n0, t, mt, bound); return 1; }
            if (mt - bound > worst) worst = mt - bound;
            tight += mt == bound;
            free(big);
        }
        free(base);
    }
    printf("%d random colourings, t = 1..4: M(blow-up) <= t M + 2 floor(t/2) every time; equality in %d of %d cases\n", runs, tight, 4 * runs);
    return 0;
}

int main(int argc, char **argv) {
    if (argc == 4 && !strcmp(argv[1], "family")) return family(atoi(argv[2]), atoi(argv[3]));
    if (argc == 2 && !strcmp(argv[1], "word")) return word();
    if (argc == 4 && !strcmp(argv[1], "blow")) return blow(atol(argv[2]), atoi(argv[3]));
    fprintf(stderr, "usage: nested family J R | nested word < FILE | nested blow SEED RUNS\n");
    return 2;
}
