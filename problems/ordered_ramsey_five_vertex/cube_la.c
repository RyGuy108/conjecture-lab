/* cube_la.c: a small lookahead cuber for the row-6 CNF (search.build(26, 6) in DIMACS),
 * written for this problem (search-side code; no claim rests on it alone).
 *
 * Build:  gcc -O2 -o cube_la cube_la.c
 * Usage:  ./cube_la CNF MAXDEPTH MINFREE > CUBES
 *
 * It grows a binary decision tree by depth-first search. At each node it
 *  1. runs unit propagation;
 *  2. probes every free variable v in both polarities (failed-literal detection): if v = b
 *     propagates to a conflict, then v = !b is implied by the formula and the node's
 *     assignment, so it is fixed at this node and probing repeats; if both polarities fail,
 *     the node is refuted;
 *  3. scores each free variable by the clauses its two lookaheads shorten: for polarity b,
 *     diff_b = sum over clauses that are unsatisfied after the lookahead and lost at least
 *     one literal in it of W[remaining length] (W[k] = 5^(2-k) for k >= 2, so a new binary
 *     clause weighs 1, a ternary 0.2, ...); score = 1024 * diff_T * diff_F + diff_T + diff_F
 *     (as in march's product heuristic);
 *  4. stops (leaf) when the depth reaches MAXDEPTH or at most MINFREE variables are free;
 *     otherwise branches on the best variable, true branch first.
 * Output, one line per leaf in depth-first order: "a l1 ... lk 0" for an open cube or
 * "r l1 ... lk 0" for a refuted one, where l1..lk are the branching decisions from the root
 * in order (fixed failed literals are not printed: they follow from the formula and the
 * decisions). The decision literals of all leaves form a complete binary tree, so the leaf
 * cubes cover every assignment. Stats go to stderr.
 *
 * Probe mode:  ./cube_la CNF MAXDEPTH MINFREE SEED
 * follows one random path instead of the whole tree (at each node the branch is chosen by
 * rand() seeded with SEED; a refuted branch is skipped in favour of the other) and prints the
 * cube at every depth along it ("p" lines, or "r" where the path ends refuted), for Knuth-style
 * estimates of the tree size. A "b" field after the kind gives how many of the decisions so
 * far had both branches open (each such node doubles Knuth's estimate).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int nv, nc;
static int *cstart, *clen, *clit;      /* clause literals */
static int **occ, *nocc;               /* occ[lit index] -> clause ids */
static signed char *val;               /* per var: 0 free, 1 true, -1 false */
static int *nfalse, *nsat;
static int *trail, ntrail;
static int *qhead_dummy;
static int *touched, ntouched, *stamp, curstamp;
static double W[8];
static long long nodes, leaves_open, leaves_ref, probes;
static int maxdepth, minfree;
static int dec[1024];
static int probe_mode, nbin;

static inline int li(int lit) { return lit > 0 ? 2 * lit : -2 * lit + 1; }
static inline int litval(int lit) { int v = val[abs(lit)]; return lit > 0 ? v : -v; }

/* assign lit true and propagate; returns 0 on conflict. All assignments go on the trail,
 * clause counters are updated; record=1 collects clauses whose nfalse grew. */
static int assign_prop(int lit, int record) {
    int qh = ntrail;
    if (litval(lit) == 1) return 1;
    if (litval(lit) == -1) return 0;
    val[abs(lit)] = lit > 0 ? 1 : -1;
    trail[ntrail++] = lit;
    int ok = 1;
    while (qh < ntrail) {
        int l = trail[qh++];
        int *o = occ[li(l)];
        for (int k = 0; k < nocc[li(l)]; k++) nsat[o[k]]++;
        o = occ[li(-l)];
        for (int k = 0; k < nocc[li(-l)]; k++) {
            int c = o[k];
            nfalse[c]++;
            if (record && stamp[c] != curstamp) { stamp[c] = curstamp; touched[ntouched++] = c; }
            if (!ok || nsat[c]) continue;
            if (nfalse[c] == clen[c]) { ok = 0; continue; }
            if (nfalse[c] == clen[c] - 1) {
                for (int m = 0; m < clen[c]; m++) {
                    int u = clit[cstart[c] + m];
                    if (litval(u) == 0) {
                        val[abs(u)] = u > 0 ? 1 : -1;
                        trail[ntrail++] = u;
                        break;
                    }
                }
            }
        }
        if (!ok) break;
    }
    /* finish counter updates for queued but unprocessed literals so undo is uniform */
    while (qh < ntrail) {
        int l = trail[qh++];
        int *o = occ[li(l)];
        for (int k = 0; k < nocc[li(l)]; k++) nsat[o[k]]++;
        o = occ[li(-l)];
        for (int k = 0; k < nocc[li(-l)]; k++) nfalse[o[k]]++;
    }
    return ok;
}

static void undo_to(int mark) {
    while (ntrail > mark) {
        int l = trail[--ntrail];
        int *o = occ[li(l)];
        for (int k = 0; k < nocc[li(l)]; k++) nsat[o[k]]--;
        o = occ[li(-l)];
        for (int k = 0; k < nocc[li(-l)]; k++) nfalse[o[k]]--;
        val[abs(l)] = 0;
    }
}

/* lookahead on lit: returns -1 on conflict, else the diff score */
static double lookahead(int lit) {
    int mark = ntrail;
    curstamp++;
    ntouched = 0;
    probes++;
    int ok = assign_prop(lit, 1);
    double d = 0;
    if (ok) {
        for (int k = 0; k < ntouched; k++) {
            int c = touched[k];
            if (nsat[c]) continue;
            int r = clen[c] - nfalse[c];
            d += W[r < 7 ? r : 7];
        }
    }
    undo_to(mark);
    return ok ? d : -1;
}

static int nfree(void) {
    int f = 0;
    for (int v = 1; v <= nv; v++) if (!val[v] && (nocc[li(v)] || nocc[li(-v)])) f++;
    return f;
}

static void emit(char kind, int depth) {
    putchar(kind);
    if (probe_mode) printf(" b%d", nbin);
    for (int k = 0; k < depth; k++) printf(" %d", dec[k]);
    printf(" 0\n");
    fflush(stdout);
}

static void node(int depth) {
    int mark = ntrail;
    nodes++;
    /* failed literal probing to fixpoint */
    int changed = 1;
    double *dT = malloc(sizeof(double) * (nv + 1)), *dF = malloc(sizeof(double) * (nv + 1));
    while (changed) {
        changed = 0;
        for (int v = 1; v <= nv; v++) {
            if (val[v] || (!nocc[li(v)] && !nocc[li(-v)])) continue;
            double a = lookahead(v), b = lookahead(-v);
            if (a < 0 && b < 0) { leaves_ref++; emit('r', depth); undo_to(mark); free(dT); free(dF); return; }
            if (a < 0 || b < 0) {
                if (!assign_prop(a < 0 ? -v : v, 0)) { leaves_ref++; emit('r', depth); undo_to(mark); free(dT); free(dF); return; }
                changed = 1;
                continue;
            }
            dT[v] = a; dF[v] = b;
        }
    }
    if (depth >= maxdepth || nfree() <= minfree) {
        leaves_open++;
        emit('a', depth);
        undo_to(mark);
        free(dT); free(dF);
        return;
    }
    int best = 0; double bs = -1;
    for (int v = 1; v <= nv; v++) {
        if (val[v] || (!nocc[li(v)] && !nocc[li(-v)])) continue;
        double s = 1024.0 * dT[v] * dF[v] + dT[v] + dF[v];
        if (s > bs) { bs = s; best = v; }
    }
    free(dT); free(dF);
    if (!best) { leaves_open++; emit('a', depth); undo_to(mark); return; }
    if (probe_mode) {
        int pol = (rand() & 1) ? 1 : -1, m2 = ntrail;
        dec[depth] = pol * best;
        if (!assign_prop(pol * best, 0)) {
            undo_to(m2);
            pol = -pol; dec[depth] = pol * best;
            if (!assign_prop(pol * best, 0)) { emit('r', depth + 1); undo_to(mark); return; }
        } else nbin++;
        emit('p', depth + 1);
        node(depth + 1);
        undo_to(mark);
        return;
    }
    for (int pol = 1; pol >= -1; pol -= 2) {
        int m2 = ntrail;
        dec[depth] = pol * best;
        if (!assign_prop(pol * best, 0)) { leaves_ref++; emit('r', depth + 1); }
        else node(depth + 1);
        undo_to(m2);
    }
    undo_to(mark);
}

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: cube_la CNF MAXDEPTH MINFREE\n"); return 2; }
    maxdepth = atoi(argv[2]); minfree = atoi(argv[3]);
    if (argc > 4) { probe_mode = 1; srand((unsigned)atoi(argv[4])); }
    FILE *f = fopen(argv[1], "r");
    if (!f) { perror("cnf"); return 2; }
    if (fscanf(f, " p cnf %d %d", &nv, &nc) != 2) { fprintf(stderr, "bad header\n"); return 2; }
    cstart = malloc(sizeof(int) * (nc + 1)); clen = calloc(nc, sizeof(int));
    int cap = nc * 7, used = 0; clit = malloc(sizeof(int) * cap);
    nocc = calloc(2 * nv + 2, sizeof(int));
    for (int c = 0; c < nc; c++) {
        cstart[c] = used; int x;
        while (fscanf(f, "%d", &x) == 1 && x) {
            if (used >= cap) { cap *= 2; clit = realloc(clit, sizeof(int) * cap); }
            clit[used++] = x; clen[c]++; nocc[li(x)]++;
        }
    }
    fclose(f);
    occ = malloc(sizeof(int *) * (2 * nv + 2));
    int *fill = calloc(2 * nv + 2, sizeof(int));
    for (int i = 0; i < 2 * nv + 2; i++) occ[i] = malloc(sizeof(int) * (nocc[i] + 1));
    for (int c = 0; c < nc; c++)
        for (int m = 0; m < clen[c]; m++) { int i = li(clit[cstart[c] + m]); occ[i][fill[i]++] = c; }
    val = calloc(nv + 1, 1); nfalse = calloc(nc, sizeof(int)); nsat = calloc(nc, sizeof(int));
    trail = malloc(sizeof(int) * (nv + 1) * 2); touched = malloc(sizeof(int) * nc);
    stamp = calloc(nc, sizeof(int));
    W[0] = W[1] = 0; double w = 1; for (int k = 2; k < 8; k++) { W[k] = w; w /= 5; }
    (void)qhead_dummy;
    /* root: units */
    for (int c = 0; c < nc; c++)
        if (clen[c] == 1 && !assign_prop(clit[cstart[c]], 0)) { printf("r 0\n"); return 0; }
    node(0);
    fprintf(stderr, "nodes %lld open %lld refuted %lld probes %lld\n", nodes, leaves_open, leaves_ref, probes);
    return 0;
}
