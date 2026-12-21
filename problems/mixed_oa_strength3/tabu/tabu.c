/* Tabu search for OA(g*n; g * 2^a; 3) built from g blocks, each a signed column subset of a
   saturated OA(n; 2^m; 2) from a pool (gen_pool.py).

   Block b uses pool design d_b, columns c_b[0..a-1] (distinct, in 0..m-1) and signs s_b[j].
   For a triple t = {i,j,k} of two-level columns, block b contributes
       C_b[t] = s_i s_j s_k * J3_{d_b}(c_i, c_j, c_k)      (J3 = sum over the n rows of the
   +-1 product, a multiple of 8 for these n).  The stacked array has strength 3 iff every
   block is strength 2 (true for any column subset) and T[t] = sum_b C_b[t] = 0 for all t.
   Cost = sum_t T[t]^2 (in units of 64).  Moves: replace column j of block b by an unused
   column x of d_b with sign s (this includes a pure sign flip), or change d_b.

   usage: tabu POOLFILE g a seconds seed [allowed design list, comma separated]
   prints "SOLUTION" and one line per block "d c0:s0 c1:s1 ..." when cost 0 is reached. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <math.h>
#include <sys/time.h>
static double now(void){struct timeval tv;gettimeofday(&tv,0);return tv.tv_sec+tv.tv_usec*1e-6;}

#define MAXA 32
#define MAXM 31
#define MAXG 8
#define MAXT 5000

static int K, n, m, g, a, NT;
static signed char *J; /* J[d][x][y][z] in units of 8 */
static int tri[MAXT][3], tid[MAXA][MAXA][MAXA];
static int d[MAXG], c[MAXG][MAXA], s[MAXG][MAXA], used[MAXG][MAXM];
static int C[MAXG][MAXT], T[MAXT];
static int allowed[400], nallowed;
static unsigned long long rs;
static unsigned rnd(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return (unsigned)(rs >> 11); }
#define JJ(dd, x, y, z) J[(((long)(dd) * m + (x)) * m + (y)) * m + (z)]

static long cost(void) { long t = 0; for (int i = 0; i < NT; i++) t += (long)T[i] * T[i]; return t; }

static void recompute_block(int b) {
  for (int t = 0; t < NT; t++) {
    int i = tri[t][0], j = tri[t][1], k = tri[t][2];
    int v = s[b][i] * s[b][j] * s[b][k] * JJ(d[b], c[b][i], c[b][j], c[b][k]);
    T[t] += v - C[b][t]; C[b][t] = v;
  }
}

static void random_block(int b) {
  d[b] = allowed[rnd() % nallowed];
  int perm[MAXM];
  for (int x = 0; x < m; x++) perm[x] = x;
  for (int x = m - 1; x > 0; x--) { int y = rnd() % (x + 1); int q = perm[x]; perm[x] = perm[y]; perm[y] = q; }
  memset(used[b], 0, sizeof used[b]);
  for (int j = 0; j < a; j++) { c[b][j] = perm[j]; used[b][perm[j]] = 1; s[b][j] = (rnd() & 1) ? 1 : -1; }
  recompute_block(b);
}

/* delta of setting column j of block b to (x, sg) */
static long delta(int b, int j, int x, int sg) {
  long dl = 0;
  for (int k = 0; k < a; k++) if (k != j)
    for (int l = k + 1; l < a; l++) if (l != j) {
      int t = tid[j][k][l];
      int nv = sg * s[b][k] * s[b][l] * JJ(d[b], x, c[b][k], c[b][l]);
      int o = T[t], nt = o - C[b][t] + nv;
      dl += (long)nt * nt - (long)o * o;
    }
  return dl;
}

static void apply(int b, int j, int x, int sg) {
  used[b][c[b][j]] = 0; used[b][x] = 1; c[b][j] = x; s[b][j] = sg;
  for (int k = 0; k < a; k++) if (k != j)
    for (int l = k + 1; l < a; l++) if (l != j) {
      int t = tid[j][k][l];
      int nv = sg * s[b][k] * s[b][l] * JJ(d[b], x, c[b][k], c[b][l]);
      T[t] += nv - C[b][t]; C[b][t] = nv;
    }
}


/* exhaustive extension: add columns one at a time (one unused column and sign per block) */
static int ea, bestA; static int bc[MAXG][MAXA], bsg[MAXG][MAXA];
static long nodes;
static int ext_dfs(int A, int maxA) {
  nodes++;
  if (A > bestA) { bestA = A; for (int b = 0; b < g; b++) for (int j = 0; j < A; j++) { bc[b][j] = c[b][j]; bsg[b][j] = s[b][j]; } }
  if (A >= maxA || nodes > 20000000) return A;
  int ch[MAXG];
  int nopt[MAXG], ox[MAXG][2 * MAXM], os[MAXG][2 * MAXM];
  for (int b = 0; b < g; b++) {
    nopt[b] = 0;
    for (int x = 0; x < m; x++) if (!used[b][x]) for (int sg = -1; sg <= 1; sg += 2) { ox[b][nopt[b]] = x; os[b][nopt[b]] = sg; nopt[b]++; }
  }
  /* symmetry: new columns added in increasing (block-0 column, sign) order is NOT WLOG in
     general, so no symmetry breaking beyond requiring block-0 choice >= previous added one */
  int idx[MAXG]; for (int b = 0; b < g; b++) idx[b] = 0;
  int startb0 = 0;
  if (A > ea) { /* last added column's block-0 option index lower bound */
    int lx = c[0][A - 1], ls = s[0][A - 1];
    for (int q = 0; q < nopt[0]; q++) if (ox[0][q] > lx || (ox[0][q] == lx && os[0][q] > ls)) { startb0 = q; break; } else startb0 = nopt[0];
  }
  idx[0] = startb0;
  if (idx[0] >= nopt[0]) return bestA;
  for (;;) {
    for (int b = 0; b < g; b++) ch[b] = idx[b];
    int ok = 1;
    for (int k = 0; k < A && ok; k++) for (int l = k + 1; l < A; l++) {
      int t = 0;
      for (int b = 0; b < g; b++) t += os[b][ch[b]] * s[b][k] * s[b][l] * JJ(d[b], ox[b][ch[b]], c[b][k], c[b][l]);
      if (t) { ok = 0; break; }
    }
    if (ok) {
      for (int b = 0; b < g; b++) { c[b][A] = ox[b][ch[b]]; s[b][A] = os[b][ch[b]]; used[b][c[b][A]] = 1; }
      ext_dfs(A + 1, maxA);
      for (int b = 0; b < g; b++) used[b][c[b][A]] = 0;
      if (bestA >= maxA || nodes > 20000000) return bestA;
    }
    int b = g - 1;
    while (b >= 0) { idx[b]++; if (idx[b] < nopt[b]) break; idx[b] = (b == 0) ? nopt[0] : 0; b--; }
    if (b < 0) break;
  }
  return bestA;
}

int main(int argc, char **argv) {
  if (argc < 6) { fprintf(stderr, "usage: tabu POOL g a seconds seed [allowed]\n"); return 2; }
  FILE *f = fopen(argv[1], "r");
  if (!f || fscanf(f, "%d %d %d", &K, &n, &m) != 3) return 2;
  g = atoi(argv[2]); a = atoi(argv[3]);
  double secs = atof(argv[4]); rs = 0x9E3779B97F4A7C15ULL ^ (unsigned long long)atoll(argv[5]) * 2654435761ULL;
  for (int i = 0; i < 20; i++) rnd();
  if (a > MAXA || m > MAXM || g > MAXG || a > m) return 2;
  J = malloc((size_t)K * m * m * m);
  char *buf = malloc(n * (m + 2));
  signed char *col = malloc(n * m);
  for (int dd = 0; dd < K; dd++) {
    for (int r = 0; r < n; r++) {
      if (fscanf(f, "%s", buf) != 1 || (int)strlen(buf) != m) { fprintf(stderr, "bad pool\n"); return 2; }
      for (int x = 0; x < m; x++) col[x * n + r] = buf[x] == '+' ? 1 : -1;
    }
    for (int x = 0; x < m; x++) for (int y = 0; y < m; y++) for (int z = 0; z < m; z++) {
      int t = 0;
      for (int r = 0; r < n; r++) t += col[x * n + r] * col[y * n + r] * col[z * n + r];
      if (t % 8) { fprintf(stderr, "J3 not multiple of 8\n"); return 2; }
      JJ(dd, x, y, z) = (signed char)(t / 8);
    }
  }
  fclose(f);
  if (argc > 6) { char *p = strtok(argv[6], ","); while (p) { allowed[nallowed++] = atoi(p); p = strtok(NULL, ","); } }
  else { for (int i = 0; i < K; i++) allowed[nallowed++] = i; }
  NT = 0;
  for (int i = 0; i < a; i++) for (int j = i + 1; j < a; j++) for (int k = j + 1; k < a; k++) {
    tri[NT][0] = i; tri[NT][1] = j; tri[NT][2] = k;
    tid[i][j][k] = tid[i][k][j] = tid[j][i][k] = tid[j][k][i] = tid[k][i][j] = tid[k][j][i] = NT; NT++;
  }
  static int tabu[MAXG][MAXA];
  double t0 = now();
  long iter = 0, best_ever = -1; int restarts = 0;
  while ((now() - t0) < secs) {
    memset(T, 0, sizeof T); memset(C, 0, sizeof C); memset(tabu, 0, sizeof tabu);
    for (int b = 0; b < g; b++) random_block(b);
    long cur = cost(), best = cur; long since = 0;
    restarts++;
    while (cur > 0 && since < 200000) {
      iter++;
      long bd = -1; int bb = -1, bj = -1, bx = -1, bs = 0, nb = 0; long bestd = 1L << 60;
      for (int b = 0; b < g; b++) for (int j = 0; j < a; j++) {
        int istabu = tabu[b][j] > iter;
        for (int x = 0; x < m; x++) {
          if (used[b][x] && x != c[b][j]) continue;
          for (int sg = -1; sg <= 1; sg += 2) {
            if (x == c[b][j] && sg == s[b][j]) continue;
            long dl = delta(b, j, x, sg);
            if (istabu && cur + dl >= best) continue;
            if (dl < bestd) { bestd = dl; bb = b; bj = j; bx = x; bs = sg; nb = 1; }
            else if (dl == bestd && (rnd() % (++nb)) == 0) { bb = b; bj = j; bx = x; bs = sg; }
          }
        }
      }
      (void)bd;
      if (bb < 0) break;
      apply(bb, bj, bx, bs);
      cur += bestd;
      tabu[bb][bj] = iter + 3 + rnd() % (a / 2 + 3);
      if (cur < best) { best = cur; since = 0; } else since++;
      if ((iter & 1023) == 0) {
        if ((now() - t0) > secs) break;
        /* occasional design change */
        if (nallowed > 1 && (rnd() % 50) == 0) { int b = rnd() % g; d[b] = allowed[rnd() % nallowed]; recompute_block(b); cur = cost(); }
      }
    }
    if (best_ever < 0 || best < best_ever) best_ever = best;
    if (cur == 0 && getenv("EXTEND")) {
      int maxA = atoi(getenv("EXTEND"));
      ea = a; bestA = a; nodes = 0;
      ext_dfs(a, maxA);
      static long hist[MAXA + 1]; hist[bestA]++;
      printf("found a=%d solution, extends to %d (nodes %ld) time=%.1f\n", a, bestA, nodes, now() - t0);
      if (bestA > atoi(getenv("REPORT") ? getenv("REPORT") : "99")) {
        printf("EXTENDED a=%d\n", bestA);
        for (int b = 0; b < g; b++) { printf("%d", d[b]); for (int j = 0; j < bestA; j++) printf(" %d:%d", bc[b][j], bsg[b][j]); printf("\n"); }
        fflush(stdout);
      }
      fflush(stdout);
      continue;
    }
    if (cur == 0) {
      printf("SOLUTION g=%d n=%d a=%d iter=%ld restarts=%d time=%.1f\n", g, n, a, iter, restarts, (now() - t0));
      for (int b = 0; b < g; b++) { printf("%d", d[b]); for (int j = 0; j < a; j++) printf(" %d:%d", c[b][j], s[b][j]); printf("\n"); }
      return 0;
    }
  }
  printf("NONE g=%d n=%d a=%d best_cost=%ld iter=%ld restarts=%d\n", g, n, a, best_ever, iter, restarts);
  return 1;
}
