/* probSAT-style local search for the CNF files written by search.py --cnf.
 *
 *   gcc -O2 -o probsat probsat.c -lm
 *   ./probsat FILE.cnf SEED MAXFLIPS CB [OUT]
 *
 * CB > 0: probSAT. Picks a random unsatisfied clause, flips one of its variables with
 * probability proportional to (1 + break)^-CB (polynomial break).
 * CB < 0: clause-weighting tabu search. Flips the variable with the best weighted score
 * (make - break) that has not been flipped in the last -CB steps (unless it beats the best
 * cost seen); when no move improves, adds 1 to the weight of every unsatisfied clause.
 * No restarts. On success writes
 * the model (one signed literal per variable) to OUT (default stdout) and exits 0; exits
 * 1 if MAXFLIPS is reached. A heuristic: its answers are re-checked by verify.py.
 */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static unsigned long long rng_state;
static inline unsigned long long rng(void) {
    rng_state ^= rng_state << 13; rng_state ^= rng_state >> 7; rng_state ^= rng_state << 17;
    return rng_state;
}
static inline double urand(void) { return (rng() >> 11) * (1.0 / 9007199254740992.0); }

int main(int argc, char **argv) {
    if (argc < 5) { fprintf(stderr, "usage: probsat FILE SEED MAXFLIPS CB [OUT]\n"); return 2; }
    FILE *f = fopen(argv[1], "r");
    if (!f) { perror("open"); return 2; }
    rng_state = strtoull(argv[2], 0, 10) * 2654435761ULL + 88172645463325252ULL;
    long long maxflips = atoll(argv[3]);
    double cb = atof(argv[4]);
    int nv = 0, nc = 0;
    char line[1 << 16];
    while (fgets(line, sizeof line, f)) {
        if (line[0] == 'p') { sscanf(line, "p cnf %d %d", &nv, &nc); break; }
    }
    int *cstart = malloc(sizeof(int) * (nc + 1));
    int cap = nc * 16 + 16, nl = 0;
    int *lits = malloc(sizeof(int) * cap);
    int ci = 0, x;
    cstart[0] = 0;
    while (ci < nc && fscanf(f, "%d", &x) == 1) {
        if (x == 0) { cstart[++ci] = nl; continue; }
        if (nl >= cap) { cap *= 2; lits = realloc(lits, sizeof(int) * cap); }
        lits[nl++] = x;
    }
    fclose(f);
    /* occurrence lists per literal: index 2*v + (lit<0) */
    int nlit = 2 * (nv + 1);
    int *ocnt = calloc(nlit, sizeof(int)), *ostart = calloc(nlit + 1, sizeof(int));
    for (int i = 0; i < nl; i++) { int l = lits[i]; ocnt[2 * abs(l) + (l < 0)]++; }
    for (int i = 0; i < nlit; i++) ostart[i + 1] = ostart[i] + ocnt[i];
    int *occ = malloc(sizeof(int) * (nl + 1)), *fill = calloc(nlit, sizeof(int));
    for (int c = 0; c < nc; c++)
        for (int i = cstart[c]; i < cstart[c + 1]; i++) {
            int l = lits[i], k = 2 * abs(l) + (l < 0);
            occ[ostart[k] + fill[k]++] = c;
        }
    char *val = malloc(nv + 1);
    for (int v = 1; v <= nv; v++) val[v] = rng() & 1;
    int *ntrue = calloc(nc, sizeof(int)), *xorv = calloc(nc, sizeof(int));
    long long *brk = calloc(nv + 1, sizeof(long long)), *mk = calloc(nv + 1, sizeof(long long));
    long long *wt = malloc(sizeof(long long) * nc);
    for (int c = 0; c < nc; c++) wt[c] = 1;
    long long *tabu_until = calloc(nv + 1, sizeof(long long));
    int *unsat = malloc(sizeof(int) * nc), *where = malloc(sizeof(int) * nc), nun = 0;
    for (int c = 0; c < nc; c++) {
        for (int i = cstart[c]; i < cstart[c + 1]; i++) {
            int l = lits[i], v = abs(l);
            if ((l > 0) == val[v]) { ntrue[c]++; xorv[c] ^= v; }
        }
        if (ntrue[c] == 0) {
            where[c] = nun; unsat[nun++] = c;
            for (int i = cstart[c]; i < cstart[c + 1]; i++) mk[abs(lits[i])] += wt[c];
        } else if (ntrue[c] == 1) brk[xorv[c]] += wt[c];
    }
    double tab[64];
    for (int b = 0; b < 64; b++) tab[b] = pow(1.0 + b, -cb);
    long long flips = 0;
    int best = nun;
    long long nun_w = nun, best_w = nun;
    while (nun > 0 && flips < maxflips) {
        int v;
        if (cb > 0) {
            int c = unsat[rng() % nun];
            double w[32], tot = 0;
            int len = cstart[c + 1] - cstart[c];
            for (int i = 0; i < len; i++) {
                long long b = brk[abs(lits[cstart[c] + i])];
                w[i] = tab[b < 63 ? b : 63];
                tot += w[i];
            }
            double r = urand() * tot;
            int pick = len - 1;
            for (int i = 0; i < len; i++) { r -= w[i]; if (r <= 0) { pick = i; break; } }
            v = abs(lits[cstart[c] + pick]);
        } else {
            long long bestsc = -(1LL << 62); int bv = -1, ties = 0;
            int improving = 0;
            for (int u = 1; u <= nv; u++) {
                long long sc = mk[u] - brk[u];
                if (sc > 0) improving = 1;
                int allowed = tabu_until[u] <= flips || (nun_w - sc < best_w);
                if (!allowed) continue;
                if (sc > bestsc) { bestsc = sc; bv = u; ties = 1; }
                else if (sc == bestsc && rng() % (++ties) == 0) bv = u;
            }
            if (!improving) {
                for (int j = 0; j < nun; j++) {
                    int d = unsat[j];
                    wt[d]++; nun_w++;
                    for (int i = cstart[d]; i < cstart[d + 1]; i++) mk[abs(lits[i])]++;
                }
            }
            if (bv < 0) bv = 1 + rng() % nv;
            v = bv;
            tabu_until[v] = flips + (long long)(-cb) + (rng() % 3);
        }
        val[v] ^= 1;
        flips++;
        int lt = 2 * v + (val[v] ? 0 : 1); /* literal now true */
        int lf = lt ^ 1;                   /* literal now false */
        for (int i = ostart[lt]; i < ostart[lt + 1]; i++) {
            int d = occ[i];
            if (ntrue[d] == 0) {
                int j = where[d]; unsat[j] = unsat[--nun]; where[unsat[j]] = j;
                nun_w -= wt[d];
                for (int k = cstart[d]; k < cstart[d + 1]; k++) mk[abs(lits[k])] -= wt[d];
                brk[v] += wt[d];
            } else if (ntrue[d] == 1) brk[xorv[d]] -= wt[d];
            ntrue[d]++; xorv[d] ^= v;
        }
        for (int i = ostart[lf]; i < ostart[lf + 1]; i++) {
            int d = occ[i];
            ntrue[d]--; xorv[d] ^= v;
            if (ntrue[d] == 0) {
                where[d] = nun; unsat[nun++] = d; brk[v] -= wt[d];
                nun_w += wt[d];
                for (int k = cstart[d]; k < cstart[d + 1]; k++) mk[abs(lits[k])] += wt[d];
            } else if (ntrue[d] == 1) brk[xorv[d]] += wt[d];
        }
        if (nun_w < best_w) best_w = nun_w;
        if (nun < best) { best = nun; fprintf(stderr, "flip %lld unsat %d\n", flips, nun); }
    }
    if (nun > 0) { fprintf(stderr, "no model after %lld flips (best %d)\n", flips, best); return 1; }
    FILE *o = argc > 5 ? fopen(argv[5], "w") : stdout;
    for (int v = 1; v <= nv; v++) fprintf(o, "%d\n", val[v] ? v : -v);
    if (o != stdout) fclose(o);
    fprintf(stderr, "model after %lld flips\n", flips);
    return 0;
}
