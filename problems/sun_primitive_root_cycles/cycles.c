/* Hamilton cycles for Sun's primitive-root cycle conjectures (arXiv:1309.1679).
   Modes (one per run):
     F qlo qhi   Conj 3.10: every prime power q in [qlo,qhi], every a0 in F_q;
                 vertices F_q^*, x~y iff x!=y and a0+xy primitive.
     S plo phi   Conj 3.8 sums: odd primes p, vertices = nonzero squares, x~y iff x+y primitive.
     D plo phi   Conj 3.8 differences: arc x->y iff x-y primitive (directed).
     H plo phi   Conj 3.7(ii) sums on 1..(p-1)/2.
     K plo phi   Conj 3.7(ii) differences on 1..(p-1)/2 (directed).
   Optional 4th arg: 'dump' prints every cycle found (as field-element codes).
   Each cycle is checked here before it is counted. Prints one line per q or p, and a
   final summary. Small instances that the randomized search does not solve are decided by
   exhaustive search (n <= 24), which also proves non-existence. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

static int q, P, K;           /* field size q = P^K */
static int *expt, *logt;      /* exp/log tables w.r.t. a primitive element */
static unsigned char *prim;   /* prim[z] = 1 iff z primitive */
static int *addt;             /* addition table for K > 1 (q*q) or NULL */
static int mode, a0;
static int n, *vert;          /* vertices -> field element codes */

static uint64_t rs = 88172645463325252ULL;
static inline uint64_t rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }

static int gcd(int a, int b) { while (b) { int t = a % b; a = b; b = t; } return a; }

static int is_prime(int m) { if (m < 2) return 0; for (int d = 2; (long)d * d <= m; d++) if (m % d == 0) return 0; return 1; }
static int prime_power(int m, int *pp, int *kk) {
  for (int p = 2; p <= m; p++) if (m % p == 0) { int k = 0; while (m % p == 0) { m /= p; k++; }
      if (m != 1 || !is_prime(p)) return 0;
      *pp = p; *kk = k; return 1; }
  return 0;
}

/* element codes: integer with base-P digits = polynomial coefficients */
static int fadd(int a, int b) {
  if (K == 1) { int s = a + b; return s >= q ? s - q : s; }
  return addt[a * q + b];
}
static int fmul(int a, int b) {
  if (!a || !b) return 0;
  if (K == 1) return (int)((long)a * b % q);
  int s = logt[a] + logt[b]; if (s >= q - 1) s -= q - 1; return expt[s];
}

static int build_field(int qq) {
  free(expt); free(logt); free(prim); free(addt); addt = NULL;
  q = qq; if (!prime_power(q, &P, &K)) return 0;
  expt = malloc(sizeof(int) * q); logt = malloc(sizeof(int) * q); prim = calloc(q, 1);
  if (K == 1) {
    if (q == 2) { expt[0] = 1; logt[1] = 0; }
    for (int g = 2; g < q; g++) { /* find primitive root by order */
      long x = 1; int ord = 0; do { x = x * g % q; ord++; } while (x != 1);
      if (ord == q - 1) { long y = 1; for (int i = 0; i < q - 1; i++) { expt[i] = (int)y; logt[y] = i; y = y * g % q; } break; }
    }
  } else {
    addt = malloc(sizeof(int) * (size_t)q * q);
    for (int a = 0; a < q; a++) for (int b = 0; b < q; b++) {
      int r = 0, m = 1, x = a, y = b; for (int i = 0; i < K; i++) { r += ((x % P + y % P) % P) * m; x /= P; y /= P; m *= P; } addt[a * q + b] = r; }
    /* search monic f of degree K (low coeffs c) such that X has order q-1 mod f */
    int pk1 = q / P; int found = 0;
    for (int c = 1; c < q && !found; c++) {
      /* multiply by X: shift digits, reduce X^K = -c */
      int x = 1, ord = 0;
      do {
        int top = x / pk1, low = x % pk1, nx = low * P; /* X*x */
        if (top) { int t = 0, m = 1, cc = c; for (int i = 0; i < K; i++) { t += ((P - cc % P) % P * top % P) * m; cc /= P; m *= P; } nx = fadd(nx, t); }
        x = nx; ord++;
      } while (x != 1 && x != 0 && ord < q);
      if (x == 1 && ord == q - 1) {
        found = 1; x = 1;
        for (int i = 0; i < q - 1; i++) { expt[i] = x; logt[x] = i;
          int top = x / pk1, low = x % pk1, nx = low * P;
          if (top) { int t = 0, m = 1, cc = c; for (int j = 0; j < K; j++) { t += ((P - cc % P) % P * top % P) * m; cc /= P; m *= P; } nx = fadd(nx, t); }
          x = nx; }
      }
    }
    if (!found) { fprintf(stderr, "no primitive polynomial for q=%d\n", q); exit(2); }
  }
  for (int z = 1; z < q; z++) prim[z] = gcd(logt[z], q - 1) == 1;
  return 1;
}

static inline int arc(int u, int v) {
  int x = vert[u], y = vert[v];
  switch (mode) {
    case 'F': return prim[fadd(a0, fmul(x, y))];
    case 'S': case 'H': return prim[(x + y) % q];
    default: return prim[(x - y + q) % q];
  }
}

/* ---- randomized insertion ---- */
static int *nx, *pv, *inC, *mem, *pos, *pend;
static int insertion(int tries_scale) {
  int m = 0; for (int i = 0; i < n; i++) inC[i] = 0;
  /* initial triangle u->v->w->u */
  int ok = 0;
  for (int t = 0; t < 50 * n && !ok; t++) {
    int u = rnd() % n, v = rnd() % n, w = rnd() % n;
    if (u != v && v != w && w != u && arc(u, v) && arc(v, w) && arc(w, u)) {
      nx[u] = v; nx[v] = w; nx[w] = u; pv[v] = u; pv[w] = v; pv[u] = w;
      inC[u] = inC[v] = inC[w] = 1; mem[0] = u; mem[1] = v; mem[2] = w; pos[u] = 0; pos[v] = 1; pos[w] = 2; m = 3; ok = 1; }
  }
  if (!ok) return 0;
  int np = 0; for (int i = 0; i < n; i++) if (!inC[i]) pend[np++] = i;
  for (int i = np - 1; i > 0; i--) { int j = rnd() % (i + 1); int t = pend[i]; pend[i] = pend[j]; pend[j] = t; }
  long budget = (long)tries_scale * n + 1000;
  while (np > 0 && budget-- > 0) {
    int k = rnd() % np, w = pend[k];
    int c = mem[rnd() % m], done = 0;
    for (int s = 0; s < m; s++, c = nx[c]) {
      if (arc(c, w) && arc(w, nx[c])) { /* insert */
        int d = nx[c]; nx[c] = w; pv[w] = c; nx[w] = d; pv[d] = w; inC[w] = 1; mem[m] = w; pos[w] = m; m++;
        pend[k] = pend[--np]; done = 1; break; }
    }
    if (done) continue;
    /* swap move: w replaces some y = nx[c] with c->w->nx[y] */
    c = mem[rnd() % m];
    for (int s = 0; s < m; s++, c = nx[c]) {
      int y = nx[c], d = nx[y];
      if (y != c && d != c && arc(c, w) && arc(w, d)) {
        nx[c] = w; pv[w] = c; nx[w] = d; pv[d] = w; inC[w] = 1; inC[y] = 0;
        mem[pos[y]] = w; pos[w] = pos[y]; pend[k] = y; done = 1; break; }
    }
    (void)done; /* w stays pending; try another vertex */
  }
  return np == 0;
}


/* ---- Posa rotation-extension (undirected modes) ---- */
static int *pth, *ix;
static int posa(long budget) {
  for (int i = 0; i < n; i++) { pth[i] = i; ix[i] = i; }
  int len = 1; { int r0 = rnd() % n; pth[0] = r0; pth[r0] = 0; ix[0] = r0; ix[r0] = 0; }
  while (budget-- > 0) {
    int e = pth[len - 1], ext = -1;
    if (len < n) { /* try to extend: scan unvisited from a random start */
      int nu = n - len, st = rnd() % nu; /* unvisited vertices are pth[len..n-1] */
      for (int s = 0; s < nu; s++) { int v = pth[len + (st + s) % nu]; if (arc(e, v)) { ext = v; break; } }
    }
    if (ext >= 0) { int j = ix[ext], o = pth[len]; pth[len] = ext; ix[ext] = len; pth[j] = o; ix[o] = j; len++; continue; }
    if (len == n && arc(e, pth[0])) { for (int i = 0; i < n; i++) nx[pth[i]] = pth[(i + 1) % n]; return 1; }
    /* rotation: pick a random path vertex pth[i] (i <= len-3) adjacent to e */
    if (len < 3) { int j = 1 + rnd() % (n - 1), o = pth[0]; pth[0] = pth[j]; pth[j] = o; ix[pth[0]] = 0; ix[o] = j; len = 1; continue; }
    int st = rnd() % (len - 2), piv = -1;
    for (int s = 0; s < len - 2; s++) { int i = (st + s) % (len - 2); if (arc(e, pth[i])) { piv = i; break; } }
    if (piv < 0 || (rnd() % 8 == 0)) { /* also flip the whole path sometimes */
      for (int a = 0, b = len - 1; a < b; a++, b--) { int t = pth[a]; pth[a] = pth[b]; pth[b] = t; ix[pth[a]] = a; ix[pth[b]] = b; }
      continue; }
    for (int a = piv + 1, b = len - 1; a < b; a++, b--) { int t = pth[a]; pth[a] = pth[b]; pth[b] = t; ix[pth[a]] = a; ix[pth[b]] = b; }
  }
  return 0;
}

/* ---- exhaustive (n <= 24): Hamilton cycle through vertex 0 ---- */
static int path[64]; static uint32_t adjm[64];
static int dfs(int depth, uint32_t used) {
  int u = path[depth - 1];
  if (depth == n) return (adjm[u] >> 0) & 1;
  uint32_t c = adjm[u] & ~used;
  while (c) { int v = __builtin_ctz(c); c &= c - 1; path[depth] = v; if (dfs(depth + 1, used | (1u << v))) return 1; }
  return 0;
}
static int exhaustive(void) {
  for (int u = 0; u < n; u++) { adjm[u] = 0; for (int v = 0; v < n; v++) if (u != v && arc(u, v)) adjm[u] |= 1u << v; }
  path[0] = 0; if (dfs(1, 1u)) { for (int i = 0; i < n; i++) { nx[path[i]] = path[(i + 1) % n]; } return 1; }
  return 0;
}

static int check_cycle(void) {
  char *seen = calloc(n, 1); int u = 0, ok = 1;
  for (int i = 0; i < n; i++) { if (seen[u] || !arc(u, nx[u]) || u == nx[u]) { ok = 0; break; } seen[u] = 1; u = nx[u]; }
  if (u != 0) ok = 0;
  free(seen); return ok;
}

static int dumpflag;
/* returns 1 found, 0 proven none (exhaustive), -1 unresolved */
static int solve(void) {
  if (n < 3) return n == 0 ? -1 : -1;
  int und = (mode == 'F' || mode == 'S' || mode == 'H');
  for (int t = 0; t < 30; t++) {
    int r = und ? posa((long)(t < 10 ? 20 : 400) * n + 2000) : insertion(t < 10 ? 40 : 400);
    if (r) { if (!check_cycle()) { fprintf(stderr, "BUG\n"); exit(3); } return 1; } }
  if (n <= 24) { if (exhaustive()) { if (!check_cycle()) { fprintf(stderr, "BUG2\n"); exit(3); } return 1; } return 0; }
  return -1;
}
static void dump(const char *tag, int par) {
  printf("cycle %s %d %d :", tag, q, par); int u = 0; for (int i = 0; i < n; i++) { printf(" %d", vert[u]); u = nx[u]; } printf("\n");
}

static void alloc_n(int nn) {
  n = nn; vert = realloc(vert, sizeof(int) * (n + 1)); nx = realloc(nx, sizeof(int) * (n + 1)); pv = realloc(pv, sizeof(int) * (n + 1));
  pth = realloc(pth, sizeof(int) * (n + 1)); ix = realloc(ix, sizeof(int) * (n + 1));
  inC = realloc(inC, sizeof(int) * (n + 1)); mem = realloc(mem, sizeof(int) * (n + 1)); pos = realloc(pos, sizeof(int) * (n + 1)); pend = realloc(pend, sizeof(int) * (n + 1));
}

int main(int argc, char **argv) {
  if (argc < 4) { fprintf(stderr, "usage: cycles MODE lo hi [dump]\n"); return 1; }
  mode = argv[1][0]; int lo = atoi(argv[2]), hi = atoi(argv[3]); dumpflag = argc > 4 && !strcmp(argv[4], "dump");
  long inst = 0, found = 0, none = 0, unres = 0, fields = 0;
  for (int m = lo; m <= hi; m++) {
    if (mode == 'F') { int pp, kk; if (!prime_power(m, &pp, &kk)) continue; }
    else if (!is_prime(m) || m < 3) continue;
    build_field(m); fields++;
    if (mode == 'F') {
      alloc_n(q - 1); for (int i = 0; i < n; i++) vert[i] = i + 1;
      int bad = 0;
      for (a0 = 0; a0 < q; a0++) { int r = solve(); inst++;
        if (r == 1) { found++; if (dumpflag) dump("F", a0); }
        else { if (r == 0) none++; else unres++; bad++; printf("q=%d a0=%d %s\n", q, a0, r == 0 ? "NONE" : "UNRESOLVED"); } }
      if (bad == 0 && q < 200) printf("q=%d all %d a0 ok\n", q, q);
    } else {
      int h = (q - 1) / 2; alloc_n(h);
      if (mode == 'S' || mode == 'D') { char *sq = calloc(q, 1); int c = 0; for (int x = 1; x < q; x++) sq[(long)x * x % q] = 1; for (int x = 1; x < q; x++) if (sq[x]) vert[c++] = x; free(sq); }
      else for (int i = 0; i < h; i++) vert[i] = i + 1;
      int r = solve(); inst++;
      if (r == 1) { found++; if (dumpflag) dump(argv[1], 0); }
      else { if (r == 0) none++; else unres++; printf("p=%d %s\n", q, r == 0 ? "NONE" : "UNRESOLVED"); }
    }
  }
  printf("summary mode=%c range=[%d,%d] fields=%ld instances=%ld found=%ld none=%ld unresolved=%ld\n", mode, lo, hi, fields, inst, found, none, unres);
  return 0;
}
