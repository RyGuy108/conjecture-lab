// For one cross-section h x y: every z such that the box h x y x z is tiled by cubes of side at least 2.
// Cubes of prime side are enough (PROOF.md, Lemma 1). The box is swept along z. A state holds, for each
// of the h*y cells of a slice, how much further the cube through it reaches; the time to the next cube end is
// skipped, so every state has a cell with 0. The reachable states form a finite graph with weights, and the z we want are
// the lengths of the closed walks at the all-zero state. States are kept up to the symmetries of the cross-section.
// The program reads the least generators off the lengths up to ZMAX and then proves that no other length occurs:
// it follows every walk together with the class of its length in the finite automaton of the semigroup.
//   g++ -O2 -o strip strip.cpp && ./strip h y [ZMAX=240] [state limit]
// Output: "h y states generators..." or "h y FAILED reason".
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <numeric>
#include <set>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
typedef string State;
int H, Y, cells;
vector<State> states;
unordered_map<State, int> number_of;
set<pair<int, int>> out;  // (weight, next state) of the state being expanded

State reflect(const State& a, bool in_h, bool in_y) {
  State b(cells, 0);
  for (int j = 0; j < Y; j++)
    for (int i = 0; i < H; i++) b[(in_y ? Y - 1 - j : j) * H + (in_h ? H - 1 - i : i)] = a[j * H + i];
  return b;
}
State canonical(const State& a) {
  State best = a;
  for (int m = 1; m < 4; m++) best = min(best, reflect(a, m & 1, m & 2));
  if (H == Y) {
    State t(cells, 0);
    for (int j = 0; j < Y; j++)
      for (int i = 0; i < H; i++) t[i * H + j] = a[j * H + i];
    for (int m = 0; m < 4; m++) best = min(best, reflect(t, m & 1, m & 2));
  }
  return best;
}
void fill(State& a, int pos) {  // start cubes on the free cells in every possible way
  while (pos < cells && a[pos]) pos++;
  if (pos == cells) {
    int step = *min_element(a.begin(), a.end());
    State b = a;
    for (char& c : b) c -= step;
    b = canonical(b);
    auto it = number_of.find(b);
    int k = it == number_of.end() ? (int)states.size() : it->second;
    if (it == number_of.end()) number_of.emplace(b, k), states.push_back(b);
    out.insert({step, k});
    return;
  }
  int j = pos / H, i = pos % H, room = 0;
  while (i + room < H && !a[pos + room]) room++;
  static const int primes[] = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31};
  for (int s : primes) {
    if (s > room || j + s > Y) break;
    for (int d = 0; d < s; d++)
      for (int e = 0; e < s; e++)
        if (a[(j + d) * H + i + e]) return;  // a larger cube would not fit either
    for (int d = 0; d < s; d++) for (int e = 0; e < s; e++) a[(j + d) * H + i + e] = s;
    fill(a, pos + s);
    for (int d = 0; d < s; d++) for (int e = 0; e < s; e++) a[(j + d) * H + i + e] = 0;
  }
}
int main(int argc, char** argv) {
  if (argc < 3) return 2;
  H = min(atoi(argv[1]), atoi(argv[2])), Y = max(atoi(argv[1]), atoi(argv[2])), cells = H * Y;
  int zmax = argc > 3 ? atoi(argv[3]) : 240;
  size_t limit = argc > 4 ? atol(argv[4]) : 8000000;
  if (H > 36) return 2;  // 37 is the first prime side missing above
  vector<size_t> first;  // edges of state k: first[k] .. first[k+1]
  vector<pair<int, int>> edges;
  State zero(cells, 0);
  number_of[zero] = 0, states.push_back(zero);
  for (size_t k = 0; k < states.size(); k++) {
    out.clear();
    State a = states[k];
    fill(a, 0);
    first.push_back(edges.size());
    edges.insert(edges.end(), out.begin(), out.end());
    if (states.size() > limit) return printf("%d %d FAILED more than %zu states\n", H, Y, limit), 1;
  }
  first.push_back(edges.size());
  size_t n = states.size();
  number_of.clear(), vector<State>().swap(states);
  // lengths of closed walks at state 0, up to zmax
  vector<vector<int>> at(zmax + 1);
  vector<int> seen(n, -1), gens;
  vector<char> hit(zmax + 1, 0);
  at[0] = {0};
  for (int t = 0; t <= zmax; t++) {
    for (int k : at[t]) {
      if (seen[k] == t) continue;
      seen[k] = t;
      if (k == 0) hit[t] = 1;
      for (size_t e = first[k]; e < first[k + 1]; e++)
        if (t + edges[e].first <= zmax) at[t + edges[e].first].push_back(edges[e].second);
    }
    vector<int>().swap(at[t]);
  }
  int d = 0;
  for (int t = 1; t <= zmax; t++) {
    if (!hit[t]) continue;
    bool sum = false;
    for (int s = 1; s < t && !sum; s++) sum = hit[s] && hit[t - s];
    if (!sum) gens.push_back(t), d = gcd(d, t);
  }
  // finite automaton of the semigroup: lengths below c as they are, from c on modulo d
  int c = 0, big = 200000;
  vector<char> in(big + 1, 0);
  in[0] = 1;
  if (gens.empty()) d = 1, c = 1;
  else {
    for (int t = 1; t <= big; t++) for (int g : gens) if (t >= g && in[t - g]) in[t] = 1;
    for (int t = 0; t <= big; t += d) if (!in[t]) c = t + d;
    if (c > big - gens[0]) return printf("%d %d FAILED conductor\n", H, Y), 1;
  }
  int classes = c + d, words = (classes + 63) / 64;
  auto cls = [&](int t) { return t < c ? t : c + (t - c) % d; };
  vector<unsigned long long> mark(n * words, 0);
  vector<pair<int, int>> todo = {{0, 0}};
  mark[0] = 1;
  while (!todo.empty()) {
    auto [k, t] = todo.back();
    todo.pop_back();
    if (k == 0 && !in[t]) return printf("%d %d FAILED a length outside the semigroup found up to %d\n", H, Y, zmax), 1;
    for (size_t e = first[k]; e < first[k + 1]; e++) {
      int u = cls(t + edges[e].first);
      auto& w = mark[(size_t)edges[e].second * words + u / 64];
      if (w >> (u % 64) & 1) continue;
      w |= 1ULL << (u % 64);
      todo.push_back({edges[e].second, u});
    }
  }
  printf("%d %d %zu", H, Y, n);
  for (int g : gens) printf(" %d", g);
  puts("");
}
