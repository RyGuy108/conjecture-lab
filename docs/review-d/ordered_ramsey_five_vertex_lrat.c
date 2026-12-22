/* Review LRAT checker (account D). RUP steps only; a RAT step (negative hint) is rejected.
 * Text LRAT. Exit 0 only if the empty clause is derived.
 *   cc -O2 -o lrat ordered_ramsey_five_vertex_lrat.c && ./lrat F.cnf F.lrat
 * Addition "id lits 0 hints 0": with every literal of the new clause false, each hint, in
 * order, must be a live clause that is unit (its literal is then set) or falsified (done).
 * Deletion "id d ids 0". Identifiers of additions must strictly increase. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAXV 100000

static int **cls;          /* cls[id] = 0-terminated literals, NULL if absent or deleted */
static long cap, ncls, last_id;
static signed char val[MAXV + 1];
static int trail[MAXV + 1], ntrail;
static int *buf;
static long nbuf, bufcap;

static void die(const char *msg, long id) {
    printf("REJECTED: %s (at id %ld)\n", msg, id);
    exit(1);
}

static int next_num(FILE *f, long *out) { /* 1 number, 0 end of file, 2 the token "d" */
    int c, neg = 0;
    long x = 0;
    do c = getc_unlocked(f); while (c == ' ' || c == '\n' || c == '\r' || c == '\t');
    if (c == EOF) return 0;
    if (c == 'd') return 2;
    if (c == '-') { neg = 1; c = getc_unlocked(f); }
    if (c < '0' || c > '9') die("bad character", last_id);
    for (; c >= '0' && c <= '9'; c = getc_unlocked(f)) x = x * 10 + (c - '0');
    if (c != ' ' && c != '\n' && c != '\r' && c != '\t' && c != EOF) die("bad token", last_id);
    *out = neg ? -x : x;
    return 1;
}

static void push(int x) {
    if (nbuf == bufcap) {
        bufcap = bufcap ? 2 * bufcap : 1024;
        buf = realloc(buf, bufcap * sizeof *buf);
        if (!buf) die("out of memory", last_id);
    }
    buf[nbuf++] = x;
}

static void store(long id) {
    if (id >= cap) {
        long n = cap ? cap : 1024;
        while (n <= id) n *= 2;
        cls = realloc(cls, n * sizeof *cls);
        if (!cls) die("out of memory", id);
        memset(cls + cap, 0, (n - cap) * sizeof *cls);
        cap = n;
    }
    cls[id] = malloc((nbuf + 1) * sizeof **cls);
    if (!cls[id]) die("out of memory", id);
    memcpy(cls[id], buf, nbuf * sizeof **cls);
    cls[id][nbuf] = 0;
}

static int value(int lit) { return lit > 0 ? val[lit] : -val[-lit]; }

static void set_true(int lit) {
    int v = abs(lit);
    val[v] = lit > 0 ? 1 : -1;
    trail[ntrail++] = v;
}

int main(int argc, char **argv) {
    if (argc != 3) return 2;
    FILE *f = fopen(argv[1], "r");
    if (!f) die("cannot open cnf", 0);
    int nv, nc, c;
    while ((c = getc(f)) == 'c') while ((c = getc(f)) != '\n' && c != EOF) {}
    ungetc(c, f);
    if (fscanf(f, "p cnf %d %d", &nv, &nc) != 2 || nv > MAXV) die("bad header", 0);
    long x;
    while (next_num(f, &x) == 1) {
        if (x) { if (labs(x) > nv) die("variable out of range", ncls + 1); push((int)x); continue; }
        store(++ncls);
        nbuf = 0;
    }
    fclose(f);
    if (ncls != nc || nbuf) die("clause count differs from header", ncls);
    last_id = ncls;

    f = fopen(argv[2], "r");
    if (!f) die("cannot open proof", 0);
    static char io[1 << 20];
    setvbuf(f, io, _IOFBF, sizeof io);
    long id, adds = 0, dels = 0, live = ncls, peak = ncls;
    int r;
    while ((r = next_num(f, &id))) {
        if (r != 1 || id <= 0) die("bad line start", last_id);
        r = next_num(f, &x);
        if (r == 2) {
            for (;;) {
                if (next_num(f, &x) != 1) die("truncated deletion", id);
                if (!x) break;
                if (x <= 0 || x >= cap || !cls[x]) die("deleting absent clause", x);
                free(cls[x]); cls[x] = NULL; dels++; live--;
            }
            continue;
        }
        if (id <= last_id) die("identifier not increasing", id);
        nbuf = 0;
        while (1) {
            if (r != 1) die("truncated clause", id);
            if (!x) break;
            if (labs(x) > nv) die("variable out of range", id);
            push((int)x);
            r = next_num(f, &x);
        }
        int conflict = 0;
        for (long i = 0; i < nbuf; i++) {
            if (value(buf[i]) == 1) conflict = 1;      /* tautology */
            else if (value(buf[i]) == 0) set_true(-buf[i]);
        }
        for (;;) {
            if (next_num(f, &x) != 1) die("truncated hints", id);
            if (!x) break;
            if (x < 0) die("RAT hint", id);
            if (conflict) continue;
            if (x >= cap || !cls[x]) die("hint not a live clause", id);
            int unit = 0, open = 0;
            for (int *p = cls[x]; *p; p++) {
                int s = value(*p);
                if (s == 1) die("hint satisfied", id);
                if (s == 0 && *p != unit) { unit = *p; open++; }
            }
            if (open == 0) conflict = 1;
            else if (open == 1) set_true(unit);
            else die("hint not unit", id);
        }
        if (!conflict) die("no conflict", id);
        while (ntrail) val[trail[--ntrail]] = 0;
        store(id);
        last_id = id; adds++;
        if (++live > peak) peak = live;
        if (!nbuf) {
            printf("VERIFIED: empty clause at id %ld; %ld input, %ld additions, "
                   "%ld deleted, peak live %ld\n", id, ncls, adds, dels, peak);
            return 0;
        }
    }
    die("end of proof without the empty clause", last_id);
}
