// Proves one recorded list: the lengths z for which the box h x y x z is tiled by cubes of side at least 2 are exactly the
// sums of the given generators. verify_strips.py compiles and runs it. Written separately from strip.cpp and verify.py.
//   g++ -O2 -std=c++20 -o strip_check strip_check.cpp && ./strip_check h y g1 g2 ...       (no generator: no z at all)
//   ./strip_check --plain h y g1 ...      the same without the symmetries of the cross-section
// Exit 0 and "PROVED h y nodes" when the list is right, exit 1 and "WRONG ..." when it is not, exit 2 on bad arguments.
//
// The graph is the one of PROOF.md, Lemma 3; z is possible exactly when there is a closed walk of length z at node 0.
//   Symmetry. A reflection of the cross-section (or, for h = y, an exchange of its axes) maps edges to edges, keeps the
//   weights and fixes node 0. So walks from node 0 between classes of nodes lift to walks from node 0 between nodes, and only
//   node 0 is in the class of node 0. The program keeps one node of each class.
//   Step 1. Nodes from which node 0 cannot be reached again are on no closed walk at node 0 and are dropped.
//   Step 2. Every length is a multiple of d, the gcd of the generators: give each node k the length dist[k] of one walk from
//   node 0 to it. If d divides dist[a] + w - dist[b] for every edge a -> b of weight w, then the sum over a closed walk, which is
//   its length, is a multiple of d.
//   Step 3. The program finds c such that every multiple of d from c on is a sum of generators. By step 2 only the lengths
//   below c, and the generators themselves, are left. For these it lists, for t = 0, 1, 2, ..., all nodes at the end of a
//   walk of length t, and compares "node 0 is among them" with "t is a sum of generators".
#include <algorithm>
#include <array>
#include <bit>
#include <compare>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <numeric>
#include <vector>
using namespace std;
typedef unsigned char Byte;
typedef array<uint64_t, 4> Set;  // a set of at most 256 cells
const int PRIMES[] = {2, 3, 5, 7, 11, 13};

int h, y, cells, words;
vector<vector<int>> symmetries;  // image[c] = the cell whose value goes to c; the identity is left out
struct Square {
  Set set;
  int side;
};
vector<vector<Square>> squares;  // squares[c]: those with least cell c

struct Edge {
  uint32_t to;
  uint32_t weight;
  auto operator<=>(const Edge&) const = default;
};
vector<uint64_t> store;    // the nodes, 4 bits to a cell, `words` words to a node
vector<uint32_t> table;    // open addressing: number of the node + 1
size_t nodes = 0;
vector<Edge> found;        // edges of the node in hand

uint64_t mix(const uint64_t* key) {
  uint64_t x = 0x9E3779B97F4A7C15ull;
  for (int i = 0; i < words; i++) x = (x ^ key[i]) * 0xD6E8FEB86659FD93ull, x ^= x >> 32;
  return x;
}
void place(uint32_t number) {
  size_t slot = mix(&store[(size_t)number * words]) & (table.size() - 1);
  while (table[slot]) slot = (slot + 1) & (table.size() - 1);
  table[slot] = number + 1;
}
uint32_t node_number(const Byte* value) {
  const vector<int>* best = nullptr;  // null: the identity
  for (const auto& s : symmetries)
    for (int c = 0; c < cells; c++) {
      int now = best ? value[(*best)[c]] : value[c], other = value[s[c]];
      if (now == other) continue;
      if (other < now) best = &s;
      break;
    }
  uint64_t key[16] = {};
  for (int c = 0; c < cells; c++) key[c >> 4] |= (uint64_t)(best ? value[(*best)[c]] : value[c]) << (4 * (c & 15));
  for (size_t slot = mix(key) & (table.size() - 1); table[slot]; slot = (slot + 1) & (table.size() - 1))
    if (!memcmp(&store[(size_t)(table[slot] - 1) * words], key, 8 * words)) return table[slot] - 1;
  store.insert(store.end(), key, key + words);
  nodes++;
  if (2 * nodes > table.size()) {
    table.assign(2 * table.size(), 0);
    for (size_t k = 0; k < nodes; k++) place(k);
  } else {
    place(nodes - 1);
  }
  return nodes - 1;
}
void cover(Set filled, Byte* value, int least) {  // all covers of the cells outside `filled` by squares of prime side
  int c = 0;
  while (c < 256 && !~filled[c >> 6]) c += 64;
  if (c < 256) c += countr_one(filled[c >> 6]);
  if (c >= cells) {
    Byte next[256];
    for (int k = 0; k < cells; k++) next[k] = value[k] - least;
    found.push_back({node_number(next), (uint32_t)least});
    return;
  }
  for (const Square& q : squares[c]) {
    Set after = filled;
    bool clash = false;
    for (int w = 0; w < 4; w++) clash |= (filled[w] & q.set[w]) != 0, after[w] |= q.set[w];
    if (clash) return;  // the squares at c are nested: a larger one meets the same cell
    for (int i = 0; i < q.side; i++) memset(value + c + i * h, q.side, q.side);
    cover(after, value, min(least, q.side));
  }
}

int wrong(const char* text, long a = 0, long b = 0) {
  printf("WRONG %d %d: ", h, y);
  printf(text, a, b);
  puts("");
  return 1;
}

int main(int argc, char** argv) {
  bool plain = argc > 1 && !strcmp(argv[1], "--plain");
  argc -= plain, argv += plain;
  if (argc < 3) return 2;
  h = atoi(argv[1]), y = atoi(argv[2]), cells = h * y, words = (cells + 15) / 16;
  if (h < 2 || h > 16 || y < h || cells > 256) return 2;  // sides up to 13, so that a value fits into 4 bits
  vector<int> gens;
  for (int i = 3; i < argc; i++) {
    int g = atoi(argv[i]);
    if (g < 2 || g > 5000 || (!gens.empty() && g <= gens.back())) return 2;
    gens.push_back(g);
  }

  squares.resize(cells);
  for (int j = 0; j < y; j++)  // cell (i, j) has number j * h + i: along the short side first, so that dead ends show early
    for (int i = 0; i < h; i++)
      for (int s : PRIMES) {
        if (i + s > h || j + s > y) break;
        Square q{{}, s};
        for (int b = 0; b < s; b++)
          for (int a = 0; a < s; a++) q.set[((j + b) * h + i + a) >> 6] |= 1ull << (((j + b) * h + i + a) & 63);
        squares[j * h + i].push_back(q);
      }
  for (int m = 1; m < (h == y ? 8 : 4) && !plain; m++) {
    vector<int> image(cells);
    for (int i = 0; i < h; i++)
      for (int j = 0; j < y; j++) {
        int a = m & 1 ? h - 1 - i : i, b = m & 2 ? y - 1 - j : j;
        image[j * h + i] = m & 4 ? a * h + b : b * h + a;
      }
    symmetries.push_back(image);
  }

  // the graph
  table.assign(1 << 12, 0);
  Byte value[256] = {}, fresh[256];
  node_number(value);
  vector<uint64_t> first = {0};
  vector<Edge> edges;
  for (size_t k = 0; k < nodes; k++) {
    Set filled = {};
    int least = 255;
    for (int c = 0; c < cells; c++) {
      value[c] = store[k * words + (c >> 4)] >> (4 * (c & 15)) & 15;
      if (value[c]) filled[c >> 6] |= 1ull << (c & 63), least = min<int>(least, value[c]);
    }
    found.clear();
    memcpy(fresh, value, sizeof value);
    cover(filled, fresh, least);
    sort(found.begin(), found.end());
    found.erase(unique(found.begin(), found.end()), found.end());
    edges.insert(edges.end(), found.begin(), found.end());
    first.push_back(edges.size());
  }
  size_t n = nodes;
  vector<uint32_t>().swap(table), vector<uint64_t>().swap(store);

  // step 1: which nodes lead back to node 0
  vector<char> back(n, 0);
  {
    vector<uint64_t> from(n + 1, 0);
    for (const Edge& e : edges) from[e.to + 1]++;
    partial_sum(from.begin(), from.end(), from.begin());
    vector<uint32_t> before(edges.size());
    vector<uint64_t> free = from;
    for (size_t k = 0; k < n; k++)
      for (uint64_t e = first[k]; e < first[k + 1]; e++) before[free[edges[e].to]++] = k;
    vector<uint32_t> todo = {0};
    back[0] = 1;
    while (!todo.empty()) {
      uint32_t k = todo.back();
      todo.pop_back();
      for (uint64_t e = from[k]; e < from[k + 1]; e++)
        if (!back[before[e]]) back[before[e]] = 1, todo.push_back(before[e]);
    }
  }
  bool closed = false;
  for (size_t k = 0; k < n; k++)
    for (uint64_t e = first[k]; e < first[k + 1]; e++) closed |= edges[e].to == 0;
  if (gens.empty()) {
    if (closed) return wrong("a tiling exists, and no generator is given");
    return printf("PROVED %d %d %zu\n", h, y, n), 0;
  }

  // step 2: every length is a multiple of d
  int d = 0;
  for (int g : gens) d = gcd(d, g);
  vector<long> dist(n, -1);
  dist[0] = 0;
  vector<uint32_t> order = {0};
  for (size_t i = 0; i < order.size(); i++)
    for (uint64_t e = first[order[i]]; e < first[order[i] + 1]; e++)
      if (back[edges[e].to] && dist[edges[e].to] < 0) dist[edges[e].to] = dist[order[i]] + edges[e].weight, order.push_back(edges[e].to);
  for (uint32_t a : order)
    for (uint64_t e = first[a]; e < first[a + 1]; e++)
      if (back[edges[e].to] && (dist[a] + edges[e].weight - dist[edges[e].to]) % d)
        return wrong("some length is not a multiple of %ld", d);

  // step 3: the lengths below c
  vector<char> sum = {1};
  int c = 0;
  for (int t = 1, run = 0; c == 0 || t <= gens.back(); t++) {
    bool is = false, smaller = false;
    for (int g : gens) is |= t >= g && sum[t - g], smaller |= t > g && sum[t - g];
    if (smaller && binary_search(gens.begin(), gens.end(), t)) return wrong("%ld is a sum of smaller generators", t);
    sum.push_back(is);
    if (t % d) continue;
    run = is ? run + 1 : 0;
    if (run == gens[0] / d) c = t - gens[0] + d;  // the multiples c, c + d, ..., c + gens[0] - d, so all later ones too
    if (t > 1000000) return 2;
  }
  int last = max(c - 1, gens.back());
  vector<vector<uint32_t>> at(last + 1);
  vector<int> seen(n, -1);
  at[0] = {0};
  for (int t = 0; t <= last; t++) {
    bool hit = false;
    for (uint32_t k : at[t]) {
      if (seen[k] == t) continue;
      seen[k] = t;
      hit |= k == 0;
      for (uint64_t e = first[k]; e < first[k + 1]; e++)
        if (back[edges[e].to] && t + (int)edges[e].weight <= last) at[t + edges[e].weight].push_back(edges[e].to);
    }
    vector<uint32_t>().swap(at[t]);
    if (hit && !sum[t]) return wrong("the length %ld occurs and is no sum of the generators", t);
    if (!hit && sum[t]) return wrong("the length %ld is a sum of the generators and does not occur", t);
  }
  printf("PROVED %d %d %zu\n", h, y, n);
}
