/* Small LRAT checker written for the account D review of chromatic_gallai_ramsey_cliques.
 *
 *   cc -O2 -o lratcheck chromatic_gallai_ramsey_cliques_lrat.c
 *   ./lratcheck FORMULA.cnf PROOF.lrat      (text LRAT)
 *
 * Exit 0 and the line "s VERIFIED" only if every added clause is confirmed by unit
 * propagation over exactly the listed hint clauses, in the listed order, and the empty clause
 * is among the added clauses. Only RUP steps are accepted: a negative hint (a RAT step) is
 * an error. Each hint must name a clause that exists and is not deleted; under the
 * assignment that falsifies the new clause (plus the units found so far) a hint clause must
 * have no unfalsified literal (conflict: the step is done) or exactly one (which becomes
 * true); anything else is an error. Any malformed line is an error.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static void die(const char *msg, long line) {
    printf("s NOT VERIFIED: %s (line %ld)\n", msg, line);
    exit(1);
}

typedef struct { int *lits; int len; } clause;

static clause *db = NULL;
static long dbcap = 0;

static void ensure(long id) {
    if (id < dbcap) return;
    long nc = dbcap ? dbcap : 1024;
    while (nc <= id) nc *= 2;
    db = realloc(db, nc * sizeof(clause));
    if (!db) { fprintf(stderr, "out of memory\n"); exit(2); }
    for (long i = dbcap; i < nc; i++) { db[i].lits = NULL; db[i].len = -1; }
    dbcap = nc;
}

/* token reader: returns 1 and a token, or 0 at end of line / file (eol, eof flags) */
static FILE *fp;
static int at_eol, at_eof;
static char tok[64];

static int next_token(void) {
    int c;
    at_eol = 0;
    do { c = getc_unlocked(fp); } while (c == ' ' || c == '\t' || c == '\r');
    if (c == EOF) { at_eof = 1; at_eol = 1; return 0; }
    if (c == '\n') { at_eol = 1; return 0; }
    int n = 0;
    while (c != EOF && c != ' ' && c != '\t' && c != '\n' && c != '\r') {
        if (n >= 62) die("token too long", 0);
        tok[n++] = (char)c;
        c = getc_unlocked(fp);
    }
    tok[n] = 0;
    if (c == '\n') ungetc(c, fp);
    return 1;
}

static long to_long(const char *s, long line) {
    char *end;
    long v = strtol(s, &end, 10);
    if (*end || end == s) die("not an integer", line);
    return v;
}

static long *mark = NULL;   /* mark[idx(l)] == stamp  <=>  literal l is false now */
static long stamp = 0;
static int nvars = 0;
#define IDX(l) ((l) > 0 ? 2 * (l) : -2 * (l) + 1)

int main(int argc, char **argv) {
    if (argc != 3) { fprintf(stderr, "usage: lratcheck CNF LRAT\n"); return 2; }

    /* ---- formula ---- */
    fp = fopen(argv[1], "r");
    if (!fp) { perror(argv[1]); return 2; }
    long nclauses = -1, line = 1, id = 0;
    int *buf = malloc((1 << 20) * sizeof(int));
    long bufcap = 1 << 20;
    if (!next_token() || strcmp(tok, "p")) die("cnf: no header", line);
    if (!next_token() || strcmp(tok, "cnf")) die("cnf: no header", line);
    if (!next_token()) die("cnf: no header", line);
    nvars = (int)to_long(tok, line);
    if (!next_token()) die("cnf: no header", line);
    nclauses = to_long(tok, line);
    if (next_token() || !at_eol) die("cnf: junk after header", line);
    mark = calloc(2 * (size_t)nvars + 2, sizeof(long));
    for (;;) {
        line++;
        int n = 0, closed = 0;
        while (next_token()) {
            long v = to_long(tok, line);
            if (closed) die("cnf: literal after 0", line);
            if (v == 0) { closed = 1; continue; }
            if (v > nvars || v < -nvars) die("cnf: variable out of range", line);
            if (n >= bufcap) die("cnf: clause too long", line);
            buf[n++] = (int)v;
        }
        if (!closed) {
            if (n) die("cnf: clause without 0", line);
            if (at_eof) break;
            continue;                       /* blank line */
        }
        id++;
        ensure(id);
        db[id].len = n;
        db[id].lits = malloc((n ? n : 1) * sizeof(int));
        memcpy(db[id].lits, buf, n * sizeof(int));
        if (at_eof) break;
    }
    fclose(fp);
    if (id != nclauses) die("cnf: clause count differs from header", line);

    /* ---- proof ---- */
    fp = fopen(argv[2], "r");
    if (!fp) { perror(argv[2]); return 2; }
    at_eof = 0;
    long steps = 0, dels = 0, last = nclauses;
    int empty = 0;
    line = 0;
    while (!at_eof) {
        line++;
        if (!next_token()) { if (at_eof) break; continue; }
        long cid = to_long(tok, line);
        if (cid <= 0) die("bad clause id", line);
        if (!next_token()) die("truncated line", line);
        if (!strcmp(tok, "d")) {
            int closed = 0;
            while (next_token()) {
                long v = to_long(tok, line);
                if (closed) die("junk after 0", line);
                if (v == 0) { closed = 1; continue; }
                if (v < 0 || v >= dbcap || db[v].len < 0) die("deleting a clause that does not exist", line);
                free(db[v].lits);
                db[v].lits = NULL;
                db[v].len = -1;
                dels++;
            }
            if (!closed) die("deletion without 0", line);
            continue;
        }
        if (cid <= last) die("clause id not increasing", line);
        /* literals */
        int n = 0, closed = 0;
        long v = to_long(tok, line);
        for (;;) {
            if (v == 0) { closed = 1; break; }
            if (v > nvars || v < -nvars) die("literal out of range (extension variable?)", line);
            if (n >= bufcap) die("clause too long", line);
            buf[n++] = (int)v;
            if (!next_token()) break;
            v = to_long(tok, line);
        }
        if (!closed) die("clause without 0", line);
        stamp++;
        int taut = 0;
        for (int i = 0; i < n; i++) mark[IDX(buf[i])] = stamp;         /* l is false */
        for (int i = 0; i < n; i++) if (mark[IDX(-buf[i])] == stamp) taut = 1;
        /* hints */
        int conflict = 0;
        closed = 0;
        while (next_token()) {
            long h = to_long(tok, line);
            if (closed) die("junk after final 0", line);
            if (h == 0) { closed = 1; continue; }
            if (h < 0) die("negative hint (RAT step) not accepted", line);
            if (h >= dbcap || db[h].len < 0) die("hint names a clause that does not exist", line);
            if (conflict) continue;          /* extra hints after the conflict are ignored */
            int open = 0, unit = 0;
            for (int i = 0; i < db[h].len; i++) {
                int l = db[h].lits[i];
                if (mark[IDX(l)] != stamp) { open++; unit = l; if (open > 1) break; }
            }
            if (open == 0) conflict = 1;
            else if (open == 1) mark[IDX(-unit)] = stamp;                /* unit is true */
            else die("hint clause is not unit", line);
        }
        if (!closed) die("hints without 0", line);
        if (!conflict && !taut) die("no conflict from the hints", line);
        ensure(cid);
        db[cid].len = n;
        db[cid].lits = malloc((n ? n : 1) * sizeof(int));
        memcpy(db[cid].lits, buf, n * sizeof(int));
        last = cid;
        steps++;
        if (n == 0) { empty = 1; }
    }
    fclose(fp);
    if (!empty) die("the empty clause is not derived", line);
    printf("c %ld formula clauses, %ld added, %ld deleted\ns VERIFIED\n", nclauses, steps, dels);
    return 0;
}
