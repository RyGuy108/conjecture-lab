/* Exhaustive Cayley-graph screen for R_6(n) and R_{>=6}(n).
   Input (stdin): n k, then n*n integers cls[g][h] = inverse-class index of g^{-1}h (-1 on the
   diagonal). Enumerates every subset of the k inverse classes (connection set S), builds
   Cay(G,S) and tests, from vertex 0 only (Cayley graphs are vertex-transitive):
     mode 6 : no regular induced subgraph on exactly 6 vertices;
     mode g : no regular induced subgraph on 6 or more vertices (n <= 32).
   Prints "PASS mask" for each connection set that passes, then "SUMMARY n k passes".
   Usage: cayley MODE < table.txt */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
static int n, k, cls[64][64];
static uint64_t adj[64];
static int is_reg(uint64_t m) {
  int d0 = -1; uint64_t t = m;
  while (t) { int v = __builtin_ctzll(t); t &= t - 1;
    int d = __builtin_popcountll(adj[v] & m);
    if (d0 < 0) d0 = d; else if (d != d0) return 0; }
  return 1;
}
/* any regular 6-set containing vertex 0? */
static int has6(void) {
  int s[6]; s[0] = 0;
  for (s[1]=1;s[1]<n;s[1]++) for (s[2]=s[1]+1;s[2]<n;s[2]++) for (s[3]=s[2]+1;s[3]<n;s[3]++)
  for (s[4]=s[3]+1;s[4]<n;s[4]++) for (s[5]=s[4]+1;s[5]<n;s[5]++) {
    uint64_t m = 1ULL|(1ULL<<s[1])|(1ULL<<s[2])|(1ULL<<s[3])|(1ULL<<s[4])|(1ULL<<s[5]);
    if (is_reg(m)) return 1; }
  return 0;
}
/* any regular set of size >= 6 containing vertex 0? (all subsets of the other n-1) */
static int hasge6(void) {
  uint64_t lim = 1ULL << (n - 1);
  for (uint64_t r = 0; r < lim; r++) {
    if (__builtin_popcountll(r) < 5) continue;
    uint64_t m = (r << 1) | 1ULL;
    if (is_reg(m)) return 1; }
  return 0;
}
int main(int argc, char **argv) {
  char mode = argc > 1 ? argv[1][0] : '6';
  if (scanf("%d %d", &n, &k) != 2) return 2;
  for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) if (scanf("%d", &cls[i][j]) != 1) return 2;
  long passes = 0;
  for (uint64_t mask = 0; mask < (1ULL << k); mask++) {
    for (int i = 0; i < n; i++) { adj[i] = 0;
      for (int j = 0; j < n; j++) if (i != j && (mask >> cls[i][j] & 1)) adj[i] |= 1ULL << j; }
    if (has6()) continue;
    if (mode == 'g' && hasge6()) continue;
    passes++; printf("PASS %llu\n", (unsigned long long)mask);
  }
  printf("SUMMARY %d %d %ld\n", n, k, passes);
  return 0;
}
