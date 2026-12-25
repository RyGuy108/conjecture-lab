// the 4-theta family on an h-slab: validated (c_i,s_i,mu_i)(t0), its embedding as a state, and the energy polynomial with l1 error
#pragma once
#include "ico.hpp"
static const int JJ[4][4] = {{0, 1, 2, 2}, {1, 2, 0, 2}, {2, 0, 2, 1}, {2, 2, 1, 0}},
                 KK[4][4] = {{0, -1, -1, 1}, {-1, -1, 0, -1}, {-1, 0, -1, -1}, {1, -1, -1, 0}};
struct Axis {
  I u3, C[12], S[12], m[12];
  int lay[12];
  D z0[4];
}; // u3=phi^-2; (C,S)=unit azimuth vectors of N_v around e3; m_v=N_v.(u3,0,1)
inline Axis axis() {
  Axis a;
  a.u3 = inv(PH * PH);
  I l = isqrt(I(1.) + sqr(a.u3));
  vector<pair<D, int>> o;
  for (int v = 0; v < 12; v++) {
    I p = (N[v][0] - N[v][2] * a.u3) / l, q = N[v][1], r = isqrt(sqr(p) + sqr(q));
    a.C[v] = p / r;
    a.S[v] = q / r;
    a.m[v] = N[v][0] * a.u3 + N[v][2];
    o.push_back({mid(a.m[v]) / mid(l), v});
  }
  sort(o.begin(), o.end());
  for (int i = 0; i < 12; i++) {
    a.lay[o[i].second] = i / 3;
    a.z0[i / 3] = o[i].first;
  }
  return a;
}
// energy polynomial of a validated critical point: L(X~)=H(X~)+sum over multipliers X_mu G_mu ; |L(X*)-L(X~)| <= 1/2 sum|H_ij|w_i w_j r^2 + 2|L3|(w) r^3
inline P energy(const Alg &al, const Sys &S, const Val &V, int d, D &err) {
  P p(al.cnt[3 * d]);
  int nd = al.cnt[d];
  for (auto &t : S.L) {
    int v[3] = {t.j, t.k, t.l};
    bool mu = false;
    for (int a : v) mu |= a >= S.np;
    if (mu) continue;
    if (t.l >= 0) die("energy");
    if (t.k >= 0) {
      if (t.p >= 0) die("energy2");
      addmul(al, p, t.c, V.X[t.j].data(), nd, V.X[t.k].data(), nd, 0);
    } else
      for (int k = 0; k < nd; k++) p[t.p < 0 ? k : al.T[(size_t)k * al.tw + al.one[t.p]]] += t.c * I(V.X[t.j][k]);
  }
  for (int mu = S.np; mu < S.n; mu++)
    for (size_t i = 0; i < V.G[mu].size(); i++) {
      const int *t = &al.T[i * al.tw];
      for (int k = 0; k < nd; k++) p[t[k]] += pmul(V.X[mu][k], V.G[mu][i]);
    }
  D s = 0, c = 0;
  for (size_t e = 0; e < S.H.size(); e++) s += nrm(V.Dk[e]) * V.w[S.H[e].i] * V.w[S.H[e].j];
  for (auto &t : S.L)
    if (t.l >= 0) c += mag(t.c) * V.w[t.j] * V.w[t.k] * V.w[t.l];
  err = .5 * s * V.r * V.r + 2 * c * V.r * V.r * V.r;
  return p;
}
struct Fam {
  bool ok;
  Val v;
  P E;
  D err;
  vector<P> xs;
}; // xs: x,y,z(24..35),lam(36..47) polynomials of the embedded state
inline Sys redsys(D hc, D hr) {
  Sys S;
  S.n = 12;
  S.np = 8;
  I h(.5);
  for (int i = 0; i < 4; i++)
    for (int j = 0; j < 4; j++) {
      if (JJ[i][j]) S.add(pmul(.5 * JJ[i][j], I(1.)), -1, i, j);
      if (KK[i][j]) S.add(pmul(.5 * KK[i][j], I(1.)), -1, 4 + i, 4 + j);
    }
  for (int i = 0; i < 4; i++) {
    S.add(I(-hc), -1, i);
    S.add(I(-hr), 0, i);
    S.add(h, -1, 8 + i, i, i);
    S.add(h, -1, 8 + i, 4 + i, 4 + i);
    S.add(-h, -1, 8 + i);
  }
  S.build();
  return S;
}
inline bool redpoint(const Axis &ax, D h, vector<D> &X) {
  X.assign(12, 0.);
  for (int i = 0; i < 4; i++) {
    X[i] = ax.z0[i];
    X[4 + i] = sqrt(1 - X[i] * X[i]);
    X[8 + i] = mid(R5);
  }
  int k = (int)(h / .1) + 1;
  static Alg a1(1, 1);
  for (int s = 0; s <= k; s++) {
    Sys S = redsys(h * s / k, 0);
    vector<vector<D>> Y(12, vector<D>(2, 0.));
    for (int it = 0; it < 12; it++) {
      vector<P> G, Dk;
      for (int i = 0; i < 12; i++) Y[i][0] = X[i];
      evalG(a1, S, Y, 0, 0, G);
      evalH(a1, S, Y, 0, Dk);
      vector<D> J(144, 0.);
      for (size_t e = 0; e < S.H.size(); e++) J[S.H[e].i * 12 + S.H[e].j] = mid(Dk[e][0]);
      if (!luinv(J, 12)) return false;
      for (int i = 0; i < 12; i++)
        for (int j = 0; j < 12; j++) X[i] -= J[i * 12 + j] * mid(G[j][0]);
    }
  }
  return true;
}
inline Fam family(const Alg &al, const Axis &ax, D hc, D hr, int d) {
  Fam F;
  F.ok = false;
  vector<D> X;
  if (!redpoint(ax, hc, X)) return F;
  Sys S = redsys(hc, hr);
  F.v = validate(al, S, X, d);
  if (!F.v.ok) return F;
  F.E = energy(al, S, F.v, d, F.err);
  for (I &c : F.E) c = pmul(3, c);
  F.err *= 3;
  int nd = al.cnt[d];
  F.xs.assign(48, P(nd));
  for (int v = 0; v < 12; v++)
    for (int k = 0; k < nd; k++) {
      int i = ax.lay[v];
      F.xs[v][k] = pmul(F.v.X[4 + i][k], ax.C[v]);
      F.xs[12 + v][k] = pmul(F.v.X[4 + i][k], ax.S[v]);
      F.xs[24 + v][k] = I(F.v.X[i][k]);
      F.xs[36 + v][k] = I(F.v.X[8 + i][k]);
    }
  F.ok = true;
  return F;
}
inline D polylo(const vector<D> &p, D e) {
  I s(p[0]);
  for (size_t k = 1; k < p.size(); k++) e += fabs(p[k]);
  return lo(s + I(-e));
} // lower bound on the whole patch
