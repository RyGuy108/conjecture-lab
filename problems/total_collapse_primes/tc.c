// Total-collapse prime scan with per-prime certificates.
//
//   tc FAM LO HI CODEFILE [MAXTRIES]
//
// FAM: 1 = A401667, K(u) = (u^3 - 7u)/6, A = {-1, 0, 1}
//      2 = A400024, T(x) = V_8(x)^2,       A = {1}
//      3 = A400025, T(x) = V_9(x)^2,       A = {0}
//      4 = A402659, T(x) = V_5(x)^2,       A = {0, 1}     (V_5 = x(x^4 - 5x^2 + 5))
//      5 = A400026, T(x) = V_7(x)^2,       A = {0, 1}     (V_7 = x(x^6 - 7x^4 + 14x^2 - 7))
//      6 = A402936, D(x) = x^2 (x - 2)^2,  A = the fixed points of D
//      7 = A402158, T(z) = (z + 2) P(z) + z, A = {-2},
//          P(z) = z^7 + 5z^6 + 6z^5 - 2z^4 - 4z^3 + 2z^2 + 9z - 1
// For every prime p in [LO, HI] (LO >= 5, HI < 2^31) appends one byte to CODEFILE:
//   0   p is a term (full traversal of GF(p): every x reaches A)
//   1   lemma: A401667: 13 is a QR (p > 13), or 19 and -5 are QRs (p > 19);
//              A400024: p == 7 (mod 12); A400025: 3 is a non-residue;
//              A402158: p > 11 and P has a root in GF(p); none for 4..6
//   c   2 <= c <= 254: the orbit of x = c never enters A (it closes a cycle avoiding A)
//   255 same with an explicit start x printed on stdout as "E p x"
// Terms are printed as "T p". Statistics go to stderr.
// Method: Brent cycle detection from x = 2, 3, ...; a walk stops early when it enters A or
// meets a distinguished point already known to reach A (hash set per prime). After MAXTRIES
// good walks, or a step budget, the full functional graph is traversed.
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

typedef uint64_t u64;
typedef uint32_t u32;

static u64 P, PM1;            // the prime and p - 1 (plain residues)
static u32 PINV;              // -p^{-1} mod 2^32 (Montgomery)
static u64 M1, MM1, M2, M3, M5, M7, M14, M6INV, MM2;  // Montgomery forms of 1, -1, 2, 3, 5, 7, 14, 1/6, -2
static u64 PC[8];                 // Montgomery forms of P's coefficients (family 7), leading first
static int FAM;

// Montgomery product with R = 2^32; inputs and output in [0, p); needs p < 2^31.
static inline u64 mont(u64 a, u64 b) {
    u64 t = a * b; u32 m = (u32)t * PINV; u64 u = (t + (u64)m * P) >> 32;
    return u >= P ? u - P : u;
}
static inline u64 subm(u64 a, u64 b) { return a >= b ? a - b : a + P - b; }
static inline u64 addm(u64 a, u64 b) { u64 c = a + b; return c >= P ? c - P : c; }
static inline u64 f(u64 x);
static inline u64 toM(u64 a) { return ((unsigned __int128)(a % P) << 32) % P; }
static inline u64 fromM(u64 a) { return mont(a, 1); }

// f in the Montgomery domain (conjugate of f by x -> xR mod p, so cycles correspond).
static inline u64 f(u64 x) {
    switch (FAM) {
    case 1: { u64 t = subm(mont(x, x), M7); return mont(mont(x, t), M6INV); }
    case 2: { u64 v = subm(mont(x, x), M2); v = subm(mont(v, v), M2); v = subm(mont(v, v), M2);
              return mont(v, v); }
    case 3: { u64 v = mont(x, subm(mont(x, x), M3)); v = mont(v, subm(mont(v, v), M3));
              return mont(v, v); }
    case 4: { u64 x2 = mont(x, x); u64 t = subm(x2, M5); t = mont(t, x2); t = addm(t, M5);
              t = mont(t, x); return mont(t, t); }
    case 5: { u64 x2 = mont(x, x); u64 t = subm(x2, M7); t = mont(t, x2); t = addm(t, M14);
              t = mont(t, x2); t = subm(t, M7); t = mont(t, x); return mont(t, t); }
    case 6: { u64 t = mont(x, subm(x, M2)); return mont(t, t); }
    default: { u64 t = PC[0]; for (int i = 1; i < 8; i++) t = addm(mont(t, x), PC[i]);
              return addm(mont(addm(x, M2), t), x); }
    }
}
// membership in A, for a Montgomery-form value
static inline int inA(u64 x) {
    switch (FAM) {
    case 1: return x == 0 || x == M1 || x == MM1;
    case 2: return x == M1;
    case 3: return x == 0;
    case 4: case 5: return x == 0 || x == M1;
    case 6: return f(x) == x;
    default: return x == MM2;
    }
}
static inline u64 mulm(u64 a, u64 b) { return (u64)(((unsigned __int128)a * b) % P); }
static u64 powm(u64 a, u64 e) { u64 r = 1; a %= P; while (e) { if (e & 1) r = mulm(r, a); a = mulm(a, a); e >>= 1; } return r; }
static int qr(u64 a) { return powm(a % P, (P - 1) / 2) == 1; }

// Family 7: does P (monic, degree 7) have a root in GF(p)? deg gcd(P, x^p - x) > 0, with
// plain residues. Any root r of P is a fixed point (T(z) - z = (z + 2) P(z)) and r != -2 since
// P(-2) = -11, so for p != 11 a root is a periodic point outside A = {-2}.
static const long long PCOEF[8] = {-1, 9, 2, -4, -2, 6, 5, 1};  // lowest degree first
static void pred(u64 *a, int *da, const u64 *g, int dg) {  // a mod g, g monic
    for (int i = *da; i >= dg; i--) {
        u64 c = a[i]; if (!c) continue;
        for (int j = 0; j <= dg; j++) a[i - dg + j] = subm(a[i - dg + j], mulm(c, g[j]));
    }
    int d = dg - 1; while (d >= 0 && a[d] == 0) d--; *da = d;
}
static int p7_has_root(void) {
    u64 g[8]; for (int i = 0; i < 8; i++) g[i] = PCOEF[i] >= 0 ? (u64)PCOEF[i] % P : P - (u64)(-PCOEF[i]) % P;
    u64 r[16] = {1}, b[16] = {0, 1}; int dr = 0, db = 1;
    for (u64 e = P; e; e >>= 1) {
        u64 t[16];
        if (e & 1) {
            memset(t, 0, sizeof t);
            for (int i = 0; i <= dr; i++) for (int j = 0; j <= db; j++) t[i + j] = (t[i + j] + mulm(r[i], b[j])) % P;
            int dt = dr + db; pred(t, &dt, g, 7); memcpy(r, t, sizeof t); dr = dt; if (dr < 0) return 1;
        }
        memset(t, 0, sizeof t);
        for (int i = 0; i <= db; i++) for (int j = 0; j <= db; j++) t[i + j] = (t[i + j] + mulm(b[i], b[j])) % P;
        int dt = 2 * db; pred(t, &dt, g, 7); memcpy(b, t, sizeof t); db = dt;
    }
    // h = x^p - x mod g
    u64 h[16] = {0}; memcpy(h, r, sizeof(u64) * 8); int dh = dr < 1 ? 1 : dr;
    h[1] = subm(h[1], 1); while (dh >= 0 && h[dh] == 0) dh--;
    if (dh < 0) return 1;  // g divides x^p - x
    u64 a[16] = {0}; memcpy(a, g, sizeof(u64) * 8); int da = 7;
    while (dh >= 0) {  // Euclid: gcd(a, h)
        u64 inv = powm(h[dh], P - 2), m[16] = {0};
        for (int i = 0; i <= dh; i++) m[i] = mulm(h[i], inv);
        pred(a, &da, m, dh);
        u64 t[16]; memcpy(t, a, sizeof t); memcpy(a, m, sizeof t); memcpy(h, t, sizeof t);
        int tt = da; da = dh; dh = tt;
    }
    return da > 0;
}

static int lemma(void) {
    switch (FAM) {
    case 4: case 5: case 6: return 0;
    case 7: return P > 11 && p7_has_root();
    case 1:
        if (P > 13 && qr(13)) return 1;
        if (P > 19 && qr(19) && qr(P - 5)) return 1;
        return 0;
    case 2: return P % 12 == 7;
    default: return !qr(3);  // family 3
    }
}

// --- distinguished-point hash (open addressing, generation stamps) ---
#define DPBITS 5
#define DPMASK ((1u << DPBITS) - 1)
static u32 *hkey, *hgen; static u32 hcap, gen, hcount;
static void hreset(void) { gen++; hcount = 0; }
static void hgrow(void);
static int hfind(u32 k) {
    u32 h = (k * 2654435761u) & (hcap - 1);
    while (hgen[h] == gen) { if (hkey[h] == k) return 1; h = (h + 1) & (hcap - 1); }
    return 0;
}
static void hins(u32 k) {
    if (2 * (hcount + 1) > hcap) hgrow();
    u32 h = (k * 2654435761u) & (hcap - 1);
    while (hgen[h] == gen) { if (hkey[h] == k) return; h = (h + 1) & (hcap - 1); }
    hgen[h] = gen; hkey[h] = k; hcount++;
}
static void hgrow(void) {
    u32 oc = hcap; u32 *ok = hkey, *og = hgen; u32 og_gen = gen;
    hcap *= 2; hkey = malloc(sizeof(u32) * hcap); hgen = calloc(hcap, sizeof(u32));
    gen = 1; hcount = 0;  // fresh table: stamp 1
    for (u32 i = 0; i < oc; i++) if (og[i] == og_gen) {
        u32 h = (ok[i] * 2654435761u) & (hcap - 1);
        while (hgen[h] == gen) h = (h + 1) & (hcap - 1);
        hgen[h] = gen; hkey[h] = ok[i]; hcount++;
    }
    free(ok); free(og);
}

static u32 *walkdp; static u64 walkcap;
static long long steps_total, walks_total, fulls, full_bad;

// 1 = orbit of x reaches A (or a known-good point), 0 = closes a cycle avoiding A
static int walk(u64 x) {
    u64 nd = 0;
    if (inA(x)) return 1;
    u64 tort = x, hare = x, power = 1, lam = 0;
    for (;;) {
        hare = f(hare); lam++; steps_total++;
        if (inA(hare)) goto good;
        if ((hare & DPMASK) == 0) {
            if (hfind((u32)hare)) goto good;
            if (nd == walkcap) { walkcap *= 2; walkdp = realloc(walkdp, sizeof(u32) * walkcap); }
            walkdp[nd++] = (u32)hare;
        }
        if (hare == tort) return 0;  // hare walked the whole cycle from tort; no point in A
        if (lam == power) { tort = hare; power <<= 1; lam = 0; }
    }
good:
    for (u64 i = 0; i < nd; i++) hins(walkdp[i]);
    return 1;
}

static uint8_t *st; static u64 stcap;
// returns -1 if every x reaches A, else a start x whose orbit avoids A
static long long full_traverse(void) {
    fulls++;
    if (P > stcap) { free(st); stcap = P; st = malloc(P); }
    memset(st, 0, P);
    for (u64 x = 0; x < P; x++) if (inA(x)) st[x] = 2;
    for (u64 x = 0; x < P; x++) {
        if (st[x]) continue;
        u64 c = x;
        while (st[c] == 0) { st[c] = 1; c = f(c); }
        if (st[c] == 1) { full_bad++; return (long long)fromM(x); }  // closed a cycle on this path
        c = x;
        while (st[c] == 1) { st[c] = 2; c = f(c); }
    }
    return -1;
}

int main(int argc, char **argv) {
    if (argc < 5) { fprintf(stderr, "usage: tc FAM LO HI CODEFILE [MAXTRIES]\n"); return 2; }
    FAM = atoi(argv[1]); u64 lo = strtoull(argv[2], 0, 10), hi = strtoull(argv[3], 0, 10);
    int maxtries = argc > 5 ? atoi(argv[5]) : 4000;
    if (lo < 5 || hi >= (1ULL << 31) || FAM < 1 || FAM > 7) { fprintf(stderr, "bad args\n"); return 2; }
    FILE *cf = fopen(argv[4], "wb");
    hcap = 1 << 16; hkey = malloc(sizeof(u32) * hcap); hgen = calloc(hcap, sizeof(u32)); gen = 0;
    walkcap = 1024; walkdp = malloc(sizeof(u32) * walkcap);
    // segmented sieve
    u64 sq = (u64)sqrtl((long double)hi) + 2; uint8_t *small = calloc(sq + 1, 1);
    u64 *sp = malloc(sizeof(u64) * (sq + 1)); u64 nsp = 0;
    for (u64 i = 2; i <= sq; i++) if (!small[i]) { sp[nsp++] = i; for (u64 j = i * i; j <= sq; j += i) small[j] = 1; }
    const u64 SEG = 1 << 22; uint8_t *seg = malloc(SEG);
    long long nprimes = 0, nlemma = 0, nterms = 0, nesc = 0, hist[256] = {0};
    for (u64 base = lo; base <= hi; base += SEG) {
        u64 top = base + SEG - 1; if (top > hi) top = hi;
        memset(seg, 0, top - base + 1);
        for (u64 i = 0; i < nsp; i++) {
            u64 q = sp[i]; if (q * q > top) break;
            u64 s = (base + q - 1) / q * q; if (s < q * q) s = q * q;
            for (u64 m = s; m <= top; m += q) seg[m - base] = 1;
        }
        for (u64 n = base; n <= top; n++) {
            if (seg[n - base] || n < 2) continue;
            P = n; PM1 = n - 1; nprimes++;
            { u32 inv = (u32)P; for (int k = 0; k < 5; k++) inv *= 2 - (u32)P * inv; PINV = -inv; }
            M1 = toM(1); MM1 = toM(P - 1); M2 = toM(2); M3 = toM(3); M5 = toM(5); M7 = toM(7); M14 = toM(14);
            M6INV = toM(powm(6, P - 2)); MM2 = toM(P - 2);
            { static const long long pc[8] = {1, 5, 6, -2, -4, 2, 9, -1};
              for (int i = 0; i < 8; i++) PC[i] = toM(pc[i] >= 0 ? (u64)pc[i] : P - (u64)(-pc[i])); }
            uint8_t code;
            if (lemma()) { code = 1; nlemma++; }
            else {
                hreset();
                int found = 0; u64 c = 2; int tries = 0;
                long long budget = (long long)(40.0 * sqrt((double)P)) * 50 + 100000;
                long long s0 = steps_total;
                while (tries < maxtries && steps_total - s0 < budget && c < P) {
                    walks_total++; tries++;
                    if (!walk(toM(c))) { found = 1; break; }
                    c++;
                }
                if (found && c <= 254) code = (uint8_t)c;
                else if (found) { code = 255; nesc++; printf("E %llu %llu\n", (unsigned long long)P, (unsigned long long)c); }
                else {
                    long long bad = full_traverse();
                    if (bad < 0) { code = 0; nterms++; printf("T %llu\n", (unsigned long long)P); }
                    else { code = 255; nesc++; printf("E %llu %lld\n", (unsigned long long)P, bad); }
                }
                fflush(stdout);
            }
            hist[code]++;
            fputc(code, cf);
        }
    }
    fclose(cf);
    fprintf(stderr, "fam=%d [%llu,%llu] primes=%lld lemma=%lld terms=%lld escapes=%lld walks=%lld steps=%lld fulls=%lld full_bad=%lld\n",
            FAM, (unsigned long long)lo, (unsigned long long)hi, nprimes, nlemma, nterms, nesc, walks_total, steps_total, fulls, full_bad);
    fprintf(stderr, "codes:"); for (int i = 0; i < 256; i++) if (hist[i]) fprintf(stderr, " %d:%lld", i, hist[i]); fprintf(stderr, "\n");
    return 0;
}
