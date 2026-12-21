// Tabu search and annealing over unions of orbits of a subgroup G of Aut(Q_n), for r-identifying
// codes of at most K words in F_2^n (search only; verify.py re-checks every reported code).
//
// usage: search2 n r K group mode budget seed [outfile [samples [stall [T0]]]]
//   (samples: tabu moves tried per step, default 64; stall: tabu steps before a perturbation,
//   default 3000; T0: starting temperature of the annealing, default 1.5)
//   group: "none", or generators joined by '+':
//     t:A,B,...  translations x -> x ^ A, x -> x ^ B, ... (A, B integers)
//     c          cyclic shift of all n coordinates
//     c:k        cyclic shift of coordinates 0..k-1
//     s:i,j      swap of coordinates i and j
//   mode: "tabu" or "anneal"
// The code is a union of G-orbits with total size <= K (orbits are added greedily while they
// fit, which never increases the cost, since a superset of a separating set separates).
// cost = #words with empty I_r(C;x) + #pairs of words with equal I_r(C;x), tracked through a
// 64-bit XOR signature per word (random key per word) and a hash multiset of signatures.
// A move removes one orbit a, then further random orbits until the new orbit b fits, and adds b
// (half of the time b is the orbit of a word at distance <= r from a word of a).
// tabu: each step tries S random moves, applies the best one that is not tabu (or that beats the best cost
// so far), and forbids moving those two orbits back for a random tenure; after a long stall it
// perturbs the code with a few random swaps. anneal: Metropolis on single swaps with a
// temperature falling linearly over the time budget. Both stop at cost 0 or at the time limit.
// With a budget of "<x>M" (x million iterations) a run is deterministic for a given seed; with a
// budget in seconds the schedule follows the wall clock, so runs are not exactly repeatable.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>
#include <math.h>

static int n, r, K, N, bs;
static uint64_t *key, *sig;
static int *ball;
#define HB 21
#define HM ((1 << HB) - 1)
static uint64_t hk[1 << HB];
static int hc[1 << HB];
static long cost;
static uint64_t rng = 88172645463325252ULL;
static inline uint64_t xr(void) { rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17; return rng; }
static inline int hfind(uint64_t s) {
  uint32_t h = (uint32_t)((s * 0x9E3779B97F4A7C15ULL) >> (64 - HB));
  while (hc[h] && hk[h] != s) h = (h + 1) & HM;
  return h;
}
static inline void hadd(uint64_t s, int d) {
  if (s == 0) { cost += d; return; }  // signature 0 = uncovered word
  int h = hfind(s);
  if (d > 0) { cost += hc[h]; if (!hc[h]) hk[h] = s; hc[h]++; }
  else {
    hc[h]--; cost -= hc[h];
    if (!hc[h]) {  // linear probing deletion: reinsert the rest of the cluster
      int j = (h + 1) & HM; hk[h] = 0;
      while (hc[j]) { uint64_t k2 = hk[j]; int c2 = hc[j]; hc[j] = 0; hk[j] = 0; int h2 = hfind(k2); hk[h2] = k2; hc[h2] = c2; j = (j + 1) & HM; }
    }
  }
}
static inline void flipword(int c) {
  for (int i = 0; i < bs; i++) { int v = c ^ ball[i]; hadd(sig[v], -1); sig[v] ^= key[c]; hadd(sig[v], +1); }
}

// orbits
static int norb, *orbof, *ostart, *olist, *osize;
static char *oin;
static void fliporb(int o) { for (int i = 0; i < osize[o]; i++) flipword(olist[ostart[o] + i]); oin[o] ^= 1; }

#define MAXG 32
static int ng; static int *gen[MAXG];
static void addperm_coords(int *p) {  // p[i] = image coordinate of coordinate i
  int *g = malloc(sizeof(int) * N);
  for (int x = 0; x < N; x++) { int y = 0; for (int i = 0; i < n; i++) if (x >> i & 1) y |= 1 << p[i]; g[x] = y; }
  gen[ng++] = g;
}
static void parse_group(const char *spec) {
  if (!strcmp(spec, "none")) return;
  char *s = strdup(spec), *save = NULL;
  for (char *tok = strtok_r(s, "+", &save); tok; tok = strtok_r(NULL, "+", &save)) {
    if (tok[0] == 't' && tok[1] == ':') {
      char *s2 = tok + 2, *sv2 = NULL;
      for (char *a = strtok_r(s2, ",", &sv2); a; a = strtok_r(NULL, ",", &sv2)) {
        int t = atoi(a); int *g = malloc(sizeof(int) * N); for (int x = 0; x < N; x++) g[x] = x ^ t; gen[ng++] = g;
      }
    } else if (tok[0] == 'c') {
      int k = (tok[1] == ':') ? atoi(tok + 2) : n; int p[32];
      for (int i = 0; i < n; i++) p[i] = i;
      for (int i = 0; i < k; i++) p[i] = (i + 1) % k;
      addperm_coords(p);
    } else if (tok[0] == 's' && tok[1] == ':') {
      int i, j; sscanf(tok + 2, "%d,%d", &i, &j); int p[32];
      for (int a = 0; a < n; a++) p[a] = a;
      p[i] = j; p[j] = i; addperm_coords(p);
    } else { fprintf(stderr, "bad group token %s\n", tok); exit(2); }
  }
  free(s);
}
static void build_orbits(void) {
  orbof = malloc(sizeof(int) * N); for (int x = 0; x < N; x++) orbof[x] = -1;
  ostart = malloc(sizeof(int) * (N + 1)); olist = malloc(sizeof(int) * N); osize = malloc(sizeof(int) * N);
  int pos = 0; norb = 0;
  for (int x = 0; x < N; x++) if (orbof[x] < 0) {
    int o = norb++; ostart[o] = pos; orbof[x] = o; olist[pos++] = x; int head = ostart[o];
    while (head < pos) { int y = olist[head++]; for (int g = 0; g < ng; g++) { int z = gen[g][y]; if (orbof[z] < 0) { orbof[z] = o; olist[pos++] = z; } } }
    osize[o] = pos - ostart[o];
  }
  oin = calloc(norb, 1);
}

static double now(void) { struct timespec ts; clock_gettime(CLOCK_MONOTONIC, &ts); return ts.tv_sec + ts.tv_nsec * 1e-9; }

static int size_in;
static int *inlist, ninl; static int *inpos;
static void list_add(int o) { inpos[o] = ninl; inlist[ninl++] = o; size_in += osize[o]; }
static void list_del(int o) { int p = inpos[o]; inlist[p] = inlist[--ninl]; inpos[inlist[p]] = p; inpos[o] = -1; size_in -= osize[o]; }
static void do_in(int o) { fliporb(o); list_add(o); }
static void do_out(int o) { fliporb(o); list_del(o); }

static void greedy_fill(void) {  // add random fitting orbits while there is room
  for (int tries = 0; tries < 4 * norb && size_in < K; tries++) {
    int o = xr() % norb; if (oin[o] || size_in + osize[o] > K) continue; do_in(o);
  }
}
static int rem[64], nrem;
static void apply_move(int a, int b) {  // remove a, then more random orbits until b fits; add b
  nrem = 0; do_out(a); rem[nrem++] = a;
  while (size_in + osize[b] > K && ninl > 0 && nrem < 64) { int o = inlist[xr() % ninl]; do_out(o); rem[nrem++] = o; }
  do_in(b);
}
static void undo_move(int b) { do_out(b); for (int i = nrem - 1; i >= 0; i--) do_in(rem[i]); }
static int random_out_orbit(int near_of, int room) {  // an orbit not in the code with size <= room
  for (int t = 0; t < 200; t++) {
    int o;
    if (near_of >= 0 && (xr() & 1)) { int w = olist[ostart[near_of] + xr() % osize[near_of]]; o = orbof[w ^ ball[1 + xr() % (bs - 1)]]; }
    else o = xr() % norb;
    if (!oin[o] && osize[o] <= room) return o;
  }
  return -1;
}

int main(int argc, char **argv) {
  if (argc < 8) { fprintf(stderr, "usage: search2 n r K group tabu|anneal seconds seed [outfile]\n"); return 2; }
  n = atoi(argv[1]); r = atoi(argv[2]); K = atoi(argv[3]); const char *gspec = argv[4]; const char *mode = argv[5];
  // budget: seconds of wall clock, or "<x>M" for x million iterations (deterministic schedule)
  double secs = atof(argv[6]); long maxit = 0; long seed = atol(argv[7]);
  if (strchr(argv[6], 'M')) { maxit = (long)(atof(argv[6]) * 1e6); secs = 1e30; }
  rng ^= (uint64_t)seed * 2654435761ULL; for (int i = 0; i < 10; i++) xr();
  N = 1 << n; key = malloc(8 * N); sig = calloc(N, 8); ball = malloc(sizeof(int) * N); bs = 0;
  for (int x = 0; x < N; x++) if (__builtin_popcount(x) <= r) ball[bs++] = x;
  for (int i = 0; i < N; i++) key[i] = xr() | 1;
  parse_group(gspec); build_orbits();
  inlist = malloc(sizeof(int) * norb); inpos = malloc(sizeof(int) * norb); for (int i = 0; i < norb; i++) inpos[i] = -1;
  cost = N;  // all words uncovered
  greedy_fill();
  long *tabu_until = calloc(norb, sizeof(long));
  long stall_max = (argc > 10) ? atol(argv[10]) : 3000; long best = cost; double t0 = now(); long it = 0; int S = (argc > 9) ? atoi(argv[9]) : 64; long stall = 0;
  char *bestin = malloc(norb); memcpy(bestin, oin, norb);
  int is_tabu = !strcmp(mode, "tabu");
  double T0 = (argc > 11) ? atof(argv[11]) : 1.5, T = T0;
  while (cost > 0) {
    it++;
    if (maxit ? it > maxit : ((it & 63) == 0 && now() - t0 > secs)) break;
    if (ninl == 0) break;
    if (is_tabu) {
      long bd = 1L << 60; int ba = -1, bb = -1;
      for (int s = 0; s < S; s++) {
        int a = inlist[xr() % ninl];
        int b = random_out_orbit(a, K); if (b < 0) continue;
        long old = cost; apply_move(a, b); long d = cost - old; undo_move(b);
        int tb = tabu_until[a] > it || tabu_until[b] > it;
        if (tb && old + d >= best) continue;
        if (d < bd || (d == bd && (xr() & 1))) { bd = d; ba = a; bb = b; }
      }
      if (ba < 0) continue;
      apply_move(ba, bb); greedy_fill();
      tabu_until[ba] = it + 5 + xr() % 10; tabu_until[bb] = it + 2 + xr() % 5;
      if (cost < best) { best = cost; memcpy(bestin, oin, norb); stall = 0; }
      else if (++stall > stall_max) {  // perturb
        for (int p = 0; p < 3; p++) { int a = inlist[xr() % ninl]; int b = random_out_orbit(-1, K); if (b >= 0) apply_move(a, b); }
        greedy_fill(); stall = 0;
      }
    } else {
      if (maxit) T = T0 * (1 - (double)it / maxit) + 0.02;
      else if ((it & 1023) == 1) T = T0 * (1 - (now() - t0) / secs) + 0.02;
      int a = inlist[xr() % ninl];
      int b = random_out_orbit(a, K); if (b < 0) continue;
      long old = cost; apply_move(a, b); long d = cost - old;
      if (d <= 0 || (double)(xr() % 1000000) / 1e6 < exp(-d / T)) {
        greedy_fill();
        if (cost < best) { best = cost; memcpy(bestin, oin, norb); }
      } else undo_move(b);
    }
  }
  int found = (cost == 0);
  printf("n=%d r=%d K=%d group=%s mode=%s orbits=%d size=%d cost=%ld best=%ld it=%ld time=%.1f\n",
         n, r, K, gspec, mode, norb, size_in, cost, best, it, now() - t0);
  if (found) {
    char fn[512];
    if (argc > 8) snprintf(fn, sizeof fn, "%s", argv[8]); else snprintf(fn, sizeof fn, "code2_n%d_r%d_K%d.txt", n, r, K);
    FILE *f = fopen(fn, "w");
    for (int o = 0; o < norb; o++) if (oin[o]) for (int i = 0; i < osize[o]; i++) fprintf(f, "%d\n", olist[ostart[o] + i]);
    fclose(f);
  }
  return found ? 0 : 1;
}
