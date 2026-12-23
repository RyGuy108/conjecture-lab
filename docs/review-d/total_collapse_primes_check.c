// Reviewer's separate checker for problems/total_collapse_primes (account D review, 2026-12-22).
// Own code: nothing is taken from problems/total_collapse_primes/tc.c. Plain 64-bit residues with
// the % operator (p < 2^31, so every product is below 2^62); no Montgomery form, no distinguished
// points, no hash table.
//
//   cc -O2 -o tcp_check total_collapse_primes_check.c
//   tcp_check full  FAM N                      every prime p <= N decided from the definition
//   tcp_check term  FAM P                      one prime P by two methods; exit 0 iff P is a term
//   tcp_check certs FAM HI CODES ESCAPES       every recorded code for the primes 5 <= p <= HI
//   tcp_check certs FAM HI CODES ESCAPES prefix   the same when HI is below the recorded bound
//   tcp_check certs FAM HI CODES ESCAPES all K    FAM 2, 3 only: at a code-1 prime the lemma condition
//                                                 is always tested, the explicit cycle from x = 2
//                                                 only at every K-th code-1 prime (K = 1: at all)
//   With the environment variable TCP_FROM=LO the certs mode still reads one code per prime from 5
//   but checks only the primes >= LO (for spot checks of a window; the summary says so).
//
// FAM: 1 = A401667  f(u) = (u^3 - 7u)/6,           A = {-1, 0, 1}   (p >= 5)
//      2 = A400024  f(x) = V8(x)^2,                A = {1}
//      3 = A400025  f(x) = V3(V3(x))^2,            A = {0}
//      4 = A402158  f(z) = (z + 2) P(z) + z,       A = {-2}
// p is a term iff every x in GF(p) reaches A; as f(A) is inside A this is: every periodic point
// of f lies in A.
//
// full:  builds the table of f, removes points of in-degree 0 until none is left (what remains
//        is exactly the set of periodic points) and reports p as a term iff that set is A.
//        Output: "T p" per term, then "DONE primes=.. terms=..".
// certs: CODES holds one byte per prime 5 <= p <= HI (the decompressed codes_<oeis>.xz),
//        ESCAPES holds lines "p x". For every prime:
//          code 0        the whole of GF(p) is traversed (three states) and must collapse;
//          code 1        an explicit periodic point outside A is produced and checked by direct
//                        evaluation: FAM 1 a square root r of 13 with f(r) = r, or u = (a + s)/2
//                        with a^2 = 19, s^2 = -5 and f(f(u)) = u; FAM 2 (needs p = 7 mod 12)
//                        and FAM 3 (needs 3 a non-residue) the cycle reached from x = 2;
//                        FAM 4 a root r of P found by gcd(P, x^p - x) and splitting, with
//                        P(r) = 0, f(r) = r, r != -2;
//          code 2..254   the orbit of x = code: a point m and a length L >= 1 are found with
//                        f^L(m) = m, and none of m, f(m), ..., f^(L-1)(m) is in A;
//          code 255      the same from the start listed in ESCAPES.
//        Output: counts per kind, the first failures, "RESULT ok" or "RESULT FAIL"; exit 0 / 1.
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef uint64_t u64;
typedef uint32_t u32;

static u64 p;          // current prime
static int fam;
static u64 inv6;       // family 1
static u64 c7, c2, c3; // 7 mod p, 2 mod p, 3 mod p
static u64 pc[8];      // P's coefficients mod p, leading first

static u64 mulmod(u64 a, u64 b) { return a * b % p; }
static u64 submod(u64 a, u64 b) { return a >= b ? a - b : a + p - b; }
static u64 addmod(u64 a, u64 b) { u64 c = a + b; return c >= p ? c - p : c; }
static u64 powmod(u64 a, u64 e) {
    u64 r = 1 % p; a %= p;
    while (e) { if (e & 1) r = mulmod(r, a); a = mulmod(a, a); e >>= 1; }
    return r;
}
static u64 lift(long long c) { long long r = c % (long long)p; if (r < 0) r += (long long)p; return (u64)r; }

static void setprime(u64 q) {
    static const long long P7[8] = {1, 5, 6, -2, -4, 2, 9, -1};
    p = q; c7 = 7 % p; c2 = 2 % p; c3 = 3 % p;
    inv6 = (p >= 5) ? powmod(6, p - 2) : 0;
    for (int i = 0; i < 8; i++) pc[i] = lift(P7[i]);
}

static u64 f(u64 x) {
    if (fam == 1) { u64 t = submod(mulmod(x, x), c7); return mulmod(mulmod(x, t), inv6); }
    if (fam == 2) {
        u64 v = submod(mulmod(x, x), c2); v = submod(mulmod(v, v), c2); v = submod(mulmod(v, v), c2);
        return mulmod(v, v);
    }
    if (fam == 3) {
        u64 v = mulmod(x, submod(mulmod(x, x), c3)); v = mulmod(v, submod(mulmod(v, v), c3));
        return mulmod(v, v);
    }
    u64 s = pc[0];
    for (int i = 1; i < 8; i++) s = addmod(mulmod(s, x), pc[i]);
    return addmod(mulmod(addmod(x, c2), s), x);
}
static int inA(u64 x) {
    if (fam == 1) return x == 0 || x == 1 % p || x == p - 1;
    if (fam == 2) return x == 1 % p;
    if (fam == 3) return x == 0;
    return x == (p - c2) % p;
}
static int sizeA(void) {  // number of distinct elements of A in GF(p)
    if (fam == 1) return p == 2 ? 2 : 3;
    return 1;
}

// ---- primes -----------------------------------------------------------------------------
static uint8_t *comp;  // comp[n] = 1 iff n is composite (n >= 2)
static void sieve(u64 n) {
    comp = calloc(n + 1, 1);
    if (!comp) { fprintf(stderr, "out of memory\n"); exit(2); }
    for (u64 i = 2; i * i <= n; i++) if (!comp[i]) for (u64 j = i * i; j <= n; j += i) comp[j] = 1;
}

// ---- mode full: periodic points by removing in-degree-0 points ------------------------------
static int term_by_peeling(u32 *F, uint8_t *deg, u32 *stack) {
    u64 n = p, top = 0, left = n;
    memset(deg, 0, n);
    for (u64 x = 0; x < n; x++) { F[x] = (u32)f(x); if (deg[F[x]] < 255) deg[F[x]]++; }
    // in-degree is at most deg f <= 18 < 255, so the counter never saturates
    for (u64 x = 0; x < n; x++) if (deg[x] == 0) stack[top++] = (u32)x;
    while (top) {
        u32 x = stack[--top]; left--;
        deg[x] = 255;  // removed
        u32 y = F[x];
        if (--deg[y] == 0) stack[top++] = y;
    }
    // what is left (deg != 255) is the set of periodic points
    u64 bad = 0, inside = 0;
    for (u64 x = 0; x < n; x++) if (deg[x] != 255) { if (inA(x)) inside++; else bad++; }
    if (inside + bad != left) { fprintf(stderr, "internal count error at p=%llu\n", (unsigned long long)p); exit(2); }
    if ((int)inside != sizeA()) {  // every point of A is periodic for these four families
        fprintf(stderr, "A not periodic at p=%llu (fam %d)\n", (unsigned long long)p, fam); exit(2);
    }
    return bad == 0;
}

// ---- mode certs ------------------------------------------------------------------------------
static u64 steps;      // f evaluations in orbit checks
static u64 maxcycle;

// 1 iff a point m and L >= 1 are found on the orbit of x with f^L(m) = m and m, f(m), ... not in A
static int orbit_avoids_A(u64 x) {
    x %= p;
    u64 power = 1, lam = 1, tort = x, hare = f(x); steps++;
    while (tort != hare) {
        if (power == lam) { tort = hare; power <<= 1; lam = 0; }
        hare = f(hare); lam++; steps++;
    }
    // claim: f^lam(tort) = tort. Check it directly while testing membership.
    u64 c = tort;
    for (u64 i = 0; i < lam; i++) { if (inA(c)) return 0; c = f(c); steps++; }
    if (c != tort) return 0;
    if (lam > maxcycle) maxcycle = lam;
    return 1;
}

static int collapses_by_traversal(uint8_t *st) {
    memset(st, 0, p);
    for (u64 x = 0; x < p; x++) {
        if (st[x]) continue;
        u64 c = x;
        while (st[c] == 0) { st[c] = 1; c = f(c); }
        if (st[c] == 1) {            // the path from x closed a new cycle through c
            u64 d = c;
            do { if (!inA(d)) return 0; d = f(d); } while (d != c);
        }
        c = x;
        while (st[c] == 1) { st[c] = 2; c = f(c); }
    }
    return 1;
}

static int euler(u64 a) { a %= p; if (a == 0) return 0; return powmod(a, (p - 1) / 2) == 1 ? 1 : -1; }
static u64 sqrtmod(u64 a) {  // a nonzero square, p odd; the caller checks the answer
    a %= p;
    u64 q = p - 1; int s = 0;
    while ((q & 1) == 0) { q >>= 1; s++; }
    u64 z = 2; while (euler(z) != -1) z++;
    u64 c = powmod(z, q), t = powmod(a, q), r = powmod(a, (q + 1) / 2); int m = s;
    while (t != 1) {
        int i = 0; u64 t2 = t;
        while (t2 != 1) { t2 = mulmod(t2, t2); i++; if (i >= m) return 0; }
        u64 b = c; for (int j = 0; j < m - i - 1; j++) b = mulmod(b, b);
        m = i; c = mulmod(b, b); t = mulmod(t, c); r = mulmod(r, b);
    }
    return r;
}

// polynomials over GF(p), lowest degree first, degree < 16; deg -1 = zero
typedef struct { u64 c[16]; int d; } poly;
static void pnorm(poly *a) { while (a->d >= 0 && a->c[a->d] == 0) a->d--; }
static void prem(poly *a, const poly *g) {  // a := a mod g, g nonzero
    u64 inv = powmod(g->c[g->d], p - 2);
    for (int i = a->d; i >= g->d; i--) {
        u64 q = mulmod(a->c[i], inv);
        if (!q) continue;
        for (int j = 0; j <= g->d; j++) a->c[i - g->d + j] = submod(a->c[i - g->d + j], mulmod(q, g->c[j]));
    }
    if (a->d >= g->d) a->d = g->d - 1;
    pnorm(a);
}
static void pmulrem(poly *r, const poly *a, const poly *b, const poly *g) {  // r := a b mod g, deg a, b < deg g <= 7
    poly t; memset(&t, 0, sizeof t); t.d = -1;
    if (a->d >= 0 && b->d >= 0) {
        for (int i = 0; i <= a->d; i++) for (int j = 0; j <= b->d; j++)
            t.c[i + j] = addmod(t.c[i + j], mulmod(a->c[i], b->c[j]));
        t.d = a->d + b->d;
        prem(&t, g);
    }
    *r = t;
}
static void ppow(poly *r, const poly *base, u64 e, const poly *g) {  // base^e mod g
    poly b = *base, acc; memset(&acc, 0, sizeof acc); acc.c[0] = 1; acc.d = 0;
    prem(&b, g); prem(&acc, g);
    while (e) {
        if (e & 1) pmulrem(&acc, &acc, &b, g);
        pmulrem(&b, &b, &b, g);
        e >>= 1;
    }
    *r = acc;
}
static void pgcd(poly *r, poly a, poly b) {
    while (b.d >= 0) { prem(&a, &b); poly t = a; a = b; b = t; }
    *r = a;
}
// a root of P in GF(p), or p if none was found
static u64 root_of_P(void) {
    poly g; memset(&g, 0, sizeof g); g.d = 7;
    for (int i = 0; i < 8; i++) g.c[7 - i] = pc[i];
    poly x; memset(&x, 0, sizeof x); x.c[1] = 1; x.d = 1;
    poly h; ppow(&h, &x, p, &g);               // x^p mod P
    h.c[1] = submod(h.c[1], 1); if (h.d < 1) h.d = 1; pnorm(&h);
    poly lin;
    if (h.d < 0) lin = g; else pgcd(&lin, g, h);   // product of the distinct linear factors
    if (lin.d <= 0) return p;
    for (u64 a = 0; lin.d > 1 && a < 400; a++) {
        poly xa; memset(&xa, 0, sizeof xa); xa.c[0] = a % p; xa.c[1] = 1; xa.d = 1;
        poly w; ppow(&w, &xa, (p - 1) / 2, &lin);
        w.c[0] = submod(w.c[0], 1); if (w.d < 0) w.d = 0; pnorm(&w);
        if (w.d < 0) continue;
        poly d; pgcd(&d, lin, w);
        if (d.d > 0 && d.d < lin.d) lin = d;
    }
    if (lin.d != 1) return p;
    return mulmod(submod(0, lin.c[0]), powmod(lin.c[1], p - 2));
}
static u64 evalP(u64 z) { u64 s = pc[0]; for (int i = 1; i < 8; i++) s = addmod(mulmod(s, z), pc[i]); return s; }

static long long lem_case[4];
static long long lemma_every = 1, lemma_seen, lemma_walked;  // FAM 2, 3: walk the orbit of 2 at every K-th code-1 prime
static int lemma_witness(void) {
    if (fam == 1) {
        if (euler(13) == 1) {
            u64 r = sqrtmod(13);
            lem_case[0]++;
            return mulmod(r, r) == 13 % p && f(r) == r && !inA(r);
        }
        if (euler(19) == 1 && euler(p - 5 % p) == 1) {
            u64 a = sqrtmod(19), s = sqrtmod(p - 5 % p);
            u64 u = mulmod(addmod(a, s), powmod(2, p - 2));
            lem_case[1]++;
            return mulmod(a, a) == 19 % p && mulmod(s, s) == (p - 5 % p) % p && f(f(u)) == u && !inA(u);
        }
        return 0;
    }
    if (fam == 2 || fam == 3) {
        lem_case[0]++;
        if (!(fam == 2 ? p % 12 == 7 : euler(3) == -1)) return 0;
        if (lemma_seen++ % lemma_every) return 1;   // condition only (the lemma is proved in the review draft)
        lemma_walked++;
        return orbit_avoids_A(2);
    }
    u64 r = root_of_P();
    lem_case[0]++;
    return r < p && evalP(r) == 0 && f(r) == r && !inA(r);
}

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "usage: full FAM N | term FAM P | certs FAM HI CODES ESCAPES [prefix]\n"); return 2; }
    fam = atoi(argv[2]);
    u64 n = strtoull(argv[3], 0, 10);
    if (fam < 1 || fam > 4 || n < 5 || n >= (1ULL << 31)) { fprintf(stderr, "bad arguments\n"); return 2; }
    sieve(n);
    if (!strcmp(argv[1], "full")) {
        u32 *F = malloc(sizeof(u32) * (n + 1)), *stack = malloc(sizeof(u32) * (n + 1));
        uint8_t *deg = malloc(n + 1);
        long long np = 0, nt = 0;
        for (u64 q = (fam == 1 ? 5 : 2); q <= n; q++) {
            if (comp[q]) continue;
            setprime(q); np++;
            if (term_by_peeling(F, deg, stack)) { nt++; printf("T %llu\n", (unsigned long long)q); }
        }
        printf("DONE fam=%d N=%llu primes=%lld terms=%lld\n", fam, (unsigned long long)n, np, nt);
        return 0;
    }
    if (!strcmp(argv[1], "term")) {  // one prime: traversal of all of GF(p), and the peeling method
        if (comp[n]) { fprintf(stderr, "%llu is not prime\n", (unsigned long long)n); return 2; }
        setprime(n);
        uint8_t *st1 = malloc(n);
        int t1 = collapses_by_traversal(st1);
        u32 *F = malloc(sizeof(u32) * n), *stack = malloc(sizeof(u32) * n);
        int t2 = term_by_peeling(F, st1, stack);
        printf("TERM fam=%d p=%llu traversal=%d peeling=%d\n", fam, (unsigned long long)n, t1, t2);
        return t1 == t2 ? (t1 ? 0 : 1) : 2;
    }
    if (strcmp(argv[1], "certs") || argc < 6) { fprintf(stderr, "bad mode\n"); return 2; }
    FILE *cf = fopen(argv[4], "rb"); if (!cf) { perror(argv[4]); return 2; }
    uint8_t *codes = malloc(n + 1); size_t ncodes = fread(codes, 1, n + 1, cf); fclose(cf);
    FILE *ef = fopen(argv[5], "r"); if (!ef) { perror(argv[5]); return 2; }
    u64 *ep = malloc(sizeof(u64) * 100000), *ex = malloc(sizeof(u64) * 100000); size_t ne = 0;
    unsigned long long a, b;
    while (ne < 100000 && fscanf(ef, "%llu %llu", &a, &b) == 2) { ep[ne] = a; ex[ne] = b; ne++; }
    fclose(ef);
    if (argc > 7 && !strcmp(argv[6], "all")) lemma_every = atoll(argv[7]);
    if (lemma_every < 1) { fprintf(stderr, "bad K\n"); return 2; }
    u64 from = getenv("TCP_FROM") ? strtoull(getenv("TCP_FROM"), 0, 10) : 0; long long skipped = 0;
    uint8_t *st = NULL; u64 stcap = 0;
    long long np = 0, n0 = 0, n1 = 0, norb = 0, nesc = 0, fail = 0, big = 0, used = 0;
    size_t k = 0;
    for (u64 q = 5; q <= n; q++) {
        if (comp[q]) continue;
        if (k >= ncodes) { fail++; if (fail <= 20) printf("FAIL no code for p=%llu\n", (unsigned long long)q); k++; continue; }
        int code = codes[k++]; np++;
        if (q < from) { skipped++; continue; }
        setprime(q);
        int ok;
        if (code == 0) {
            n0++;
            if (q > stcap) { free(st); st = malloc(q); stcap = q; }
            ok = collapses_by_traversal(st);
            printf("TERM %llu %s\n", (unsigned long long)q, ok ? "collapses" : "DOES NOT COLLAPSE");
        } else if (code == 1) {
            n1++; ok = lemma_witness();
        } else if (code < 255) {
            norb++; if ((u64)code >= q) big++;
            ok = orbit_avoids_A((u64)code);
        } else {
            nesc++; ok = 0;
            for (size_t i = 0; i < ne; i++) if (ep[i] == q) { ok = ex[i] < q && orbit_avoids_A(ex[i]); used++; break; }
        }
        if (!ok) { fail++; if (fail <= 20) printf("FAIL p=%llu code=%d\n", (unsigned long long)q, code); }
        if ((np & 0xFFFFF) == 0) { fprintf(stderr, "fam %d: %lld primes done, p=%llu, steps=%llu, fail=%lld\n",
                                           fam, np, (unsigned long long)q, (unsigned long long)steps, fail); }
    }
    int prefix = argc > 6 && !strcmp(argv[6], "prefix");  // HI below the recorded bound: a prefix of the codes
    if (!prefix && k != ncodes) { fail++; printf("FAIL %zu codes for %zu primes\n", ncodes, k); }
    if (!prefix && used != (long long)ne) { fail++; printf("FAIL %zu escape lines, %lld used\n", ne, used); }
    printf("SUMMARY fam=%d hi=%llu primes=%lld term=%lld lemma=%lld (case0=%lld case1=%lld) orbit=%lld escape=%lld "
           "start>=p:%lld orbit_steps=%llu maxcycle=%llu failures=%lld\n",
           fam, (unsigned long long)n, np, n0, n1, lem_case[0], lem_case[1], norb, nesc, big,
           (unsigned long long)steps, (unsigned long long)maxcycle, fail);
    if (skipped) printf("WINDOW only the primes >= %llu were checked; %lld smaller primes were not\n", (unsigned long long)from, skipped);
    if (fam == 2 || fam == 3)
        printf("LEMMA fam=%d code-1 primes with the condition tested: %lld, with the explicit cycle from 2 walked: %lld (every %lld-th)\n",
               fam, lemma_seen, lemma_walked, lemma_every);
    printf(fail ? "RESULT FAIL\n" : "RESULT ok\n");
    return fail ? 1 : 0;
}
