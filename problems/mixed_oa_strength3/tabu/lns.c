/* Large-neighbourhood exhaustive search for OA(g*2^m; g * 2^a; 3) from regular blocks.

   A solution: g blocks, each a list of A signed nonzero vectors of F_2^m (distinct within a
   block); strength 3 iff for every pair {k,l} of columns and every further column j the
   signed line occurrences  sum_b [v_bj = v_bk ^ v_bl] s_bj s_bk s_bl  vanish.
   Step: take a solution with A columns, delete every r-subset of its columns in turn, and
   extend the rest again by exhaustive search (one new column = one unused vector and sign
   per block; new columns ordered by their block-0 vector, block-0 sign +, both WLOG).
   Every A-column solution met is queued (hash on its sorted column set) and explored in
   turn; any solution with more than A columns is printed and the search moves up a level.

   usage: lns g m r seconds < start.txt     (start.txt: "g m A" then g lines of A pairs "v s") */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/time.h>
#define MAXG 6
#define MAXA 32
#define MAXQ 200000
static double now(void){struct timeval tv;gettimeofday(&tv,0);return tv.tv_sec+tv.tv_usec*1e-6;}
static int g, m, NV, r;
typedef struct { int A; unsigned char v[MAXG][MAXA]; signed char s[MAXG][MAXA]; } Sol;
static Sol *Q; static int qh, qt; static int targetA;
static unsigned long long *H; static int nh;
static Sol best; static int bestA;
static long nodes;

static unsigned long long hsol(const Sol *x) {
  /* column-permutation invariant: sort column codes */
  unsigned long long code[MAXA];
  for (int j = 0; j < x->A; j++) {
    unsigned long long h = 1469598103934665603ULL;
    for (int b = 0; b < g; b++) { h = (h ^ (x->v[b][j] * 2 + (x->s[b][j] * x->s[0][j] > 0))) * 1099511628211ULL; }
    code[j] = h;
  }
  for (int i = 1; i < x->A; i++) for (int j = i; j > 0 && code[j - 1] > code[j]; j--) { unsigned long long t = code[j]; code[j] = code[j - 1]; code[j - 1] = t; }
  unsigned long long h = 7;
  for (int j = 0; j < x->A; j++) h = (h ^ code[j]) * 0x100000001B3ULL + j;
  return h;
}
static int seen(unsigned long long h) {
  for (int i = 0; i < nh; i++) if (H[i] == h) return 1;
  return 0;
}
static int full_check(const Sol *x);
static void push(const Sol *x) {
  if (!full_check(x)) { fprintf(stderr, "BUG: invalid solution reached\n"); exit(3); }
  unsigned long long h = hsol(x);
  if (seen(h)) return;
  if (nh < 4 * MAXQ) H[nh++] = h;
  if (qt < MAXQ) Q[qt++] = *x;
}

/* extend x (A columns) by one column per DFS level, up to limit */
static Sol cur;
static int PS[MAXA + 1][MAXA * MAXA];
#define pairsum PS[A]
static int CHV[MAXA + 1][MAXG], CHS[MAXA + 1][MAXG];
#define chv CHV[A]
#define chs CHS[A]
static void extend(int A, int base, int limit);
static void choose(int b, int A, int base, int limit) {
  nodes++;
  if (b == g) {
    for (int k = 0; k < A; k++) for (int l = k + 1; l < A; l++) if (pairsum[k * MAXA + l]) return;
    for (int bb = 0; bb < g; bb++) { cur.v[bb][A] = chv[bb]; cur.s[bb][A] = chs[bb]; }
    cur.A = A + 1;
    extend(A + 1, base, limit);
    cur.A = A;
    return;
  }
  int rem = g - b - 1;
  int lo = 1;
  if (b == 0 && A > base) lo = cur.v[0][A - 1] + 1;
  for (int v = lo; v < NV; v++) {
    int u = 0; for (int j = 0; j < A; j++) if (cur.v[b][j] == v) { u = 1; break; }
    if (u) continue;
    for (int sg = 1; sg >= -1; sg -= 2) {
      if (b == 0 && sg < 0) continue;
      /* add contributions */
      int ok = 1;
      int touched[MAXA * MAXA / 2], nt = 0;
      for (int k = 0; k < A; k++) {
        int w = cur.v[b][k] ^ v;
        for (int l = k + 1; l < A; l++) if (cur.v[b][l] == w) {
          int p = k * MAXA + l;
          pairsum[p] += sg * cur.s[b][k] * cur.s[b][l];
          touched[nt++] = p;
        }
      }
      /* prune: every pair sum must be reachable with rem more blocks */
      for (int k = 0; k < A && ok; k++) for (int l = k + 1; l < A; l++) { int q = pairsum[k * MAXA + l]; if (q > rem || -q > rem) { ok = 0; break; } }
      if (ok) { chv[b] = v; chs[b] = sg; choose(b + 1, A, base, limit); }
      for (int i = 0; i < nt; i++) {
        int p = touched[i], k = p / MAXA, l = p % MAXA;
        pairsum[p] -= sg * cur.s[b][k] * cur.s[b][l];
      }
      if (bestA > targetA) return;
    }
  }
}
static void extend(int A, int base, int limit) {
  if (A >= targetA) {
    if (A > bestA) { bestA = A; best = cur; best.A = A; }
    if (A == targetA) push(&cur);
    if (A > targetA) return;
  }
  if (A >= limit || bestA > targetA) return;
  memset(PS[A], 0, sizeof PS[A]);
  choose(0, A, base, limit);
}

static int full_check(const Sol *x) {
  for (int b = 0; b < g; b++) for (int i = 0; i < x->A; i++) { if (!x->v[b][i]) return 0; for (int j = i + 1; j < x->A; j++) if (x->v[b][i] == x->v[b][j]) return 0; }
  for (int i = 0; i < x->A; i++) for (int j = i + 1; j < x->A; j++) for (int k = j + 1; k < x->A; k++) {
    int t = 0;
    for (int b = 0; b < g; b++) if ((x->v[b][i] ^ x->v[b][j] ^ x->v[b][k]) == 0) t += x->s[b][i] * x->s[b][j] * x->s[b][k];
    if (t) return 0;
  }
  return 1;
}
static void print_sol(const Sol *x) {
  printf("%d %d %d\n", g, m, x->A);
  for (int b = 0; b < g; b++) { for (int j = 0; j < x->A; j++) printf("%d %d ", x->v[b][j], x->s[b][j]); printf("\n"); }
  fflush(stdout);
}

int main(int argc, char **argv) {
  if (argc < 5) return 2;
  g = atoi(argv[1]); m = atoi(argv[2]); r = atoi(argv[3]); double secs = atof(argv[4]);
  NV = 1 << m;
  Q = malloc(sizeof(Sol) * MAXQ); H = malloc(sizeof(unsigned long long) * 4 * MAXQ);
  Sol x; int gg, mm;
  if (scanf("%d %d %d", &gg, &mm, &x.A) != 3 || gg != g || mm != m) return 2;
  for (int b = 0; b < g; b++) for (int j = 0; j < x.A; j++) { int v, s; if (scanf("%d %d", &v, &s) != 2) return 2; x.v[b][j] = v; x.s[b][j] = s; }
  targetA = x.A; bestA = x.A;
  push(&x);
  for (;;) { /* further start solutions of the same size */
    Sol z; if (scanf("%d %d %d", &gg, &mm, &z.A) != 3) break;
    for (int b = 0; b < g; b++) for (int j = 0; j < z.A; j++) { int v, s; if (scanf("%d %d", &v, &s) != 2) return 2; z.v[b][j] = v; z.s[b][j] = s; }
    if (z.A == targetA) push(&z);
  }
  double t0 = now();
  while (qh < qt && now() - t0 < secs) {
    Sol y = Q[qh++];
    int idx[MAXA];
    for (int i = 0; i < r; i++) idx[i] = i;
    for (;;) {
      /* delete columns idx[0..r-1] */
      cur.A = 0;
      int del[MAXA] = {0}; for (int i = 0; i < r; i++) del[idx[i]] = 1;
      for (int j = 0; j < y.A; j++) if (!del[j]) { for (int b = 0; b < g; b++) { cur.v[b][cur.A] = y.v[b][j]; cur.s[b][cur.A] = y.s[b][j]; } cur.A++; }
      int base = cur.A;
      extend(base, base, targetA + 1);
      if (bestA > targetA) {
        printf("FOUND a=%d after %.1fs (queue %d/%d, nodes %ld)\n", bestA, now() - t0, qh, qt, nodes);
        print_sol(&best);
        targetA = bestA; qh = qt = 0; nh = 0; push(&best);
        break;
      }
      int i = r - 1;
      while (i >= 0 && idx[i] == y.A - r + i) i--;
      if (i < 0) break;
      idx[i]++; for (int k = i + 1; k < r; k++) idx[k] = idx[k - 1] + 1;
      if (now() - t0 > secs) break;
    }
    if (qh % 50 == 0) { fprintf(stderr, "explored %d / queued %d at a=%d, %.0fs\n", qh, qt, targetA, now() - t0); }
  }
  if (getenv("DUMP")) { FILE *df = fopen(getenv("DUMP"), "w"); for (int i = 0; i < qt; i++) { Sol *y = &Q[i]; fprintf(df, "%d %d %d\n", g, m, y->A); for (int b = 0; b < g; b++) { for (int j = 0; j < y->A; j++) fprintf(df, "%d %d ", y->v[b][j], y->s[b][j]); fprintf(df, "\n"); } } fclose(df); }
  printf("END a=%d explored %d queued %d nodes %ld time %.1f\n", targetA, qh, qt, nodes, now() - t0);
  return 0;
}
