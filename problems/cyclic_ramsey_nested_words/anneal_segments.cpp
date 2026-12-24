// Search program: simulated annealing over structured circular words (evidence only; verify.py re-checks
// every word that is recorded).
//
//   g++ -O3 -march=native -o anneal_segments anneal_segments.cpp
//   ./anneal_segments r S Bmin Bmax seconds seed steps Thigh Tlow noise target [segments]
//
// A block has S segments. Segment i has A points and majority letter i mod r. With e > 0 it repeats
// (f majority letters, then e of each other letter, in ascending order for o = 0, descending for o = 1).
// The block has between Bmin and Bmax points; the word is the block followed by its copies with all
// letters shifted by S, 2S, ... mod r. Points with equal letters are joined by red edges.
// noise = 0 keeps e = 0 in every segment. `segments` is a start "A/e/f/o,A/e/f/o,...".
//
// M is the largest red cyclic nested matching, computed for the start points of one block (enough,
// since the word repeats up to a change of letters). The program minimises a smoothed form of
// (M+1)(r+1)/n and prints HIT as soon as n - (M+1)(r+1) >= target. Runs are limited by processor
// time, so the same seed need not stop at the same place on another machine.
#include <bits/stdc++.h>
using namespace std;
typedef unsigned short u16;
struct Segment { int A, e, f, o; };
typedef vector<Segment> Block;

static int r, S, shift_, copies, Bmin, Bmax, B, n, noise;
alignas(64) static u16 W[90000], P[2][9000];
static mt19937_64 rng;
static double uniform() { return (rng() >> 11) * 0x1p-53; }

static void write_block(const Block &q) {
  int p = 0;
  for (int i = 0; i < S; i++) {
    int letter = i % r, period = q[i].f + (r - 1) * q[i].e;
    for (int j = 0; j < q[i].A; j++) {
      int x = letter;
      if (q[i].e) {
        int z = j % period;
        if (z >= q[i].f) {
          int t = 1 + (z - q[i].f) / q[i].e;
          x = (letter + (q[i].o ? r - t : t)) % r;
        }
      }
      W[p++] = x;
    }
  }
  B = p;
}

// sets n and M; returns the smoothed ratio, or 1e9 for a block of the wrong size
static double evaluate(const Block &q, int &M) {
  int total = 0;
  for (auto &s : q) total += s.A;
  if (total < Bmin || total > Bmax || (total + 1) > 9000 || (copies + 2) * total > 90000) return 1e9;
  write_block(q);
  n = B * copies;
  for (int k = 1; k <= copies + 1; k++) {
    int s = (k * shift_) % r;
    for (int i = 0; i < B; i++) { int x = W[i] + s; W[k * B + i] = x >= r ? x - r : x; }
  }
  memset(P, 0, sizeof(P));
  u16 *before = P[0], *last = P[1];  // most nested red chords on arcs of m - 2 and m - 1 points
  for (int m = 2; m <= n; m++) {
    last[B] = last[0]; before[B] = before[0];
    const u16 *end = W + m - 1;
#pragma GCC ivdep
    for (int a = 0; a < B; a++) {
      u16 u = last[a] > last[a + 1] ? last[a] : last[a + 1], v = before[a + 1] + (W[a] == end[a]);
      before[a] = u > v ? u : v;
    }
    swap(before, last);
  }
  M = 0;
  for (int a = 0; a < B; a++) M = max(M, (int)last[a]);
  double b = min(0.8, 40.0 * (r + 1) / n), sum = 0;
  for (int a = 0; a < B; a++) sum += exp(-b * (M - last[a]));
  return (M + 1 + 0.4 * log(sum / B) / b) * (r + 1) / n;
}

static int step(int x) { int m = 1 + x / 6, t = 1 + rng() % (1 + rng() % m); return rng() % 2 ? t : -t; }

static void move(Block &q) {
  int i = rng() % S, k = rng() % 12;
  if (k < 4) q[i].A = max(0, q[i].A + step(q[i].A));
  else if (k < 7) {
    int j = rng() % 2 ? rng() % S : (i + 1) % S, t = min(q[i].A, abs(step(q[i].A)));
    q[i].A -= t; q[j].A += t;
  } else if (k == 7) swap(q[i], q[rng() % S]);
  else if (k == 8) { int j = rng() % S; Segment t = q[i]; q.erase(q.begin() + i); q.insert(q.begin() + j, t); }
  else if (!noise) q[i].A = q[rng() % S].A;
  else if (k == 9) {
    if (q[i].e == 0) { q[i].e = 1 + rng() % 2; q[i].f = 1 + rng() % (2 * r * q[i].e); q[i].o = rng() % 2; }
    else if (rng() % 3 == 0) q[i].e = 0;
    else q[i].e = max(0, q[i].e + (int)(rng() % 3) - 1);
  } else if (k == 10) { q[i].f = max(1, q[i].f + (int)(rng() % 5) - 2); if (rng() % 4 == 0) q[i].o ^= 1; }
  else { int j = rng() % S, A = q[i].A; q[i] = q[j]; if (rng() % 3) q[i].A = A; }
}

static Block random_block() {
  vector<double> x(S);
  double total = 0, power = 1 + 4 * uniform();
  for (auto &y : x) total += y = pow(uniform(), power) + .02;
  if (rng() % 2) sort(x.begin(), x.end());
  double size = Bmin + (Bmax - Bmin) * (.3 + .6 * uniform());
  Block q;
  for (auto y : x) {
    Segment s{(int)(y / total * size), 0, 0, 0};
    if (noise && rng() % 2) { s.e = 1; s.f = 1 + rng() % (2 * r); s.o = rng() % 2; }
    q.push_back(s);
  }
  return q;
}

static void show(const char *tag, const Block &q, int M, int n, long count) {
  printf("%s r=%d l=%d S=%d n=%d M=%d k=%d excess=%d evals=%ld ", tag, r, r + 1, S, n, M, M + 1, n - (M + 1) * (r + 1), count);
  for (int i = 0; i < S; i++) printf("%s%d/%d/%d/%d", i ? "," : "", q[i].A, q[i].e, q[i].f, q[i].o);
  puts(""); fflush(stdout);
}

int main(int c, char **v) {
  if (c < 12) { fprintf(stderr, "usage: r S Bmin Bmax seconds seed steps Thigh Tlow noise target [segments]\n"); return 2; }
  r = atoi(v[1]); S = atoi(v[2]); Bmin = atoi(v[3]); Bmax = atoi(v[4]);
  double seconds = atof(v[5]); rng.seed(atoi(v[6])); long steps = atol(v[7]);
  double high = atof(v[8]), low = atof(v[9]); noise = atoi(v[10]); int target = atoi(v[11]);
  shift_ = S % r; copies = shift_ ? r / __gcd(r, shift_) : 1;
  Block start;
  if (c > 12) {
    stringstream text(v[12]); string part;
    while (getline(text, part, ',')) {
      Segment s{0, 0, 0, 0};
      sscanf(part.c_str(), "%d/%d/%d/%d", &s.A, &s.e, &s.f, &s.o);
      start.push_back(s);
    }
    if ((int)start.size() != S) { fprintf(stderr, "need %d segments\n", S); return 2; }
  }
  clock_t t0 = clock();
  auto elapsed = [&] { return (clock() - t0) / (double)CLOCKS_PER_SEC; };
  double best = 1e9; Block best_block; int best_M = 0, best_n = 1, round = 0; long count = 0;
  while (elapsed() < seconds) {
    Block q = start; double hot = high; round++;
    if (best < 1e8 && round > (start.empty() ? 6 : 1) && rng() % 4) {  // restart near the best, maybe rescaled
      q = best_block; hot = high * (.1 + .5 * uniform());
      if (rng() % 4 == 0) {
        double f = .8 + .6 * uniform(); if (rng() % 6 == 0) f = 2;
        int total = 0; for (auto &x : q) total += max(x.A, (int)(x.A * f + .5));
        if (total <= Bmax) for (auto &x : q) { x.A = (int)(x.A * f + .5); if (f == 2) { x.e *= 2; x.f *= 2; } }
      }
    }
    if (q.empty()) q = random_block();
    int M; double E = evaluate(q, M);
    if (E > 1e8) { if (!start.empty() && round == 1) { fprintf(stderr, "start has a wrong size\n"); return 2; } continue; }
    double round_best = 1e9; Block round_block = q; int round_M = 0, round_n = 1;
    for (long s = 0; s < steps; s++) {
      double T = hot * pow(low / hot, (double)s / steps);
      Block z = q; move(z); if (rng() % 4 == 0) move(z);
      double E2 = evaluate(z, M); count++;
      if (E2 > 1e8) continue;
      if (E2 <= E || uniform() < exp((E - E2) / T)) { q = z; E = E2; }
      if (n - (M + 1) * (r + 1) >= target) { show("HIT", z, M, n, count); return 0; }
      double ratio = (M + 1.0) * (r + 1) / n;
      if (ratio < round_best) { round_best = ratio; round_block = z; round_M = M; round_n = n; }
      if ((s & 63) == 0 && elapsed() > seconds) break;
    }
    if (round_best < best) {
      best = round_best; best_block = round_block; best_M = round_M; best_n = round_n;
      show("..", best_block, best_M, best_n, count);
    }
  }
  if (best < 1e8) show("end", best_block, best_M, best_n, count);
  return 0;
}
