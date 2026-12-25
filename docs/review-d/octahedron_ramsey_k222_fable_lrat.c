/* Reviewer's own LRAT checker (text format, RUP steps with hints only; a step with a
 * negative hint, i.e. a RAT step, is rejected). Written for the review of
 * octahedron_ramsey_k222; shares no code with the checkers in problems/.
 *
 *   cc -O2 -o lratchk octahedron_ramsey_k222_fable_lrat.c
 *   ./lratchk F.cnf F.lrat        prints "VERIFIED UNSAT" and exits 0, or a reason and exits 1
 *
 * What is checked. Clause i (1-based, file order) of the CNF has id i. A proof line is either
 *   <id> d <id>* 0                   delete those clauses, or
 *   <id> <lit>* 0 <hint>* 0          add the clause <lit>* under id <id>.
 * For an addition: every literal of the new clause is set false; then the hints are read in
 * order. Each hint must name a live clause. If all its literals are false, the step is proved.
 * If exactly one literal is not false, that literal is set true (unit propagation). If two or
 * more are not false, the proof is rejected. A step whose hints end without a conflict is
 * rejected. An id may not be reused while live. The proof is accepted when a step adds the
 * empty clause. Every accepted step adds a clause implied by the live clauses, so acceptance
 * means the CNF is unsatisfiable. Integers only.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int **cl;       /* cl[id] = literals, or NULL when not live */
static int *len;       /* number of literals */
static long cap;       /* allocated ids */
static long *stamp;    /* stamp[2*v + (lit<0)] == step  <=>  that literal is true in this step */
static long nvars_cap;

static void die(const char *msg, long a, long b) {
    printf("REJECTED: %s (%ld, %ld)\n", msg, a, b);
    exit(1);
}

static void need_id(long id) {
    if (id < cap) return;
    long nc = cap ? cap : 1024;
    while (nc <= id) nc *= 2;
    cl = realloc(cl, nc * sizeof *cl);
    len = realloc(len, nc * sizeof *len);
    if (!cl || !len) die("out of memory", id, 0);
    for (long i = cap; i < nc; i++) { cl[i] = NULL; len[i] = 0; }
    cap = nc;
}

static void need_var(long v) {
    if (v < nvars_cap) return;
    long nc = nvars_cap ? nvars_cap : 1024;
    while (nc <= v) nc *= 2;
    stamp = realloc(stamp, 2 * nc * sizeof *stamp);
    if (!stamp) die("out of memory", v, 0);
    for (long i = 2 * nvars_cap; i < 2 * nc; i++) stamp[i] = 0;
    nvars_cap = nc;
}

static inline long idx(int lit) { return lit > 0 ? 2L * lit : 2L * (-lit) + 1; }

/* buffered token reader: returns 1 and sets *out for an integer, 2 for the letter d,
 * 0 at end of file; *nl is set when a newline was passed before the token */
static FILE *fp;
static char buf[1 << 16];
static size_t bpos, blen;
static int getch(void) {
    if (bpos == blen) {
        blen = fread(buf, 1, sizeof buf, fp);
        bpos = 0;
        if (blen == 0) return EOF;
    }
    return (unsigned char)buf[bpos++];
}
static int pushed = -2;
static int nextch(void) { if (pushed != -2) { int c = pushed; pushed = -2; return c; } return getch(); }

static int token(long *out, int *nl) {
    int c;
    *nl = 0;
    for (;;) {
        c = nextch();
        if (c == EOF) return 0;
        if (c == '\n') { *nl = 1; continue; }
        if (c == ' ' || c == '\t' || c == '\r') continue;
        break;
    }
    if (c == 'd') return 2;
    int neg = 0;
    if (c == '-') { neg = 1; c = nextch(); }
    if (c < '0' || c > '9') die("unexpected character in input", c, 0);
    long v = 0;
    while (c >= '0' && c <= '9') {
        v = v * 10 + (c - '0');
        if (v > 4000000000000L) die("number too large", v, 0);
        c = nextch();
    }
    pushed = c;
    *out = neg ? -v : v;
    return 1;
}

int main(int argc, char **argv) {
    if (argc != 3) { fprintf(stderr, "usage: %s F.cnf F.lrat\n", argv[0]); return 2; }

    /* ---- CNF ---- */
    fp = fopen(argv[1], "r");
    if (!fp) die("cannot open CNF", 0, 0);
    long nv = -1, nc = -1;
    {
        /* header line(s): skip comment lines, read "p cnf V C" */
        char line[256];
        for (;;) {
            if (!fgets(line, sizeof line, fp)) die("no CNF header", 0, 0);
            if (line[0] == 'c') continue;
            if (sscanf(line, "p cnf %ld %ld", &nv, &nc) != 2) die("bad CNF header", 0, 0);
            break;
        }
    }
    if (nv < 0 || nc < 0) die("bad CNF header", nv, nc);
    need_var(nv + 1);
    need_id(nc + 1);
    long id = 0, t;
    int nl, k;
    int *tmp = NULL;
    long tcap = 0, tn = 0;
    bpos = blen = 0; pushed = -2;
    while ((k = token(&t, &nl)) != 0) {
        if (k == 2) die("letter d in CNF", id, 0);
        if (t == 0) {
            id++;
            if (id > nc) die("more clauses than the header says", id, nc);
            cl[id] = malloc((tn ? tn : 1) * sizeof(int));
            if (!cl[id]) die("out of memory", id, 0);
            memcpy(cl[id], tmp, tn * sizeof(int));
            len[id] = (int)tn;
            tn = 0;
        } else {
            long v = t < 0 ? -t : t;
            if (v > nv) die("variable above the header's count", v, nv);
            if (tn == tcap) { tcap = tcap ? 2 * tcap : 64; tmp = realloc(tmp, tcap * sizeof(int)); }
            tmp[tn++] = (int)t;
        }
    }
    if (tn) die("unterminated clause in CNF", id, 0);
    if (id != nc) die("fewer clauses than the header says", id, nc);
    fclose(fp);

    /* ---- proof ---- */
    fp = fopen(argv[2], "r");
    if (!fp) die("cannot open proof", 0, 0);
    bpos = blen = 0; pushed = -2;
    long step = 0, adds = 0, dels = 0;
    for (;;) {
        k = token(&t, &nl);
        if (k == 0) break;
        if (k != 1 || t <= 0) die("proof line does not start with a positive id", step, t);
        long cid = t;
        step++;
        k = token(&t, &nl);
        if (k == 0 || nl) die("truncated proof line", cid, 0);
        if (k == 2) {
            for (;;) {
                k = token(&t, &nl);
                if (k != 1 || nl) die("truncated deletion line", cid, 0);
                if (t == 0) break;
                if (t < 0) die("negative id in deletion", cid, t);
                if (t < cap && cl[t]) { free(cl[t]); cl[t] = NULL; len[t] = 0; }
            }
            dels++;
            continue;
        }
        /* literals */
        tn = 0;
        for (;;) {
            if (k != 1 || nl) die("truncated addition line (literals)", cid, 0);
            if (t == 0) break;
            long v = t < 0 ? -t : t;
            if (v > 2000000000L) die("variable too large", cid, v);
            need_var(v + 1);
            if (tn == tcap) { tcap = tcap ? 2 * tcap : 64; tmp = realloc(tmp, tcap * sizeof(int)); }
            tmp[tn++] = (int)t;
            k = token(&t, &nl);
        }
        /* the negation of the new clause */
        for (long i = 0; i < tn; i++) stamp[idx(-tmp[i])] = step;
        int conflict = 0;
        for (;;) {
            k = token(&t, &nl);
            if (k != 1 || nl) die("truncated addition line (hints)", cid, 0);
            if (t == 0) break;
            if (t < 0) die("negative hint (RAT step), not supported", cid, t);
            if (conflict) continue; /* further hints after the conflict are ignored */
            if (t >= cap || !cl[t]) die("hint names a clause that is not live", cid, t);
            int *c = cl[t];
            int n = len[t], unf = 0, unit = 0;
            for (int i = 0; i < n; i++) {
                if (stamp[idx(-c[i])] == step) continue; /* literal is false */
                unf++;
                unit = c[i];
                if (unf > 1) break;
            }
            if (unf == 0) conflict = 1;
            else if (unf == 1) stamp[idx(unit)] = step;
            else die("hint clause is not unit", cid, t);
        }
        if (!conflict) die("hints do not reach a conflict", cid, 0);
        need_id(cid + 1);
        if (cl[cid]) die("id reused while live", cid, 0);
        cl[cid] = malloc((tn ? tn : 1) * sizeof(int));
        if (!cl[cid]) die("out of memory", cid, 0);
        memcpy(cl[cid], tmp, tn * sizeof(int));
        len[cid] = (int)tn;
        adds++;
        if (tn == 0) {
            printf("VERIFIED UNSAT: %ld CNF clauses, %ld additions, %ld deletion lines\n", nc, adds, dels);
            return 0;
        }
    }
    printf("REJECTED: proof ends without the empty clause (%ld additions)\n", adds);
    return 1;
}
