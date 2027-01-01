// Graphs on at most 20 vertices as bit masks, and a canonical form by colour refinement and branching (no outside library).
#pragma once
#include <algorithm>
#include <cstring>
#include <vector>
typedef unsigned U;
typedef unsigned __int128 Wide;
struct Key { // the pairs of a graph with at most 20 vertices: 190 bits
  unsigned long long w[3];
  bool operator==(const Key& o) const { return w[0] == o.w[0] && w[1] == o.w[1] && w[2] == o.w[2]; }
  bool operator<(const Key& o) const { return w[0] != o.w[0] ? w[0] < o.w[0] : w[1] != o.w[1] ? w[1] < o.w[1] : w[2] < o.w[2]; }
};
struct KeyHash {
  size_t operator()(const Key& k) const {
    unsigned long long h = 0x9E3779B97F4A7C15ull;
    for (unsigned long long x : k.w) {
      h ^= x;
      h *= 0xBF58476D1CE4E5B9ull;
      h ^= h >> 31;
    }
    return h;
  }
};
struct Canon {
  int n;
  const U* a;
  Key best;
  bool have;
  void refine(std::vector<int>& c) const { // new colour = rank of (old colour, number of neighbours of each colour), until nothing changes
    int k = 1 + *std::max_element(c.begin(), c.end());
    while (true) {
      std::vector<std::pair<Wide, int>> s(n);
      for (int v = 0; v < n; v++) {
        Wide x = (Wide)c[v] << 105;
        for (U t = a[v]; t; t &= t - 1) x += (Wide)1 << (5 * c[__builtin_ctz(t)]);
        s[v] = {x, v};
      }
      std::sort(s.begin(), s.end());
      int r = 0;
      for (int i = 0; i < n; i++) {
        if (i && s[i].first != s[i - 1].first) r++;
        c[s[i].second] = r;
      }
      if (r + 1 == k) return;
      k = r + 1;
    }
  }
  void walk(std::vector<int> c) {
    refine(c);
    std::vector<int> size(n, 0);
    for (int v = 0; v < n; v++) size[c[v]]++;
    int cell = -1;
    for (int k = 0; k < n && cell < 0; k++)
      if (size[k] > 1) cell = k;
    if (cell < 0) {
      Key key = {{0, 0, 0}};
      std::vector<int> at(n);
      for (int v = 0; v < n; v++) at[c[v]] = v;
      int p = 0;
      for (int j = 1; j < n; j++)
        for (int i = 0; i < j; i++, p++)
          if (a[at[i]] >> at[j] & 1) key.w[p / 64] |= 1ull << (p % 64);
      if (!have || key < best) {
        best = key;
        have = true;
      }
      return;
    }
    std::vector<int> tried;
    for (int v = 0; v < n; v++)
      if (c[v] == cell) {
        bool twin = false;
        for (int w : tried) {
          U both = (1u << v) | (1u << w);
          if ((a[v] & ~both) == (a[w] & ~both)) twin = true;
        }
        if (twin) continue; // exchanging two twins is an automorphism, so the branch of v gives the same keys
        tried.push_back(v);
        std::vector<int> d(n);
        for (int w = 0; w < n; w++) d[w] = c[w] + (c[w] > cell || (c[w] == cell && w != v));
        walk(d);
      }
  }
};
// colours must be 0, ..., k - 1 with none left out
static inline Key canon(const U* a, int n, const std::vector<int>& colours) {
  Canon x{n, a, {}, false};
  x.walk(colours);
  return x.best;
}
static inline void open_key(const Key& key, int n, U* a) {
  for (int i = 0; i < n; i++) a[i] = 0;
  int p = 0;
  for (int j = 1; j < n; j++)
    for (int i = 0; i < j; i++, p++)
      if (key.w[p / 64] >> (p % 64) & 1) {
        a[i] |= 1u << j;
        a[j] |= 1u << i;
      }
}
static inline bool connected(const U* a, U s) {
  U x = s & -s, last = x;
  while (last) {
    U y = 0;
    for (U t = last; t; t &= t - 1) y |= a[__builtin_ctz(t)] & s;
    last = y & ~x;
    x |= y;
  }
  return x == s;
}
