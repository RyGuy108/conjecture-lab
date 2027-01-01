/* Picks the triple to split on for codegree_cubes.py (any choice is sound; this one only sets
 * the size of the tree). Unit propagation with clause counters, then for every free triple v
 * propagate v and -v; a triple with one failing side is fixed to the other side, and the
 * product of the two sides' weights decides: shortened clauses among the first nbase (the
 * 4-set and 5-set clauses) plus half the number of triples fixed. Counting the counter and
 * lex-leader clauses too gave much deeper trees. Deterministic.
 * Build: gcc -O2 -shared -fPIC -o split_literal.so split_literal.c */
#include <stdlib.h>
#include <string.h>

typedef struct {
    int nv, nc, nt;       /* variables, clauses, triples (the variables 1..nt) */
    int nbase;            /* the clauses that count for the weight are 0..nbase-1 */
    int *cs, *cl;         /* clause starts, literals */
    int *os, *occ;        /* occurrence lists by literal index */
    signed char *val;
    int *nfalse, *ntrue;  /* per clause, over the processed trail */
    int *trail, n;
} State;

#define IX(l) ((l) > 0 ? 2 * (l) : -2 * (l) + 1)

static const double W[8] = {0, 0, 1.0, 0.2, 0.05, 0.01, 0.003, 0.001};
static double weight;

State *split_new(int nv, int nc, int nt, int nbase, const int *start, const int *lits) {
    State *s = calloc(1, sizeof(State));
    int m = start[nc];
    s->nv = nv; s->nc = nc; s->nt = nt; s->nbase = nbase;
    s->cs = malloc((nc + 1) * sizeof(int)); memcpy(s->cs, start, (nc + 1) * sizeof(int));
    s->cl = malloc(m * sizeof(int)); memcpy(s->cl, lits, m * sizeof(int));
    s->os = calloc(2 * nv + 4, sizeof(int)); s->occ = malloc(m * sizeof(int));
    for (int i = 0; i < m; i++) s->os[IX(lits[i]) + 1]++;
    for (int i = 1; i < 2 * nv + 4; i++) s->os[i] += s->os[i - 1];
    int *p = malloc((2 * nv + 4) * sizeof(int));
    memcpy(p, s->os, (2 * nv + 4) * sizeof(int));
    for (int c = 0; c < nc; c++)
        for (int j = start[c]; j < start[c + 1]; j++) s->occ[p[IX(lits[j])]++] = c;
    free(p);
    s->val = calloc(nv + 1, 1);
    s->nfalse = calloc(nc, sizeof(int)); s->ntrue = calloc(nc, sizeof(int));
    s->trail = malloc((nv + 1) * sizeof(int));
    return s;
}

static int assign(State *s, int l) {
    int v = abs(l), x = l > 0 ? 1 : -1;
    if (s->val[v]) return s->val[v] == x;
    s->val[v] = x; s->trail[s->n++] = l;
    return 1;
}

static int propagate(State *s, int *done) {
    int q = *done;
    while (q < s->n) {
        int l = s->trail[q++], bad = 0;
        for (int i = s->os[IX(l)]; i < s->os[IX(l) + 1]; i++) s->ntrue[s->occ[i]]++;
        for (int i = s->os[IX(-l)]; i < s->os[IX(-l) + 1]; i++) {
            int c = s->occ[i];
            s->nfalse[c]++;
            if (s->ntrue[c] || bad) continue;
            int nfree = s->cs[c + 1] - s->cs[c] - s->nfalse[c];
            if (nfree > 1) { if (nfree < 8 && c < s->nbase) weight += W[nfree]; continue; }
            int ok = 0;
            for (int j = s->cs[c]; j < s->cs[c + 1]; j++) {
                int y = s->cl[j], x = s->val[abs(y)];
                if (!x) { assign(s, y); ok = 1; break; }
                if ((x > 0) == (y > 0)) { ok = 1; break; }
            }
            if (!ok) bad = 1;
        }
        if (bad) { *done = q; return 0; }
    }
    *done = q;
    return 1;
}

static void undo(State *s, int to, int done) {
    while (s->n > to) {
        int l = s->trail[--s->n];
        if (s->n < done) {
            for (int i = s->os[IX(l)]; i < s->os[IX(l) + 1]; i++) s->ntrue[s->occ[i]]--;
            for (int i = s->os[IX(-l)]; i < s->os[IX(-l) + 1]; i++) s->nfalse[s->occ[i]]--;
        }
        s->val[abs(l)] = 0;
    }
}

/* -1: refuted by this propagation; 0: no free triple; otherwise the triple to split on.
 * *nfixed: the number of triples that unit propagation from the cube fixes (0 if refuted). */
int split_choose(State *s, const int *cube, int ncube, int *nfixed) {
    int q = 0, ok = 1, best = 0, changed = 1;
    double best_score = -1;
    for (int i = 0; i < ncube && ok; i++) ok = assign(s, cube[i]);
    if (ok) ok = propagate(s, &q);
    *nfixed = 0;
    for (int i = 0; i < s->n && ok; i++) *nfixed += abs(s->trail[i]) <= s->nt;
    while (changed && ok) {
        changed = 0; best = 0; best_score = -1;
        for (int v = 1; v <= s->nt && ok; v++) {
            if (s->val[v]) continue;
            int t0 = s->n, side[2];
            double a[2];
            for (int k = 0; k < 2; k++) {
                int qq = q;
                weight = 0;
                assign(s, k ? -v : v);
                side[k] = propagate(s, &qq);
                a[k] = weight;
                for (int i = t0; i < s->n; i++) a[k] += abs(s->trail[i]) <= s->nt ? 0.5 : 0;
                undo(s, t0, qq);
            }
            if (!side[0] && !side[1]) { ok = 0; break; }
            if (!side[0] || !side[1]) {
                assign(s, side[0] ? v : -v);
                ok = propagate(s, &q);
                changed = 1;
                continue;
            }
            double score = a[0] * a[1] * 1024 + a[0] + a[1];
            if (score > best_score) { best_score = score; best = v; }
        }
    }
    undo(s, 0, q);
    return ok ? best : -1;
}
