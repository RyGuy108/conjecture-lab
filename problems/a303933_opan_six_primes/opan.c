// opan.c: exact count of odd primitive abundant numbers N with omega(N) = K,
// in a finite class: every exponent <= ECAP, and optionally Omega(N) == OMEGA (0 = any).
//
// N = p_1^e_1 ... p_K^e_K, odd primes p_1 < ... < p_K. N is primitive abundant iff
// h(N) > 2 and h(N/p_i) < 2 for all i (h = sigma/n). Depth-first search over the first K-1
// prime powers; the last prime s > p_{K-1} with exponent f:
//   f = 1: s in (max_i y_i, x) with x = a/(2b-a), y_i = a u_i/(2 b v_i - a u_i), where
//          a/b = h(prefix) and u_i/v_i = r_i = h(p_i^(e_i-1))/h(p_i^e_i); counted with pi().
//   f >= 2: only s0 = floor(x)+1 is possible (needs x not an integer); f is then forced.
// Intermediate levels use long double only to prune, with a safety margin, so a prune
// never removes a solution; every counted N passes exact GMP tests at the last level.
// Exact ties h = 2 (perfect divisors) abort the run.
//
// Build: gcc -O2 -o opan opan.c -lm -l:libgmp.so.10
// Usage: opan K ECAP [OMEGA] [PILIM_LOG2]
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>

// ---- minimal GMP declarations (system libgmp.so.10, no headers installed) ----
typedef struct { int a; int s; unsigned long *d; } mpz_struct;
typedef mpz_struct mpz_t[1];
void __gmpz_init(mpz_t);
void __gmpz_set_ui(mpz_t, unsigned long);
void __gmpz_set(mpz_t, const mpz_t);
void __gmpz_mul(mpz_t, const mpz_t, const mpz_t);
void __gmpz_mul_ui(mpz_t, const mpz_t, unsigned long);
void __gmpz_add_ui(mpz_t, const mpz_t, unsigned long);
void __gmpz_sub_ui(mpz_t, const mpz_t, unsigned long);
void __gmpz_sub(mpz_t, const mpz_t, const mpz_t);
void __gmpz_add(mpz_t, const mpz_t, const mpz_t);
void __gmpz_ui_pow_ui(mpz_t, unsigned long, unsigned long);
void __gmpz_fdiv_q(mpz_t, const mpz_t, const mpz_t);
int __gmpz_cmp(const mpz_t, const mpz_t);
int __gmpz_cmp_ui(const mpz_t, unsigned long);
unsigned long __gmpz_get_ui(const mpz_t);
size_t __gmpz_sizeinbase(const mpz_t, int);
int __gmpz_probab_prime_p(const mpz_t, int);
char *__gmpz_get_str(char *, int, const mpz_t);
#define mpz_init __gmpz_init
#define mpz_set_ui __gmpz_set_ui
#define mpz_set __gmpz_set
#define mpz_mul __gmpz_mul
#define mpz_mul_ui __gmpz_mul_ui
#define mpz_add_ui __gmpz_add_ui
#define mpz_sub_ui __gmpz_sub_ui
#define mpz_sub __gmpz_sub
#define mpz_add __gmpz_add
#define mpz_ui_pow_ui __gmpz_ui_pow_ui
#define mpz_fdiv_q __gmpz_fdiv_q
#define mpz_cmp __gmpz_cmp
#define mpz_cmp_ui __gmpz_cmp_ui
#define mpz_get_ui __gmpz_get_ui
#define mpz_sizeinbase __gmpz_sizeinbase
#define mpz_probab_prime_p __gmpz_probab_prime_p
#define mpz_get_str __gmpz_get_str
static int mpz_fits64(const mpz_t x) { return x->s >= 0 && x->s <= 1; }
static uint64_t mpz_get64(const mpz_t x) { return x->s == 0 ? 0 : x->d[0]; }

// ---- prime table: odd primes up to PMAX for intermediate levels ----
#define PMAX 200000000u
static uint32_t *pr; static long npr;
// ---- pi(x) table for x <= PILIM: bitset of odd numbers, cumulative counts per word ----
static uint64_t PILIM; static uint64_t *obits; static uint64_t *ocum; // bit j <-> 2j+1 prime
static void build_pi(void) {
    uint64_t nw = PILIM / 128 + 2; obits = calloc(nw, 8); ocum = malloc(nw * 8);
    // mark all odd as prime then sieve by odd primes <= sqrt(PILIM)
    memset(obits, 0xff, nw * 8);
    obits[0] &= ~1ull; // 1 not prime
    uint64_t r = (uint64_t)sqrtl((long double)PILIM) + 1;
    for (uint64_t p = 3; p <= r; p += 2) {
        if (!((obits[p >> 7] >> ((p >> 1) & 63)) & 1)) continue;
        for (uint64_t m = p * p; m <= PILIM + 128; m += 2 * p) obits[m >> 7] &= ~(1ull << ((m >> 1) & 63));
    }
    uint64_t c = 0; for (uint64_t w = 0; w < nw; w++) { ocum[w] = c; c += __builtin_popcountll(obits[w]); }
}
static uint64_t pi_tab(uint64_t x) { // number of primes <= x (x <= PILIM)
    if (x < 2) return 0;
    uint64_t j = (x - 1) >> 1; // odd numbers 1..x  <-> bits 0..j
    uint64_t w = j >> 6, b = j & 63;
    uint64_t mask = (b == 63) ? ~0ull : ((1ull << (b + 1)) - 1);
    return 1 + ocum[w] + __builtin_popcountll(obits[w] & mask); // +1 for the prime 2
}
static int isprime_tab(uint64_t x) { if (x < 3 || !(x & 1)) return x == 2; uint64_t j = x >> 1; return (obits[j >> 6] >> (j & 63)) & 1; }

// ---- deterministic Miller-Rabin for 64-bit ----
static uint64_t mulmod(uint64_t a, uint64_t b, uint64_t m) { return (unsigned __int128)a * b % m; }
static uint64_t powmod(uint64_t a, uint64_t e, uint64_t m) { uint64_t r = 1; a %= m; while (e) { if (e & 1) r = mulmod(r, a, m); a = mulmod(a, a, m); e >>= 1; } return r; }
static int isprime64(uint64_t n) {
    if (n < 2) return 0; static const uint64_t sp[] = {2,3,5,7,11,13,17,19,23,29,31,37};
    for (int i = 0; i < 12; i++) { if (n % sp[i] == 0) return n == sp[i]; }
    uint64_t d = n - 1; int s = 0; while (!(d & 1)) { d >>= 1; s++; }
    for (int i = 0; i < 12; i++) { uint64_t x = powmod(sp[i], d, n); if (x == 1 || x == n - 1) continue;
        int ok = 0; for (int r = 1; r < s; r++) { x = mulmod(x, x, n); if (x == n - 1) { ok = 1; break; } } if (!ok) return 0; }
    return 1; // bases 2..37 are deterministic for n < 3.3e24
}

// ---- problem state ----
static int K, ECAP, OMEGA;
static int pp_i[16]; static uint64_t pp[16]; static int ee[16]; static int omg[16];
static mpz_t S[16], Nn[16];   // exact sigma and N of the prefix of length j
static mpz_t t1, t2, t3, t4, t5, X, Y, U, V;
static unsigned __int128 count = 0; static long long nprefix = 0, nqbig = 0, ns0 = 0, ns0big = 0;
static uint64_t maxhi = 0; static char maxhi_s[512] = "";
static long long ninterval = 0;
static FILE *fbig; // queries beyond the pi table
static const long double MARG = 1e-12L;

static long double hpe(long double p, int e) { // h(p^e) = (1 - p^-(e+1)) / (1 - 1/p)
    return (1.0L - powl(p, -(long double)(e + 1))) / (1.0L - 1.0L / p);
}
static void die(const char *m) { fprintf(stderr, "FATAL: %s\n", m); exit(2); }

// sigma(p^e) = (p^(e+1)-1)/(p-1) and p^e into (sig, pw)
static void ppow(mpz_t sig, mpz_t pw, uint64_t p, int e) {
    mpz_ui_pow_ui(pw, p, e);
    mpz_mul_ui(sig, pw, p); mpz_sub_ui(sig, sig, 1);
    // divide by p-1: use fdiv_q with t5 = p-1
    mpz_set_ui(t5, p - 1); mpz_fdiv_q(sig, sig, t5);
}

// Exact last level, prefix length j = K-1 with exact S[j], Nn[j].
static void last_level(void) {
    int j = K - 1; uint64_t q = pp[j - 1];
    nprefix++;
    mpz_t *a = &S[j], *b = &Nn[j];
    // A < 2 exactly: 2b - a > 0
    mpz_mul_ui(t1, *b, 2); mpz_sub(t1, t1, *a); // t1 = 2b - a
    int c = mpz_cmp_ui(t1, 0);
    if (c == 0) die("prefix with h = 2 (perfect)");
    if (c < 0) return; // prefix abundant
    // x = a / (2b - a); hi = floor((a-1)/(2b-a)) = largest integer < x
    mpz_sub_ui(t2, *a, 1); mpz_fdiv_q(X, t2, t1); // X = hi
    // lo = max_i floor(y_i), y_i = a u_i / (2 b v_i - a u_i), u_i/v_i = (p^(e+1)-p)/(p^(e+1)-1)
    // the max is attained at the i with the smallest t_i = (p-1)/(p^(e+1)-1); check near ties exactly
    long double tmin = 1e300L; for (int i = 0; i < j; i++) { long double ti = expl(logl((long double)pp[i] - 1) - logl(powl((long double)pp[i], ee[i] + 1) - 1)); if (ti < tmin) tmin = ti; }
    int first = 1;
    for (int i = 0; i < j; i++) {
        long double ti = expl(logl((long double)pp[i] - 1) - logl(powl((long double)pp[i], ee[i] + 1) - 1));
        if (ti > tmin * (1 + 1e-6L)) continue;
        mpz_ui_pow_ui(t3, pp[i], ee[i] + 1); mpz_sub_ui(V, t3, 1); mpz_sub_ui(U, t3, pp[i]); // U/V = r_i
        mpz_mul(t3, *a, U);              // a u
        mpz_mul(t4, *b, V); mpz_mul_ui(t4, t4, 2); mpz_sub(t4, t4, t3); // 2bv - au (>0 since A R < 2)
        if (mpz_cmp_ui(t4, 0) <= 0) die("A*R >= 2");
        mpz_fdiv_q(t2, t3, t4);          // floor(y_i)
        if (first || mpz_cmp(t2, Y) > 0) { mpz_set(Y, t2); first = 0; }
    }
    // also need s > q
    if (mpz_cmp_ui(Y, q) < 0) mpz_set_ui(Y, q);
    // f = 1 interval: primes in (Y, X]
    int omega_ok1 = (OMEGA == 0) || (omg[j - 1] + 1 == OMEGA);
    if (omega_ok1 && mpz_cmp(X, Y) > 0) {
        ninterval++;
        if (mpz_fits64(X) && mpz_get64(X) <= PILIM) {
            count += pi_tab(mpz_get64(X)) - pi_tab(mpz_get64(Y));
            if (mpz_get64(X) > maxhi) maxhi = mpz_get64(X);
        } else {
            nqbig++;
            char *xs = mpz_get_str(NULL, 10, X), *ys = mpz_get_str(NULL, 10, Y);
            fprintf(fbig, "%s %s\n", ys, xs); free(xs); free(ys);
        }
    }
    // f >= 2: s0 = floor(x) + 1 with x not an integer, i.e. s0 = floor(a/(2b-a)) + 1 if (2b-a) does not divide a
    mpz_fdiv_q(t2, *a, t1); mpz_mul(t3, t2, t1);
    if (mpz_cmp(t3, *a) == 0) return; // x integer: no candidate
    mpz_add_ui(t2, t2, 1); // s0
    if (mpz_cmp_ui(t2, q) <= 0) return;
    ns0++;
    if (!mpz_fits64(t2)) { ns0big++; char *s = mpz_get_str(NULL, 10, t2); fprintf(fbig, "S0 %s\n", s); free(s); return; }
    uint64_t s0 = mpz_get64(t2);
    if (!(s0 <= PILIM ? isprime_tab(s0) : isprime64(s0))) return;
    // find smallest f >= 2 with a*sigma(s0^f) > 2*b*s0^f; check f <= ECAP
    for (int f = 2; f <= ECAP; f++) {
        ppow(t3, t4, s0, f); // t3 = sigma(s0^f), t4 = s0^f
        mpz_mul(U, *a, t3); mpz_mul(V, *b, t4); mpz_mul_ui(V, V, 2);
        int cc = mpz_cmp(U, V);
        if (cc == 0) die("h = 2 at last prime");
        if (cc > 0) {
            // check primitivity at every prefix prime: h(N) r_i < 2  <=>  a sig u_i < 2 b s0^f v_i
            for (int i = 0; i < j; i++) {
                mpz_ui_pow_ui(t5, pp[i], ee[i] + 1);
                mpz_t uu, vv; mpz_init(uu); mpz_init(vv); // rare path
                mpz_sub_ui(vv, t5, 1); mpz_sub_ui(uu, t5, pp[i]);
                mpz_mul(X, U, uu); mpz_mul(Y, V, vv);
                int c2 = mpz_cmp(X, Y);
                if (c2 == 0) die("h(N/p) = 2");
                if (c2 > 0) return;
            }
            if (OMEGA == 0 || omg[j - 1] + f == OMEGA) count += 1;
            return;
        }
    }
}

// Stop test for the exponent loop of the last prefix prime q = pp[j], j = K-2, at exponent
// E = ee[j], with exact S[j+1], Nn[j+1] (prefix with q^E) and S[j], Nn[j] (without q).
// Returns 1 only if no completion exists for any exponent e >= E of q (proof in RESULT.md):
//   A_inf = h(prev) q/(q-1) < 2, x = A_inf/(2-A_inf), M = ceil(x)-1, s* = M+1, W = h(prefix_E) r_i
//   (any prefix index i), C1: M <= q or W (1+1/M) >= 2, C2: s* <= q or s* composite or
//   W h(s*^f*) >= 2 with f* = min f: A_inf h(s*^f) > 2.
static long long nstop = 0, ninfeq = 0; static int USESTOP = 1;
static mpz_t ai, bi, Mz, w1, w2, w3, w4;
static int stop_last_exponent(int j) {
    uint64_t q = pp[j];
    mpz_mul_ui(ai, S[j], q); mpz_mul_ui(bi, Nn[j], q - 1);       // A_inf = ai/bi
    mpz_mul_ui(w1, bi, 2); mpz_sub(w1, w1, ai);                   // 2bi - ai
    int c = mpz_cmp_ui(w1, 0);
    if (c < 0) return 0;              // A_inf > 2: loop ends by deficiency
    if (c == 0) { ninfeq++; return 0; } // A_inf = 2: no stop rule
    mpz_sub_ui(w2, ai, 1); mpz_fdiv_q(Mz, w2, w1);                // M = floor((ai-1)/(2bi-ai))
    // W = S[j+1] u_i / (Nn[j+1] v_i) for i = j (prime q itself; any index is sound)
    mpz_ui_pow_ui(w3, q, ee[j] + 1); mpz_sub_ui(V, w3, 1); mpz_sub_ui(U, w3, q);
    mpz_mul(w3, S[j + 1], U); mpz_mul(w4, Nn[j + 1], V);            // W = w3/w4
    // C1
    if (mpz_cmp_ui(Mz, q) > 0) { // need W (M+1) >= 2 M  <=> w3 (M+1) >= 2 w4 M
        mpz_add_ui(w2, Mz, 1); mpz_mul(w2, w2, w3); mpz_mul(w1, w4, Mz); mpz_mul_ui(w1, w1, 2);
        if (mpz_cmp(w2, w1) < 0) return 0;
    }
    // C2
    mpz_add_ui(w2, Mz, 1); // s*
    if (mpz_cmp_ui(w2, q) <= 0) return 1;
    if (mpz_fits64(w2)) { uint64_t s = mpz_get64(w2); int pr_ = s <= PILIM ? isprime_tab(s) : isprime64(s); if (!pr_) return 1; }
    else return 0; // be conservative for huge s*
    uint64_t s = mpz_get64(w2);
    for (int f = 1; f < 100000; f++) {
        ppow(t3, t4, s, f);                       // t3 = sigma(s^f), t4 = s^f
        mpz_mul(w1, ai, t3); mpz_mul(w2, bi, t4); mpz_mul_ui(w2, w2, 2);
        if (mpz_cmp(w1, w2) > 0) {                // f = f*
            mpz_mul(w1, w3, t3); mpz_mul(w2, w4, t4); mpz_mul_ui(w2, w2, 2);
            return mpz_cmp(w1, w2) >= 0;
        }
    }
    return 0;
}

static void rec(int j, long qi, long double A) {
    // choose prime index > qi for position j (0-based), j < K-1
    int r = K - j; // primes still to choose including this one
    for (long t = qi + 1; t < npr; t++) {
        if (t + r >= npr) die("prime table too small");
        long double p = pr[t];
        long double B = A; for (int s = 0; s < r; s++) B *= (long double)pr[t + s] / (pr[t + s] - 1);
        if (B < 2.0L * (1 - MARG)) break; // no completion with primes >= p (bound decreases in t)
        long double Binf_rest = 1; for (int s = 1; s < r; s++) Binf_rest *= (long double)pr[t + s] / (pr[t + s] - 1);
        int prevom = j ? omg[j - 1] : 0;
        for (int e = 1; e <= ECAP; e++) {
            if (OMEGA && prevom + e + (r - 1) > OMEGA) break;
            long double A2 = A * hpe(p, e);
            if (A2 > 2.0L * (1 + MARG)) break; // prefix abundant (h increases with e)
            if (A2 * Binf_rest < 2.0L * (1 - MARG)) continue; // larger e may still work
            pp[j] = pr[t]; ee[j] = e; omg[j] = prevom + e;
            ppow(t1, t2, pr[t], e);
            mpz_mul(S[j + 1], S[j], t1); mpz_mul(Nn[j + 1], Nn[j], t2);
            if (j + 1 == K - 1) {
                if (USESTOP && e >= 2 && stop_last_exponent(j)) { nstop++; break; }
                last_level();
            } else rec(j + 1, t, A2);
        }
    }
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: opan K ECAP [OMEGA] [PILIM_LOG2] [BIGFILE]\n"); return 1; }
    K = atoi(argv[1]); ECAP = atoi(argv[2]); OMEGA = argc > 3 ? atoi(argv[3]) : 0;
    int plog = argc > 4 ? atoi(argv[4]) : 30; PILIM = (1ull << plog);
    fbig = fopen(argc > 5 ? argv[5] : "/dev/null", "w");
    if (K < 2) die("K >= 2");
    build_pi();
    pr = malloc(sizeof(uint32_t) * 12000000); npr = 0;
    for (uint64_t x = 3; x <= PMAX && x <= PILIM; x += 2) if (isprime_tab(x)) pr[npr++] = (uint32_t)x;
    for (int i = 0; i < 16; i++) { mpz_init(S[i]); mpz_init(Nn[i]); }
    mpz_init(t1); mpz_init(t2); mpz_init(t3); mpz_init(t4); mpz_init(t5); mpz_init(X); mpz_init(Y); mpz_init(U); mpz_init(V);
    mpz_init(ai); mpz_init(bi); mpz_init(Mz); mpz_init(w1); mpz_init(w2); mpz_init(w3); mpz_init(w4);
    if (getenv("NOSTOP")) USESTOP = 0;
    mpz_set_ui(S[0], 1); mpz_set_ui(Nn[0], 1);
    rec(0, -1, 1.0L);
    char buf[64]; int n = 0; unsigned __int128 c = count; if (!c) buf[n++] = '0'; while (c) { buf[n++] = '0' + (int)(c % 10); c /= 10; }
    printf("K=%d ECAP=%d OMEGA=%d count_small=", K, ECAP, OMEGA); while (n) putchar(buf[--n]);
    printf(" stops=%lld inf_eq2=%lld prefixes=%lld intervals=%lld big_intervals=%lld s0_cands=%lld s0_big=%lld maxhi_small=%llu\n",
           nstop, ninfeq, nprefix, ninterval, nqbig, ns0, ns0big, (unsigned long long)maxhi);
    fclose(fbig);
    return (nqbig || ns0big) ? 3 : 0;
}
