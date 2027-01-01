// First program for the lists of section 3 of PROOF.md. growth_check.cpp makes the same lists with separate code. Needs nauty 2.8 for canonical
// forms.
//
//   build:  g++ -O3 -DMAXN=WORDSIZE -I$NAUTY growth.cpp $NAUTY/{nauty,nautil,naugraph,schreier,naurng}.c -o growth
//   run:    ./growth 14 6 0;  ./growth 14 6 1;  ./growth 15 7 0;  ./growth 15 7 1;  ./growth 14 0 2;  ./growth 15 0 2
//
// usage: growth n dmin mode [jobs]     (jobs > 1: that many processes share the searches; the numbers are the same)
//   mode 0: all pairs (G, y), G connected on n vertices and not bipartite, y of degree >= dmin, such that y is a bad start (no play from "a peg on
//   every
//           vertex but y" ends in one peg)
//   mode 1: the same for bipartite G and starts y that the count modulo 3 does not exclude
//   mode 2: all connected graphs on n vertices without a good start (dmin is not used)
// The output has the number of pairs or graphs for each number of edges. The last line "edges m" is the largest number of edges that occurs.
// Method (PROOF.md, Lemma 1): begin with the spanning trees that contain all edges at y (mode 0: plus one edge that closes an odd cycle), add one
// edge at a time that does not touch y (mode 2: any edge), and keep what is bad.
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>
#include <unordered_set>
#include <vector>
#include <sys/wait.h>
#include <unistd.h>
#include "nauty.h"
typedef unsigned U;
typedef unsigned __int128 Key; // the pairs of a graph with at most 16 vertices: 120 bits
struct Hash {
  size_t operator()(Key k) const {
    unsigned long long a = k, b = k >> 64;
    a = (a ^ (a >> 31)) * 0x9E3779B97F4A7C15ull;
    b = (b ^ (b >> 29)) * 0xBF58476D1CE4E5B9ull;
    return a ^ (b >> 7) ^ (a >> 32);
  }
};
typedef std::unordered_set<Key, Hash> Set;
static int n, mode;
static std::vector<U> stamp, todo;
static U now = 0;

static void forget() {
  if (++now == 0) {
    std::fill(stamp.begin(), stamp.end(), 0u);
    now = 1;
  }
}

static bool good(const U* a, int y) { // forwards from "a peg on every vertex but y"; does not search again what it has seen since forget()
  U full = (1u << n) - 1, s = full ^ (1u << y);
  todo.clear();
  todo.push_back(s);
  stamp[s] = now;
  while (!todo.empty()) {
    U P = todo.back();
    todo.pop_back();
    if (!(P & (P - 1))) return true;
    for (U holes = full & ~P; holes; holes &= holes - 1) {
      int h = __builtin_ctz(holes);
      for (U x = a[h] & P; x; x &= x - 1)
        for (U z = x & (x - 1); z; z &= z - 1) {
          U Q = (P & ~(x & -x) & ~(z & -z)) | (1u << h);
          if (stamp[Q] != now) {
            stamp[Q] = now;
            todo.push_back(Q);
          }
        }
    }
  }
  return false;
}

static bool bad(const U* a) {
  forget();
  if (mode != 2) return !good(a, 0);
  for (int y = 0; y < n; y++)
    if (good(a, y)) return false;
  return true;
}

static Key canon(const U* a) { // vertex 0 is y; in mode 2 all vertices are alike
  static DEFAULTOPTIONS_GRAPH(opt);
  static statsblk stats;
  graph g[32], c[32];
  int lab[32], ptn[32], orb[32], k = 0;
  opt.getcanon = TRUE;
  opt.defaultptn = mode == 2;
  if (mode != 2) { // cells: y, the neighbours of y, the other vertices
    lab[k] = 0;
    ptn[k++] = 0;
    for (int v = 1; v < n; v++)
      if (a[0] >> v & 1) {
        lab[k] = v;
        ptn[k++] = 1;
      }
    ptn[k - 1] = 0;
    for (int v = 1; v < n; v++)
      if (!(a[0] >> v & 1)) {
        lab[k] = v;
        ptn[k++] = 1;
      }
    ptn[n - 1] = 0;
  }
  for (int v = 0; v < n; v++) {
    g[v] = 0;
    for (int w = 0; w < n; w++)
      if (a[v] >> w & 1) g[v] |= bit[w];
  }
  densenauty(g, lab, ptn, orb, &opt, &stats, 1, n, c);
  Key key = 0;
  for (int j = 1; j < n; j++)
    for (int i = 0; i < j; i++) key = key << 1 | ((c[i] & bit[j]) ? 1 : 0);
  return key;
}

static void flip(U* a, int i, int j) {
  a[i] ^= 1u << j;
  a[j] ^= 1u << i;
}

static void open_key(Key key, U* a) {
  std::fill(a, a + 32, 0u);
  for (int j = n - 1; j >= 1; j--)
    for (int i = j - 1; i >= 0; i--) {
      if (key & 1) flip(a, i, j);
      key >>= 1;
    }
}

static U side_of_y(const U* a) { // the vertices at an even distance from y (a is connected and bipartite)
  U A = 1, B = 0;
  for (int t = 0; t < n; t++) {
    U A2 = A, B2 = B;
    for (int v = 0; v < n; v++) {
      if (A >> v & 1) B2 |= a[v];
      if (B >> v & 1) A2 |= a[v];
    }
    A = A2;
    B = B2;
  }
  return A;
}

// The bad graphs with one edge more than those in level. Every process goes through all of them and searches only its share, chosen by the hash.
static Set grow(const std::vector<Key>& level, size_t jobs) {
  std::vector<FILE*> file(jobs);
  std::vector<pid_t> child(jobs);
  fflush(stdout);
  for (size_t p = 0; p < jobs; p++) {
    file[p] = tmpfile();
    if (!file[p] || (child[p] = fork()) < 0) exit(3);
    if (child[p]) continue;
    Set seen;
    for (Key k : level) {
      U a[32], A = 0;
      open_key(k, a);
      if (mode == 1) A = side_of_y(a);
      for (int i = 1; i < n; i++)
        for (int j = mode == 2 ? 0 : 1; j < i; j++)
          if (!(a[i] >> j & 1) && (mode != 1 || (A >> i & 1) != (A >> j & 1))) {
            flip(a, i, j);
            Key q = canon(a);
            if (Hash()(q) % jobs == p && seen.insert(q).second && bad(a) && fwrite(&q, sizeof q, 1, file[p]) != 1) _exit(3);
            flip(a, i, j);
          }
    }
    _exit(fflush(file[p]) != 0);
  }
  Set next;
  for (size_t p = 0; p < jobs; p++) {
    int status = 0;
    if (waitpid(child[p], &status, 0) != child[p] || status != 0) exit(3);
    rewind(file[p]);
    for (Key q; fread(&q, sizeof q, 1, file[p]) == 1;) next.insert(q);
    fclose(file[p]);
  }
  return next;
}

int main(int argc, char** argv) {
  if (argc < 4 || (n = atoi(argv[1])) < 4 || n > 16) {
    puts("usage: growth n dmin mode [jobs], 4 <= n <= 16");
    return 2;
  }
  int dmin = atoi(argv[2]);
  mode = atoi(argv[3]);
  stamp.assign(1u << n, 0);
  nauty_check(WORDSIZE, 1, n, NAUTYVERSIONID);
  Set level;
  long trees = 0;
  // all rooted trees by level sequences (Beyer and Hedetniemi 1980); the root is y
  std::vector<int> L(n);
  for (int i = 0; i < n; i++) L[i] = i;
  while (true) {
    U a[32] = {0};
    std::vector<int> last(n + 1, 0);
    for (int i = 1; i < n; i++) {
      flip(a, last[L[i] - 1], i);
      last[L[i]] = i;
    }
    if (mode == 2) {
      if (bad(a)) level.insert(canon(a));
    } else if (__builtin_popcount(a[0]) >= dmin) {
      trees++;
      U A = side_of_y(a);
      int na = __builtin_popcount(A);
      if (mode == 1) {
        if ((na - 1 - (n - na) + 3 * n) % 3 != 0 && bad(a)) level.insert(canon(a));
      } else
        for (int i = 1; i < n; i++)
          for (int j = 1; j < i; j++)
            if ((A >> i & 1) == (A >> j & 1)) {
              flip(a, i, j);
              if (bad(a)) level.insert(canon(a));
              flip(a, i, j);
            }
    }
    int p = n - 1;
    while (p > 0 && L[p] == 1) p--;
    if (p == 0) break;
    int q = p - 1;
    while (L[q] != L[p] - 1) q--;
    for (int i = p; i < n; i++) L[i] = L[i - (p - q)];
  }
  if (mode == 2)
    printf("n = %d, connected graphs without a good start\n", n);
  else
    printf("n = %d, bad starts of degree >= %d, %s; %ld rooted trees\n", n, dmin, mode ? "bipartite, not excluded" : "not bipartite", trees);
  for (int e = mode ? n - 1 : n; !level.empty(); e++) {
    printf("edges %d: %zu", e, level.size());
    if (mode != 2) {
      std::map<int, long> by;
      for (Key k : level) {
        U a[32];
        open_key(k, a);
        by[__builtin_popcount(a[0])]++;
      }
      printf("; by degree of y");
      for (auto& b : by) printf(" %d:%ld", b.first, b.second);
    }
    if (level.size() <= 3)
      for (Key k : level) {
        U a[32];
        open_key(k, a);
        printf(" |");
        for (int i = 0; i < n; i++)
          for (int j = i + 1; j < n; j++)
            if (a[i] >> j & 1) printf(" %d-%d", i, j);
      }
    puts("");
    fflush(stdout);
    Set next = grow(std::vector<Key>(level.begin(), level.end()), argc > 4 ? std::max(1, atoi(argv[4])) : 1);
    level.swap(next);
  }
  puts("done: none with more edges");
}
