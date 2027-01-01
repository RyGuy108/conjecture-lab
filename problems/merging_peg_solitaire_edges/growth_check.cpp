// The same lists as growth.cpp by separate code: own canonical form (canon.h), trees built leaf by leaf, and a search backwards from one peg.
// usage: growth_check n dmin mode   (mode 0: G not bipartite; 1: G bipartite, y allowed; 2: graphs without a good start, dmin is not used)
#include <cstdio>
#include <cstdlib>
#include <unordered_set>
#include "canon.h"
typedef std::unordered_set<Key, KeyHash> Set;
static int n, mode;
static std::vector<U> mark, stack_;
static U now = 0;
static bool reaches(const U* a, U targets) { // is "a peg everywhere but at one vertex of targets" a start from which one peg can be reached?
  if (++now == 0) {
    std::fill(mark.begin(), mark.end(), 0u);
    now = 1;
  }
  U full = (1u << n) - 1;
  stack_.clear();
  for (int v = 0; v < n; v++) {
    mark[1u << v] = now;
    stack_.push_back(1u << v);
  }
  while (!stack_.empty()) { // undo a merge into y: the peg of y goes back to two empty neighbours x, z
    U P = stack_.back();
    stack_.pop_back();
    for (U yy = P; yy; yy &= yy - 1) {
      int y = __builtin_ctz(yy);
      U free = a[y] & ~P;
      for (U s = free; s; s &= s - 1)
        for (U t = s & (s - 1); t; t &= t - 1) {
          U Q = (P ^ (1u << y)) | (s & -s) | (t & -t);
          if (mark[Q] == now) continue;
          U holes = full & ~Q;
          if (!(holes & (holes - 1)) && (holes & targets)) return true;
          mark[Q] = now;
          stack_.push_back(Q);
        }
    }
  }
  return false;
}
static std::vector<int> start_colours() {
  std::vector<int> c(n, mode == 2 ? 0 : 1);
  if (mode != 2) c[0] = 0;
  return c;
}
static bool bad(const U* a) { return !reaches(a, mode == 2 ? (1u << n) - 1 : 1u); }
static U side_of_y(const U* a, bool& two) {
  U A = 1, B = 0;
  for (int i = 0; i < n; i++) {
    U s = A, t = B;
    for (int v = 0; v < n; v++) {
      if (s >> v & 1) B |= a[v];
      if (t >> v & 1) A |= a[v];
    }
  }
  two = !(A & B);
  return A;
}
// A bad graph with an edge less is again bad. So look up a few of the graphs with one edge less in the list of the level before; if one is missing, a
// is good.
static bool may_be_bad(U* a, const Set& level) {
  int asked = 0;
  for (int i = mode == 2 ? 0 : 1; i < n; i++)
    for (int j = i + 1; j < n; j++)
      if (a[i] >> j & 1) {
        a[i] ^= 1u << j;
        a[j] ^= 1u << i;
        bool two = false;
        bool use = connected(a, (1u << n) - 1);
        if (use && mode == 0) {
          side_of_y(a, two);
          use = !two;
        }
        bool there = !use || level.count(canon(a, n, start_colours()));
        a[i] ^= 1u << j;
        a[j] ^= 1u << i;
        if (!there) return false;
        if (use && ++asked == 8) return true;
      }
  return true;
}
int main(int argc, char** argv) {
  if (argc < 4) return 2;
  int N = atoi(argv[1]), dmin = atoi(argv[2]);
  mode = atoi(argv[3]);
  mark.assign(1u << N, 0);
  Set trees;
  {
    U a[1] = {0};
    n = 1;
    trees.insert(canon(a, 1, {0}));
  }
  int kept = mode;
  if (mode != 2) mode = 0;
  for (n = 2; n <= N; n++) {
    Set more;
    for (const Key& k : trees) {
      U a[20];
      open_key(k, n - 1, a);
      // in canonical order y has colour 0, so it is vertex 0 again
      for (int v = 0; v < n - 1; v++) {
        a[n - 1] = 1u << v;
        a[v] |= 1u << (n - 1);
        more.insert(canon(a, n, start_colours()));
        a[v] ^= 1u << (n - 1);
      }
    }
    trees.swap(more);
  }
  n = N;
  mode = kept;
  Set level;
  long used = 0;
  for (const Key& k : trees) {
    U a[20];
    open_key(k, n, a);
    if (mode != 2 && __builtin_popcount(a[0]) < dmin) continue;
    used++;
    bool two;
    U A = side_of_y(a, two);
    int na = __builtin_popcount(A);
    if (mode == 2) {
      if (bad(a)) level.insert(k);
    } else if (mode == 1) {
      if ((na - 1 - (n - na) + 3 * n) % 3 && bad(a)) level.insert(k);
    } else
      for (int i = 1; i < n; i++)
        for (int j = i + 1; j < n; j++)
          if ((A >> i & 1) == (A >> j & 1)) {
            a[i] ^= 1u << j;
            a[j] ^= 1u << i;
            Key q = canon(a, n, start_colours());
            if (!level.count(q) && bad(a)) level.insert(q);
            a[i] ^= 1u << j;
            a[j] ^= 1u << i;
          }
  }
  printf("n = %d, mode %d, dmin %d: %ld trees\n", n, mode, dmin, used);
  for (int e = mode ? n - 1 : n; !level.empty(); e++) {
    printf("edges %d: %zu\n", e, level.size());
    fflush(stdout);
    Set next, seen;
    for (const Key& k : level) {
      U a[20];
      open_key(k, n, a);
      bool two;
      U A = side_of_y(a, two);
      for (int i = mode == 2 ? 0 : 1; i < n; i++)
        for (int j = i + 1; j < n; j++)
          if (!(a[i] >> j & 1) && (mode != 1 || (A >> i & 1) != (A >> j & 1))) {
            a[i] ^= 1u << j;
            a[j] ^= 1u << i;
            Key q = canon(a, n, start_colours());
            if (seen.insert(q).second && may_be_bad(a, level) && bad(a)) next.insert(q);
            a[i] ^= 1u << j;
            a[j] ^= 1u << i;
          }
    }
    level.swap(next);
  }
  puts("done");
}
