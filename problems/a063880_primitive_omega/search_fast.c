/*
 * search_fast.c: a C port of search.py (same tree, same B1-B6 tests, same counters).
 *
 * Lists every powerful n with exactly k distinct primes in a class given by the exponent of 2
 * with F(n) = prod sigma(p^e)/(p^e+1) = T (T = 2 unless --target is given). The pruning argument
 * is RESULT.md "Pruning argument"; each test below names its step. The search tree is the one
 * of search.py node for node (same loop order, same refinement rule, same tie-breaking), so the
 * counters "nodes", "refinements", "leaf_tests" and "max_prime_tested" must agree with
 * search.py on every class both can run (checked in test_problem.py and RESULT.md).
 *
 * Exact arithmetic: GMP integers (libgmp.so.10, the system library; gmp.h is not installed
 * here, so the few prototypes used are declared below with the documented mpz_t layout).
 * Primality: exact. Long ranges of candidate primes use a segmented sieve of Eratosthenes,
 * short ones a Miller-Rabin test with the first 12 prime bases, deterministic below
 * 3.18 * 10^23 > 2^64; every candidate fits in 64 bits (the program stops otherwise).
 *
 * Build and run from the repo root:
 *   gcc -O2 -o /tmp/a063880_fast problems/a063880_primitive_omega/search_fast.c -l:libgmp.so.10
 *   /tmp/a063880_fast --k 4 --amin 15 --amax 15            # JSON record on stdout
 *   /tmp/a063880_fast --k 3 --odd --amin 2 --amax 8 --target 7/3
 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

/* ---- the GMP interface used (documented ABI of mpz_t on LP64) ---- */
typedef unsigned long mp_limb_t;
typedef struct {
    int _mp_alloc;
    int _mp_size;
    mp_limb_t *_mp_d;
} mpz_struct;
typedef mpz_struct mpz_t[1];
typedef mpz_struct *mpz_ptr;
typedef const mpz_struct *mpz_srcptr;
void __gmpz_init(mpz_ptr);
void __gmpz_clear(mpz_ptr);
void __gmpz_set(mpz_ptr, mpz_srcptr);
void __gmpz_set_ui(mpz_ptr, unsigned long);
void __gmpz_mul(mpz_ptr, mpz_srcptr, mpz_srcptr);
void __gmpz_mul_ui(mpz_ptr, mpz_srcptr, unsigned long);
void __gmpz_mul_2exp(mpz_ptr, mpz_srcptr, unsigned long);
void __gmpz_add(mpz_ptr, mpz_srcptr, mpz_srcptr);
void __gmpz_add_ui(mpz_ptr, mpz_srcptr, unsigned long);
void __gmpz_sub(mpz_ptr, mpz_srcptr, mpz_srcptr);
void __gmpz_sub_ui(mpz_ptr, mpz_srcptr, unsigned long);
int __gmpz_cmp(mpz_srcptr, mpz_srcptr);
int __gmpz_cmp_ui(mpz_srcptr, unsigned long);
void __gmpz_pow_ui(mpz_ptr, mpz_srcptr, unsigned long);
void __gmpz_fdiv_q(mpz_ptr, mpz_srcptr, mpz_srcptr);
void __gmpz_divexact_ui(mpz_ptr, mpz_srcptr, unsigned long);
int __gmpz_fits_ulong_p(mpz_srcptr);
unsigned long __gmpz_get_ui(mpz_srcptr);
char *__gmpz_get_str(char *, int, mpz_srcptr);
int __gmpz_set_str(mpz_ptr, const char *, int);
#define Z_init __gmpz_init
#define Z_set __gmpz_set
#define Z_seti __gmpz_set_ui
#define Z_mul __gmpz_mul
#define Z_muli __gmpz_mul_ui
#define Z_add __gmpz_add
#define Z_addi __gmpz_add_ui
#define Z_sub __gmpz_sub
#define Z_subi __gmpz_sub_ui
#define Z_cmp __gmpz_cmp
#define Z_cmpi __gmpz_cmp_ui
#define Z_pow __gmpz_pow_ui
#define Z_fdiv __gmpz_fdiv_q
#define Z_sgn(z) (((z)->_mp_size > 0) - ((z)->_mp_size < 0))

typedef unsigned __int128 u128;
typedef uint64_t u64;

static void die(const char *msg) {
    fprintf(stderr, "error: %s\n", msg);
    exit(2);
}

static u64 Z_getu(mpz_srcptr z) {
    if (Z_sgn(z) < 0 || !__gmpz_fits_ulong_p(z)) die("value does not fit in 64 bits");
    return __gmpz_get_ui(z);
}

/* ---- primality: Miller-Rabin with Montgomery multiplication (odd n < 2^64) ---- */
typedef struct {
    u64 n, ninv, r2;
} Mont;
static inline u64 mont_redc(const Mont *m, u128 t) {
    u64 tl = (u64)t;
    u64 q = tl * m->ninv; /* q = t * (-n^-1) mod 2^64 */
    /* t < n^2 and q n < 2^64 n, so t + q n < n (n + 2^64) < 2^128 for n < 2^63 */
    u128 s = t + (u128)q * m->n;
    u64 r = (u64)(s >> 64); /* r < 2n */
    return r >= m->n ? r - m->n : r;
}
static inline u64 mont_mul(const Mont *m, u64 a, u64 b) { return mont_redc(m, (u128)a * b); }
static void mont_init(Mont *m, u64 n) {
    m->n = n;
    u64 inv = n; /* Newton: inverse of n mod 2^64 */
    for (int i = 0; i < 6; i++) inv *= 2 - n * inv;
    m->ninv = (u64)0 - inv;
    u128 r = ((u128)1 << 64) % n; /* R mod n */
    m->r2 = (u64)(r * r % n);     /* R^2 mod n */
}
static inline u64 mont_to(const Mont *m, u64 a) { return mont_mul(m, a % m->n, m->r2); }
static int mr_witness(const Mont *m, u64 b, u64 d, int s) {
    /* returns 1 if b proves n composite */
    u64 n = m->n;
    u64 one = mont_to(m, 1), mone = mont_to(m, n - 1);
    u64 x = one, base = mont_to(m, b);
    u64 dd = d;
    while (dd) {
        if (dd & 1) x = mont_mul(m, x, base);
        base = mont_mul(m, base, base);
        dd >>= 1;
    }
    if (x == one || x == mone) return 0;
    for (int r = 1; r < s; r++) {
        x = mont_mul(m, x, x);
        if (x == mone) return 0;
    }
    return 1;
}
/* Deterministic base sets (Jaeschke 1993; Sorenson-Webster 2015 for the first 12 primes). */
static int is_prime(u64 n) {
    if (n < 2) return 0;
    static const u64 small[13] = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41};
    for (int i = 0; i < 13; i++)
        if (n % small[i] == 0) return n == small[i];
    if (n < 43 * 43) return 1;
    static const u64 B[12] = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37};
    int nb = n < 3474749660383ull ? 6 : n < 341550071728321ull ? 7 : n < 3825123056546413051ull ? 9 : 12;
    if (n >= (1ull << 63)) die("primality test asked for a number >= 2^63");
    u64 d = n - 1;
    int s = 0;
    while (!(d & 1)) {
        d >>= 1;
        s++;
    }
    Mont m;
    mont_init(&m, n);
    for (int i = 0; i < nb; i++)
        if (mr_witness(&m, B[i], d, s)) return 0;
    return 1;
}

/* small primes for the segmented sieve (up to 2^25: ranges up to 2^50) */
#define SP_LIM (1u << 25)
static uint32_t *sp;
static size_t nsp;
static void init_small_primes(void) {
    unsigned char *c = calloc(SP_LIM + 1, 1);
    if (!c) die("memory");
    sp = malloc(sizeof(uint32_t) * 2100000);
    if (!sp) die("memory");
    for (u64 i = 2; i <= SP_LIM; i++) {
        if (c[i]) continue;
        sp[nsp++] = (uint32_t)i;
        for (u64 j = i * i; j <= SP_LIM; j += i) c[j] = 1;
    }
    free(c);
}
static u64 isqrt64(u64 n) {
    if (n < 2) return n;
    u64 r = n, y = (r + 1) / 2; /* Newton iteration on integers */
    while (y < r) {
        r = y;
        y = (r + n / r) / 2;
    }
    return r;
}

/* iterator over the primes in [lo, hi) */
#define SEG 65536
typedef struct {
    u64 lo, hi, cur, seg_lo;
    int sieve;
    unsigned char *buf;
} PIter;
static void sieve_segment(PIter *it) {
    u64 a = it->seg_lo, b = a + SEG;
    if (b > it->hi) b = it->hi;
    memset(it->buf, 1, SEG);
    u64 r = isqrt64(b);
    for (size_t i = 0; i < nsp && sp[i] <= r; i++) {
        u64 p = sp[i];
        u64 st = (a + p - 1) / p * p;
        if (st < p * p) st = p * p;
        for (u64 j = st; j < b; j += p) it->buf[j - a] = 0;
    }
    for (u64 x = a; x < b && x < 2; x++) it->buf[x - a] = 0;
}
static void piter_init(PIter *it, u64 lo, u64 hi) {
    it->lo = lo;
    it->hi = hi;
    it->cur = lo;
    it->buf = NULL;
    it->sieve = 0;
    if (hi > lo && hi - lo > 4096) {
        if (isqrt64(hi) + 1 > SP_LIM) die("range beyond the sieve limit");
        it->sieve = 1;
        it->buf = malloc(SEG);
        if (!it->buf) die("memory");
        it->seg_lo = lo;
        sieve_segment(it);
    }
}
/* returns 0 when exhausted */
static int piter_next(PIter *it, u64 *out) {
    if (!it->sieve) {
        while (it->cur < it->hi) {
            u64 q = it->cur++;
            if (is_prime(q)) {
                *out = q;
                return 1;
            }
        }
        return 0;
    }
    while (it->cur < it->hi) {
        if (it->cur >= it->seg_lo + SEG) {
            it->seg_lo += SEG;
            sieve_segment(it);
        }
        u64 q = it->cur++;
        if (it->buf[q - it->seg_lo]) {
            *out = q;
            return 1;
        }
    }
    return 0;
}
static void piter_free(PIter *it) { free(it->buf); }

/* ---- f(p, e) = sigma(p^e)/(p^e+1), unreduced, with a direct-mapped cache ---- */
#define FC_BITS 20
typedef struct {
    u64 p;
    int e;
    mpz_t a, b;
} FEnt;
static FEnt *fc;
static void f_get(u64 p, int e, mpz_srcptr *a, mpz_srcptr *b) {
    u64 h = (p * 0x9E3779B97F4A7C15ull + (u64)e * 0xC2B2AE3D27D4EB4Full) >> (64 - FC_BITS);
    FEnt *x = &fc[h];
    if (x->p != p || x->e != e) {
        mpz_t t;
        Z_init(t);
        Z_seti(t, p);
        Z_pow(x->b, t, (unsigned long)e); /* p^e */
        Z_muli(x->a, x->b, p);            /* p^(e+1) */
        Z_subi(x->a, x->a, 1);
        __gmpz_divexact_ui(x->a, x->a, p - 1);
        Z_addi(x->b, x->b, 1);
        __gmpz_clear(t);
        x->p = p;
        x->e = e;
    }
    *a = x->a;
    *b = x->b;
}
/* slack_key = (p^(e+1)-1)//(p+1) (heuristic: which cell to split) */
static void slack_key(mpz_ptr out, u64 p, int e) {
    mpz_t t;
    Z_init(t);
    Z_seti(t, p);
    Z_pow(out, t, (unsigned long)(e + 1));
    Z_subi(out, out, 1);
    Z_seti(t, p + 1);
    Z_fdiv(out, out, t);
    __gmpz_clear(t);
}
static int min_slack(const u64 *cp, const int *ce, int nc) {
    mpz_t best, cur;
    Z_init(best);
    Z_init(cur);
    int bi = 0;
    slack_key(best, cp[0], ce[0]);
    for (int i = 1; i < nc; i++) {
        slack_key(cur, cp[i], ce[i]);
        if (Z_cmp(cur, best) < 0) { /* strict: the first minimum wins, as Python's min */
            Z_set(best, cur);
            bi = i;
        }
    }
    __gmpz_clear(best);
    __gmpz_clear(cur);
    return bi;
}

/* ---- search state ---- */
typedef struct {
    int n;
    u64 p[8];
    int e[8];
} Exps;
typedef struct {
    int n;
    u64 p[8];
    int e[8];
} Cells;

static int K;
static mpz_t TN, TD;
static u64 nodes, leaf_tests, refinements, max_prime;
static int nsol;
static char sols[64][512];

#define NW 40
typedef struct {
    mpz_t w[NW];
} Work;
static Work *work[100000];
static Work *W(int depth) {
    if (depth >= 100000) die("recursion too deep");
    if (!work[depth]) {
        work[depth] = malloc(sizeof(Work));
        for (int i = 0; i < NW; i++) Z_init(work[depth]->w[i]);
    }
    return work[depth];
}

static void setu128(mpz_ptr z, u128 v) {
    Z_seti(z, (unsigned long)(v >> 64));
    __gmpz_mul_2exp(z, z, 64);
    Z_addi(z, z, (unsigned long)v);
}

static void record(const Exps *ex) {
    /* exact check: prod f = TN/TD and every exponent >= 2 and k primes */
    mpz_t pn, pd, l, r;
    Z_init(pn);
    Z_init(pd);
    Z_init(l);
    Z_init(r);
    Z_seti(pn, 1);
    Z_seti(pd, 1);
    if (ex->n != K) die("solution with the wrong number of primes");
    for (int i = 0; i < ex->n; i++) {
        mpz_srcptr a, b;
        if (ex->e[i] < 2) die("exponent below 2");
        f_get(ex->p[i], ex->e[i], &a, &b);
        Z_mul(pn, pn, a);
        Z_mul(pd, pd, b);
    }
    Z_mul(l, pn, TD);
    Z_mul(r, TN, pd);
    if (Z_cmp(l, r) != 0) die("recorded a non-solution");
    /* sort by prime and print as JSON object */
    Exps s = *ex;
    for (int i = 0; i < s.n; i++)
        for (int j = i + 1; j < s.n; j++)
            if (s.p[j] < s.p[i]) {
                u64 tp = s.p[i];
                s.p[i] = s.p[j];
                s.p[j] = tp;
                int te = s.e[i];
                s.e[i] = s.e[j];
                s.e[j] = te;
            }
    if (nsol < 64) {
        char *o = sols[nsol];
        int len = sprintf(o, "{");
        for (int i = 0; i < s.n; i++)
            len += sprintf(o + len, "%s\"%llu\": %d", i ? ", " : "", (unsigned long long)s.p[i], s.e[i]);
        sprintf(o + len, "}");
    }
    nsol++;
    __gmpz_clear(pn);
    __gmpz_clear(pd);
    __gmpz_clear(l);
    __gmpz_clear(r);
}

static void exps_add(Exps *d, const Exps *s, u64 p, int e) {
    *d = *s;
    d->p[d->n] = p;
    d->e[d->n] = e;
    d->n++;
}

/* B6: all primes fixed, exponents of cells free in [E_i, inf), target tn/td */
static void box_solve(const Exps *fixed, const Cells *cells, mpz_srcptr tn, mpz_srcptr td, int depth) {
    Work *wk = W(depth);
    mpz_ptr lo_n = wk->w[0], lo_d = wk->w[1], sup_n = wk->w[2], sup_d = wk->w[3], t1 = wk->w[4], t2 = wk->w[5];
    mpz_ptr ntn = wk->w[6], ntd = wk->w[7];
    Z_seti(lo_n, 1);
    Z_seti(lo_d, 1);
    Z_seti(sup_n, 1);
    Z_seti(sup_d, 1);
    for (int i = 0; i < cells->n; i++) {
        mpz_srcptr a, b;
        f_get(cells->p[i], cells->e[i], &a, &b);
        Z_mul(lo_n, lo_n, a);
        Z_mul(lo_d, lo_d, b);
        Z_muli(sup_n, sup_n, cells->p[i]);
        Z_muli(sup_d, sup_d, cells->p[i] - 1);
    }
    Z_mul(t1, lo_n, td);
    Z_mul(t2, tn, lo_d);
    if (Z_cmp(t1, t2) > 0) return;
    Z_mul(t1, sup_n, td);
    Z_mul(t2, tn, sup_d);
    if (Z_cmp(t1, t2) <= 0) return;
    if (cells->n == 1) {
        u64 p = cells->p[0];
        int e = cells->e[0];
        mpz_srcptr a, b;
        for (;;) { /* terminates: f(p, e) increases to L(p) > target */
            f_get(p, e, &a, &b);
            Z_mul(t1, a, td);
            Z_mul(t2, tn, b);
            if (Z_cmp(t1, t2) >= 0) break;
            e++;
        }
        if (Z_cmp(t1, t2) == 0) {
            Exps s;
            exps_add(&s, fixed, p, e);
            record(&s);
        }
        return;
    }
    int i = min_slack(cells->p, cells->e, cells->n);
    u64 p = cells->p[i];
    int e0 = cells->e[i];
    mpz_srcptr a, b;
    f_get(p, e0, &a, &b);
    Exps fe;
    exps_add(&fe, fixed, p, e0);
    Cells c2;
    c2.n = 0;
    for (int j = 0; j < cells->n; j++)
        if (j != i) {
            c2.p[c2.n] = cells->p[j];
            c2.e[c2.n] = cells->e[j];
            c2.n++;
        }
    Z_mul(ntn, tn, b);
    Z_mul(ntd, td, a);
    box_solve(&fe, &c2, ntn, ntd, depth + 1);
    Cells c3 = *cells;
    c3.e[i] = e0 + 1;
    box_solve(fixed, &c3, tn, td, depth + 1);
}

static void dfs(const Exps *ex, mpz_srcptr fn, mpz_srcptr fd, const Cells *cells, u64 last, int m, int depth) {
    nodes++;
    Work *wk = W(depth);
    mpz_ptr pl_n = wk->w[0], pl_d = wk->w[1], ps_n = wk->w[2], ps_d = wk->w[3];
    mpz_ptr xn = wk->w[4], xd = wk->w[5], nn = wk->w[6], nd = wk->w[7], ra = wk->w[8], rb = wk->w[9];
    mpz_ptr t1 = wk->w[10], t2 = wk->w[11], t3 = wk->w[12], cfn = wk->w[13], cfd = wk->w[14];
    mpz_ptr qz = wk->w[15], qa = wk->w[16], qb = wk->w[17], ctn = wk->w[18], ctd = wk->w[19];
    if (m == 0) {
        if (cells->n == 0) {
            leaf_tests++;
            Z_mul(t1, fn, TD);
            Z_mul(t2, TN, fd);
            if (Z_cmp(t1, t2) == 0) record(ex);
        } else {
            Z_mul(ctn, TN, fd);
            Z_mul(ctd, TD, fn);
            box_solve(ex, cells, ctn, ctd, depth + 1);
        }
        return;
    }
    Z_set(pl_n, fn);
    Z_set(pl_d, fd);
    Z_set(ps_n, fn);
    Z_set(ps_d, fd);
    for (int i = 0; i < cells->n; i++) {
        mpz_srcptr a, b;
        f_get(cells->p[i], cells->e[i], &a, &b);
        Z_mul(pl_n, pl_n, a);
        Z_mul(pl_d, pl_d, b);
        Z_muli(ps_n, ps_n, cells->p[i]);
        Z_muli(ps_d, ps_d, cells->p[i] - 1);
    }
    /* B1 */
    Z_mul(t1, pl_n, TD);
    Z_mul(t2, TN, pl_d);
    if (Z_cmp(t1, t2) >= 0) return;
    Z_mul(xn, TN, pl_d); /* R_max = xn/xd */
    Z_mul(xd, TD, pl_n);
    if (cells->n) {
        Z_mul(t1, ps_n, TD);
        Z_mul(t2, TN, ps_d);
        if (Z_cmp(t1, t2) == 0) die("closure: P_sup = T with primes left");
        Z_mul(nn, TN, ps_d); /* R_min = nn/nd */
        Z_mul(nd, TD, ps_n);
        Z_sub(ra, nn, nd);
        Z_sub(rb, xn, xd);
        int refine = Z_sgn(ra) <= 0;
        if (!refine && m >= 2) { /* rb*nd > 2*ra*xd */
            Z_mul(t1, rb, nd);
            Z_mul(t2, ra, xd);
            Z_muli(t2, t2, 2);
            refine = Z_cmp(t1, t2) > 0;
        }
        if (!refine && m == 1) { /* nd*rb - xd*ra > 6*ra*rb */
            Z_mul(t1, nd, rb);
            Z_mul(t2, xd, ra);
            Z_sub(t1, t1, t2);
            Z_mul(t3, ra, rb);
            Z_muli(t3, t3, 6);
            refine = Z_cmp(t1, t3) > 0;
        }
        if (refine) { /* B5 */
            refinements++;
            int i = min_slack(cells->p, cells->e, cells->n);
            u64 p = cells->p[i];
            int e0 = cells->e[i];
            mpz_srcptr a, b;
            f_get(p, e0, &a, &b);
            Exps e2;
            exps_add(&e2, ex, p, e0);
            Cells c2;
            c2.n = 0;
            for (int j = 0; j < cells->n; j++)
                if (j != i) {
                    c2.p[c2.n] = cells->p[j];
                    c2.e[c2.n] = cells->e[j];
                    c2.n++;
                }
            Z_mul(cfn, fn, a);
            Z_mul(cfd, fd, b);
            dfs(&e2, cfn, cfd, &c2, last, m, depth + 1);
            Cells c3 = *cells;
            c3.e[i] = e0 + 1;
            dfs(ex, fn, fd, &c3, last, m, depth + 1);
            return;
        }
    } else {
        Z_set(nn, xn);
        Z_set(nd, xd);
        Z_sub(ra, nn, nd);
        Z_set(rb, ra);
    }
    if (m == 1) {
        /* B3: 1/rho_max - 1 < s < 1/rho_min + 1 */
        Z_fdiv(t1, xd, rb);
        u64 lo_s = Z_getu(t1);
        lo_s = lo_s >= 1 ? lo_s - 1 : 0;
        if (lo_s < last + 1) lo_s = last + 1;
        Z_fdiv(t1, nd, ra);
        u64 hi_s = Z_getu(t1) + 2;
        for (u64 s = lo_s; s <= hi_s; s++) {
            /* s*rb > xd - rb and s*ra < nd + ra */
            Z_muli(t1, rb, s);
            Z_sub(t2, xd, rb);
            if (Z_cmp(t1, t2) <= 0) continue;
            Z_muli(t1, ra, s);
            Z_add(t2, nd, ra);
            if (Z_cmp(t1, t2) >= 0) continue;
            if (!is_prime(s)) continue;
            if (s > max_prime) max_prime = s;
            Cells c2 = *cells;
            c2.p[c2.n] = s;
            c2.e[c2.n] = 2;
            c2.n++;
            if (cells->n) {
                Z_mul(ctn, TN, fd);
                Z_mul(ctd, TD, fn);
                box_solve(ex, &c2, ctn, ctd, depth + 1);
            } else {
                box_solve(ex, &c2, nn, nd, depth + 1);
            }
        }
        return;
    }
    /* m >= 2. B2: next prime q has f(q,2) < R_max and L(q)^m > R_min. */
    Z_fdiv(t1, xd, rb);
    u64 q = Z_getu(t1);
    q = q >= 1 ? q - 1 : 0;
    if (q < last + 1) q = last + 1;
    for (;;) { /* while (q^2+q+1)*xd >= xn*(q^2+1): q += 1 */
        if (q >= (1ull << 62)) die("q too large");
        u128 q2 = (u128)q * q;
        setu128(qa, q2 + q + 1);
        setu128(qb, q2 + 1);
        Z_mul(t1, qa, xd);
        Z_mul(t2, xn, qb);
        if (Z_cmp(t1, t2) < 0) break;
        q++;
    }
    /* condition C(q): q^m*nd > nn*(q-1)^m, true on a down-set of q; find the first q failing */
#define CQ(Q)                                    \
    (Z_seti(qz, (Q)), Z_pow(t1, qz, m), Z_mul(t1, t1, nd), Z_seti(qz, (Q) - 1), Z_pow(t2, qz, m), \
     Z_mul(t2, t2, nn), Z_cmp(t1, t2) > 0)
    u64 qend;
    if (!CQ(q)) {
        qend = q;
    } else {
        u64 lo = q, step = 1, hi;
        for (;;) { /* lo satisfies C */
            hi = lo + step;
            if (hi >= (1ull << 62)) die("q range too large");
            if (!CQ(hi)) break;
            lo = hi;
            step *= 2;
        }
        while (hi - lo > 1) {
            u64 mid = lo + (hi - lo) / 2;
            if (CQ(mid))
                lo = mid;
            else
                hi = mid;
        }
        qend = hi;
    }
    PIter it;
    piter_init(&it, q, qend);
    u64 qq;
    while (piter_next(&it, &qq)) {
        if (qq > max_prime) max_prime = qq;
        /* q*xd > xn*(q-1) ? (L(q) > R_max) */
        Z_muli(t1, xd, qq);
        Z_muli(t2, xn, qq - 1);
        if (Z_cmp(t1, t2) > 0) { /* B4 */
            int e = 2;
            for (;;) {
                mpz_srcptr a, b;
                f_get(qq, e, &a, &b);
                Z_mul(t1, a, xd);
                Z_mul(t2, xn, b);
                if (Z_cmp(t1, t2) >= 0) break;
                Exps e2;
                exps_add(&e2, ex, qq, e);
                Z_mul(cfn, fn, a);
                Z_mul(cfd, fd, b);
                dfs(&e2, cfn, cfd, cells, qq, m - 1, depth + 1);
                e++;
            }
        } else {
            Cells c2 = *cells;
            c2.p[c2.n] = qq;
            c2.e[c2.n] = 2;
            c2.n++;
            dfs(ex, fn, fd, &c2, qq, m - 1, depth + 1);
        }
    }
    piter_free(&it);
}

int main(int argc, char **argv) {
    int k = 3, odd = 0, amin = 2, amax = 0;
    const char *target = "2";
    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "--k") && i + 1 < argc)
            k = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--odd"))
            odd = 1;
        else if (!strcmp(argv[i], "--amin") && i + 1 < argc)
            amin = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--amax") && i + 1 < argc)
            amax = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--target") && i + 1 < argc)
            target = argv[++i];
        else
            die("usage: --k K [--odd] [--amin A --amax B] [--target N/D]");
    }
    if (k < 1 || k > 7) die("k out of range");
    K = k;
    Z_init(TN);
    Z_init(TD);
    {
        char buf[4096];
        if (strlen(target) >= sizeof buf) die("bad target");
        strcpy(buf, target);
        char *sl = strchr(buf, '/');
        if (sl) *sl = 0;
        if (__gmpz_set_str(TN, buf, 10) != 0) die("bad target");
        if (sl) {
            if (__gmpz_set_str(TD, sl + 1, 10) != 0) die("bad target");
        } else {
            Z_seti(TD, 1);
        }
        if (Z_sgn(TN) <= 0 || Z_sgn(TD) <= 0) die("bad target");
    }
    fc = calloc((size_t)1 << FC_BITS, sizeof(FEnt));
    for (size_t i = 0; i < ((size_t)1 << FC_BITS); i++) {
        Z_init(fc[i].a);
        Z_init(fc[i].b);
        fc[i].e = -1;
    }
    init_small_primes();
    struct timespec t0, t1;
    clock_gettime(CLOCK_MONOTONIC, &t0);
    Exps ex = {0};
    Cells c = {0};
    mpz_t fn, fd;
    Z_init(fn);
    Z_init(fd);
    if (odd) {
        Z_seti(fn, 1);
        Z_seti(fd, 1);
        dfs(&ex, fn, fd, &c, 2, k, 0);
    }
    int na = 0;
    if (amax)
        for (int a = amin; a <= amax; a++) {
            mpz_srcptr A, B;
            f_get(2, a, &A, &B);
            Z_set(fn, A);
            Z_set(fd, B);
            Exps e2;
            exps_add(&e2, &ex, 2, a);
            dfs(&e2, fn, fd, &c, 2, k - 1, 0);
            na++;
        }
    clock_gettime(CLOCK_MONOTONIC, &t1);
    double secs = (t1.tv_sec - t0.tv_sec) + 1e-9 * (t1.tv_nsec - t0.tv_nsec);
    long isecs = (long)(secs + 0.5);
    if (isecs < 1) isecs = 1;
    printf("{\"k\": %d, \"target\": \"%s\", \"two_exponents\": [", k, target);
    if (amax)
        for (int a = amin; a <= amax; a++) printf("%s%d", a > amin ? ", " : "", a);
    printf("], \"odd\": %s, \"solutions\": [", odd ? "true" : "false");
    for (int i = 0; i < nsol && i < 64; i++) printf("%s%s", i ? ", " : "", sols[i]);
    printf("], \"nodes\": %llu, \"leaf_tests\": %llu, \"refinements\": %llu, \"max_prime_tested\": %llu, "
           "\"seconds\": %ld, \"program\": \"search_fast.c\"}\n",
           (unsigned long long)nodes, (unsigned long long)leaf_tests, (unsigned long long)refinements,
           (unsigned long long)max_prime, isecs);
    return nsol > 64 ? 3 : 0;
}
