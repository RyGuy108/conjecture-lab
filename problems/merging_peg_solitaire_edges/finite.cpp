// The three other finite checks of PROOF.md, with own code (canon.h) and without lists from outside.
//   finite solve a b e        all connected bipartite graphs with classes of a and b vertices and e edges: is each one solvable?
//   finite lemma4 a b e d     the same graphs: the statement of Lemma 4 for each y in the class of a vertices with at least d neighbours
//   finite onecut r           case (a) of section 6: the graphs with a cut vertex c, 7 vertices behind it, and a vertex y of largest degree r
// The graphs are found by taking away edges from the largest one, keeping what can still become one of them.
#include <cstdio>
#include <cstdlib>
#include <string>
#include <unordered_set>
#include "canon.h"
typedef std::unordered_set<Key, KeyHash> Set;
static std::vector<U> mark, todo;
static U now = 0;
static bool good_start(const U* a, int n, int y) {
  if (++now == 0) {
    std::fill(mark.begin(), mark.end(), 0u);
    now = 1;
  }
  U full = (1u << n) - 1;
  todo.clear();
  todo.push_back(full ^ (1u << y));
  while (!todo.empty()) {
    U P = todo.back();
    todo.pop_back();
    if (!(P & (P - 1))) return true;
    for (U hh = full & ~P; hh; hh &= hh - 1) {
      int h = __builtin_ctz(hh);
      U q = a[h] & P;
      for (U x = q; x; x &= x - 1)
        for (U z = x & (x - 1); z; z &= z - 1) {
          U Q = (P & ~(x & -x) & ~(z & -z)) | (1u << h);
          if (mark[Q] != now) {
            mark[Q] = now;
            todo.push_back(Q);
          }
        }
    }
  }
  return false;
}
static bool solvable(const U* a, int n, U starts) {
  if (mark.size() < (1u << n)) mark.assign(1u << n, 0);
  for (int y = 0; y < n; y++)
    if ((starts >> y & 1) && good_start(a, n, y)) return true;
  return false;
}
static std::vector<Key> bipartite(int A, int B, int e) {
  int n = A + B;
  std::vector<int> col(n);
  for (int v = 0; v < n; v++) col[v] = v >= A;
  U a[20];
  for (int v = 0; v < n; v++) a[v] = v < A ? ((1u << n) - 1) ^ ((1u << A) - 1) : (1u << A) - 1;
  Set level;
  level.insert(canon(a, n, col));
  for (int m = A * B; m > e; m--) {
    Set next;
    for (const Key& k : level) {
      open_key(k, n, a);
      for (int i = 0; i < A; i++)
        for (int j = A; j < n; j++)
          if (a[i] >> j & 1) {
            a[i] ^= 1u << j;
            a[j] ^= 1u << i;
            if (connected(a, (1u << n) - 1)) next.insert(canon(a, n, col));
            a[i] ^= 1u << j;
            a[j] ^= 1u << i;
          }
    }
    level.swap(next);
  }
  return std::vector<Key>(level.begin(), level.end());
}
static bool lemma4(const U* a, int A, int n, int y) {
  U full = (1u << n) - 1;
  std::vector<U> pairs;
  for (int p = 0; p < A; p++)
    if (p != y)
      for (int b = A; b < n; b++)
        if (a[y] >> b & 1) {
          U out = (1u << p) | (1u << b);
          if ((a[p] & a[y] & ~(1u << b)) && connected(a, full & ~out)) pairs.push_back(out);
        }
  for (int i = 0; i < n; i++)
    for (int j = i; j < n; j++) {
      U Q = (1u << i) | (1u << j);
      bool found = false;
      for (U p : pairs)
        if (!(p & Q)) {
          found = true;
          break;
        }
      if (!found) return false;
    }
  return true;
}
static int count_edges(const U* a, int n) {
  int s = 0;
  for (int v = 0; v < n; v++) s += __builtin_popcount(a[v]);
  return s / 2;
}
int main(int argc, char** argv) {
  std::string what = argc > 1 ? argv[1] : "";
  long bad = 0;
  if (what == "solve" && argc == 5) {
    int A = atoi(argv[2]), B = atoi(argv[3]), e = atoi(argv[4]);
    auto L = bipartite(A, B, e);
    U a[20];
    U first = (1u << A) - 1, all = (1u << (A + B)) - 1, starts = 0; // the starts that the count modulo 3 does not exclude
    if ((A - 1 - B + 60) % 3) starts |= first;
    if ((B - 1 - A + 60) % 3) starts |= all ^ first;
    for (const Key& k : L) {
      open_key(k, A + B, a);
      if (!solvable(a, A + B, starts)) bad++;
    }
    printf("classes %d + %d, %d edges: %zu graphs, not solvable: %ld\n", A, B, e, L.size(), bad);
  } else if (what == "lemma4" && argc == 6) {
    int A = atoi(argv[2]), B = atoi(argv[3]), e = atoi(argv[4]), d = atoi(argv[5]);
    auto L = bipartite(A, B, e);
    U a[20];
    long pairs = 0;
    for (const Key& k : L) {
      open_key(k, A + B, a);
      for (int y = 0; y < A; y++)
        if (__builtin_popcount(a[y]) >= d) {
          pairs++;
          if (!lemma4(a, A, A + B, y)) bad++;
        }
    }
    printf("classes %d + %d, %d edges, degree of y >= %d: %zu graphs, %ld pairs (H, y), Lemma 4 fails: %ld\n", A, B, e, d, L.size(), pairs, bad);
  } else if (what == "onecut" && argc == 3) {
    int r = atoi(argv[2]), n = r + 9, f = (n - 6) * (n - 7) / 2 + 7;
    // near side: c = 0, y = 1, the neighbours of y = 2, ..., r + 1. Far side: c = 0 and 7 more vertices.
    U a[20];
    int m = r + 2;
    std::vector<int> col(m, 2);
    col[0] = 0;
    col[1] = 1;
    std::vector<std::vector<Key>> near(r * (r + 1) / 2 + r + 1), far(29);
    {
      for (int v = 0; v < m; v++) a[v] = ((1u << m) - 1) ^ (1u << v);
      a[0] ^= 2;
      a[1] ^= 1;
      Set level;
      level.insert(canon(a, m, col));
      for (int e = count_edges(a, m); e >= f - 28 && !level.empty(); e--) {
        near[e].assign(level.begin(), level.end());
        Set next;
        for (const Key& k : level) {
          open_key(k, m, a);
          for (int i = 0; i < m; i++)
            for (int j = 2; j < m; j++)
              if (i != 1 && i < j && (a[i] >> j & 1)) {
                a[i] ^= 1u << j;
                a[j] ^= 1u << i;
                if (a[0]) next.insert(canon(a, m, col));
                a[i] ^= 1u << j;
                a[j] ^= 1u << i;
              }
        }
        level.swap(next);
      }
    }
    {
      std::vector<int> c8(8, 1);
      c8[0] = 0;
      for (int v = 0; v < 8; v++) a[v] = 255 ^ (1u << v);
      Set level;
      level.insert(canon(a, 8, c8));
      for (int e = 28; e >= 7 && f - e < (int)near.size() && !level.empty(); e--) {
        far[e].assign(level.begin(), level.end());
        Set next;
        for (const Key& k : level) {
          open_key(k, 8, a);
          for (int i = 0; i < 8; i++)
            for (int j = i + 1; j < 8; j++)
              if (a[i] >> j & 1) {
                a[i] ^= 1u << j;
                a[j] ^= 1u << i;
                if (connected(a, 255)) next.insert(canon(a, 8, c8));
                a[i] ^= 1u << j;
                a[j] ^= 1u << i;
              }
        }
        level.swap(next);
      }
    }
    long graphs = 0;
    for (int e = 7; e <= 28; e++)
      if (f - e >= 0 && f - e < (int)near.size())
        for (const Key& k : near[f - e])
          for (const Key& l : far[e]) {
            U b[20] = {0}, t[8];
            open_key(k, m, b);
            open_key(l, 8, t);
            for (int i = 0; i < 8; i++)
              for (int j = 0; j < 8; j++)
                if (t[i] >> j & 1) b[i ? m + i - 1 : 0] |= 1u << (j ? m + j - 1 : 0);
            bool fits = true;
            for (int v = 0; v < n; v++)
              if (__builtin_popcount(b[v]) > r) fits = false;
            if (!fits) continue;
            graphs++;
            if (!solvable(b, n, (1u << n) - 1)) bad++;
          }
    printf("r = %d, n = %d, %d edges: %ld graphs, not solvable: %ld\n", r, n, f, graphs, bad);
  } else {
    puts("usage: finite solve a b e | finite lemma4 a b e d | finite onecut r");
    return 2;
  }
  return bad != 0;
}
