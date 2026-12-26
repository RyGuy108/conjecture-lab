// Existence search for Theorems 3 and 4 of PROOF.md: starting from the cubes of prime side, build every box up to N that
// follows by gluing two boxes or by a pinwheel of five boxes (tried while all sides are at most LIM), and print the
// bounds found and the pinwheels that they need. verify.py checks the output with its own code.
//   g++ -O2 -std=c++20 -o closure closure.cpp && ./closure N LIM LARGEST_CUBE WITH_FACES
// First line: "all <n>" (every box with all sides >= n), then "face <h> <N_h>" lines, then "pin h Y Z a b c d" lines.
#include <algorithm>
#include <array>
#include <bitset>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <set>
#include <vector>
using namespace std;
typedef array<int, 3> Box;
typedef array<int, 7> Pin;
const int MAX = 256;
int N, largest;
vector<bitset<MAX>> rows;  // rows[x * (N + 1) + y][z]
map<Box, Pin> pins;
set<Box> needed;

bool has(int x, int y, int z) { return rows[x * (N + 1) + y][z]; }
void add(Box t) {
  do rows[t[0] * (N + 1) + t[1]][t[2]] = 1;
  while (next_permutation(t.begin(), t.end()));
}
bool prime(int n) {
  for (int k = 2; k * k <= n; k++) if (n % k == 0) return false;
  return n > 1;
}
int cut(const Box& t, int& axis) {  // a cut into two boxes that are there
  auto [x, y, z] = t;
  for (int k = 1; k <= z / 2; k++) if (has(x, y, k) && has(x, y, z - k)) return axis = 2, k;
  for (int k = 1; k <= y / 2; k++) if (has(x, k, z) && has(x, y - k, z)) return axis = 1, k;
  for (int k = 1; k <= x / 2; k++) if (has(k, y, z) && has(x - k, y, z)) return axis = 0, k;
  return 0;
}
bool pinwheel(int h, int Y, int Z, Pin& p) {
  for (int a = 2; a < Y - 1; a++) {
    const auto& row = rows[h * (N + 1) + a];
    if (row.none()) continue;
    for (int c = 2; c < Z - 1; c++) {
      if (!has(h, Y - a, c)) continue;
      for (int b = c + 2; b < Z - 1; b++) {
        if (!row[b]) continue;
        for (int d = a + 2; d < Y - 1; d++)
          if (has(h, d, Z - b) && has(h, Y - d, Z - c) && has(h, d - a, b - c)) return p = {h, Y, Z, a, b, c, d}, true;
      }
    }
  }
  return false;
}
void need(Box t) {
  sort(t.begin(), t.end());
  if (!needed.insert(t).second) return;
  if (auto it = pins.find(t); it != pins.end()) {
    auto [h, Y, Z, a, b, c, d] = it->second;
    need({h, a, b}), need({h, Y - a, c}), need({h, Y - d, Z - c}), need({h, d, Z - b}), need({h, d - a, b - c});
    return;
  }
  int axis = 0, k = cut(t, axis);
  if (!k) return;  // a cube
  Box s = t;
  s[axis] = k, t[axis] -= k;
  need(s), need(t);
}
int main(int argc, char** argv) {
  if (argc != 5) return 2;
  N = atoi(argv[1]);
  int lim = atoi(argv[2]);
  largest = atoi(argv[3]);
  bool faces = atoi(argv[4]);
  if (N >= MAX) return 2;
  rows.resize((N + 1) * (N + 1));
  for (int x = 2; x <= N; x++)
    for (int y = x; y <= N; y++)
      for (int z = y; z <= N; z++) {
        int axis;
        Pin p;
        bool ok = (x == z && x <= largest && prime(x)) || cut({x, y, z}, axis);
        if (!ok && z <= lim && (pinwheel(x, y, z, p) || pinwheel(y, x, z, p) || pinwheel(z, x, y, p))) ok = true, pins[{x, y, z}] = p;
        if (ok) add({x, y, z});
      }
  int all = 0;
  for (int n = 3; 2 * n - 1 <= N && !all; n++) {
    bool ok = true;
    for (int x = n; x < 2 * n && ok; x++) for (int y = x; y < 2 * n && ok; y++) for (int z = y; z < 2 * n && ok; z++) ok = has(x, y, z);
    if (ok) all = n;
  }
  printf("all %d\n", all);
  for (int x = all; x < 2 * all; x++) for (int y = x; y < 2 * all; y++) for (int z = y; z < 2 * all; z++) need({x, y, z});
  for (int h = 7; h < all && faces; h++) {
    if (h == 8) continue;
    int from = 0;
    for (int n = 2; 2 * n - 1 <= N && !from; n++) {
      bool ok = true;
      for (int y = n; y < 2 * n && ok; y++) for (int z = y; z < 2 * n && ok; z++) ok = has(h, y, z);
      if (ok) from = n;
    }
    printf("face %d %d\n", h, from);
    for (int y = from; y < 2 * from; y++) for (int z = y; z < 2 * from; z++) need({h, y, z});
  }
  for (auto& [t, p] : pins)
    if (needed.count(t)) printf("pin %d %d %d %d %d %d %d\n", p[0], p[1], p[2], p[3], p[4], p[5], p[6]);
}
