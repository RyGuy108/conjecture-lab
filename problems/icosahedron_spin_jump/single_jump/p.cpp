// (P): F(h,e) > F_3(h) for e in the triangle, e not the 3-fold axis.   usage: p h0 h1 mode VA out [uref wref]
// mode z: h0=0, both sides divided by h^6 (Lemma L9). V=[U-VA,U]x[0,VA] is the convex corner patch (Hessian test). uref wref: negative control.
#include "f3.hpp"
static const int d = 6;
static P der(const Alg &al, const P &p, int j) {
  P r;
  for (size_t k = 0; k < p.size(); k++) {
    auto m = al.M[k];
    if (!m[j]) continue;
    D c = m[j];
    m[j]--;
    size_t i = al.ix.at(m);
    if (r.size() <= i) r.resize(i + 1);
    r[i] += pmul(c, p[k]);
  }
  if (r.empty()) r.resize(1);
  return r;
}
struct Ev {
  const Alg &al;
  const P &p;
  int deg;
  D T[3];
  D L[3];
  Ev(const Alg &a, const P &q, const D *t) : al(a), p(q) {
    deg = 0;
    for (int i = 0; i < 3; i++) T[i] = t[i];
    for (size_t k = 0; k < p.size(); k++) {
      auto m = al.M[k];
      deg = max(deg, m[0] + m[1] + m[2]);
    }
    for (int j = 0; j < 3; j++) {
      L[j] = 0;
      P q = der(al, p, j);
      for (size_t k = 0; k < q.size(); k++) {
        D c = mag(q[k]);
        auto m = al.M[k];
        for (int a = 0; a < 3; a++)
          for (int e = 0; e < m[a]; e++) c *= T[a];
        L[j] += c;
      }
    }
  }
  vector<vector<I>> c1;
  void set0(D t) {
    c1.assign(deg + 1, vector<I>(deg + 1));
    vector<I> pw(deg + 1);
    pw[0] = I(1.);
    for (int i = 1; i <= deg; i++) pw[i] = pmul(t, pw[i - 1]);
    for (size_t k = 0; k < p.size(); k++) {
      auto &m = al.M[k];
      c1[m[1]][m[2]] += pw[m[0]] * p[k];
    }
  }
  vector<I> c2;
  void set1(D t) {
    c2.assign(deg + 1, I());
    for (int e = 0; e <= deg; e++) {
      I s;
      for (int i = deg - e; i >= 0; i--) s = pmul(t, s) + c1[i][e];
      c2[e] = s;
    }
  }
  I at(D t) {
    I s;
    for (int i = deg; i >= 0; i--) s = pmul(t, s) + c2[i];
    return s;
  }
};
int main(int ac, char **av) {
  start();
  if (ac < 6) return 1;
  D h0 = atof(av[1]), h1 = atof(av[2]), VA = atof(av[4]);
  bool zero = av[3][0] == 'z';
  const D U = 49. / 128, W = 5. / 8;
  Alg al(3, d);
  Axis ax = axis();
  if (!(U > hi(ax.u3)) || !(U - VA < lo(ax.u3))) die("U");
  {
    I c = pmul(.5, I(h0) + I(h1)), r = pmul(.5, I(h1) - I(h0));
    if (lo(c) != hi(c) || lo(r) != hi(r)) die("slab ends not exact");
  }
  D hc = zero ? 0 : (h0 + h1) / 2, hr = zero ? h1 : (h1 - h0) / 2;
  if (zero && h0 != 0) die("mode z");
  clock_t c0 = clock();
  string tmp = string(av[5]) + ".part";
  FILE *f = fopen(tmp.c_str(), "w");
  D T0lo = zero ? 0 : -1, third = 2. / 3;
  D T[3] = {1, third, third}; // third>=2/3 (rounded up)
  // error factors: for |g|_l1<=err, second t1,t2-derivatives of g on |t1|,|t2|<=2/3 are at most fac*err
  D fac = 0, f1 = 0;
  for (int n = 1; n < 200; n++) {
    D a = n, b = (D)n * (n - 1);
    for (int i = 0; i < n - 1; i++) a *= third;
    for (int i = 0; i < n - 2; i++) b *= third;
    f1 = mx(f1, a);
    fac = mx(fac, b);
  }
  fac = mx(fac, f1 * f1); // terms decrease for n>=6
  Fam F = family(al, ax, hc, hr, d);
  if (!F.ok) {
    puts("family failed");
    return 2;
  }
  { // the family solves the class problem at e3: A+L_3>0 on m^perp off span(x,y); alpha; the conditions on cos t_i, sin t_i for the case of equality
    Patch b = {hc, hr, 0, 0, 0, 0};
    vector<P> xs(36);
    for (int i = 0; i < 36; i++) xs[i] = F.xs[i < 24 ? i : i + 12];
    if (!psd(al, xs, b, ax.m, d, F.v.r)) {
      puts("family psd failed");
      return 2;
    }
    P a(al.cnt[d]);
    D e = 0;
    for (int v = 0; v < 12; v++)
      for (int k = 0; k < al.cnt[d]; k++) a[k] += ax.m[v] * F.xs[24 + v][k];
    for (int v = 0; v < 12; v++) e += mag(ax.m[v]) * F.v.r;
    for (size_t k = 1; k < a.size(); k++)
      if ((int)k != al.one[0]) e += mag(a[k]);
    I c = a[0], g = a[al.one[0]];
    e += hi(c) - lo(c) + hi(g) - lo(g);
    fprintf(f, "F %.17g %.17g %.17g %.17g %.17g %.17g %.17g\n", hc, hr, lo(ax.u3), hi(ax.u3), mid(c), mid(g), e);
    auto &X = F.v.X;
    D r = 2 * F.v.r;
    vector<D> df(X[3].size());
    D e1 = 0;
    for (size_t k = 0; k < df.size(); k++) {
      I q = I(X[3][k]) - I(X[2][k]);
      df[k] = mid(q);
      e1 += hi(q) - lo(q);
    }
    if (!(polylo(X[2], r) > 0 && polylo(df, r + e1) > 0 && polylo(X[6], r) > 0 && polylo(X[7], r) > 0)) {
      puts("family shape failed");
      return 2;
    }
  }
  if (ac > 7) {
    Patch b = {hc, hr, atof(av[6]), 0, atof(av[7]), 0};
    vector<D> X0;
    if (!center2(b.hc, b.uc, b.wc, X0)) return 3;
    auto xh = hatx(X0), yh = haty(X0);
    Sys S = system(2, b, xh, yh, 0);
    Val v = validate(al, S, X0, d);
    if (!v.ok) return 3;
    F.E = energy(al, S, v, d, F.err);
    printf("NEGATIVE CONTROL: reference axis %s %s; ", av[6], av[7]);
  }
  struct B {
    D u, ur, w, wr;
    bool H;
  };
  vector<B> st;
  for (int i = 0; i < 4; i++)
    for (int j = 0; j < 4; j++)
      st.push_back({U - VA + VA * (2 * i + 1) / 8, VA / 8, VA * (2 * j + 1) / 8, VA / 8, true});
  for (int i = 0; i < 8; i++)
    for (int j = 0; j < 8; j++) st.push_back({(2 * i + 1) * U / 16, U / 16, (2 * j + 1) * W / 16, W / 16, false});
  long cnt[8] = {0}, n = 0, ne3 = 0, skip = 0, inV = 0;
  bool ok = true;
  D worst = 9e9, wh = 9e9;
  auto patch = [&](const B &q, string &line) -> int {
    Patch b = {hc, hr, q.u, 1.5 * q.ur, q.w, 1.5 * q.wr};
    vector<D> X0;
    if (!center2(b.hc, b.uc, b.wc, X0)) return 1;
    vector<I> xh = hatx(X0), yh = haty(X0);
    if (q.H) {
      D a = 0, s = 0;
      for (int v = 0; v < 12; v++) {
        D sg = F.v.X[4 + ax.lay[v]][0];
        xh[v] = pmul(sg, ax.C[v]);
        yh[v] = pmul(sg, ax.S[v]);
        D X = mid(xh[v]), Y = mid(yh[v]);
        a += X0[v] * X + X0[12 + v] * Y;
        s += X0[v] * Y - X0[12 + v] * X;
      }
      D l = sqrt(a * a + s * s), c = a / l;
      s /= l;
      for (int v = 0; v <= 12; v++) {
        D &x = v < 12 ? X0[v] : X0[48], &y = v < 12 ? X0[12 + v] : X0[49];
        D p = c * x - s * y, r = s * x + c * y;
        x = p;
        y = r;
      }
    }
    X0[50] = 0;
    X0.resize(51);
    Sys S = system(2, b, xh, yh, 0);
    Val v = validate(al, S, X0, d);
    if (!v.ok) return 1;
    if (!gauge(v, xh, yh)) return 2;
    if (!psdV(al, v, b, d)) return 3;
    {
      bool g = false;
      for (int i = 0; i < 8 && !g; i++)
        for (int c = 0; c < 2; c++) {
          vector<D> y = v.X[12 * c + i];
          if (y[0] < 0)
            for (D &t : y) t = -t;
          if (polylo(y, v.r * v.w[12 * c + i]) > 0) {
            g = true;
            break;
          }
        }
      if (!g) return 4;
    }
    D ea;
    P a = alphapoly(al, v, b, d, ea);
    char buf[600];
    I c = a[0], g[3];
    ea += hi(c) - lo(c);
    for (int i = 0; i < 3; i++) {
      g[i] = a[al.one[i]];
      ea += hi(g[i]) - lo(g[i]);
    }
    for (size_t k = al.cnt[1]; k < a.size(); k++) ea += mag(a[k]);
    snprintf(buf, 600, "P %.17g %.17g %.17g %.17g %.17g %.17g %d %.17g %.17g %.17g %.17g %.17g\n", b.hc, b.hr, b.uc,
             b.ur, b.wc, b.wr, (int)q.H, mid(c), mid(g[0]), mid(g[1]), mid(g[2]), ea);
    line = buf;
    D err;
    P E = energy(al, S, v, d, err);
    err += F.err;
    for (size_t k = 0; k < E.size(); k++) E[k] += -F.E[k];
    if (zero) {
      P Q(al.cnt[3 * d - 6]);
      D low = 0;
      for (size_t k = 0; k < E.size(); k++) {
        auto m = al.M[k];
        if (m[0] < 6) {
          low = mx(low, mag(E[k]));
          continue;
        }
        m[0] -= 6;
        Q[al.ix.at(m)] += E[k];
      }
      if (!(low < 1e-9)) return 5;
      E = Q;
    }
    if (q.H) {
      P d1 = der(al, E, 1), a11 = der(al, d1, 1), a12 = der(al, d1, 2), a22 = der(al, der(al, E, 2), 2);
      Ev A(al, a11, T), Bb(al, a12, T), C(al, a22, T);
      D E2 = fac * err;
      bool good = false;
      for (int nn : {6, 12, 20}) {
        D rho[3] = {(1 + (T0lo < 0 ? 1. : 0.)) / 2 / nn + 1e-12, third / nn + 1e-12, third / nn + 1e-12};
        auto rad = [&](Ev &e) {
          D s = E2;
          for (int j = 0; j < 3; j++) s += e.L[j] * rho[j];
          return s;
        };
        D ra = rad(A), rb = rad(Bb), rc = rad(C);
        good = true;
        D m = 9e9;
        for (int i = 0; i < nn && good; i++) {
          D t0 = T0lo + (1 - T0lo) * (2 * i + 1) / 2 / nn;
          A.set0(t0);
          Bb.set0(t0);
          C.set0(t0);
          for (int j = 0; j < nn && good; j++) {
            D t1 = third * (2 * j + 1 - nn) / nn;
            A.set1(t1);
            Bb.set1(t1);
            C.set1(t1);
            for (int k = 0; k < nn; k++) {
              D t2 = third * (2 * k + 1 - nn) / nn;
              I x = A.at(t2) + I(-ra), z = C.at(t2) + I(-rc), y = Bb.at(t2);
              D by = mag(y) + rb;
              I de = I(lo(x)) * I(lo(z)) - I(by) * I(by);
              if (!(lo(x) > 0 && lo(z) > 0 && lo(de) > 0)) {
                good = false;
                break;
              }
              m = min(m, min(lo(x), lo(z)));
            }
          }
        }
        if (good) {
          wh = min(wh, m);
          break;
        }
      }
      if (!good) return 6;
      if (q.u - q.ur <= lo(ax.u3) && q.u + q.ur >= hi(ax.u3) &&
          q.w - q.wr <=
              0) { // the axis e3 lies in this patch: its critical point there is the 4-theta state (uniqueness radius rp), so n1=n2=0 and the gradient of F vanishes
        I t1 = (ax.u3 - I(b.uc)) / I(b.ur), t2 = -(I(b.wc) / I(b.wr));
        if (!(mag(t1) <= 1 && mag(t2) <= 1)) return 7;
        vector<I> pa(d + 1), pb(d + 1);
        pa[0] = pb[0] = I(1.);
        for (int i = 1; i <= d; i++) {
          pa[i] = pa[i - 1] * t1;
          pb[i] = pb[i - 1] * t2;
        }
        for (int i = 0; i < 51; i++) {
          vector<I> s(d + 1);
          for (int k = 0; k < al.cnt[d]; k++) {
            auto &m = al.M[k];
            s[m[0]] += pmul(v.X[i][k], pa[m[1]] * pb[m[2]]);
          }
          if (i < 48)
            for (int k = 0; k < al.cnt[d]; k++) {
              auto &m = al.M[k];
              if (m[1] || m[2]) {
                if (mag(F.xs[i][k]) != 0) return 7;
              } else s[m[0]] += -F.xs[i][k];
            }
          D q2 = i < 48 ? F.v.r : 0;
          for (I x : s) q2 += mag(x);
          if (!(q2 <= v.rp * v.w[i])) return 7;
        }
        ne3++;
      }
      return 0;
    }
    Ev G(al, E, T);
    bool good = false;
    for (int nn : {8, 16}) {
      D rho[3] = {(1 - T0lo) / 2 / nn + 1e-12, third / nn + 1e-12, third / nn + 1e-12}, s = err;
      for (int j = 0; j < 3; j++) s += G.L[j] * rho[j];
      good = true;
      D m = 9e9;
      for (int i = 0; i < nn && good; i++) {
        G.set0(T0lo + (1 - T0lo) * (2 * i + 1) / 2 / nn);
        for (int j = 0; j < nn && good; j++) {
          G.set1(third * (2 * j + 1 - nn) / nn);
          for (int k = 0; k < nn; k++) {
            D x = lo(G.at(third * (2 * k + 1 - nn) / nn) + I(-s));
            m = min(m, x);
            if (!(x > 0)) {
              good = false;
              break;
            }
          }
        }
      }
      if (good) {
        worst = min(worst, m);
        break;
      }
    }
    return good ? 0 : 6;
  };
  while (!st.empty()) {
    B q = st.back();
    st.pop_back();
    if (outside(q.u - q.ur, q.w - q.wr)) {
      skip++;
      continue;
    }
    if (!q.H && q.u - q.ur >= U - VA && q.w + q.wr <= VA) {
      inV++;
      continue;
    }
    string line;
    int r = patch(q, line);
    n++;
    cnt[r]++;
    if (r == 0) {
      fputs(line.c_str(), f);
      continue;
    }
    if (r == 5 || r == 7 || q.ur < .0015) {
      ok = false;
      printf("BAD u %g w %g code %d ", q.u, q.w, r);
      break;
    }
    if (q.ur > q.wr * .8) {
      st.push_back({q.u - q.ur / 2, q.ur / 2, q.w, q.wr, q.H});
      st.push_back({q.u + q.ur / 2, q.ur / 2, q.w, q.wr, q.H});
    } else {
      st.push_back({q.u, q.ur, q.w - q.wr / 2, q.wr / 2, q.H});
      st.push_back({q.u, q.ur, q.w + q.wr / 2, q.wr / 2, q.H});
    }
  }
  if (ok && ne3 < 1) {
    ok = false;
    printf("no patch at e3 ");
  }
  noexceptions();
  printf("P [%.17g,%.17g] %s VA %g: %s patches ok %ld tried %ld skipped %ld inV %ld e3 %ld codes", h0, h1, av[3], VA,
         ok ? "OK" : "FAILED", cnt[0], n, skip, inV, ne3);
  for (int i = 0; i < 8; i++) printf(" %ld", cnt[i]);
  printf(" min %.3g hess %.3g famerr %.2g time %.1f\n", worst, wh, F.err, (double)(clock() - c0) / CLOCKS_PER_SEC);
  fprintf(f, "%s %ld\n", ok ? "END" : "FAILED", cnt[0]);
  fclose(f);
  if (ok) rename(tmp.c_str(), av[5]);
  return !ok;
}
