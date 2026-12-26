/* Reviewer's check of one list of boxes_by_cubes: the lengths z for which the box h x y x z is tiled by integer cubes of
   side at least 2 are exactly the sums of the given generators. Written for the review of 2026-12-26; it shares no code
   with strip.cpp, strip_check.cpp or verify.py of the problem folder.

     cc -O2 -o strips boxes_by_cubes_fable_strips.c
     ./strips [-s] [-a] h y g1 g2 ...        (no generator: no length at all)
       -s  keep one profile from each class under the reflections of the cross-section (and its transposition if h = y)
       -a  allow cubes of every side from 2 to h, not only of prime side (so Lemma 1 of PROOF.md is not used)
     Prints "RIGHT h y nodes edges" and exits 0, or "WRONG ..." and exits 1; exit 2 on bad arguments or lack of room.

   Profiles. Cut the box at a plane z = t that no cube crosses with empty space behind it: every cell of the h x y
   cross-section has a value, the length by which the cube through that cell reaches beyond the plane (0: no cube yet). A
   step fills the cells of value 0 with squares (new cubes that start at this plane), then moves the plane forward by the
   least value w and subtracts w from every value. A tiling of length z is a sequence of steps from the profile 0 back to
   the profile 0 whose values of w add up to z, and conversely.

   Lengths. Let m be the least generator. For every profile and every class r modulo m the program finds the least length
   of a sequence of steps from the profile 0 to that profile with length in the class r (shortest paths on the pairs
   (profile, r); all steps have positive length). From these, P[r] is the least positive length in the class r of a sequence
   that ends at the profile 0. The set L of lengths is closed under addition. If P[0] = m, then m is in L and L consists
   of 0 and the numbers P[r] + km. The same holds for the sums of the generators with their least members A[r] of each
   class. So L is the set of sums exactly when P[0] = m and P[r] = A[r] for every r (both may be "none").
   The generators must be increasing, and none may be a sum of smaller ones.

   With -s: a reflection maps steps to steps of the same length and fixes the profile 0, which is alone in its class, so a
   sequence of steps between classes lifts to a sequence between profiles and the lengths are the same. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAXC 256
#define NONE 0xFFFFFFFFu

static int H, Y, cells, words, nsides, sides[16], nsym;
static int sym[8][MAXC];
static uint64_t *store;
static size_t nodes, cap_nodes;
static uint32_t *table;
static size_t table_size;
static uint64_t *edge;            /* target * 16 + length */
static size_t nedges, cap_edges;
static uint64_t *mine;            /* edges of the profile in hand */
static size_t nmine, cap_mine;
static unsigned char val[MAXC];

static void *room(void *p, size_t bytes) {
  p = realloc(p, bytes);
  if (!p) { puts("no room"); exit(2); }
  return p;
}

static uint64_t hash(const uint64_t *k) {
  uint64_t x = 1469598103934665603ull;
  for (int i = 0; i < words; i++) { x ^= k[i]; x *= 1099511628211ull; x ^= x >> 29; }
  return x;
}

static void put(uint32_t n) {
  size_t s = hash(store + (size_t)n * words) & (table_size - 1);
  while (table[s] != NONE) s = (s + 1) & (table_size - 1);
  table[s] = n;
}

static void pack(const unsigned char *v, const int *map, uint64_t *k) {
  memset(k, 0, 8 * words);
  for (int c = 0; c < cells; c++) k[c >> 4] |= (uint64_t)v[map ? map[c] : c] << (4 * (c & 15));
}

static uint32_t number(const unsigned char *v) {
  uint64_t k[16], other[16];
  pack(v, 0, k);
  for (int s = 0; s < nsym; s++) {
    pack(v, sym[s], other);
    for (int i = 0; i < words; i++)
      if (other[i] != k[i]) {
        if (other[i] < k[i]) memcpy(k, other, 8 * words);
        break;
      }
  }
  size_t s = hash(k) & (table_size - 1);
  for (; table[s] != NONE; s = (s + 1) & (table_size - 1))
    if (!memcmp(store + (size_t)table[s] * words, k, 8 * words)) return table[s];
  if (nodes == cap_nodes) store = room(store, (cap_nodes *= 2) * words * 8);
  if (nodes >= 0x0FFFFFF0u) { puts("too many profiles"); exit(2); }
  memcpy(store + nodes * words, k, 8 * words);
  nodes++;
  if (2 * nodes > table_size) {
    table_size *= 2;
    table = room(table, table_size * 4);
    memset(table, 0xFF, table_size * 4);
    for (size_t n = 0; n < nodes; n++) put((uint32_t)n);
  } else {
    put((uint32_t)(nodes - 1));
  }
  return (uint32_t)(nodes - 1);
}

/* cell (row i, column j) has the number j * H + i */
static void fill(int from) {
  int c = from;
  while (c < cells && val[c]) c++;
  if (c == cells) {
    unsigned char next[MAXC];
    int w = 255;
    for (int k = 0; k < cells; k++) if (val[k] < w) w = val[k];
    for (int k = 0; k < cells; k++) next[k] = val[k] - w;
    if (nmine == cap_mine) mine = room(mine, (cap_mine *= 2) * 8);
    mine[nmine++] = (uint64_t)number(next) * 16 + w;
    return;
  }
  int i = c % H, j = c / H;
  for (int a = 0; a < nsides; a++) {
    int s = sides[a], ok = i + s <= H && j + s <= Y;
    for (int u = 0; ok && u < s; u++)
      for (int v = 0; v < s; v++)
        if (val[(j + u) * H + i + v]) { ok = 0; break; }
    if (!ok) break;               /* a larger square with the same corner contains this one */
    for (int u = 0; u < s; u++) memset(val + (j + u) * H + i, s, s);
    fill(c + 1);
    for (int u = 0; u < s; u++) memset(val + (j + u) * H + i, 0, s);
  }
}

static int cmp(const void *a, const void *b) {
  uint64_t x = *(const uint64_t *)a, y = *(const uint64_t *)b;
  return x < y ? -1 : x > y;
}

int main(int argc, char **argv) {
  int use_sym = 0, all_sides = 0;
  while (argc > 1 && argv[1][0] == '-') {
    if (!strcmp(argv[1], "-s")) use_sym = 1;
    else if (!strcmp(argv[1], "-a")) all_sides = 1;
    else return 2;
    argc--, argv++;
  }
  if (argc < 3) return 2;
  H = atoi(argv[1]), Y = atoi(argv[2]);
  cells = H * Y, words = (cells + 15) / 16;
  if (H < 2 || H > 15 || Y < H || cells > MAXC) return 2;   /* values up to 15 fit into four bits */
  int ngen = argc - 3, gen[64];
  if (ngen > 64) return 2;
  for (int i = 0; i < ngen; i++) {
    gen[i] = atoi(argv[3 + i]);
    if (gen[i] < 2 || gen[i] > 100000 || (i && gen[i] <= gen[i - 1])) return 2;
  }
  for (int s = 2; s <= H; s++) {
    int prime = 1;
    for (int d = 2; d * d <= s; d++) if (s % d == 0) prime = 0;
    if (prime || all_sides) sides[nsides++] = s;
  }
  if (use_sym)
    for (int m = 1; m < (H == Y ? 8 : 4); m++, nsym++)
      for (int i = 0; i < H; i++)
        for (int j = 0; j < Y; j++) {
          int a = m & 1 ? H - 1 - i : i, b = m & 2 ? Y - 1 - j : j;
          sym[nsym][j * H + i] = m & 4 ? a * H + b : b * H + a;
        }

  cap_nodes = 1024, store = room(0, cap_nodes * words * 8);
  table_size = 4096, table = room(0, table_size * 4), memset(table, 0xFF, table_size * 4);
  cap_edges = 4096, edge = room(0, cap_edges * 8);
  cap_mine = 4096, mine = room(0, cap_mine * 8);
  size_t cap_first = 1024, *first = room(0, cap_first * sizeof(size_t));
  unsigned char zero[MAXC] = {0};
  number(zero);
  first[0] = 0;
  for (size_t k = 0; k < nodes; k++) {
    for (int c = 0; c < cells; c++) val[c] = store[k * words + (c >> 4)] >> (4 * (c & 15)) & 15;
    nmine = 0;
    fill(0);
    qsort(mine, nmine, 8, cmp);
    for (size_t e = 0; e < nmine; e++) {
      if (e && mine[e] == mine[e - 1]) continue;
      if (nedges == cap_edges) edge = room(edge, (cap_edges *= 2) * 8);
      edge[nedges++] = mine[e];
    }
    if (k + 2 > cap_first) first = room(first, (cap_first *= 2) * sizeof(size_t));
    first[k + 1] = nedges;
  }
  free(table), free(store), free(mine);

  if (!ngen) {
    for (size_t e = 0; e < nedges; e++)
      if (edge[e] >> 4 == 0) return printf("WRONG %d %d: a tiling exists, and no generator is given\n", H, Y), 1;
    return printf("RIGHT %d %d %zu %zu\n", H, Y, nodes, nedges), 0;
  }
  int m = gen[0];

  /* A[r]: the least sum of generators in the class r; shortest paths on the classes */
  uint32_t *A = room(0, m * 4);
  for (int r = 0; r < m; r++) A[r] = NONE;
  A[0] = 0;
  for (int changed = 1; changed;) {
    changed = 0;
    for (int r = 0; r < m; r++)
      for (int i = 1; i < ngen && A[r] != NONE; i++)
        if (A[r] + gen[i] < A[(r + gen[i]) % m]) A[(r + gen[i]) % m] = A[r] + gen[i], changed = 1;
  }
  /* no generator is a sum of smaller ones */
  {
    char *sum = calloc(gen[ngen - 1] + 1, 1);
    sum[0] = 1;
    for (int t = 1; t <= gen[ngen - 1]; t++) {
      int is_gen = 0;
      for (int i = 0; i < ngen; i++) {
        if (gen[i] == t) is_gen = 1;
        if (gen[i] < t && sum[t - gen[i]]) sum[t] = 1;
      }
      if (is_gen && sum[t]) return printf("WRONG %d %d: %d is a sum of smaller generators\n", H, Y, t), 1;
      sum[t] |= is_gen;
    }
    free(sum);
  }

  /* D[k * m + r]: the least length in the class r of a sequence of steps from the profile 0 to the profile k */
  size_t pairs = nodes * (size_t)m;
  if (pairs > 0xFFFFFFF0u) { puts("too many pairs"); return 2; }
  uint32_t *D = room(0, pairs * 4);
  memset(D, 0xFF, pairs * 4);
  uint32_t *bucket[16];
  size_t fill_[16] = {0}, cap[16];
  for (int b = 0; b < 16; b++) cap[b] = 1024, bucket[b] = room(0, cap[b] * 4);
  D[0] = 0;
  bucket[0][fill_[0]++] = 0;
  size_t waiting = 1;
  for (uint32_t t = 0; waiting; t++) {
    int b = t & 15;
    for (size_t x = 0; x < fill_[b]; x++) {       /* nothing is added to this bucket while it is read: lengths are 1 to 15 */
      uint32_t p = bucket[b][x];
      if (D[p] != t) continue;
      size_t k = p / m;
      int r = p % m;
      for (size_t e = first[k]; e < first[k + 1]; e++) {
        int w = edge[e] & 15;
        size_t q = (edge[e] >> 4) * m + (r + w) % m;
        if (t + w < D[q]) {
          D[q] = t + w;
          int nb = (t + w) & 15;
          if (fill_[nb] == cap[nb]) bucket[nb] = room(bucket[nb], (cap[nb] *= 2) * 4);
          bucket[nb][fill_[nb]++] = (uint32_t)q;
          waiting++;
        }
      }
    }
    waiting -= fill_[b];
    fill_[b] = 0;
  }
  uint32_t *P = room(0, m * 4);
  for (int r = 0; r < m; r++) P[r] = NONE;
  for (size_t k = 0; k < nodes; k++)
    for (size_t e = first[k]; e < first[k + 1]; e++)
      if (edge[e] >> 4 == 0) {
        int w = edge[e] & 15;
        for (int r = 0; r < m; r++)
          if (D[k * m + r] != NONE && D[k * m + r] + w < P[(r + w) % m]) P[(r + w) % m] = D[k * m + r] + w;
      }
  if (P[0] != (uint32_t)m) return printf("WRONG %d %d: the least positive multiple of %d among the lengths is %ld\n", H, Y, m, P[0] == NONE ? -1L : (long)P[0]), 1;
  for (int r = 1; r < m; r++)
    if (P[r] != A[r])
      return printf("WRONG %d %d: class %d modulo %d: least length %ld, least sum of generators %ld\n", H, Y, r, m,
                    P[r] == NONE ? -1L : (long)P[r], A[r] == NONE ? -1L : (long)A[r]), 1;
  printf("RIGHT %d %d %zu %zu\n", H, Y, nodes, nedges);
  return 0;
}
