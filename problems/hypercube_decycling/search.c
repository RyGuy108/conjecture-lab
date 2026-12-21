/* Annealing for large induced forests in a Cayley graph Cay(F_2^m, S), |S| = n.
 * With S = unit vectors (m = n) the graph is Q_n.  For other S (distinct, nonzero),
 * a forest F' in the quotient lifts to the forest pi^{-1}(F') in Q_n, pi(e_i) = S[i].
 *
 * usage: search m secs seed p_accept out.txt [start.txt] g_0 g_1 ... g_{n-1}
 *   p_accept: probability of accepting a move that loses one vertex (squared for two...)
 *   start.txt: optional file of vertices to start from ("-" for none)
 * The state is always an induced forest.  A move picks v outside F, keeps one F-neighbour
 * of v in each tree of F (chosen at random) and deletes the other F-neighbours of v there,
 * then inserts v.  Writes the best forest found (one vertex per line) to out.txt.
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <time.h>

static int m, N, n, g[64];
static unsigned char *inF;
static int *par, *tabu;
static uint64_t rs = 0x9E3779B97F4A7C15ULL;
static inline uint64_t xr(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static inline int fd(int x) { while (par[x] != x) { par[x] = par[par[x]]; x = par[x]; } return x; }

static int rebuild(void) {  /* returns -1 if F has a cycle, else number of vertices */
  int cnt = 0;
  for (int v = 0; v < N; v++) par[v] = v;
  for (int v = 0; v < N; v++) if (inF[v]) {
    cnt++;
    for (int i = 0; i < n; i++) { int u = v ^ g[i]; if (u < v && inF[u]) {
      int a = fd(u), b = fd(v); if (a == b) return -1; par[a] = b; } }
  }
  return cnt;
}

int main(int argc, char **argv) {
  if (argc < 7) { fprintf(stderr, "usage: search m secs seed p out [start|-] gens...\n"); return 2; }
  m = atoi(argv[1]); double secs = atof(argv[2]); rs ^= (uint64_t)atoll(argv[3]) * 0x2545F4914F6CDD1DULL;
  double p = atof(argv[4]); const char *out = argv[5]; const char *start = argv[6];
  n = argc - 7; for (int i = 0; i < n; i++) g[i] = atoi(argv[7 + i]);
  N = 1 << m;
  inF = calloc(N, 1); par = malloc(sizeof(int) * N); tabu = calloc(N, sizeof(int));
  unsigned char *best = calloc(N, 1);
  if (strcmp(start, "-") != 0) {
    FILE *f = fopen(start, "r"); int v;
    while (fscanf(f, "%d", &v) == 1) inF[v] = 1;
    fclose(f);
  }
  int size = rebuild();
  if (size < 0) { fprintf(stderr, "start set has a cycle\n"); return 2; }
  int bestsize = size; memcpy(best, inF, N);
  for (int i = 0; i < 20; i++) xr();
  clock_t t0 = clock(); long it = 0;
  int nb[64], root[64], rem[64];
  uint32_t thr1 = (uint32_t)(p * 4294967295.0), thr2 = (uint32_t)(p * p * 4294967295.0);
  while (1) {
    it++;
    if ((it & 4095) == 0 && (double)(clock() - t0) / CLOCKS_PER_SEC > secs) break;
    int v = xr() % N; if (inF[v] || tabu[v] > it) continue;
    int k = 0;
    for (int i = 0; i < n; i++) { int u = v ^ g[i]; if (inF[u]) { nb[k] = u; root[k] = fd(u); k++; } }
    /* shuffle so the kept neighbour per tree is random */
    for (int i = k - 1; i > 0; i--) { int j = xr() % (i + 1);
      int t = nb[i]; nb[i] = nb[j]; nb[j] = t; t = root[i]; root[i] = root[j]; root[j] = t; }
    int r = 0;
    for (int i = 0; i < k; i++) { int dup = 0; for (int j = 0; j < i; j++) if (root[j] == root[i]) { dup = 1; break; }
      if (dup) rem[r++] = nb[i]; }
    int delta = 1 - r;
    if (delta < 0) {
      uint32_t x = (uint32_t)xr();
      if (delta == -1 ? x > thr1 : (delta == -2 ? x > thr2 : 1)) continue;
    }
    inF[v] = 1; size += delta;
    for (int i = 0; i < r; i++) { inF[rem[i]] = 0; tabu[rem[i]] = it + 3 + (int)(xr() % 8); }
    if (r == 0) { for (int i = 0; i < k; i++) { int a = fd(nb[i]), b = fd(v); if (a != b) par[a] = b; } }
    else if (rebuild() < 0) { fprintf(stderr, "bug: cycle\n"); return 3; }
    if (size > bestsize) { bestsize = size; memcpy(best, inF, N);
      fprintf(stderr, "  t=%.1fs it=%ld best=%d\n", (double)(clock() - t0) / CLOCKS_PER_SEC, it, bestsize); }
  }
  memcpy(inF, best, N);
  if (rebuild() != bestsize) { fprintf(stderr, "bug: best not a forest\n"); return 3; }
  FILE *f = fopen(out, "w"); for (int v = 0; v < N; v++) if (best[v]) fprintf(f, "%d\n", v); fclose(f);
  printf("m=%d n=%d best=%d it=%ld\n", m, n, bestsize, it);
  return 0;
}
