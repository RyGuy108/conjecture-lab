// Is there a nonempty family D of at most B k-subsets of {0..n-1} such that every R in D has a point y outside R with
// every k-set F that contains y and misses R also in D? (PROOF.md, Lemma 2 for n < 3k.) n >= 2k+1.
//
//   g++ -O3 -march=native -fopenmp -o closed_family closed_family.cpp && ./closed_family n k [B]     (B = 2 C(n-2,k-1) - 1)
//
// Branch on the y of an unfinished R with the fewest choices left; a choice that brings D above B is dropped. The first two
// labels are fixed by symmetry (see main). Exhaustive: no other pruning.
#include <algorithm>
#include <bitset>
#include <cstdio>
#include <cstdlib>
#include <utility>
#include <vector>
using namespace std;
typedef bitset<512> Set;

int n, k, m, B;
vector<int> V;
vector<vector<Set>> star;
long long nodes = 0;
volatile bool stop = false;
Set found;
vector<pair<Set, Set>> later;  // states put aside at the given depth, to be searched in parallel

bool search(Set D, Set done, int depth, long long &count) {
  if (stop) return false;
  if (depth == 0) {
    later.push_back({D, done});
    return false;
  }
  ++count;
  while (true) {
    int size = D.count();
    if (size > B) return false;
    int at = -1;
    vector<pair<int, int>> choices;
    for (int r = 0; r < m; r++) {
      if (!D[r] || done[r]) continue;
      vector<pair<int, int>> options;
      bool closed = false;
      for (int y = 0; y < n && !closed; y++) {
        if (V[r] >> y & 1) continue;
        int s = (D | star[r][y]).count();
        if (s == size) closed = true;
        if (s <= B) options.push_back({s, y});
      }
      if (closed) {
        done[r] = 1;
        continue;
      }
      if (options.empty()) return false;
      if (at < 0 || options.size() < choices.size()) {
        at = r;
        choices = options;
        if (choices.size() == 1) break;
      }
    }
    if (at < 0) {
#pragma omp critical
      found = D;
      stop = true;
      return true;
    }
    done[at] = 1;
    if (choices.size() == 1) {
      D |= star[at][choices[0].second];
      continue;
    }
    sort(choices.begin(), choices.end());
    for (auto &c : choices)
      if (search(D | star[at][c.second], done, depth - 1, count)) return true;
    return false;
  }
}

int main(int argc, char **argv) {
  if (argc < 3) return 2;
  n = atoi(argv[1]), k = atoi(argv[2]);
  for (int s = 0; s < 1 << n; s++)
    if (__builtin_popcount(s) == k) V.push_back(s);
  m = V.size();
  if (m > 512) return 2;
  star.assign(m, vector<Set>(n));
  for (int r = 0; r < m; r++)
    for (int f = 0; f < m; f++)
      if (!(V[f] & V[r]))
        for (int y = 0; y < n; y++)
          if (V[f] >> y & 1) star[r][y][f] = 1;
  long long c = 1;
  for (int i = 0; i < k - 1; i++) c = c * (n - 2 - i) / (i + 1);
  B = argc > 3 ? atoi(argv[3]) : 2 * c - 1;
  // R0 = {0..k-1} is in D and has the label y = k; then F0 = {k..2k-1} is in D, with the label 0 (or another point of R0)
  // or 2k (or another point outside both). Permutations of the points make this complete.
  int r0 = 0, f0 = 0;
  for (int r = 0; r < m; r++) {
    if (V[r] == (1 << k) - 1) r0 = r;
    if (V[r] == ((1 << k) - 1) << k) f0 = r;
  }
  bool yes = false;
  for (int y : {0, 2 * k}) {
    Set start = star[r0][k] | star[f0][y], done;
    start[r0] = done[r0] = done[f0] = 1;
    if (!yes) yes = search(start, done, 6, nodes);
  }
  long long total = nodes;
#pragma omp parallel for schedule(dynamic, 1) reduction(+ : total)
  for (size_t j = 0; j < later.size(); j++) {
    long long count = 0;
    if (search(later[j].first, later[j].second, 1 << 30, count)) yes = true;
    total += count;
  }
  printf("n=%d k=%d B=%d: %s (size %zu), %lld nodes\n", n, k, B, yes ? "exists" : "none", yes ? found.count() : 0, total);
}
