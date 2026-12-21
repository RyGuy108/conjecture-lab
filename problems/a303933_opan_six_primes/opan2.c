// opan2.c: exact count of odd primitive abundant numbers N with omega(N) = K, with a proved
// stop rule for the exponent loop of every prefix prime, so no exponent cap is needed.
// Optional class restrictions: every exponent <= ECAP (ECAP = 0: no cap) and Omega(N) == OMEGA.
//
// N = p_1^e_1 ... p_K^e_K, odd primes p_1 < ... < p_K. N is primitive abundant iff
// h(N) > 2 and h(N/p_i) < 2 for all i (h = sigma/n). Depth-first search over the first K-1
// prime powers; the last prime as in opan.c (interval of primes for exponent 1, one forced
// candidate s0 for exponent >= 2), all with exact GMP tests.
//
// Stop rule (proof in RESULT.md). Prefix P = p_1^e_1..p_{j-1}^e_{j-1}, next prime q, exponent
// E >= 2, m primes still to choose. Any OPAN N = P q^e R with e >= E has
//   h(R) > L := 2/h(P q^inf),  h(R) < U := 2/h(P q^(E-1)),  h(R/t) < V := 2/h(P q^E) (t | R),
// where R/t lowers the exponent of t by one. exist(m, q; L, U, V) decides exactly whether such
// an R (m distinct primes > q, any exponents) exists; it may answer "yes" when unsure (budget,
// huge numbers), never "no" wrongly. "no" ends the exponent loop of q.
//
// Build: gcc -O2 -o opan2 opan2.c -lm -l:libgmp.so.10
// Usage: opan2 K ECAP [OMEGA] [PILIM_LOG2] [BIGFILE] [P1MIN P1MAX]
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <time.h>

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

void __gmpz_nextprime(mpz_t, const mpz_t);
void __gmpz_clear(mpz_t);
#define mpz_nextprime __gmpz_nextprime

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
#define HARDCAP 3000
static int K, ECAP, OMEGA;
static uint64_t P1MIN = 0, P1MAX = ~0ull; static int E1MIN = 1, E1MAX = 0; static double tstop = 0;
static int USESTOP = 1, PROGRESS = 0;
static uint64_t pp[16]; static int ee[16]; static int omg[16];
static mpz_t S[16], Nn[16];   // exact sigma and N of the prefix of length j
static mpz_t t1, t2, t3, t4, t5, X, Y, U, V;
static unsigned __int128 count = 0; static long long nprefix = 0, nqbig = 0, ns0 = 0, ns0big = 0;
static uint64_t maxhi = 0;
static long long ninterval = 0, caphit = 0;
static int maxexp[16];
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
    for (int f = 2; ; f++) {
        if (ECAP && f > ECAP) break;
        if (f > HARDCAP) { caphit++; break; }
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

// ---- exact existence test for the stop rule ----
// exist(m, qmin) with arguments L, U, V at index m: is there R = m prime powers, distinct primes
// all > qmin, with L < h(R) < U and h(R/t) < V for every prime t | R?  Returns 0 only when
// none exists (every pruning step below is exact and conservative); returns 1 when one exists
// or when the test gives up (work budget, numbers beyond 64 bits in a prime loop).
#define MD 12
static mpz_t ALn[MD], ALd[MD], AUn[MD], AUd[MD], AVn[MD], AVd[MD];
static mpz_t h1n[MD], h1d[MD], h0n[MD], h0d[MD], gA[MD], gB[MD], bpn[MD], bpd[MD];
static mpz_t c1, c2;
static long long xwork, XWMAX = 3000000; static int xunknown;
static long long nexist_calls = 0, nexist_unknown = 0;
static int cmpq(const mpz_t an, const mpz_t ad, const mpz_t bn, const mpz_t bd) { // sign(a/b... ) a=an/ad vs b=bn/bd
    mpz_mul(c1, an, bd); mpz_mul(c2, bn, ad); return mpz_cmp(c1, c2);
}
static int isprime_u64(uint64_t s) { return s <= PILIM ? isprime_tab(s) : isprime64(s); }
// is there a prime p with lo < p <= hi?  (0 only if certainly none)
static int prime_in(const mpz_t lo, const mpz_t hi, mpz_t tmp) {
    if (mpz_cmp(hi, lo) <= 0) return 0;
    mpz_add_ui(tmp, lo, 1); mpz_mul_ui(tmp, tmp, 2);           // Bertrand: a prime in (n, 2n], n = lo+1
    if (mpz_cmp(hi, tmp) >= 0) return 1;
    if (mpz_fits64(hi)) {
        uint64_t a = mpz_get64(lo), b = mpz_get64(hi);
        if (b <= PILIM) return pi_tab(b) > pi_tab(a);
        if (b - a > 4000000) { xunknown = 1; return 1; }
        for (uint64_t s = a + 1; s <= b; s++) { xwork++; if (isprime64(s)) return 1; }
        return 0;
    }
    mpz_nextprime(tmp, lo);                                     // next probable prime > lo
    return mpz_cmp(tmp, hi) <= 0;
}
static int exist(int m, uint64_t qmin) {
    mpz_t *Ln = &ALn[m], *Ld = &ALd[m], *Un = &AUn[m], *Ud = &AUd[m], *Vn = &AVn[m], *Vd = &AVd[m];
    if (mpz_cmp(*Un, *Ud) <= 0 || mpz_cmp(*Vn, *Vd) <= 0) return 0;   // U <= 1 or V <= 1
    if (mpz_cmp(*Ln, *Ld) <= 0) return 1;                              // L <= 1: huge primes work
    if (++xwork > XWMAX) { xunknown = 1; return 1; }
    if (m == 1) {
        // f = 1: primes s with qmin < s, h(s) < U (s > Ud/(Un-Ud)), h(s) > L (s < x = Ld/(Ln-Ld))
        mpz_sub(gA[m], *Ln, *Ld); mpz_sub_ui(gB[m], *Ld, 1); mpz_fdiv_q(gB[m], gB[m], gA[m]); // gB = hi = largest s < x
        mpz_sub(gA[m], *Un, *Ud); mpz_fdiv_q(gA[m], *Ud, gA[m]);                                // gA = floor(Ud/(Un-Ud))
        if (mpz_cmp_ui(gA[m], qmin) < 0) mpz_set_ui(gA[m], qmin);
        if (prime_in(gA[m], gB[m], h1n[m])) return 1;
        // f >= 2: only s0 = ceil(x) = hi + 1, with f the least exponent such that h(s0^f) > L
        mpz_add_ui(gB[m], gB[m], 1);
        if (mpz_cmp_ui(gB[m], qmin) <= 0) return 0;
        if (mpz_fits64(gB[m])) { if (!isprime_u64(mpz_get64(gB[m]))) return 0; }
        else if (!mpz_probab_prime_p(gB[m], 25)) return 0;
        mpz_add_ui(h1n[m], gB[m], 1); mpz_set(h1d[m], gB[m]); mpz_set_ui(h0n[m], 1); mpz_set_ui(h0d[m], 1);
        for (int f = 1; cmpq(h1n[m], h1d[m], *Ln, *Ld) <= 0; f++) {
            if (f > 4000) { xunknown = 1; return 1; }
            mpz_set(h0n[m], h1n[m]); mpz_set(h0d[m], h1d[m]);
            mpz_mul(h1n[m], h1n[m], gB[m]); mpz_add_ui(h1n[m], h1n[m], 1); mpz_mul(h1d[m], h1d[m], gB[m]);
        }
        return cmpq(h1n[m], h1d[m], *Un, *Ud) < 0 && cmpq(h0n[m], h0d[m], *Vn, *Vd) < 0;
    }
    // m >= 2. First prime s: h(s) < min(U, V), i.e. s > Wd/(Wn-Wd).
    mpz_t *Wn = Un, *Wd = Ud; if (cmpq(*Vn, *Vd, *Un, *Ud) < 0) { Wn = Vn; Wd = Vd; }
    mpz_sub(gA[m], *Wn, *Wd); mpz_fdiv_q(gA[m], *Wd, gA[m]);
    if (!mpz_fits64(gA[m]) || mpz_get64(gA[m]) > (1ull << 62)) { xunknown = 1; return 1; }
    uint64_t s = mpz_get64(gA[m]); if (s < qmin) s = qmin; s++;
    long idx = -1;
    if (s <= pr[npr - 1]) { long a = 0, b = npr - 1; while (a < b) { long c = (a + b) / 2; if (pr[c] >= s) b = c; else a = c + 1; } idx = a; s = pr[idx]; }
    else { if (!(s & 1)) s++; while (!isprime64(s)) s += 2; }
    for (;;) {
        if (++xwork > XWMAX) { xunknown = 1; return 1; }
        if (s > (1ull << 62)) { xunknown = 1; return 1; }
        // upper bound: h(R) < prod over the m consecutive primes from s of p/(p-1); need > L
        mpz_set_ui(bpn[m], 1); mpz_set_ui(bpd[m], 1);
        if (idx >= 0 && idx + m - 1 < npr) for (int i = 0; i < m; i++) { mpz_mul_ui(bpn[m], bpn[m], pr[idx + i]); mpz_mul_ui(bpd[m], bpd[m], pr[idx + i] - 1); }
        else for (int i = 0; i < m; i++) { mpz_mul_ui(bpn[m], bpn[m], s); mpz_mul_ui(bpd[m], bpd[m], s - 1); }
        if (cmpq(bpn[m], bpd[m], *Ln, *Ld) <= 0) break;
        mpz_set_ui(h0n[m], 1); mpz_set_ui(h0d[m], 1); mpz_set_ui(h1n[m], s + 1); mpz_set_ui(h1d[m], s);
        for (int f = 1; ; f++) {
            if (cmpq(h1n[m], h1d[m], *Un, *Ud) >= 0 || cmpq(h1n[m], h1d[m], *Vn, *Vd) >= 0) break;
            if (f > 4000) { xunknown = 1; return 1; }
            int mm = m - 1;
            // U' = min(V/h0, U/h1), V' = V/h1
            mpz_mul(AUn[mm], *Vn, h0d[m]); mpz_mul(AUd[mm], *Vd, h0n[m]);
            mpz_mul(gA[m], *Un, h1d[m]); mpz_mul(gB[m], *Ud, h1n[m]);
            if (cmpq(gA[m], gB[m], AUn[mm], AUd[mm]) < 0) { mpz_set(AUn[mm], gA[m]); mpz_set(AUd[mm], gB[m]); }
            mpz_mul(AVn[mm], *Vn, h1d[m]); mpz_mul(AVd[mm], *Vd, h1n[m]);
            if (f >= 2) { // tail f' >= f: L' = L (s-1)/s
                mpz_mul_ui(ALn[mm], *Ln, s - 1); mpz_mul_ui(ALd[mm], *Ld, s);
                if (!exist(mm, s)) break;
            }
            mpz_mul(ALn[mm], *Ln, h1d[m]); mpz_mul(ALd[mm], *Ld, h1n[m]);
            if (exist(mm, s)) return 1;
            mpz_set(h0n[m], h1n[m]); mpz_set(h0d[m], h1d[m]);
            mpz_mul_ui(h1n[m], h1n[m], s); mpz_add_ui(h1n[m], h1n[m], 1); mpz_mul_ui(h1d[m], h1d[m], s);
        }
        if (idx >= 0 && idx + 1 < npr) s = pr[++idx];
        else { idx = -1; s += 2; while (!isprime64(s)) s += 2; }
    }
    return 0;
}
// stop test at prefix position j (0-based), prime q = pp[j], exponent E = ee[j] >= 2,
// with exact S[j], Nn[j] (without q) and S[j+1], Nn[j+1] (with q^E). 1 = provably no
// completion for any exponent e >= E of q.
static long long nstop[16], nstopcall[16];
static int stop_general(int j) {
    int m = K - 1 - j, E = ee[j]; uint64_t q = pp[j];
    mpz_mul_ui(ALn[m], Nn[j], 2 * (q - 1)); mpz_mul_ui(ALd[m], S[j], q);
    ppow(t1, t2, q, E - 1);
    mpz_mul(AUn[m], Nn[j], t2); mpz_mul_ui(AUn[m], AUn[m], 2); mpz_mul(AUd[m], S[j], t1);
    mpz_mul_ui(AVn[m], Nn[j + 1], 2); mpz_set(AVd[m], S[j + 1]);
    nstopcall[j]++; nexist_calls++;
    xwork = 0; xunknown = 0;
    int r = exist(m, q);
    if (r && xunknown) nexist_unknown++;
    return !r;
}

static void rec(int j, long qi, long double A) {
    int r = K - j; // primes still to choose including this one
    for (long t = qi + 1; t < npr; t++) {
        if (t + r >= npr) die("prime table too small");
        if (j == 0 && (pr[t] < P1MIN || pr[t] > P1MAX)) { if (pr[t] > P1MAX) break; continue; }
        long double p = pr[t];
        long double B = A; for (int s = 0; s < r; s++) B *= (long double)pr[t + s] / (pr[t + s] - 1);
        if (B < 2.0L * (1 - MARG)) break; // no completion with primes >= p (bound decreases in t)
        long double Binf_rest = 1; for (int s = 1; s < r; s++) Binf_rest *= (long double)pr[t + s] / (pr[t + s] - 1);
        int prevom = j ? omg[j - 1] : 0;
        for (int e = 1; ; e++) {
            if (j == 0 && E1MAX && e > E1MAX) break;
            if (ECAP && e > ECAP) break;
            if (e > HARDCAP) { caphit++; break; }
            if (OMEGA && prevom + e + (r - 1) > OMEGA) break;
            long double A2 = A * hpe(p, e);
            if (A2 > 2.0L * (1 + MARG)) break; // prefix abundant (h increases with e)
            if (A2 * Binf_rest < 2.0L * (1 - MARG)) continue; // larger e may still work
            pp[j] = pr[t]; ee[j] = e; omg[j] = prevom + e;
            ppow(t1, t2, pr[t], e);
            mpz_mul(S[j + 1], S[j], t1); mpz_mul(Nn[j + 1], Nn[j], t2);
            mpz_mul_ui(t3, Nn[j + 1], 2); int c = mpz_cmp(S[j + 1], t3);
            if (c == 0) die("prefix with h = 2 (perfect)");
            if (c > 0) break;                  // prefix abundant: no completion for this or larger e
            if (USESTOP && e >= 2) { clock_t c0 = clock(); int st = stop_general(j); tstop += (double)(clock() - c0) / CLOCKS_PER_SEC; if (st) { nstop[j]++; break; } }
            if (j == 0 && e < E1MIN) continue;   // range split on the first exponent (stop test still applied)
            if (e > maxexp[j]) maxexp[j] = e;
            if (j + 1 == K - 1) last_level(); else rec(j + 1, t, A2);
            if (PROGRESS && j == PROGRESS - 1) { char cb[48]; int nn = 0; unsigned __int128 cc = count; if (!cc) cb[nn++] = '0'; while (cc) { cb[nn++] = '0' + (int)(cc % 10); cc /= 10; } cb[nn] = 0;
                for (int a = 0, b = nn - 1; a < b; a++, b--) { char x = cb[a]; cb[a] = cb[b]; cb[b] = x; }
                fprintf(stderr, "progress"); for (int i = 0; i <= j; i++) fprintf(stderr, " %llu^%d", (unsigned long long)pp[i], ee[i]);
                fprintf(stderr, " count=%s big=%lld prefixes=%lld caphit=%lld exist_unknown=%lld s0_big=%lld maxexp=%d,%d,%d,%d cpu=%.0f stopcpu=%.0f\n", cb, nqbig, nprefix, caphit, nexist_unknown, ns0big, maxexp[1], maxexp[2], maxexp[3], maxexp[4], (double)clock() / CLOCKS_PER_SEC, tstop); fflush(fbig); fflush(stderr); }
        }
    }
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: opan2 K ECAP [OMEGA] [PILIM_LOG2] [BIGFILE] [P1MIN P1MAX]\n"); return 1; }
    K = atoi(argv[1]); ECAP = atoi(argv[2]); OMEGA = argc > 3 ? atoi(argv[3]) : 0;
    int plog = argc > 4 ? atoi(argv[4]) : 30; PILIM = (1ull << plog);
    fbig = fopen(argc > 5 ? argv[5] : "/dev/null", "w");
    if (argc > 7) { P1MIN = strtoull(argv[6], 0, 10); P1MAX = strtoull(argv[7], 0, 10); }
    if (getenv("XWMAX")) XWMAX = atoll(getenv("XWMAX"));
    if (getenv("E1MIN")) E1MIN = atoi(getenv("E1MIN"));
    if (getenv("E1MAX")) E1MAX = atoi(getenv("E1MAX"));
    if (K < 2) die("K >= 2");
    clock_t t0 = clock();
    build_pi();
    pr = malloc(sizeof(uint32_t) * 12000000); npr = 0;
    for (uint64_t x = 3; x <= PMAX && x <= PILIM; x += 2) if (isprime_tab(x)) pr[npr++] = (uint32_t)x;
    for (int i = 0; i < 16; i++) { mpz_init(S[i]); mpz_init(Nn[i]); }
    for (int i = 0; i < MD; i++) { mpz_init(ALn[i]); mpz_init(ALd[i]); mpz_init(AUn[i]); mpz_init(AUd[i]); mpz_init(AVn[i]); mpz_init(AVd[i]);
        mpz_init(h1n[i]); mpz_init(h1d[i]); mpz_init(h0n[i]); mpz_init(h0d[i]); mpz_init(gA[i]); mpz_init(gB[i]); mpz_init(bpn[i]); mpz_init(bpd[i]); }
    mpz_init(c1); mpz_init(c2);
    mpz_init(t1); mpz_init(t2); mpz_init(t3); mpz_init(t4); mpz_init(t5); mpz_init(X); mpz_init(Y); mpz_init(U); mpz_init(V);
    if (getenv("NOSTOP")) USESTOP = 0;
    if (getenv("PROGRESS")) PROGRESS = atoi(getenv("PROGRESS"));
    mpz_set_ui(S[0], 1); mpz_set_ui(Nn[0], 1);
    if (getenv("STOPSCAN")) { // stop test alone for the first prime 3: least E with no OPAN having 3^e || N, e >= E
        int emax = atoi(getenv("STOPSCAN"));
        pp[0] = 3;
        for (int E = 2; E <= emax; E++) {
            ee[0] = E; ppow(t1, t2, 3, E); mpz_set(S[1], t1); mpz_set(Nn[1], t2);
            clock_t c0 = clock(); int st = stop_general(0);
            printf("STOPSCAN K=%d prime 3 E=%d stop=%d unknown=%d work=%lld cpu=%.1fs\n", K, E, st, xunknown, xwork, (double)(clock() - c0) / CLOCKS_PER_SEC);
            fflush(stdout);
            if (st) break;
        }
        return 0;
    }
    rec(0, -1, 1.0L);
    char buf[64]; int n = 0; unsigned __int128 c = count; if (!c) buf[n++] = '0'; while (c) { buf[n++] = '0' + (int)(c % 10); c /= 10; }
    printf("K=%d ECAP=%d OMEGA=%d count_small=", K, ECAP, OMEGA); while (n) putchar(buf[--n]);
    printf(" caphit=%lld exist_calls=%lld exist_unknown=%lld prefixes=%lld intervals=%lld big_intervals=%lld s0_cands=%lld s0_big=%lld maxhi_small=%llu\n",
           caphit, nexist_calls, nexist_unknown, nprefix, ninterval, nqbig, ns0, ns0big, (unsigned long long)maxhi);
    printf("stops/calls/maxexp by level:"); for (int j = 0; j < K - 1; j++) printf(" %d:%lld/%lld/%d", j, nstop[j], nstopcall[j], maxexp[j]); printf(" E1=%d..%d cpu=%.1fs stopcpu=%.1fs\n", E1MIN, E1MAX, (double)(clock() - t0) / CLOCKS_PER_SEC, tstop);
    fclose(fbig);
    return (nqbig || ns0big) ? 3 : (caphit ? 4 : 0);
}
