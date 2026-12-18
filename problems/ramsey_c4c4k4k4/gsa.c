// gsa: simulated annealing for multicolour Ramsey lower bounds, n <= 128.
// colour i forbids typ[i]: 0 = C4, 3 = K3, 4 = K4, 5 = K5.
// Symmetry: vertices 0..m*b-1 form b blocks of size m, Z_m acts by shifting inside each block,
// the last f vertices are fixed; edge orbits are coloured as a unit. m = 1 means no symmetry.
// usage: gsa n m b f types secs seed [init_matrix_file] [T0] [T1] [sweepiters]
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <time.h>
typedef unsigned __int128 B;
static int n, k, typ[8];
static B A[8][128];
static unsigned char col[128][128];
static unsigned long long rs;
static inline unsigned long long rnd(void){ rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static inline double urand(void){ return (rnd() >> 11) * (1.0 / 9007199254740992.0); }
static inline int pc(B x){ return __builtin_popcountll((unsigned long long)x) + __builtin_popcountll((unsigned long long)(x >> 64)); }
static inline int ctz(B x){ unsigned long long lo = (unsigned long long)x; return lo ? __builtin_ctzll(lo) : 64 + __builtin_ctzll((unsigned long long)(x >> 64)); }
#define BIT(i) (((B)1) << (i))
// number of forbidden copies in colour c that contain edge uv (uv itself ignored in the masks)
static long through(int c_, int u, int v){ int c = c_;
  B Nu = A[c][u] & ~BIT(v), Nv = A[c][v] & ~BIT(u);
  int t = typ[c];
  if (t == 0){ long s = 0; B X = Nu; while (X){ int x = ctz(X); X &= X - 1; s += pc(A[c][x] & Nv & ~BIT(u)); } return s; }
  B C = Nu & Nv;
  if (t == 3) return pc(C);
  if (t == 4){ long s = 0; B X = C; while (X){ int x = ctz(X); X &= X - 1; s += pc(A[c][x] & C); } return s / 2; }
  if (t == 5){ long s = 0; B X = C; while (X){ int x = ctz(X); X &= X - 1; B D = A[c][x] & C & ~((BIT(x) << 1) - 1);
      while (D){ int y = ctz(D); D &= D - 1; s += pc(A[c][y] & D); } } return s; }
  if (t == 9){ long c = pc(C); long s = c * (c - 1) / 2; B X = C;
    while (X){ int x = ctz(X); X &= X - 1; s += pc(Nu & A[c_][x] & ~BIT(v)) + pc(Nv & A[c_][x] & ~BIT(u)); } return s; }
  return 0;
}
static int esz(int t){ return t == 0 ? 4 : t == 9 ? 5 : t * (t - 1) / 2; }
static void setc(int u, int v, int c){ int o = col[u][v]; A[o][u] &= ~BIT(v); A[o][v] &= ~BIT(u); A[c][u] |= BIT(v); A[c][v] |= BIT(u); col[u][v] = col[v][u] = c; }
static long chg(int u, int v, int b){ int a = col[u][v]; if (a == b) return 0; long d = -through(a, u, v); setc(u, v, b); d += through(b, u, v); return d; }
static int norb, *ostart, *olen, (*oe)[2], *ocol, (*orbof)[128];
static long totalcost(void){
  long cs[8] = {0};
  for (int u = 0; u < n; u++) for (int v = u + 1; v < n; v++){ int c = col[u][v]; cs[c] += through(c, u, v); }
  long s = 0; for (int c = 0; c < k; c++) s += cs[c] / esz(typ[c]); return s;
}
int main(int argc, char **argv){
  if (argc < 8){ fprintf(stderr, "usage\n"); return 2; }
  n = atoi(argv[1]); int m = atoi(argv[2]), b = atoi(argv[3]), f = atoi(argv[4]);
  if (m * b + f != n || n > 128){ fprintf(stderr, "bad n\n"); return 2; }
  char *p = argv[5]; k = 0; while (*p){ typ[k++] = atoi(p); while (*p && *p != ',') p++; if (*p) p++; }
  double secs = atof(argv[6]); rs = atoll(argv[7]) * 2654435761ULL + 88172645463325252ULL;
  const char *init = argc > 8 ? argv[8] : "-";
  double T0 = argc > 9 ? atof(argv[9]) : 2.0, T1 = argc > 10 ? atof(argv[10]) : 0.15;
  long sweep = argc > 11 ? atol(argv[11]) : 20000000;
  int ne = n * (n - 1) / 2;
  ostart = malloc(sizeof(int) * ne); olen = malloc(sizeof(int) * ne); oe = malloc(sizeof(int[2]) * ne);
  ocol = malloc(sizeof(int) * ne); orbof = malloc(sizeof(int[128]) * 128);
  for (int u = 0; u < 128; u++) for (int v = 0; v < 128; v++) orbof[u][v] = -1;
  int cnt = 0; norb = 0;
  for (int u = 0; u < n; u++) for (int v = u + 1; v < n; v++) if (orbof[u][v] < 0){
    ostart[norb] = cnt; int c = 0;
    for (int s = 0; s < m; s++){
      int uu = u, vv = v;
      if (uu < m * b) uu = (uu / m) * m + (uu % m + s) % m;
      if (vv < m * b) vv = (vv / m) * m + (vv % m + s) % m;
      int x = uu < vv ? uu : vv, y = uu < vv ? vv : uu; if (orbof[x][y] >= 0) continue;
      orbof[x][y] = orbof[y][x] = norb; oe[cnt][0] = x; oe[cnt][1] = y; cnt++; c++;
    }
    olen[norb] = c; norb++;
  }
  fprintf(stderr, "n=%d orbits=%d types=%s\n", n, norb, argv[5]);
  // density of colour 0 when it is C4: about 1/sqrt(n)
  double p0 = typ[0] == 0 ? 1.0 / sqrt((double)n) : 1.0 / k;
  static unsigned char initc[128][128]; int ninit = 0;
  if (strcmp(init, "-")){
    FILE *F = fopen(init, "r"); char line[512];
    while (F && fgets(line, sizeof line, F)){
      int L = strlen(line); while (L && (line[L-1] == '\n' || line[L-1] == '\r')) line[--L] = 0;
      if (L < 2 || line[0] == '#' || (line[0] >= 'A' && line[0] <= 'Z')) continue;
      for (int j = 0; j < L && j < 128; j++) initc[ninit][j] = line[j] >= '0' && line[j] <= '9' ? line[j] - '0' : 255;
      ninit++;
    }
    if (F) fclose(F);
    fprintf(stderr, "init rows %d\n", ninit);
  }
  int frz = getenv("FREEZE0") != NULL;
  int frozen = getenv("FROZEN") ? atoi(getenv("FROZEN")) : 0;
  int *movable = malloc(sizeof(int) * ne); int nmov = 0;
  for (int o = 0; o < norb; o++){ int u = oe[ostart[o]][0], v = oe[ostart[o]][1]; if (!(u < frozen && v < frozen)) movable[nmov++] = o; }
  if (frozen) fprintf(stderr, "frozen %d movable orbits %d\n", frozen, nmov);
  clock_t st = clock(); long best = 1L << 60; long iters = 0; int rest = 0;
  while ((double)(clock() - st) / CLOCKS_PER_SEC < secs){
    memset(A, 0, sizeof A);
    for (int u = 0; u < n; u++) for (int v = 0; v < n; v++) col[u][v] = 0;
    for (int u = 0; u < n; u++) for (int v = u + 1; v < n; v++){ A[0][u] |= BIT(v); A[0][v] |= BIT(u); }
    for (int o = 0; o < norb; o++){
      int u = oe[ostart[o]][0], v = oe[ostart[o]][1]; int c;
      if (u < ninit && v < ninit && initc[u][v] < k && (rest == 0 || getenv("REINIT"))) c = initc[u][v];
      else if (getenv("FREEZE0")) c = 1 + (int)(urand() * (k - 1));
      else if (typ[0] == 0) c = urand() < p0 ? 0 : 1 + (int)(urand() * (k - 1));
      else c = (int)(urand() * k);
      for (int e = ostart[o]; e < ostart[o] + olen[o]; e++) setc(oe[e][0], oe[e][1], c);
      ocol[o] = c;
    }
    long cost = totalcost(), lbest = cost;
    if (rest == 0) fprintf(stderr, "start cost %ld\n", cost);
    double T = T0, alpha = exp(log(T1 / T0) / (double)sweep);
    for (long it = 0; it < sweep && cost > 0; it++){
      iters++; if ((iters & 0xffff) == 0 && (double)(clock() - st) / CLOCKS_PER_SEC > secs) break;
      int o = movable[rnd() % nmov], a = ocol[o];
      // focus: prefer orbits whose representative edge lies in a violation
      for (int tries = 0; tries < 6; tries++){
        int u = oe[ostart[o]][0], v = oe[ostart[o]][1];
        if (through(a, u, v) > 0) break;
        o = movable[rnd() % nmov]; a = ocol[o];
      }
      if (frz && a == 0) continue;
      int c; if (frz){ if (k < 3) continue; c = 1 + rnd() % (k - 2); if (c >= a) c++; } else { c = rnd() % (k - 1); if (c >= a) c++; }
      long d = 0; for (int e = ostart[o]; e < ostart[o] + olen[o]; e++) d += chg(oe[e][0], oe[e][1], c);
      if (d <= 0 || urand() < exp(-(double)d / T)){ ocol[o] = c; cost += d; if (cost < lbest) lbest = cost; }
      else for (int e = ostart[o]; e < ostart[o] + olen[o]; e++) chg(oe[e][0], oe[e][1], a);
      T *= alpha;
    }
    rest++; if (lbest < best) best = lbest;
    fprintf(stderr, "restart %d lbest %ld end %ld t=%.0f\n", rest, lbest, cost, (double)(clock() - st) / CLOCKS_PER_SEC);
    if (cost == 0){
      if (totalcost() != 0){ fprintf(stderr, "INTERNAL MISMATCH\n"); return 3; }
      printf("FOUND n=%d m=%d b=%d f=%d types=%s iters %ld\n", n, m, b, f, argv[5], iters);
      for (int u = 0; u < n; u++){ for (int v = 0; v < n; v++) putchar(u == v ? '-' : '0' + col[u][v]); putchar('\n'); }
      return 0;
    }
  }
  printf("NOTFOUND n=%d m=%d b=%d f=%d best %ld iters %ld restarts %d\n", n, m, b, f, best, iters, rest);
  return 1;
}
