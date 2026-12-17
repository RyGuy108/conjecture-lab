/* Count connected node sets invariant under one isometry h, by Redelmeier's algorithm on
   the orbit graph of h, then checking connectivity of the preimage in the node graph.
   Input (stdin): N nodes, adjacency, orbit of each node, orbit weights in the root order,
   orbit adjacency, roots. Output: counts[1..NMAX] of sets with total node weight n. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned long long u64;
static int NMAX, nn, no, nroots;
static int *ndeg, **nadj, *norb;          /* nodes */
static int *ow, *odeg, **oadj, **onodes, *ocnt; /* orbits, index = order rank */
static int *roots;
static int *inset, *seen, *nodemark, *stackbuf;
static int setlist[64], setsize, setweight, root;
static u64 counts[64];
static int connected(void) {
  int total = 0, sp = 0, got = 0, start = -1;
  for (int i = 0; i < setsize; i++) { int o = setlist[i];
    for (int k = 0; k < ocnt[o]; k++) { nodemark[onodes[o][k]] = 1; total++; if (start < 0) start = onodes[o][k]; } }
  stackbuf[sp++] = start; nodemark[start] = 2; got = 1;
  while (sp) { int v = stackbuf[--sp];
    for (int k = 0; k < ndeg[v]; k++) { int u = nadj[v][k]; if (nodemark[u] == 1) { nodemark[u] = 2; got++; stackbuf[sp++] = u; } } }
  for (int i = 0; i < setsize; i++) { int o = setlist[i]; for (int k = 0; k < ocnt[o]; k++) nodemark[onodes[o][k]] = 0; }
  return got == total;
}
static void rec(int *untried, int nu) {
  while (nu > 0) {
    int v = untried[--nu];
    if (setweight + ow[v] > NMAX) continue;
    setlist[setsize++] = v; setweight += ow[v]; inset[v] = 1;
    if (connected()) counts[setweight]++;
    int *nu2 = malloc(sizeof(int) * (nu + odeg[v] + 1)); int m = nu;
    memcpy(nu2, untried, sizeof(int) * nu);
    int added[256], na = 0;
    for (int k = 0; k < odeg[v]; k++) { int u = oadj[v][k];
      if (u > root && !seen[u]) { seen[u] = 1; added[na++] = u; nu2[m++] = u; } }
    rec(nu2, m);
    for (int k = 0; k < na; k++) seen[added[k]] = 0;
    free(nu2);
    setsize--; setweight -= ow[v]; inset[v] = 0;
  }
}
int main(int argc, char **argv) {
  NMAX = atoi(argv[1]);
  if (scanf("%d %d", &nn, &no) != 2) return 1;
  ndeg = malloc(nn * sizeof(int)); nadj = malloc(nn * sizeof(int*)); norb = malloc(nn * sizeof(int));
  for (int i = 0; i < nn; i++) { scanf("%d %d", &norb[i], &ndeg[i]); nadj[i] = malloc(ndeg[i] * sizeof(int));
    for (int k = 0; k < ndeg[i]; k++) scanf("%d", &nadj[i][k]); }
  ow = malloc(no * sizeof(int)); odeg = malloc(no * sizeof(int)); oadj = malloc(no * sizeof(int*));
  onodes = malloc(no * sizeof(int*)); ocnt = calloc(no, sizeof(int));
  for (int o = 0; o < no; o++) { scanf("%d %d", &ow[o], &odeg[o]); oadj[o] = malloc(odeg[o] * sizeof(int));
    for (int k = 0; k < odeg[o]; k++) scanf("%d", &oadj[o][k]); onodes[o] = malloc(ow[o] * sizeof(int)); }
  for (int i = 0; i < nn; i++) { int o = norb[i]; onodes[o][ocnt[o]++] = i; }
  scanf("%d", &nroots); roots = malloc(nroots * sizeof(int));
  for (int i = 0; i < nroots; i++) scanf("%d", &roots[i]);
  inset = calloc(no, sizeof(int)); seen = calloc(no, sizeof(int)); nodemark = calloc(nn, sizeof(int));
  stackbuf = malloc(nn * sizeof(int));
  for (int r = 0; r < nroots; r++) {
    root = roots[r]; seen[root] = 1; int u[1] = {root}; rec(u, 1); seen[root] = 0;
  }
  for (int n = 1; n <= NMAX; n++) printf("%llu ", counts[n]); printf("\n");
  return 0;
}
