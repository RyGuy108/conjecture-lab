// the class problem on a patch (h,e=(u,w,1)): Lagrangian, starting points, positivity of A+L on m^perp
#pragma once
#include "core.hpp"
struct Patch {
  D hc, hr, uc, ur, wc, wr;
};
struct Alpha {
  D A, g[3], q;
}; // alpha = A + g.t + q t3
inline I m0(const Patch &b, int v) { return N[v][0] * I(b.uc) + N[v][1] * I(b.wc) + N[v][2]; }
inline I m1(const Patch &b, int v) { return N[v][0] * I(b.ur); }
inline I m2(const Patch &b, int v) { return N[v][1] * I(b.wr); }
// variables: x 0..11, y 12..23, z 24..35, lam 36..47, n1 48, n2 49, (n3 50), om last.  parameters t0:h t1:u t2:w (t3:alpha)
// L = sum_edges s.s - h sum z + sum lam/2 (|s|^2-1) + n1 m.x + n2 m.y + n3 (m.z-alpha) + om (x.yh - y.xh)
inline Sys system(int K, const Patch &b, const vector<I> &xh, const vector<I> &yh, const Alpha *al) {
  Sys S;
  S.n = 49 + K;
  S.np = 36;
  int om = 48 + K;
  I one(1.), half(.5);
  for (int j = 0; j < 3; j++)
    for (int u = 0; u < 12; u++)
      for (int v : NB[u])
        if (u < v) S.add(one, -1, 12 * j + u, 12 * j + v);
  for (int v = 0; v < 12; v++) {
    S.add(I(-b.hc), -1, 24 + v);
    S.add(I(-b.hr), 0, 24 + v);
    for (int j = 0; j < 3; j++) S.add(half, -1, 36 + v, 12 * j + v, 12 * j + v);
    S.add(-half, -1, 36 + v);
    for (int j = 0; j < K; j++) {
      S.add(m0(b, v), -1, 48 + j, 12 * j + v);
      S.add(m1(b, v), 1, 48 + j, 12 * j + v);
      S.add(m2(b, v), 2, 48 + j, 12 * j + v);
    }
    S.add(yh[v], -1, om, v);
    S.add(-xh[v], -1, om, 12 + v);
  }
  if (K == 3) {
    S.add(I(-al->A), -1, 50);
    for (int i = 0; i < 3; i++) S.add(I(-al->g[i]), i, 50);
    S.add(I(-al->q), 3, 50);
  }
  S.build();
  return S;
}
// ---- floating-point starting points (nothing here needs to be right: validate() decides)
inline bool newton(int K, D h, D u, D w, D alpha, vector<D> &X, D tol = 1e-12) {
  int n = 49 + K, om = 48 + K;
  X[om] = 0;
  for (int it = 0; it < 40; it++) {
    vector<D> J(n * n, 0.), g(n, 0.);
    D m[12];
    for (int v = 0; v < 12; v++) m[v] = mid(N[v][0]) * u + mid(N[v][1]) * w + mid(N[v][2]);
    auto a = [&](int i, int j, D c) {
      J[i * n + j] += c;
      J[j * n + i] += c;
    };
    for (int j = 0; j < 3; j++)
      for (int v = 0; v < 12; v++) {
        int i = 12 * j + v;
        g[i] += X[36 + v] * X[i];
        J[i * n + i] += X[36 + v];
        for (int t : NB[v]) {
          g[i] += X[12 * j + t];
          J[i * n + 12 * j + t] += 1;
        }
        a(i, 36 + v, X[i]);
        g[36 + v] += .5 * X[i] * X[i];
        if (j < K) {
          g[i] += X[48 + j] * m[v];
          a(i, 48 + j, m[v]);
          g[48 + j] += m[v] * X[i];
        }
        if (j == 2) g[i] -= h;
      }
    for (int v = 0; v < 12; v++) {
      g[36 + v] -= .5;
      g[v] += X[om] * X[12 + v];
      g[12 + v] -= X[om] * X[v];
      a(v, om, X[12 + v]);
      a(12 + v, om, -X[v]);
    }
    if (K == 3) g[50] -= alpha;
    D r = 0;
    for (D x : g) r = mx(r, fabs(x));
    if (!(r < 1e3)) return false;
    if (r < tol) return true;
    if (!luinv(J, n)) return false;
    for (int i = 0; i < n; i++)
      for (int j = 0; j < n; j++) X[i] -= J[i * n + j] * g[j];
  }
  return false;
}
inline vector<D> startN(D u, D w) {
  D e[3] = {u, w, 1}, l = sqrt(u * u + w * w + 1);
  for (D &x : e) x /= l;
  D f[3] = {0, 0, 0};
  int k = 0;
  for (int i = 1; i < 3; i++)
    if (fabs(e[i]) < fabs(e[k])) k = i;
  f[k] = 1;
  D p = e[k];
  D s = 0;
  for (int i = 0; i < 3; i++) {
    f[i] -= p * e[i];
    s += f[i] * f[i];
  }
  s = sqrt(s);
  for (D &x : f) x /= s;
  D g[3] = {e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]};
  vector<D> X(51, 0.);
  for (int v = 0; v < 12; v++)
    for (int c = 0; c < 3; c++) {
      D n = mid(N[v][c]);
      X[v] += n * f[c];
      X[12 + v] += n * g[c];
      X[24 + v] += n * e[c];
    }
  for (int v = 0; v < 12; v++) X[36 + v] = mid(R5);
  return X;
}
inline bool center2(D h, D u, D w, vector<D> &X) {
  X = startN(u, w);
  int k = (int)(h / .1) + 1;
  for (int i = 0; i <= k; i++)
    if (!newton(2, h * i / k, u, w, 0, X, i < k ? 1e-8 : 1e-12)) return false;
  X[50] = 0;
  return true;
}
inline vector<I> hatx(const vector<D> &X) {
  vector<I> r;
  for (int v = 0; v < 12; v++) r.push_back(I(X[v]));
  return r;
}
inline vector<I> haty(const vector<D> &X) {
  vector<I> r;
  for (int v = 0; v < 12; v++) r.push_back(I(X[12 + v]));
  return r;
}
// ---- positivity on m^perp:  C = A + L + tau (m m^T + x x^T + y y^T) > 0 for all states within r of the polynomials.
// xs[i] (i=0..35: x,y,then lam at 24..35) are the coefficient lists; m given on the patch. If (A+L)x, (A+L)y are multiples of m and m.x=m.y=0 this gives A+L>0 on m^perp off span(x,y).
inline bool psd(const Alg &al, const vector<P> &xs, const Patch &b, const I *mc, int d, D r) {
  const D tau = .375;
  int nc = al.cnt[2 * d];
  vector<vector<I>> C(nc, vector<I>(144));
  for (int i = 0; i < 12; i++)
    for (int j = 0; j <= i; j++) {
      P p(nc);
      addmulI(al, p, xs[i], xs[j]);
      addmulI(al, p, xs[12 + i], xs[12 + j]);
      I a[3] = {mc[i], m1(b, i), m2(b, i)}, c[3] = {mc[j], m1(b, j), m2(b, j)};
      int id[3] = {0, al.one[1], al.one[2]};
      for (int s = 0; s < 3; s++)
        for (int t = 0; t < 3; t++) p[al.T[(size_t)id[s] * al.tw + id[t]]] += a[s] * c[t];
      for (I &x : p) x = pmul(tau, x);
      if (A[i][j]) p[0] += I(1.);
      if (i == j)
        for (size_t k = 0; k < xs[24 + i].size(); k++) p[k] += xs[24 + i][k];
      for (int k = 0; k < nc; k++) C[k][i * 12 + j] = C[k][j * 12 + i] = p[k];
    }
  D sg = r * (1 + tau * (48 + 24 * r));
  for (int k = 1; k < nc; k++) {
    if (k < al.cnt[1]) sg += norm2(C[k], 12);
    else {
      D f = 0;
      for (I x : C[k]) {
        D m = mag(x);
        f += m * m;
      }
      sg += sqrt(f);
    }
  }
  for (int i = 0; i < 12; i++) C[0][13 * i] += I(-sg);
  return cholpd(C[0], 12);
}
inline bool psdV(const Alg &al, const Val &V, const Patch &b, int d) {
  vector<P> xs(36);
  for (int i = 0; i < 36; i++) {
    int s = i < 24 ? i : i + 12;
    xs[i].resize(al.cnt[d]);
    for (int k = 0; k < al.cnt[d]; k++) xs[i][k] = I(V.X[s][k]);
  }
  I mc[12];
  for (int v = 0; v < 12; v++) mc[v] = m0(b, v);
  D wm = 0;
  for (D w : V.w) wm = mx(wm, w);
  return psd(al, xs, b, mc, d, V.r * wm);
}
// x.xh + y.yh > 0 on the patch, so the gauge multiplier om vanishes
inline bool gauge(const Val &V, const vector<I> &xh, const vector<I> &yh) {
  int nd = V.X[0].size();
  P p(nd);
  D e = 0;
  for (int v = 0; v < 12; v++) {
    for (int k = 0; k < nd; k++) {
      p[k] += xh[v] * I(V.X[v][k]);
      p[k] += yh[v] * I(V.X[12 + v][k]);
    }
    e += V.r * (V.w[v] * mag(xh[v]) + V.w[12 + v] * mag(yh[v]));
  }
  for (int k = 1; k < nd; k++) e += mag(p[k]);
  return lo(p[0] + I(-e)) > 0;
}
// alpha = m.z as a polynomial of degree d+1; err: l1 error
inline P alphapoly(const Alg &al, const Val &V, const Patch &b, int d, D &err) {
  P p(al.cnt[d + 1]);
  err = 0;
  for (int v = 0; v < 12; v++) {
    I c[3] = {m0(b, v), m1(b, v), m2(b, v)};
    int id[3] = {0, al.one[1], al.one[2]};
    for (int s = 0; s < 3; s++) {
      for (int k = 0; k < al.cnt[d]; k++) p[al.T[(size_t)k * al.tw + id[s]]] += c[s] * I(V.X[24 + v][k]);
      err += mag(c[s]) * V.r * V.w[24 + v];
    }
  }
  return p;
}
