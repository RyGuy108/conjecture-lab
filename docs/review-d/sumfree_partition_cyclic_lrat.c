/* Minimal LRAT (text, RUP-only) checker written for the account D review of
 * sumfree_partition_cyclic. Not derived from drat-trim / lrat-check.
 *
 *   cc -O2 -o lratd sumfree_partition_cyclic_lrat.c
 *   ./lratd formula.cnf proof.lrat      exit 0 and "VERIFIED" only if the proof derives
 *                                       the empty clause from the formula.
 *
 * Proof lines:  "<id> <lit>* 0 <hint>* 0"   (lemma; hints are ids of earlier clauses)
 *               "<id> d <id>* 0"            (deletion)
 * Check of a lemma C with hints h_1..h_r: assign every literal of C false; for each hint in
 * order the hinted clause must exist and have at most one literal that is not false; if it has
 * none the lemma is proved (conflict); if it has one, that literal becomes true. The lemma is
 * rejected if the hints end without a conflict. Negative hints (RAT) are rejected. A lemma that
 * contains x and -x is a tautology and is accepted. Every accepted lemma is therefore implied
 * by the clauses present, so an accepted empty lemma proves the formula unsatisfiable.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int **cl;        /* cl[id] = malloc'd array: [len, lit...] or NULL */
static long ncl_cap;
static signed char *val; /* val[var] in {-1,0,1} */
static int nvars;

static void die(const char *m, long a) { fprintf(stderr, "FAILED: %s (%ld)\n", m, a); exit(1); }

static void store(long id, int *lits, int len) {
    if (id >= ncl_cap) {
        long nc = ncl_cap * 2; if (nc <= id) nc = id + 1024;
        cl = realloc(cl, nc * sizeof(int *)); if (!cl) die("oom", id);
        memset(cl + ncl_cap, 0, (nc - ncl_cap) * sizeof(int *)); ncl_cap = nc;
    }
    if (cl[id]) die("clause id reused", id);
    int *c = malloc((len + 1) * sizeof(int)); if (!c) die("oom", id);
    c[0] = len; memcpy(c + 1, lits, len * sizeof(int)); cl[id] = c;
}
static int value(int lit) { int v = val[abs(lit)]; return lit > 0 ? v : -v; }

int main(int argc, char **argv) {
    if (argc != 3) { fprintf(stderr, "usage: lratd cnf lrat\n"); return 2; }
    FILE *f = fopen(argv[1], "r"); if (!f) die("cannot open cnf", 0);
    long nclauses; char line[256];
    for (;;) { if (!fgets(line, sizeof line, f)) die("no header", 0); if (line[0] == 'p') break; if (line[0] != 'c') die("bad cnf line", 0); }
    if (sscanf(line, "p cnf %d %ld", &nvars, &nclauses) != 2) die("bad header", 0);
    ncl_cap = nclauses + 1024; cl = calloc(ncl_cap, sizeof(int *));
    val = calloc(nvars + 1, 1);
    int cap = 1 << 16, *buf = malloc(cap * sizeof(int)), len = 0; long id = 0; int x;
    while (fscanf(f, "%d", &x) == 1) {
        if (x == 0) { store(++id, buf, len); len = 0; }
        else { if (abs(x) > nvars) die("cnf literal out of range", x); if (len == cap) die("clause too long", id); buf[len++] = x; }
    }
    if (len != 0 || id != nclauses) die("cnf clause count mismatch", id);
    fclose(f);

    f = fopen(argv[2], "r"); if (!f) die("cannot open proof", 0);
    int *trail = malloc((nvars + 1) * sizeof(int)); long lemmas = 0, last = nclauses; int done = 0;
    char tok[64];
    while (fscanf(f, "%63s", tok) == 1) {
        char *e; long lid = strtol(tok, &e, 10); if (*e || lid <= 0) die("bad line id", lemmas);
        if (fscanf(f, "%63s", tok) != 1) die("truncated line", lid);
        if (tok[0] == 'd' && tok[1] == 0) {
            long d; for (;;) { if (fscanf(f, "%ld", &d) != 1) die("truncated deletion", lid); if (d == 0) break;
                if (d < 0 || d >= ncl_cap || !cl[d]) die("deleting a missing clause", d); free(cl[d]); cl[d] = NULL; }
            continue;
        }
        if (lid <= last) die("lemma id not increasing", lid);
        last = lid; len = 0;
        long v = strtol(tok, &e, 10); if (*e) die("bad literal", lid);
        while (v != 0) { if (v > nvars || -v > nvars) die("lemma literal out of range", lid); if (len == cap) die("lemma too long", lid);
            buf[len++] = (int)v; if (fscanf(f, "%ld", &v) != 1) die("truncated lemma", lid); }
        int nt = 0, conflict = 0;
        for (int i = 0; i < len; i++) { int s = value(buf[i]);
            if (s == 1) { conflict = 1; }                 /* x and -x both in lemma: tautology */
            else if (s == 0) { val[abs(buf[i])] = buf[i] > 0 ? -1 : 1; trail[nt++] = abs(buf[i]); } }
        long h;
        for (;;) { if (fscanf(f, "%ld", &h) != 1) die("truncated hints", lid); if (h == 0) break;
            if (conflict) continue;
            if (h < 0) die("RAT hint not supported", lid);
            if (h >= ncl_cap || !cl[h]) die("hint names a missing clause", lid);
            int *c = cl[h], unit = 0, nonfalse = 0;
            for (int i = 1; i <= c[0]; i++) if (value(c[i]) != -1) { nonfalse++; unit = c[i]; }
            if (nonfalse == 0) conflict = 1;
            else if (nonfalse > 1) die("hint clause is not unit", lid);
            else if (value(unit) == 0) { val[abs(unit)] = unit > 0 ? 1 : -1; trail[nt++] = abs(unit); }
        }
        if (!conflict) die("hints do not give a conflict", lid);
        while (nt) val[trail[--nt]] = 0;
        store(lid, buf, len); lemmas++;
        if (len == 0) { done = 1; break; }
    }
    if (!done) die("empty clause never derived", lemmas);
    printf("VERIFIED %ld lemmas\n", lemmas);
    return 0;
}
