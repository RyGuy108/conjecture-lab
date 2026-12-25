// consequences for the 4-theta branch: (1) F_3''<0 on [0,TOP] (M_3 strictly increasing); (2) enclosure of h* = the zero of F_3-E_u near 2.93807, and of M_3(h*)
#include "f3.hpp"
struct Sl {
  D a, b;
  Fam F;
  D hc, hr;
};
static vector<Sl> PS; // the families of p.cpp, recomputed on the P slabs (same function, same arguments)
static vector<I> at(const Alg &al, const Fam &F, D hc, D hr, D h) {
  vector<I> x(12);
  I t = (I(h) - I(hc)) / I(hr), p(1.);
  if (!(mag(t) <= 1)) die("at");
  for (int j = 0; j <= 6; j++) {
    array<int, 4> m = {j, 0, 0, 0};
    int k = al.ix.at(m);
    for (int i = 0; i < 12; i++) x[i] += pmul(F.v.X[i][k], p);
    p = p * t;
  }
  return x;
}
// same branch: at one common field the two validated solutions agree because of the uniqueness radius; then they agree on the whole common interval
static bool same(const Alg &al, const Fam &F, D hc, D hr, D a, D b) {
  int n = 0;
  for (auto &s : PS) {
    D l = mx(a, s.a), u = b < s.b ? b : s.b;
    if (!(u > l)) continue;
    D h = .5 * (l + u);
    auto x = at(al, F, hc, hr, h), y = at(al, s.F, s.hc, s.hr, h);
    for (int i = 0; i < 12; i++)
      if (!(mag(x[i] - y[i]) + s.F.v.r * s.F.v.w[i] <= F.v.rp * F.v.w[i])) return false;
    n++;
  }
  return n > 0;
}
int main() {
  start();
  const int d = 6;
  Alg al(3, d);
  Axis ax = axis();
  D third = 2. / 3, mn = 9e9, mxx = 0;
  bool ok = true;
  const D TOP = 24069. / 8192;
  const int n = 48;
  {
    D a, b;
    char m[9], v[20];
    int k;
    FILE *f = popen("\"${PYTHON:-python3}\" slabs.py P", "r"); // run.py sets PYTHON and starts this program in its folder
    while (fscanf(f, "%d %lf %lf %8s %19s", &k, &a, &b, m, v) == 5) {
      Sl s;
      s.a = a;
      s.b = b;
      s.hc = m[0] == 'z' ? 0 : (a + b) / 2;
      s.hr = m[0] == 'z' ? b : (b - a) / 2;
      s.F = family(al, ax, s.hc, s.hr, d);
      if (!s.F.ok) die("P family");
      PS.push_back(s);
    }
    pclose(f);
    if (PS.size() != 47) die("slabs");
  }
  for (int k = 0; k < n; k++) {
    D a = TOP * 0 + k / 16., b = (k + 1) / 16.;
    if (k == 47) b = 2.94140625;
    D hc = (a + b) / 2, hr = (b - a) / 2;
    Fam F = family(al, ax, hc, 1.5 * hr, d);
    if (!F.ok || !same(al, F, hc, 1.5 * hr, a, b)) {
      ok = false;
      break;
    } // valid on 1.5 times the slab
    vector<I> c(3 * d + 1);
    for (size_t i = 0; i < F.E.size(); i++) {
      auto m = al.M[i];
      if (m[1] || m[2]) {
        if (mag(F.E[i]) != 0) die("mono");
        continue;
      }
      c[m[0]] = F.E[i];
    }
    D fac = 0;
    for (int j = 2; j < 100; j++) {
      D f = (D)j * (j - 1);
      for (int i = 0; i < j - 2; i++) f *= third;
      fac = mx(fac, f);
    } // |t0|<=2/3
    I s = pmul(2, c[2]);
    D rest = fac * F.err;
    for (int j = 3; j <= 3 * d; j++) {
      D f = (D)j * (j - 1);
      for (int i = 0; i < j - 2; i++) f *= third;
      rest += f * mag(c[j]);
    }
    I M1 = -(s + I(rest, rest, 0)) / sqr(I(1.5 * hr));
    mn = min(mn, lo(M1));
    mxx = mx(mxx, hi(M1));
    if (!(lo(M1) > 0)) ok = false;
  }
  printf("M_3'(h) on [0,TOP]: %s, between %.6f and %.6f\n", ok ? "POSITIVE" : "FAILED", mn, mxx);
  {
    auto x = at(al, PS[0].F, PS[0].hc, PS[0].hr, 0);
    I l = isqrt(I(1.) + sqr(ax.u3));
    bool g = true;
    for (int v = 0; v < 12; v++) {
      int i = ax.lay[v];
      I c = ax.m[v] / l, q = isqrt(I(1.) - sqr(c));
      for (int a = 0; a < 3; a++)
        g &= mag(x[4 * a + i] - (a == 0 ? c : a == 1 ? q : R5)) <= PS[0].F.v.rp * PS[0].F.v.w[4 * a + i];
    }
    printf("branch starts at cos t_i=N_v.e3, h=0: %s\n", g ? "yes" : "FAILED");
    ok &= g;
  }
  D hc = 2.9380690, hr = 0x1p-12;
  Fam F = family(al, ax, hc, hr, d);
  if (!F.ok || !same(al, F, hc, hr, 2.93806, 2.93808)) {
    puts("family at h*");
    return 1;
  }
  auto ev = [&](D h, I &E, I &M) {
    I t = (I(h) - I(hc)) / I(hr);
    E = I();
    M = I();
    I p(1.);
    for (int j = 0; j <= 3 * d; j++) {
      array<int, 4> m = {j, 0, 0, 0};
      E += p * F.E[al.ix.at(m)];
      if (j <= d)
        for (int i = 0; i < 4; i++) M += pmul(3, pmul(F.v.X[i][al.ix.at(m)], p));
      p = p * t;
    }
    E += I(F.err, F.err, 0);
    D r = 12 * F.v.r;
    M += I(r, r, 0);
  };
  auto Eu = [&](D h) { return -(pmul(5, R5) + pmul(2, I(h)) + pmul(5, sqr(I(h) - I(1.))) / (I(4.) + R5)); };
  D a = 2.93806, b = 2.93808;
  I E, M, E2, M2;
  ev(a, E, M);
  ev(b, E2, M2);
  if (!(hi(E - Eu(a)) < 0 && lo(E2 - Eu(b)) > 0)) {
    puts("bracket");
    return 1;
  }
  for (int i = 0; i < 60; i++) {
    D c = .5 * (a + b);
    if (!(c > a && c < b)) break;
    ev(c, E, M);
    I q = E - Eu(c);
    if (hi(q) < 0) a = c;
    else if (lo(q) > 0) b = c;
    else break;
  }
  ev(a, E, M);
  ev(b, E2, M2);
  printf("h* in [%.17g,%.17g]\nM_3(h*) in [%.15g,%.15g]\n", a, b, lo(M), hi(M2));
  I mu1 = I(2.) + pmul(10, I(a) - I(1.)) / (I(4.) + R5), mu2 = I(2.) + pmul(10, I(b) - I(1.)) / (I(4.) + R5);
  noexceptions();
  printf("mu(h*) in [%.15g,%.15g]; jump in [%.15g,%.15g]\n", lo(mu1), hi(mu2), lo(mu1 - M2), hi(mu2 - M));
  return !ok;
}
