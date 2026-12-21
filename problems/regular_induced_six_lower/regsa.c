/* Simulated annealing for R_6(n) (kmax = 6) or R_{>=6}(n) (kmax > 6, final exhaustive check).
   Cost = number of vertex sets S with 6 <= |S| <= kmax and G[S] regular.
   Usage: regsa n kmax iters seed T0 [restarts]
   Prints the best cost per restart; prints "FOUND <graph6>" for a graph of cost 0 that also
   passes the exhaustive check (exactly 6 for kmax = 6, every size >= 6 otherwise). */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <math.h>
static int n, kmax; static uint32_t adj[32];
static uint64_t rs = 88172645463325252ULL;
static inline uint64_t rnd(void){ rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static inline int isreg(uint32_t m){ uint32_t t = m; int d0 = __builtin_popcount(adj[__builtin_ctz(t)] & m); t &= t-1;
  while (t){ int v = __builtin_ctz(t); t &= t-1; if (__builtin_popcount(adj[v] & m) != d0) return 0; } return 1; }
static int others[32], no;
static long rec(int start, uint32_t m, int sz){ long c = 0;
  if (sz >= 6 && isreg(m)) c++;
  if (sz == kmax) return c;
  for (int i = start; i < no; i++) c += rec(i+1, m | (1u<<others[i]), sz+1);
  return c; }
static long count_pair(int u, int v){ no = 0; for (int i = 0; i < n; i++) if (i!=u && i!=v) others[no++] = i;
  return rec(0, (1u<<u)|(1u<<v), 2) ; }
/* sets of size 6..kmax containing u,v, but rec counts sizes >=6 only when sz>=6: ok */
static long count_all(void){ no = n; for (int i = 0; i < n; i++) others[i] = i; return rec(0, 0, 0); }
static int exhaustive_ok(void){ if (kmax == 6) return count_all() == 0;
  if (n > 24) return 0;
  for (uint32_t m = 0; m < (1u<<n); m++) if (__builtin_popcount(m) >= 6 && isreg(m)) return 0; return 1; }
static void print_g6(void){ int bits[600], k = 0; for (int j = 1; j < n; j++) for (int i = 0; i < j; i++) bits[k++] = adj[i]>>j&1;
  while (k % 6) bits[k++] = 0; putchar(n+63); for (int i = 0; i < k; i += 6){ int x = 0; for (int b = 0; b < 6; b++) x = 2*x + bits[i+b]; putchar(63+x);} putchar('\n'); }
int main(int argc, char **argv){
  n = atoi(argv[1]); kmax = atoi(argv[2]); long iters = atol(argv[3]); rs ^= (uint64_t)atol(argv[4]) * 0x9E3779B97F4A7C15ULL;
  double T0 = atof(argv[5]); int restarts = argc > 6 ? atoi(argv[6]) : 1;
  for (int r = 0; r < restarts; r++){
    for (int i = 0; i < n; i++) adj[i] = 0;
    for (int i = 0; i < n; i++) for (int j = i+1; j < n; j++) if (rnd() & 1){ adj[i] |= 1u<<j; adj[j] |= 1u<<i; }
    long cur = count_all(), best = cur; double T = T0;
    for (long it = 0; it < iters && cur > 0; it++){
      int u = rnd() % n, v = rnd() % n; if (u == v) continue;
      long b = count_pair(u, v); adj[u] ^= 1u<<v; adj[v] ^= 1u<<u; long a = count_pair(u, v);
      long nc = cur - b + a;
      if (nc <= cur || (double)(rnd() >> 11) * (1.0/9007199254740992.0) < exp(-(nc-cur)/T)) cur = nc;
      else { adj[u] ^= 1u<<v; adj[v] ^= 1u<<u; }
      if (cur < best) best = cur;
      T = T0 * (1.0 - (double)it / iters) + 0.02;
    }
    printf("restart %d best %ld final %ld\n", r, best, cur); fflush(stdout);
    if (cur == 0 && exhaustive_ok()){ printf("FOUND "); print_g6(); fflush(stdout); }
    else if (cur == 0) printf("cost 0 for sizes 6..%d but larger regular set exists\n", kmax);
  }
  return 0; }
