/* Audit program (account D, 2027-01-01), own code, for a113257_sieve.c and a113257_cert.c.

   Compile:  cc -O2 -DSIEVE_PATH='"<checkout>/problems/a113257_no_square/a113257_sieve.c"' \
                 -o a113257_own a113257_no_square_audit_fable_own.c
   The folder's file is included unchanged (its main is renamed), so its function build() is
   called directly and its table is compared entry by entry with values computed here.

   Own computation of a(n) mod m for every n <= N, m = p^t, from
       a(n) = sum_{k=1}^{n} (n+1-k)^(2k^2)            (k = n-i+1 in the definition)
   without any period: for each residue rho of n mod m the partial sums
       S_rho(j) = sum_{k=1}^{j} ((rho+1-k) mod m)^(2k^2) mod m
   are run through j = 1..N and a(n) = S_(n mod m)(n). A term is looked up as
       unit base b:      b^(2k^2 mod ord(b))   (table of the powers of b up to its order)
       base divisible by p: 0 if 2k^2 >= t, else the power computed directly.
   "direct" below is the definition itself: sum_{i=1}^{n} (i^2)^((n-i+1)^2) mod m with the full
   exponent in a square-and-multiply loop.

   Modes:
     tables N0 m1 m2 ...   for each m: build() of the folder against own values for n <= nb+2T+N0,
                           and own values against the direct sum for n <= N0
     sieve LO HI CUT m1 ...  own sieve of [LO, HI] with own tables of own period m*lcm(m, lambda);
                           prints survivors of the first CUT moduli and of all moduli
     cert LO HI QMAX       own "first modulus among 4, 3, 5, 7, ... with a(n) a non-square", as
                           lines "n m r" (to compare with a113257_cert and result.json) */
#define main folder_sieve_main
#include SIEVE_PATH
#undef main
#include <string.h>

static u64 mpow(u64 b, u64 e, u64 m) { u64 r = 1 % m; b %= m; while (e) { if (e & 1) r = r * b % m; b = b * b % m; e >>= 1; } return r; }
static u64 mgcd(u64 a, u64 b) { while (b) { u64 t = a % b; a = b; b = t; } return a; }

static void prime_power(u64 m, u64 *p, u64 *t) {
    u64 x = m; *p = 0; *t = 0;
    for (u64 d = 2; d * d <= x; d++) if (x % d == 0) { *p = d; break; }
    if (!*p) *p = x;
    while (x % *p == 0) { x /= *p; (*t)++; }
    if (x != 1 || m < 2) { fprintf(stderr, "%llu is not a prime power\n", (unsigned long long)m); exit(2); }
}

/* own a(n) mod m for n = 0..N (a(0) = 0); returns lambda in *lam_out */
static unsigned short *own_amod(u64 m, u64 N, u64 *lam_out) {
    u64 p, t; prime_power(m, &p, &t);
    u64 *ord = calloc(m, sizeof(u64)), *off = calloc(m + 1, sizeof(u64)), tot = 0, lam = 1;
    for (u64 b = 0; b < m; b++) {
        if (b % p) { u64 o = 1, y = b % m; while (y != 1) { y = y * b % m; o++; } ord[b] = o; lam = lam / mgcd(lam, o) * o; }
        off[b] = tot; tot += ord[b];
    }
    unsigned short *tab = malloc(sizeof(unsigned short) * (tot + 1));
    for (u64 b = 0; b < m; b++) { u64 y = 1 % m; for (u64 j = 0; j < ord[b]; j++) { tab[off[b] + j] = (unsigned short)y; y = y * b % m; } }
    unsigned short *arr = calloc(N + 1, sizeof(unsigned short));
    unsigned int *k2 = malloc(sizeof(unsigned int) * (N + 1));   /* 2k^2 mod lambda (ord(b) divides lambda) */
    for (u64 k = 0; k <= N; k++) k2[k] = (unsigned int)((2 * (k % lam) * (k % lam)) % lam);
    for (u64 rho = 0; rho < m; rho++) {
        u64 s = 0, b = (rho + 1) % m;   /* before the step for k the base is (rho + 1 - k) mod m */
        for (u64 k = 1; k <= N; k++) {
            b = b ? b - 1 : m - 1;
            u64 term;
            if (ord[b]) term = tab[off[b] + k2[k] % ord[b]];
            else term = (2 * k * k >= t) ? 0 : mpow(b, 2 * k * k, m);
            s += term; if (s >= m) s -= m;
            if (k % m == rho) arr[k] = (unsigned short)s;
        }
    }
    free(ord); free(off); free(tab); free(k2);
    *lam_out = lam;
    return arr;
}

static u64 direct(u64 n, u64 m) {   /* the definition, reduced mod m */
    u64 s = 0;
    for (u64 i = 1; i <= n; i++) s = (s + mpow(i * i % m, (n - i + 1) * (n - i + 1), m)) % m;
    return s;
}

static int mode_tables(int argc, char **argv) {
    u64 N0 = strtoull(argv[2], 0, 10); int bad = 0;
    for (int a = 3; a < argc; a++) {
        u64 m = strtoull(argv[a], 0, 10), nb, lam;
        unsigned char *mk; u64 T = build(m, &mk, &nb);
        u64 p, t; prime_power(m, &p, &t);
        u64 N = nb + 2 * T + N0;
        unsigned short *arr = own_amod(m, N, &lam);
        unsigned char *sq = calloc(m, 1); for (u64 y = 0; y < m; y++) sq[y * y % m] = 1;
        u64 e1 = 0, e2 = 0, e3 = 0, kills = 0;
        for (u64 n = 1; n <= N0 && n <= N; n++) if (arr[n] != direct(n, m)) e1++;            /* own against the definition */
        for (u64 n = nb; n <= N; n++) { int k = !sq[arr[n]]; if (mk[n % T] != k) e2++; }      /* folder's table against own */
        for (u64 n = nb; n + T <= N; n++) if (arr[n] != arr[n + T]) e3++;                     /* T is a period of own values */
        for (u64 j = 0; j < T; j++) kills += mk[j];
        u64 least = 0;   /* least period of the own values on [nb, N], among divisors of T */
        for (u64 d = 1; d <= T && !least; d++) { if (T % d) continue; int ok = 1; for (u64 n = nb; n + d <= N && ok; n++) if (arr[n] != arr[n + d]) ok = 0; if (ok) least = d; }
        printf("m %llu lambda %llu nb %llu T %llu killed %llu | n checked to %llu | own!=direct %llu | table!=own %llu | period failures %llu | least period dividing T %llu\n",
               (unsigned long long)m, (unsigned long long)lam, (unsigned long long)nb, (unsigned long long)T, (unsigned long long)kills,
               (unsigned long long)N, (unsigned long long)e1, (unsigned long long)e2, (unsigned long long)e3, (unsigned long long)least);
        fflush(stdout);
        if (e1 || e2 || e3) bad = 1;
        free(arr); free(sq); free(mk);
    }
    printf(bad ? "TABLES: DIFFERENCE FOUND\n" : "TABLES: all equal\n");
    return bad;
}

static int mode_sieve(int argc, char **argv) {
    u64 lo = strtoull(argv[2], 0, 10), hi = strtoull(argv[3], 0, 10); int cut = atoi(argv[4]), r = argc - 5;
    if (lo < 2) { fprintf(stderr, "LO >= 2\n"); return 2; }
    u64 *T = malloc(sizeof(u64) * r), *c = malloc(sizeof(u64) * r); unsigned char **kt = malloc(sizeof(void *) * r);
    for (int i = 0; i < r; i++) {
        u64 m = strtoull(argv[5 + i], 0, 10), lam, p, t; prime_power(m, &p, &t);
        if (t > 8) { fprintf(stderr, "t <= 8 only (period valid from n = 1)\n"); return 2; }
        unsigned short *arr0 = own_amod(m, 1, &lam); free(arr0);
        T[i] = m * (m / mgcd(m, lam) * lam);   /* own period m * lcm(m, lambda), valid for n >= 1 when 2*2^2 >= t */
        unsigned short *arr = own_amod(m, T[i] + 2, &lam);
        unsigned char *sq = calloc(m, 1); for (u64 y = 0; y < m; y++) sq[y * y % m] = 1;
        kt[i] = malloc(T[i]);
        for (u64 n = 2; n < 2 + T[i]; n++) kt[i][n % T[i]] = !sq[arr[n]];
        free(arr); free(sq);
    }
    u64 scut = 0, sall = 0, first[5] = {0}, lastneed = 0, maxi = 0;
    for (u64 n = lo; n <= hi; n++) {
        if (kt[0][n % T[0]]) continue;
        int i; for (i = 1; i < r; i++) if (kt[i][n % T[i]]) break;
        if (i >= cut) { if (scut < 5) first[scut] = n; scut++; }
        if (i == r) { if (sall < 20) printf("survivor %llu\n", (unsigned long long)n); sall++; }
        else if ((u64)i > maxi) { maxi = (u64)i; lastneed = n; }
    }
    printf("own sieve [%llu, %llu], %d moduli: survivors of the first %d moduli %llu (first: %llu %llu %llu), survivors of all %llu; deepest modulus needed: #%llu = %s (at n = %llu)\n",
           (unsigned long long)lo, (unsigned long long)hi, r, cut, (unsigned long long)scut, (unsigned long long)first[0], (unsigned long long)first[1],
           (unsigned long long)first[2], (unsigned long long)sall, (unsigned long long)maxi + 1, argv[5 + maxi], (unsigned long long)lastneed);
    return sall != 0;
}

static int mode_cert(char **argv) {
    u64 lo = strtoull(argv[2], 0, 10), hi = strtoull(argv[3], 0, 10), qmax = strtoull(argv[4], 0, 10);
    unsigned char *done = calloc(hi + 1, 1); u64 *M = calloc(hi + 1, sizeof(u64)), *R = calloc(hi + 1, sizeof(u64)), left = hi - lo + 1, lam;
    for (u64 m = 4; m < qmax && left; m = (m == 4 ? 3 : m + 2)) {
        if (m != 4) { int pr = 1; for (u64 d = 3; d * d <= m; d += 2) if (m % d == 0) pr = 0; if (!pr) continue; }
        unsigned short *arr = own_amod(m, hi, &lam);
        unsigned char *sq = calloc(m, 1); for (u64 y = 0; y < m; y++) sq[y * y % m] = 1;
        for (u64 n = lo; n <= hi; n++) if (!done[n] && !sq[arr[n]]) { done[n] = 1; M[n] = m; R[n] = arr[n]; left--; }
        free(arr); free(sq);
    }
    for (u64 n = lo; n <= hi; n++) printf("%llu %llu %llu\n", (unsigned long long)n, (unsigned long long)M[n], (unsigned long long)R[n]);
    return 0;
}

int main(int argc, char **argv) {
    if (argc >= 4 && !strcmp(argv[1], "tables")) return mode_tables(argc, argv);
    if (argc >= 7 && !strcmp(argv[1], "sieve")) return mode_sieve(argc, argv);
    if (argc == 5 && !strcmp(argv[1], "cert")) return mode_cert(argv);
    fprintf(stderr, "usage: tables N0 m...| sieve LO HI CUT m...| cert LO HI QMAX\n");
    return 2;
}
