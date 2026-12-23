/*
 * Reviewer's separate branch and bound for problems/a063880_primitive_omega (account D review).
 * A C version of class BB in a063880_primitive_omega_check.py (same tree, same counters), written
 * for the classes that are too slow in Python (k = 4 with v_2 = 14, 15, 16; k = 5 with v_2 = 7).
 * Own code; no file of problems/ is included or read.
 *
 * Lists every n = prod p_i^e_i with p_1 < ... < p_k primes, every e_i >= 2, in a class given by
 * the exponent of 2, with F(n) = prod sigma(p^e)/(p^e+1) = T (T = 2 unless --target N/D).
 * Exponents of odd primes are not bounded: an item (p, e, tail) with tail = 1 stands for every
 * exponent >= e, and its factor lies in [f(p, e), p/(p-1)).
 *
 * Exact arithmetic: GMP integers for every comparison. Primality of a 64-bit candidate:
 * trial division by the primes below 100, then Miller-Rabin with the bases 2..37 (the first 12
 * primes), which is a proof for every n < 3.18 * 10^23 (Sorenson and Webster, Math. Comp. 86
 * (2017)); long ranges use a sieve of Eratosthenes. The program stops with an error (exit 2) if
 * a last-prime candidate does not fit in 64 bits or a next-prime candidate reaches 2^62, if a
 * closure (supremum exactly T with primes left)
 * is met, or if a recorded solution fails the final exact test. Nothing is cut by a cap.
 *
 * Needs GMP (gmp.h and libgmp). On the review machine (macOS, Apple clang) gmp.h is NOT on the
 * default include path: a plain `cc file.c -lgmp` fails with "gmp.h file not found". Build with
 * the Homebrew paths (checked: /opt/homebrew/include/gmp.h exists there):
 *   cc -O2 -I/opt/homebrew/include -L/opt/homebrew/lib \
 *      -o OUT/a063880_check docs/review-d/a063880_primitive_omega_check.c -lgmp
 * (OUT = any scratch folder; on Linux with libgmp-dev: cc -O2 -o OUT/a063880_check FILE -lgmp).
 * Run:
 *   OUT/a063880_check --k 4 --amin 15 --amax 15
 *   OUT/a063880_check --k 3 --odd --amin 2 --amax 12
 *
 * 2026-12-23, two changes needed for k = 4, v_2 = 16 (counters of smaller classes unchanged):
 * (1) in the last-prime branch a window bound 1/(R_min - 1) that does not fit in 64 bits no
 * longer stops the program when the node still has an open exponent cell; such a node is split
 * (always a valid partition), exactly what the "window longer than 8" rule did already;
 * (2) last-prime candidates may use the full 64 bits (before: 63); the Miller-Rabin code works
 * for every 64-bit n because products are formed in 128 bits.
 */
#include <gmp.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

typedef unsigned __int128 u128;
typedef uint64_t u64;

static void die(const char *msg) {
    fprintf(stderr, "error: %s\n", msg);
    exit(2);
}

/* ---------- primality of 64-bit numbers ---------- */
static u64 mulmod(u64 a, u64 b, u64 n) { return (u64)((u128)a * b % n); }
static u64 powmod(u64 a, u64 d, u64 n) {
    u64 r = 1;
    a %= n;
    while (d) {
        if (d & 1) r = mulmod(r, a, n);
        a = mulmod(a, a, n);
        d >>= 1;
    }
    return r;
}
static const u64 SMALL[25] = {2,  3,  5,  7,  11, 13, 17, 19, 23, 29, 31, 37, 41,
                              43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97};
static int is_prime(u64 n) {
    if (n < 2) return 0;
    for (int i = 0; i < 25; i++)
        if (n % SMALL[i] == 0) return n == SMALL[i];
    if (n < 101 * 101) return 1;
    u64 d = n - 1;
    int s = 0;
    while (!(d & 1)) {
        d >>= 1;
        s++;
    }
    for (int i = 0; i < 12; i++) {
        u64 x = powmod(SMALL[i], d, n);
        if (x == 1 || x == n - 1) continue;
        int composite = 1;
        for (int r = 1; r < s; r++) {
            x = mulmod(x, x, n);
            if (x == n - 1) {
                composite = 0;
                break;
            }
        }
        if (composite) return 0;
    }
    return 1;
}

/* base primes for sieving ranges that end below 2^48 */
#define BASE_LIMIT (1u << 24)
static uint32_t *base_primes;
static size_t n_base;
static void init_base(void) {
    unsigned char *c = calloc((size_t)BASE_LIMIT + 1, 1);
    base_primes = malloc(sizeof(uint32_t) * 1200000);
    if (!c || !base_primes) die("memory");
    for (u64 i = 2; i <= BASE_LIMIT; i++) {
        if (c[i]) continue;
        if (n_base >= 1200000) die("base prime table too small");
        base_primes[n_base++] = (uint32_t)i;
        for (u64 j = i * i; j <= BASE_LIMIT; j += i) c[j] = 1;
    }
    free(c);
}

/* ---------- f(p, e) = sigma(p^e) / (p^e + 1) ---------- */
static void f_get(mpz_t a, mpz_t b, u64 p, int e) {
    mpz_ui_pow_ui(b, p, (unsigned long)e);
    mpz_mul_ui(a, b, p);
    mpz_sub_ui(a, a, 1);
    mpz_divexact_ui(a, a, p - 1);
    mpz_add_ui(b, b, 1);
}

typedef struct {
    int n;
    u64 p[8];
    int e[8];
    int tail[8];
} Items;

static int K;
static mpz_t TN, TD;
static u64 nodes, splits, max_prime;
static int nsol;

#define NW 24
#define MAXDEPTH 20000
typedef struct {
    mpz_t w[NW];
} Work;
static Work *pool[MAXDEPTH];
static Work *W(int depth) {
    if (depth >= MAXDEPTH) die("recursion too deep");
    if (!pool[depth]) {
        pool[depth] = malloc(sizeof(Work));
        if (!pool[depth]) die("memory");
        for (int i = 0; i < NW; i++) mpz_init(pool[depth]->w[i]);
    }
    return pool[depth];
}

static void record(const Items *it) {
    /* final exact test, sigma as a plain sum of powers */
    mpz_t num, den, s, pw, l, r;
    mpz_inits(num, den, s, pw, l, r, NULL);
    mpz_set_ui(num, 1);
    mpz_set_ui(den, 1);
    if (it->n != K) die("solution with the wrong number of primes");
    for (int i = 0; i < it->n; i++) {
        if (it->e[i] < 2 || it->tail[i] || !is_prime(it->p[i])) die("recorded a non-candidate");
        mpz_set_ui(s, 0);
        mpz_set_ui(pw, 1);
        for (int j = 0; j <= it->e[i]; j++) {
            mpz_add(s, s, pw);
            if (j < it->e[i]) mpz_mul_ui(pw, pw, it->p[i]);
        }
        mpz_add_ui(pw, pw, 1);
        mpz_mul(num, num, s);
        mpz_mul(den, den, pw);
    }
    mpz_mul(l, num, TD);
    mpz_mul(r, TN, den);
    if (mpz_cmp(l, r) != 0) die("recorded a non-solution");
    printf("solution:");
    for (int i = 0; i < it->n; i++) printf(" %llu^%d", (unsigned long long)it->p[i], it->e[i]);
    printf("\n");
    nsol++;
    mpz_clears(num, den, s, pw, l, r, NULL);
}

/* index of the tail item with the smallest p^e (first one on ties) */
static int pick_tail(const Items *it) {
    mpz_t best, cur;
    mpz_inits(best, cur, NULL);
    int bi = -1;
    for (int i = 0; i < it->n; i++) {
        if (!it->tail[i]) continue;
        mpz_ui_pow_ui(cur, it->p[i], (unsigned long)it->e[i]);
        if (bi < 0 || mpz_cmp(cur, best) < 0) {
            mpz_set(best, cur);
            bi = i;
        }
    }
    mpz_clears(best, cur, NULL);
    if (bi < 0) die("no tail item to split");
    return bi;
}

/* all primes chosen; items with tail = 0 are already divided out of un/ud:
 * find exponents >= e_i of the tail items with prod f(p_i, .) = un/ud */
static void exponents(const Items *it, mpz_srcptr un, mpz_srcptr ud, int depth) {
    Work *wk = W(depth);
    mpz_ptr ln = wk->w[0], ld = wk->w[1], hn = wk->w[2], hd = wk->w[3], t1 = wk->w[4], t2 = wk->w[5];
    mpz_ptr a = wk->w[6], b = wk->w[7], nun = wk->w[8], nud = wk->w[9];
    int nt = 0, last_tail = -1;
    for (int i = 0; i < it->n; i++)
        if (it->tail[i]) {
            nt++;
            last_tail = i;
        }
    if (nt == 0) {
        if (mpz_cmp(un, ud) == 0) record(it);
        return;
    }
    if (nt == 1) {
        /* f(p, e) = U/V  <=>  p^e (pV - (p-1)U) = (p-1)U + V */
        u64 p = it->p[last_tail];
        mpz_mul_ui(t1, ud, p);
        mpz_mul_ui(t2, un, p - 1);
        mpz_sub(t1, t1, t2); /* den */
        if (mpz_sgn(t1) <= 0) return;
        mpz_add(t2, t2, ud); /* num */
        if (!mpz_divisible_p(t2, t1)) return;
        mpz_divexact(t2, t2, t1);
        int e = 0;
        while (mpz_divisible_ui_p(t2, p)) {
            mpz_divexact_ui(t2, t2, p);
            e++;
        }
        if (mpz_cmp_ui(t2, 1) == 0 && e >= it->e[last_tail]) {
            Items s = *it;
            s.e[last_tail] = e;
            s.tail[last_tail] = 0;
            record(&s);
        }
        return;
    }
    mpz_set_ui(ln, 1);
    mpz_set_ui(ld, 1);
    mpz_set_ui(hn, 1);
    mpz_set_ui(hd, 1);
    for (int i = 0; i < it->n; i++) {
        if (!it->tail[i]) continue;
        f_get(a, b, it->p[i], it->e[i]);
        mpz_mul(ln, ln, a);
        mpz_mul(ld, ld, b);
        mpz_mul_ui(hn, hn, it->p[i]);
        mpz_mul_ui(hd, hd, it->p[i] - 1);
    }
    mpz_mul(t1, ln, ud);
    mpz_mul(t2, un, ld);
    if (mpz_cmp(t1, t2) > 0) return; /* every admissible product exceeds U/V */
    mpz_mul(t1, hn, ud);
    mpz_mul(t2, un, hd);
    if (mpz_cmp(t1, t2) <= 0) return; /* every admissible product is below U/V */
    int i = pick_tail(it);
    Items x = *it;
    x.tail[i] = 0; /* exponent exactly e */
    f_get(a, b, it->p[i], it->e[i]);
    mpz_mul(nun, un, b);
    mpz_mul(nud, ud, a);
    exponents(&x, nun, nud, depth + 1);
    Items y = *it;
    y.e[i] = it->e[i] + 1; /* exponent >= e + 1 */
    exponents(&y, un, ud, depth + 1);
}

static void leaf(const Items *it, int depth) {
    Work *wk = W(depth);
    mpz_ptr en = wk->w[0], ed = wk->w[1], a = wk->w[2], b = wk->w[3], un = wk->w[4], ud = wk->w[5];
    mpz_set_ui(en, 1);
    mpz_set_ui(ed, 1);
    for (int i = 0; i < it->n; i++) {
        if (it->tail[i]) continue;
        f_get(a, b, it->p[i], it->e[i]);
        mpz_mul(en, en, a);
        mpz_mul(ed, ed, b);
    }
    mpz_mul(un, TN, ed);
    mpz_mul(ud, TD, en);
    exponents(it, un, ud, depth + 1);
}

static void node(const Items *it, u64 last, int m, int depth);

static void split(const Items *it, u64 last, int m, int depth) {
    splits++;
    int i = pick_tail(it);
    Items x = *it;
    x.tail[i] = 0;
    node(&x, last, m, depth + 1);
    Items y = *it;
    y.e[i] = it->e[i] + 1;
    node(&y, last, m, depth + 1);
}

static void set_u128(mpz_ptr z, u128 v) {
    mpz_set_ui(z, (unsigned long)(v >> 64));
    mpz_mul_2exp(z, z, 64);
    mpz_add_ui(z, z, (unsigned long)v);
}

static u64 get_u64(mpz_srcptr z) {
    if (mpz_sgn(z) < 0 || mpz_sizeinbase(z, 2) > 64) die("candidate prime does not fit in 64 bits");
    return mpz_get_ui(z);
}

static void node(const Items *it, u64 last, int m, int depth) {
    nodes++;
    if (m == 0) {
        leaf(it, depth + 1);
        return;
    }
    Work *wk = W(depth);
    mpz_ptr ln = wk->w[0], ld = wk->w[1], hn = wk->w[2], hd = wk->w[3];
    mpz_ptr xn = wk->w[4], xd = wk->w[5], yn = wk->w[6], yd = wk->w[7], dx = wk->w[8], dy = wk->w[9];
    mpz_ptr t1 = wk->w[10], t2 = wk->w[11], a = wk->w[12], b = wk->w[13], qa = wk->w[14], qb = wk->w[15];
    int tails = 0;
    mpz_set_ui(ln, 1);
    mpz_set_ui(ld, 1);
    mpz_set_ui(hn, 1);
    mpz_set_ui(hd, 1);
    for (int i = 0; i < it->n; i++) {
        f_get(a, b, it->p[i], it->e[i]);
        mpz_mul(ln, ln, a);
        mpz_mul(ld, ld, b);
        if (it->tail[i]) {
            tails = 1;
            mpz_mul_ui(hn, hn, it->p[i]);
            mpz_mul_ui(hd, hd, it->p[i] - 1);
        } else {
            mpz_mul(hn, hn, a);
            mpz_mul(hd, hd, b);
        }
    }
    /* the m missing factors are each > 1 and the present product is >= lo */
    mpz_mul(t1, ln, TD);
    mpz_mul(t2, TN, ld);
    if (mpz_cmp(t1, t2) >= 0) return;
    mpz_mul(xn, TN, ld); /* R_max = T / lo */
    mpz_mul(xd, TD, ln);
    if (tails) {
        mpz_mul(t1, hn, TD);
        mpz_mul(t2, TN, hd);
        int c = mpz_cmp(t1, t2); /* sign of hi - T */
        if (c == 0) die("closure: supremum equals the target with primes left");
        if (c > 0) {
            split(it, last, m, depth);
            return;
        }
        mpz_mul(yn, TN, hd); /* R_min = T / hi */
        mpz_mul(yd, TD, hn);
    } else {
        mpz_set(yn, xn);
        mpz_set(yd, xd);
    }
    mpz_sub(dx, xn, xd);
    mpz_sub(dy, yn, yd);
    mpz_fdiv_q(t1, xd, dx); /* a missing prime q has 1/(q+1) < R_max - 1 */
    u64 first = get_u64(t1);
    if (first < last + 1) first = last + 1;
    if (m == 1) {
        mpz_cdiv_q(t1, yd, dy); /* s < 1/(R_min - 1) + 1 */
        if (tails && mpz_sizeinbase(t1, 2) > 64) { /* window far longer than 8: split, as below */
            split(it, last, m, depth);
            return;
        }
        u64 s_hi = get_u64(t1);
        if (s_hi > UINT64_MAX - 2) die("last-prime window ends at 2^64");
        if (tails && s_hi > first && s_hi - first > 8) {
            split(it, last, m, depth);
            return;
        }
        for (u64 s = first; s <= s_hi; s++) {
            if (!is_prime(s)) continue;
            if (s > max_prime) max_prime = s;
            Items x = *it;
            x.p[x.n] = s;
            x.e[x.n] = 2;
            x.tail[x.n] = 1;
            x.n++;
            leaf(&x, depth + 1);
        }
        return;
    }
    if (tails) { /* R_max - 1 > (3/2)(R_min - 1): narrow the interval first */
        mpz_mul(t1, dx, yd);
        mpz_mul_ui(t1, t1, 2);
        mpz_mul(t2, dy, xd);
        mpz_mul_ui(t2, t2, 3);
        if (mpz_cmp(t1, t2) > 0) {
            split(it, last, m, depth);
            return;
        }
    }
    u64 q = first;
    for (;;) { /* need f(q, 2) < R_max */
        if (q >> 62) die("prime range beyond 2^62");
        u128 q2 = (u128)q * q;
        set_u128(qa, q2 + q + 1);
        set_u128(qb, q2 + 1);
        mpz_mul(t1, qa, xd);
        mpz_mul(t2, xn, qb);
        if (mpz_cmp(t1, t2) < 0) break;
        q++;
    }
    /* C(q): q^m yd > yn (q-1)^m, that is L(q)^m > R_min; it holds on an initial segment of q */
#define CQ(Q) (mpz_ui_pow_ui(t1, (Q), m), mpz_mul(t1, t1, yd), mpz_ui_pow_ui(t2, (Q) - 1, m), mpz_mul(t2, t2, yn), mpz_cmp(t1, t2) > 0)
    u64 qend; /* first q >= start with C(q) false */
    if (!CQ(q)) {
        qend = q;
    } else {
        u64 lo = q, step = 1, hi;
        for (;;) {
            hi = lo + step;
            if (hi >> 62) die("prime range beyond 2^62");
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
    /* primes in [q, qend): a sieve for long ranges, single tests otherwise */
    unsigned char *buf = NULL;
    const u64 SEG = 1u << 16;
    int sieve = (qend - q > 2048) && (qend >> 48) == 0;
    if (sieve) {
        buf = malloc(SEG);
        if (!buf) die("memory");
    }
    u64 seg_lo = q, seg_hi = q; /* current sieved segment [seg_lo, seg_hi) */
    for (u64 c = q; c < qend; c++) {
        int pr;
        if (sieve) {
            if (c >= seg_hi) {
                seg_lo = c;
                seg_hi = seg_lo + SEG < qend ? seg_lo + SEG : qend;
                memset(buf, 1, SEG);
                for (size_t i = 0; i < n_base; i++) {
                    u64 p = base_primes[i];
                    if (p * p >= seg_hi) break;
                    u64 st = (seg_lo + p - 1) / p * p;
                    if (st < p * p) st = p * p;
                    for (u64 j = st; j < seg_hi; j += p) buf[j - seg_lo] = 0;
                }
            }
            pr = c >= 2 && buf[c - seg_lo];
        } else {
            pr = is_prime(c);
        }
        if (!pr) continue;
        if (c > max_prime) max_prime = c;
        mpz_mul_ui(t1, xd, c);
        mpz_mul_ui(t2, xn, c - 1);
        Items x = *it;
        x.p[x.n] = c;
        x.n++;
        if (mpz_cmp(t1, t2) > 0) { /* L(q) > R_max: the exponent is bounded by f(q, e) < R_max */
            for (int e = 2;; e++) {
                f_get(a, b, c, e);
                mpz_mul(t1, a, xd);
                mpz_mul(t2, xn, b);
                if (mpz_cmp(t1, t2) >= 0) break;
                x.e[x.n - 1] = e;
                x.tail[x.n - 1] = 0;
                node(&x, c, m - 1, depth + 1);
            }
        } else {
            x.e[x.n - 1] = 2;
            x.tail[x.n - 1] = 1;
            node(&x, c, m - 1, depth + 1);
        }
    }
    free(buf);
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
    if (amax && amin < 2) die("the exponent of 2 must be at least 2");
    K = k;
    mpz_inits(TN, TD, NULL);
    {
        char buf[4096];
        if (strlen(target) >= sizeof buf) die("bad target");
        strcpy(buf, target);
        char *sl = strchr(buf, '/');
        if (sl) *sl = 0;
        if (mpz_set_str(TN, buf, 10) != 0) die("bad target");
        if (sl) {
            if (mpz_set_str(TD, sl + 1, 10) != 0) die("bad target");
        } else {
            mpz_set_ui(TD, 1);
        }
        if (mpz_sgn(TN) <= 0 || mpz_sgn(TD) <= 0) die("bad target");
    }
    init_base();
    struct timespec t0, t1;
    clock_gettime(CLOCK_MONOTONIC, &t0);
    Items it;
    memset(&it, 0, sizeof it);
    if (odd) node(&it, 2, k, 0);
    if (amax)
        for (int a = amin; a <= amax; a++) {
            Items x;
            memset(&x, 0, sizeof x);
            x.n = 1;
            x.p[0] = 2;
            x.e[0] = a;
            x.tail[0] = 0;
            node(&x, 2, k - 1, 0);
        }
    clock_gettime(CLOCK_MONOTONIC, &t1);
    long secs = (long)(t1.tv_sec - t0.tv_sec);
    printf("k = %d, odd = %d, v_2 = %d..%d, target %s: solutions %d, nodes %llu, splits %llu, "
           "largest prime tested %llu, %ld s\n",
           k, odd, amax ? amin : 0, amax, target, nsol, (unsigned long long)nodes, (unsigned long long)splits,
           (unsigned long long)max_prime, secs);
    return 0;
}
