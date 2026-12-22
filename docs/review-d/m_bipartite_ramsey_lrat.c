/* Account D's own LRAT checker (review of problems/m_bipartite_ramsey, 2026-12-22).
 * Written from the LRAT format description, not from drat-trim or the repo's lrat_check.c.
 *
 *   cc -O2 -o lrat m_bipartite_ramsey_lrat.c
 *   ./lrat F.cnf F.lrat        exit 0 and "VERIFIED UNSAT" only if the proof is accepted
 *
 * Input: DIMACS CNF (clauses get ids 1..C in file order) and a TEXT LRAT proof whose lines
 * are   "<id> <lits> 0 <hints> 0"   (add a clause)   or   "<id> d <ids> 0"   (delete).
 * Accepted steps are reverse unit propagation only: assume every literal of the new clause
 * false; then each hint, in order, must name a live clause all of whose literals are false
 * (conflict: the step is proved, later hints are ignored) or all false but exactly one
 * unassigned literal, which becomes true. A hint that is not live, is non-positive (a RAT
 * step), is satisfied, or has two unassigned literals is an ERROR, as is a step whose hints
 * end without a conflict. New ids must be unused and larger than every earlier id. The
 * proof is accepted only if the empty clause is added by an accepted step. Any error exits
 * non-zero. Literals in the proof must be over the CNF's variables (1..V).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static void die(const char *msg, long long a, long long b) {
    fprintf(stderr, "ERROR: %s (%lld, %lld)\n", msg, a, b);
    exit(1);
}

static int **cls;          /* cls[id] = literals, 0-terminated; NULL if not live */
static long long cap;
static long long nvars;
static unsigned *stamp;    /* stamp[lit index] == cur  <=>  that literal is assigned TRUE */
static unsigned cur;

static size_t li(int lit) { return lit > 0 ? 2 * (size_t)lit : 2 * (size_t)(-lit) + 1; }

static void grow(long long id) {
    if (id < cap) return;
    long long nc = cap ? cap : 1024;
    while (nc <= id) nc *= 2;
    cls = realloc(cls, nc * sizeof *cls);
    if (!cls) die("out of memory", id, 0);
    memset(cls + cap, 0, (nc - cap) * sizeof *cls);
    cap = nc;
}

static FILE *in;
static int peeked = -2;
static int gc(void) { if (peeked != -2) { int c = peeked; peeked = -2; return c; } return getc(in); }
static void ungc(int c) { peeked = c; }

/* read next token on the current line: returns 0 at end of line, -1 at EOF (only when no
 * token was started), 1 for a number (in *val), 2 for the word "d". */
static int token(long long *val) {
    int c = gc();
    while (c == ' ' || c == '\t' || c == '\r') c = gc();
    if (c == EOF) return -1;
    if (c == '\n') return 0;
    if (c == 'd') {
        int n = gc();
        if (n != ' ' && n != '\t') die("bad token after d", n, 0);
        return 2;
    }
    int neg = 0;
    if (c == '-') { neg = 1; c = gc(); }
    if (c < '0' || c > '9') die("unexpected character", c, 0);
    long long v = 0;
    while (c >= '0' && c <= '9') {
        v = v * 10 + (c - '0');
        if (v > 4000000000000LL) die("number too large", v, 0);
        c = gc();
    }
    if (c != ' ' && c != '\t' && c != '\n' && c != '\r' && c != EOF) die("bad number end", c, 0);
    ungc(c);
    *val = neg ? -v : v;
    return 1;
}

int main(int argc, char **argv) {
    if (argc != 3) { fprintf(stderr, "usage: lrat F.cnf F.lrat\n"); return 2; }
    /* ---- CNF ---- */
    FILE *f = fopen(argv[1], "r");
    if (!f) die("cannot open cnf", 0, 0);
    long long ncl = -1, got = 0;
    char line[1 << 16];
    int *buf = NULL; size_t bcap = 0, blen = 0;
    while (fgets(line, sizeof line, f)) {
        if (line[0] == 'c') continue;
        if (line[0] == 'p') {
            if (sscanf(line, "p cnf %lld %lld", &nvars, &ncl) != 2 || nvars < 1 || ncl < 1)
                die("bad header", 0, 0);
            stamp = calloc(2 * (size_t)nvars + 2, sizeof *stamp);
            grow(ncl + 1);
            continue;
        }
        if (ncl < 0) die("clause before header", 0, 0);
        char *p = line, *e;
        for (;;) {
            long v = strtol(p, &e, 10);
            if (e == p) break;
            p = e;
            if (v == 0) {
                int *c = malloc((blen + 1) * sizeof *c);
                memcpy(c, buf, blen * sizeof *c);
                c[blen] = 0;
                if (++got > ncl) die("more clauses than header says", got, ncl);
                cls[got] = c;
                blen = 0;
            } else {
                if (v > nvars || -v > nvars) die("cnf literal out of range", v, nvars);
                if (blen == bcap) { bcap = bcap ? 2 * bcap : 64; buf = realloc(buf, bcap * sizeof *buf); }
                buf[blen++] = (int)v;
            }
        }
        if (strlen(line) == sizeof line - 1) die("cnf line too long", 0, 0);
    }
    fclose(f);
    if (got != ncl || blen) die("clause count differs from header", got, ncl);

    /* ---- proof ---- */
    in = fopen(argv[2], "r");
    if (!in) die("cannot open proof", 0, 0);
    long long maxid = ncl, added = 0, deleted = 0, lineno = 0;
    int empty_derived = 0;
    for (;;) {
        long long id, v;
        int t = token(&id);
        if (t == -1) break;
        lineno++;
        if (t == 0) continue;                       /* blank line */
        if (t != 1 || id < 1) die("line must start with a positive id", lineno, 0);
        t = token(&v);
        if (t == 2) {                               /* deletion */
            for (;;) {
                t = token(&v);
                if (t != 1) die("unterminated deletion", lineno, 0);
                if (v == 0) break;
                if (v < 1 || v >= cap || !cls[v]) die("deleting a clause that is not live", lineno, v);
                free(cls[v]); cls[v] = NULL; deleted++;
            }
            if (token(&v) != 0) die("text after deletion", lineno, 0);
            continue;
        }
        if (id <= maxid) die("clause id not increasing", lineno, id);
        blen = 0;
        while (t == 1 && v != 0) {
            if (v > nvars || -v > nvars) die("proof literal out of range", lineno, v);
            if (blen == bcap) { bcap = bcap ? 2 * bcap : 64; buf = realloc(buf, bcap * sizeof *buf); }
            buf[blen++] = (int)v;
            t = token(&v);
        }
        if (t != 1) die("unterminated clause", lineno, 0);
        if (++cur == 0) die("stamp overflow", lineno, 0);
        int conflict = 0;
        for (size_t i = 0; i < blen; i++) {
            if (stamp[li(buf[i])] == cur) conflict = 1;   /* clause has x and -x: tautology */
            stamp[li(-buf[i])] = cur;
        }
        for (;;) {
            t = token(&v);
            if (t != 1) die("unterminated hints", lineno, 0);
            if (v == 0) break;
            if (conflict) continue;
            if (v < 1) die("negative hint (RAT step) not supported", lineno, v);
            if (v >= cap || !cls[v]) die("hint is not a live clause", lineno, v);
            int unit = 0, nun = 0;
            for (int *c = cls[v]; *c; c++) {
                if (stamp[li(*c)] == cur) die("hint clause is satisfied", lineno, v);
                if (stamp[li(-*c)] != cur) {
                    if (nun && unit != *c) die("hint clause is not unit", lineno, v);
                    unit = *c; nun = 1;
                }
            }
            if (!nun) conflict = 1; else stamp[li(unit)] = cur;
        }
        if (token(&v) != 0) die("text after hints", lineno, 0);
        if (!conflict) die("hints do not give a conflict", lineno, id);
        grow(id);
        int *c = malloc((blen + 1) * sizeof *c);
        memcpy(c, buf, blen * sizeof *c);
        c[blen] = 0;
        cls[id] = c; maxid = id; added++;
        if (blen == 0) { empty_derived = 1; break; }
    }
    if (!empty_derived) die("empty clause not derived", lineno, 0);
    printf("VERIFIED UNSAT: %lld formula clauses, %lld additions, %lld deletions, empty clause id %lld\n",
           ncl, added, deleted, maxid);
    return 0;
}
