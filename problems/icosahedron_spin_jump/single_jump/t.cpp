// (T): columns (h,u,w)-box x alpha-interval on which the class minimum Phi is the energy of a validated critical point and Phi_alphaalpha>0.
// usage: t h0 h1 dlo dhi out        (all numbers must be exact doubles; the triangle is covered from the root box [0,49/128]x[0,5/8])
#include "ico.hpp"
static const int d = 3;
static long npatch = 0;
struct Rec {
  D A, q;
};
static int column(const Alg &a3, const Alg &a4, const Patch &b, D dlo, D dhi, D rd, D &a0, D *g, vector<Rec> &R) {
  vector<D> X0;
  if (!center2(b.hc, b.uc, b.wc, X0)) return 1;
  auto xh = hatx(X0), yh = haty(X0);
  Sys S2 = system(2, b, xh, yh, 0);
  Val v = validate(a3, S2, X0, d);
  if (!v.ok) return 2; // only to choose the shape of the column
  D e;
  P al = alphapoly(a3, v, b, d, e);
  a0 = mid(al[0]);
  for (int i = 0; i < 3; i++) g[i] = mid(al[a3.one[i]]);
  vector<D> Xc(52);
  for (int i = 0; i < 50; i++) Xc[i] = X0[i];
  Xc[50] = 0;
  Xc[51] = 0;
  int k = ceil((dhi - dlo + 1e-12) / (2 * rd));
  D rr = (dhi - dlo) / k / 2;
  int md = 0;
  for (int i = 0; i < k; i++)
    if (fabs(dlo + rr * (2 * i + 1)) < fabs(dlo + rr * (2 * md + 1))) md = i;
  for (int dir = 0; dir < 2; dir++) {
    vector<D> X = Xc;
    for (int i = dir ? md - 1 : md; dir ? i >= 0 : i < k; dir ? i-- : i++) {
      Alpha A;
      A.A = a0 + (dlo + rr * (2 * i + 1));
      A.q = rr + 0x1p-30;
      for (int j = 0; j < 3; j++) A.g[j] = g[j];
      npatch++;
      vector<D> Y = X;
      if (!newton(3, b.hc, b.uc, b.wc, A.A, Y)) return 3;
      auto xk = hatx(Y), yk = haty(Y);
      Sys S = system(3, b, xk, yk, &A);
      Val w = validate(a4, S, Y, d);
      if (!w.ok) return 3;
      if (!gauge(w, xk, yk)) return 4;
      if (!psdV(a4, w, b, d)) return 5;
      vector<D> J, ww;
      D z;
      if (!nonsing(a4, S, w, d, 50, false, J, ww, z)) return 6;
      if (!nonsing(a4, S, w, d, -1, true, J, ww, z)) return 6;
      D s = 0;
      for (int a = 0; a < 52; a++) s = mx(s, fabs(J[a * 52 + 50]) / ww[a]);
      D zz = -(z - 1.0);
      if (!(J[50 * 52 + 50] + ww[50] * (z / zz) * s < 0)) return 7;
      R.push_back({A.A, A.q});
      X = Y;
    }
  }
  sort(R.begin(), R.end(), [](const Rec &x, const Rec &y) { return x.A < y.A; });
  for (size_t i = 0; i + 1 < R.size(); i++)
    if (!(lo(I(R[i].A) + I(R[i].q)) >= hi(I(R[i + 1].A) - I(R[i + 1].q)))) return 8;
  return 0;
}
int main(int ac, char **av) {
  start();
  if (ac < 6) return 1;
  D h0 = atof(av[1]), h1 = atof(av[2]), dlo = atof(av[3]), dhi = atof(av[4]);
  {
    I c = pmul(.5, I(h0) + I(h1)), r = pmul(.5, I(h1) - I(h0));
    if (lo(c) != hi(c) || lo(r) != hi(r)) die("slab ends not exact");
  }
  Alg a3(3, d), a4(4, d);
  string tmp = string(av[5]) + ".part";
  FILE *f = fopen(tmp.c_str(), "w");
  clock_t t0 = clock();
  struct B {
    D u, ur, w, wr, rd;
  };
  vector<B> st;
  D U = 49. / 128, W = 5. / 8;
  for (int i = 0; i < 4; i++)
    for (int j = 0; j < 8; j++) st.push_back({(2 * i + 1) * U / 8, U / 8, (2 * j + 1) * W / 16, W / 16, .05});
  long cnt[10] = {0}, nc = 0, skip = 0;
  bool ok = true;
  while (!st.empty()) {
    B b = st.back();
    st.pop_back();
    if (outside(b.u - b.ur, b.w - b.wr)) {
      skip++;
      continue;
    }
    D l = dlo, h = dhi;
    if (b.w >= W / 2) {
      l = mx(dlo, -.28);
      h = dhi < .28 ? dhi : .28;
    }
    Patch p = {(h0 + h1) / 2, (h1 - h0) / 2, b.u, b.ur, b.w, b.wr};
    D a0, g[3];
    vector<Rec> R;
    int r = column(a3, a4, p, l, h, b.rd, a0, g, R);
    cnt[r]++;
    if (r == 0) {
      nc++;
      fprintf(f, "C %.17g %.17g %.17g %.17g %.17g %.17g %.17g %.17g %.17g %.17g %.17g %zu\n", p.hc, p.hr, p.uc, p.ur,
              p.wc, p.wr, g[0], g[1], g[2], hi(I(R[0].A) - I(R[0].q)), lo(I(R.back().A) + I(R.back().q)), R.size());
      for (auto &x : R) fprintf(f, "A %.17g %.17g\n", x.A, x.q);
      continue;
    }
    if (b.ur < .005) {
      ok = false;
      printf("BAD u %g w %g code %d\n", b.u, b.w, r);
      break;
    }
    if ((r == 3 || r == 6 || r == 7) && b.rd > .02 && b.ur < .03) {
      st.push_back({b.u, b.ur, b.w, b.wr, b.rd / 2});
      continue;
    }
    if (b.ur >= b.wr) {
      st.push_back({b.u - b.ur / 2, b.ur / 2, b.w, b.wr, b.rd});
      st.push_back({b.u + b.ur / 2, b.ur / 2, b.w, b.wr, b.rd});
    } else {
      st.push_back({b.u, b.ur, b.w - b.wr / 2, b.wr / 2, b.rd});
      st.push_back({b.u, b.ur, b.w + b.wr / 2, b.wr / 2, b.rd});
    }
  }
  noexceptions();
  printf("T [%.17g,%.17g] window %g %g: %s columns %ld patches tried %ld skipped %ld codes", h0, h1, dlo, dhi,
         ok ? "OK" : "FAILED", nc, npatch, skip);
  for (int i = 0; i < 9; i++) printf(" %ld", cnt[i]);
  printf(" time %.1f\n", (double)(clock() - t0) / CLOCKS_PER_SEC);
  fprintf(f, "%s %ld\n", ok ? "END" : "FAILED", nc);
  fclose(f);
  if (ok) rename(tmp.c_str(), av[5]);
  return !ok;
}
