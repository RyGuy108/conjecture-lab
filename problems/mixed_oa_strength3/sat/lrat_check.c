/* Verbatim copy of problems/ordered_ramsey_alt_paths/lrat_check.c (commit ee6e984), used here
 * to check the LRAT proof for the regular-block a = 13 CNF (see ../RESULT.md). */
/* lrat_check.c: a second LRAT proof checker for this problem, written independently of
 * check_lrat.py (different language, data layout and control flow).
 *
 * Build:  gcc -O2 -o lrat_check lrat_check.c
 * Usage:  ./lrat_check formula.cnf proof.lrat
 * Exit 0 and print "s VERIFIED" iff the text LRAT proof derives the empty clause from the
 * DIMACS formula; any malformed input or invalid step exits 1 with a reason on stderr.
 *
 * What it checks:
 * - the CNF header "p cnf V C" and exactly C clauses, each ending in 0; clause i (1-based, in
 *   file order) has id i;
 * - each addition line "id l1 .. lk 0 h1 .. hm 0": id is larger than every id seen so far
 *   (the formula's and earlier additions'), the lemma has no complementary literals, and the
 *   hints prove it: the negation of the lemma is assigned, then the positive hints before the
 *   first negative one are taken in order, each must be an active clause that is unit (one
 *   unassigned literal, the others false; its literal is then assigned) or falsified (the step
 *   is proved; no hint may be satisfied or have two unassigned literals). If no falsified hint
 *   comes, the step must be a RAT step on the pivot l1 (the lemma must not be empty): for
 *   every active clause D containing -l1 there must be exactly one group "-id(D) p1 p2 .." in the hints; the negation of D minus -l1 is
 *   assigned on top (a literal of D already true makes that resolvent a tautology) and the
 *   group's hints must reach a falsified clause in the same way. Groups for other clauses are
 *   an error;
 * - each deletion line "id d i1 .. ik 0" removes active clauses (deleting an inactive id is
 *   an error);
 * - the proof is accepted at the first derived empty clause; reaching end of file without
 *   one is an error.
 * It does not read binary LRAT (the proofs here are text, see subset_sat.py).
 * Like check_lrat.py it is this repo's own code, not an established checker such as drat-trim
 * or cake_lpr, so what it accepts is recorded as computational evidence (AGENTS.md).
 */
#include <stdarg.h>
#include <limits.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef long long i64;

__attribute__((format(printf, 1, 2), noreturn))
static void die(const char *msg, ...) {
    va_list ap;
    va_start(ap, msg);
    fprintf(stderr, "lrat_check: FAIL: ");
    vfprintf(stderr, msg, ap);
    fprintf(stderr, "\n");
    va_end(ap);
    exit(1);
}

/* ---------------------------------------------------------------- input */
typedef struct { FILE *f; char *buf; size_t len, pos; long long line; } reader;

static int rd_byte(reader *r) {
    if (r->pos == r->len) {
        r->len = fread(r->buf, 1, 1 << 20, r->f);
        r->pos = 0;
        if (r->len == 0) return EOF;
    }
    return (unsigned char)r->buf[r->pos++];
}
static int rd_peek(reader *r) {
    int c = rd_byte(r);
    if (c != EOF) r->pos--;
    return c;
}
/* Skip blanks (not newlines). */
static void skip_blank(reader *r) {
    int c;
    while ((c = rd_peek(r)) == ' ' || c == '\t' || c == '\r') rd_byte(r);
}
/* Read one signed integer token on the current line; returns 0 if the next token is not a
 * number (then *ok = 0). */
static long long rd_int(reader *r, int *ok) {
    skip_blank(r);
    int c = rd_peek(r), neg = 0, digits = 0;
    long long v = 0;
    if (c == '-') { neg = 1; rd_byte(r); c = rd_peek(r); }
    while (c >= '0' && c <= '9') {
        rd_byte(r);
        if (v > (LLONG_MAX - 9) / 10) die("number too large on line %lld", (long long)(r->line));
        v = 10 * v + (c - '0');
        digits++;
        c = rd_peek(r);
    }
    *ok = digits > 0 && (c == ' ' || c == '\t' || c == '\r' || c == '\n' || c == EOF);
    return neg ? -v : v;
}
static void rd_eol(reader *r) {
    skip_blank(r);
    int c = rd_byte(r);
    if (c != '\n' && c != EOF) die("trailing text on line %lld", (long long)(r->line));
    r->line++;
}
static void skip_line(reader *r) {
    int c;
    while ((c = rd_byte(r)) != '\n' && c != EOF) {}
    r->line++;
}

/* ---------------------------------------------------------------- clause store */
static int32_t *arena; static size_t arena_len, arena_cap;     /* [len, lit1, ..] blocks */
static i64 *where; static i64 where_cap;                /* id -> offset or -1 */
static i64 max_id;                                          /* largest id ever used */

static void arena_push(int32_t v) {
    if (arena_len == arena_cap) {
        arena_cap = arena_cap ? 2 * arena_cap : (1 << 20);
        arena = realloc(arena, arena_cap * sizeof *arena);
        if (!arena) die("out of memory (arena)");
    }
    arena[arena_len++] = v;
}
static void set_where(i64 id, i64 off) {
    if (id >= where_cap) {
        i64 cap = where_cap ? where_cap : (1 << 20);
        while (cap <= id) cap *= 2;
        where = realloc(where, cap * sizeof *where);
        if (!where) die("out of memory (ids)");
        for (i64 i = where_cap; i < cap; i++) where[i] = -1;
        where_cap = cap;
    }
    where[id] = off;
}
static int32_t *clause_of(i64 id) {
    if (id <= 0 || id >= where_cap || where[id] < 0) return NULL;
    return arena + where[id];
}

/* ---------------------------------------------------------------- assignment */
static int8_t *val; static i64 nvars_cap;   /* val[v]: 0 unassigned, 1 true, -1 false */
static int32_t *trail; static i64 trail_len;

static void ensure_var(i64 v) {
    if (v >= INT32_MAX) die("variable %lld too large", (long long)v);
    if (v >= nvars_cap) {
        i64 cap = nvars_cap ? nvars_cap : 1024;
        while (cap <= v) cap *= 2;
        val = realloc(val, cap);
        trail = realloc(trail, cap * sizeof *trail);
        if (!val || !trail) die("out of memory (vars)");
        memset(val + nvars_cap, 0, cap - nvars_cap);
        nvars_cap = cap;
    }
}
static int lit_value(int32_t l) {       /* 1 true, -1 false, 0 unassigned */
    int32_t v = l > 0 ? l : -l;
    int8_t x = val[v];
    return l > 0 ? x : -x;
}
static void make_true(int32_t l) {
    int32_t v = l > 0 ? l : -l;
    val[v] = l > 0 ? 1 : -1;
    trail[trail_len++] = v;
}
static void undo_to(i64 mark) {
    while (trail_len > mark) val[trail[--trail_len]] = 0;
}

/* Process one hint: 1 = falsified (conflict), 0 = unit (literal assigned); dies otherwise. */
static int use_hint(i64 step, i64 h) {
    int32_t *c = clause_of(h);
    if (!c) die("step %lld: hint %lld is not an active clause", step, h);
    int32_t n = c[0], open = 0, unit = 0;
    for (int32_t i = 1; i <= n; i++) {
        int x = lit_value(c[i]);
        if (x > 0) die("step %lld: hint %lld is satisfied, not unit", step, h);
        if (x == 0) {
            if (open && c[i] != unit) die("step %lld: hint %lld has two unassigned literals", step, h);
            open = 1; unit = c[i];
        }
    }
    if (!open) return 1;
    make_true(unit);
    return 0;
}

int main(int argc, char **argv) {
    if (argc != 3) { fprintf(stderr, "usage: lrat_check formula.cnf proof.lrat\n"); return 2; }
    reader r = {0};
    r.buf = malloc(1 << 20);
    r.line = 1;
    int ok;

    /* --- formula */
    r.f = fopen(argv[1], "rb");
    if (!r.f) die("cannot open formula");
    i64 hv = -1, hc = -1, nclauses = 0;
    for (;;) {
        skip_blank(&r);
        int c = rd_peek(&r);
        if (c == EOF) break;
        if (c == 'c' || c == '\n') { skip_line(&r); continue; }
        if (c == 'p') {
            if (hv >= 0) die("second header on line %lld", (long long)(r.line));
            char word[8] = {0};
            rd_byte(&r); skip_blank(&r);
            for (int i = 0; i < 3; i++) word[i] = (char)rd_byte(&r);
            if (strcmp(word, "cnf")) die("bad header on line %lld", (long long)(r.line));
            hv = rd_int(&r, &ok); if (!ok || hv < 0) die("bad header");
            hc = rd_int(&r, &ok); if (!ok || hc < 0) die("bad header");
            rd_eol(&r);
            ensure_var(hv + 1);
            continue;
        }
        if (hv < 0) die("clause before header on line %lld", (long long)(r.line));
        i64 off = (i64)arena_len;
        arena_push(0);
        for (;;) {
            i64 l = rd_int(&r, &ok);
            if (!ok) die("bad literal on line %lld", (long long)(r.line));
            if (l == 0) break;
            if (l > hv || -l > hv) die("literal %lld beyond header on line %lld", l, r.line);
            arena_push((int32_t)l);
            arena[off]++;
        }
        rd_eol(&r);
        nclauses++;
        set_where(nclauses, off);
    }
    fclose(r.f);
    if (hv < 0 || nclauses != hc) die("formula has %lld clauses, header says %lld", nclauses, hc);
    max_id = nclauses;

    /* --- proof */
    r.f = fopen(argv[2], "rb");
    if (!r.f) die("cannot open proof");
    r.len = r.pos = 0; r.line = 1;
    int32_t *lem = NULL; i64 lem_cap = 0;
    i64 *hint = NULL; i64 hint_cap = 0;
    i64 added = 0, deleted = 0, rat_steps = 0;
    for (;;) {
        skip_blank(&r);
        int c = rd_peek(&r);
        if (c == EOF) break;
        if (c == '\n') { skip_line(&r); continue; }
        i64 id = rd_int(&r, &ok);
        if (!ok || id <= 0) die("bad step id on proof line %lld", (long long)(r.line));
        skip_blank(&r);
        if (rd_peek(&r) == 'd') {
            rd_byte(&r);
            for (;;) {
                i64 d = rd_int(&r, &ok);
                if (!ok || d < 0) die("bad deletion on proof line %lld", (long long)(r.line));
                if (d == 0) break;
                if (!clause_of(d)) die("deletion of inactive clause %lld on line %lld", d, r.line);
                where[d] = -1;
                deleted++;
            }
            rd_eol(&r);
            continue;
        }
        if (id <= max_id) die("step id %lld not above earlier id %lld", id, max_id);
        i64 nl = 0, nh = 0;
        for (;;) {
            i64 l = rd_int(&r, &ok);
            if (!ok) die("bad literal on proof line %lld", (long long)(r.line));
            if (l == 0) break;
            ensure_var(l > 0 ? l : -l);
            if (nl == lem_cap) { lem_cap = lem_cap ? 2 * lem_cap : 64; lem = realloc(lem, lem_cap * sizeof *lem); }
            lem[nl++] = (int32_t)l;
        }
        for (;;) {
            i64 h = rd_int(&r, &ok);
            if (!ok) die("bad hint on proof line %lld", (long long)(r.line));
            if (h == 0) break;
            if (nh == hint_cap) { hint_cap = hint_cap ? 2 * hint_cap : 64; hint = realloc(hint, hint_cap * sizeof *hint); }
            hint[nh++] = h;
        }
        rd_eol(&r);

        /* assign the negation of the lemma */
        undo_to(0);
        for (i64 i = 0; i < nl; i++) {
            int x = lit_value(lem[i]);
            if (x > 0) die("step %lld: lemma has complementary literals", (long long)id);
            if (x == 0) make_true(-lem[i]);
        }
        int proved = 0;
        i64 i = 0;
        for (; i < nh && hint[i] > 0; i++)
            if (use_hint(id, hint[i])) { proved = 1; break; }
        if (!proved) {
            /* no falsified hint: only a RAT step on the pivot lem[0] can prove it */
            if (nl == 0) die("step %lld: hints end without a falsified clause", (long long)id);
            /* RAT on pivot lem[0]: every active clause with -pivot needs one group */
            int32_t piv = lem[0];
            i64 base = trail_len, groups = 0;
            while (i < nh) {
                i64 did = -hint[i++];
                if (did <= 0) die("step %lld: malformed RAT hints", (long long)id);
                int32_t *d = clause_of(did);
                if (!d) die("step %lld: RAT clause %lld is not active", id, did);
                int has = 0, taut = 0;
                for (int32_t k = 1; k <= d[0]; k++) {
                    if (d[k] == -piv) { has = 1; continue; }
                    int x = lit_value(d[k]);
                    if (x > 0) taut = 1;
                    else if (x == 0) make_true(-d[k]);
                }
                if (!has) die("step %lld: RAT group for clause %lld without the pivot", id, did);
                int done = taut;
                for (; i < nh && hint[i] > 0; i++)
                    if (!done && use_hint(id, hint[i])) done = 1;
                if (!done) die("step %lld: RAT group for clause %lld has no conflict", id, did);
                undo_to(base);
                groups++;
            }
            /* count the active clauses containing -pivot; groups must cover each once */
            i64 need = 0;
            for (i64 cid = 1; cid <= max_id && cid < where_cap; cid++) {
                int32_t *d = clause_of(cid);
                if (!d) continue;
                for (int32_t k = 1; k <= d[0]; k++)
                    if (d[k] == -piv) { need++; break; }
            }
            if (groups != need) die("step %lld: %lld RAT groups for the clauses with the negated pivot", id, groups);
            /* the same clause twice would make groups == need with one missing: forbid */
            for (i64 a = 0; a < nh; a++) {
                if (hint[a] >= 0) continue;
                for (i64 b = a + 1; b < nh; b++)
                    if (hint[b] == hint[a]) die("step %lld: repeated RAT group %lld", id, -hint[a]);
            }
            rat_steps++;
        }
        undo_to(0);
        /* store the lemma */
        i64 off = (i64)arena_len;
        arena_push((int32_t)nl);
        for (i64 k = 0; k < nl; k++) arena_push(lem[k]);
        set_where(id, off);
        max_id = id;
        added++;
        if (nl == 0) {
            printf("s VERIFIED: empty clause %lld derived (%lld formula clauses, %lld additions, "
                   "%lld RAT, %lld deletions)\n", (long long)id, (long long)nclauses,
                   (long long)added, (long long)rat_steps, (long long)deleted);
            return 0;
        }
    }
    die("proof ends without the empty clause (%lld additions)", (long long)added);
    return 1;
}
