// Interval arithmetic with outward rounding, truncated-free polynomial algebra (l1 norm), and a generic validator for critical points
// of a function L(X;t) that is cubic in X with coefficients of degree <=1 in the parameters t in [-1,1]^q.
// The whole program runs in the rounding mode FE_UPWARD (set once by start()). An interval is stored as (n,u) = [-n,u], so both ends round up.
// Compile with: g++ -O2 -mavx -frounding-math -ffp-contract=off  (never -ffast-math)
#pragma once
#include <cfenv>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>
#include <array>
#include <map>
#include <algorithm>
#include <ctime>
#ifdef __FAST_MATH__
#error no fast math
#endif
using namespace std;
typedef double D;
inline void die(const char *s) {
  printf("FATAL %s\n", s);
  fflush(stdout);
  exit(9);
}
// mx(a,b) returns b when a is NaN, so a NaN could get lost in a maximum; every program calls this before it writes its result
inline void noexceptions() {
  if (fetestexcept(FE_INVALID | FE_DIVBYZERO | FE_OVERFLOW)) die("floating-point exception");
}
struct I {
  D n, u;
  I() : n(0), u(0) {}
  I(D x) : n(-x), u(x) {}
  I(D a, D b, int) : n(a), u(b) {}
}; // I(x): the exact double x
inline I iv(D lo, D hi) { return I(-lo, hi, 0); }
inline I operator+(I a, I b) { return I(a.n + b.n, a.u + b.u, 0); }
inline I operator-(I a) { return I(a.u, a.n, 0); }
inline I operator-(I a, I b) { return a + (-b); }
inline I &operator+=(I &a, I b) {
  a.n += b.n;
  a.u += b.u;
  return a;
}
inline D mx(D a, D b) { return a > b ? a : b; }
inline I operator*(
    I a,
    I b) { // products of the end points, each rounded up, once for the upper end and once for minus the lower end
  D an = -a.n, bn = -b.n, au = -a.u;
  D p1 = a.n * b.n, p2 = an * b.u, p3 = au * b.n, p4 = a.u * b.u;
  D q1 = an * b.n, q2 = a.n * b.u, q3 = a.u * b.n, q4 = au * b.u;
  (void)bn;
  return I(mx(mx(q1, q2), mx(q3, q4)), mx(mx(p1, p2), mx(p3, p4)), 0);
}
inline I pmul(D p, I x) {
  D m = -p;
  return p >= 0 ? I(p * x.n, p * x.u, 0) : I(m * x.u, m * x.n, 0);
} // exact double times interval
inline I ppmul(D p, D q) {
  D m = -p;
  return I(m * q, p * q, 0);
} // two exact doubles
inline I inv(I a) {
  if (!(-a.n > 0)) die("inv of nonpositive");
  D m = -1.0;
  return I(m / a.u, 1.0 / (-a.n), 0);
} // a>0
inline I operator/(I a, I b) { return a * inv(b); }
inline I sqr(I a) {
  D m = mx(a.n, a.u);
  if (-a.n > 0) {
    D l = -a.n;
    return I((-l) * l, a.u * a.u, 0);
  }
  if (-a.u > 0) {
    D l = -a.u;
    return I((-l) * l, a.n * a.n, 0);
  }
  return I(0, m * m, 0);
}
inline I isqrt(I a) {
  D l = -a.n;
  if (!(l >= 0)) die("sqrt of negative");
  D s = sqrt(l);
  return I(l == 0 ? 0 : -nextafter(s, 0.0), sqrt(a.u), 0);
}
inline D mag(I a) { return mx(a.n, a.u); }
inline D lo(I a) { return -a.n; }
inline D hi(I a) { return a.u; }
inline D mid(I a) { return .5 * (a.u - a.n); }
inline bool pos(I a) { return -a.n > 0; }
inline bool neg(I a) { return -a.u > 0; }
// ---- exact geometry: N_v = np.roll((0,s,t phi),c)/sqrt(phi^2+1); A_uv=1 iff the raw product is -phi (exact.py)
static I PH, R5, NR, N[12][3];
static int A[12][12];
static vector<int> NB[12];
inline void start() {
  fesetround(FE_UPWARD);
  volatile D one = 1, three = 3;
  if (!(one / three * three > 1)) die("rounding mode");
  if (!((-one) / three * three > -1)) die("rounding mode 2");
  R5 = isqrt(I(5.));
  PH = pmul(.5, I(1.) + R5);
  NR = isqrt(PH * PH + I(1.));
  int k = 0;
  int raw[12][3][2];
  for (int c = 0; c < 3; c++)
    for (int s = -1; s <= 1; s += 2)
      for (int t = -1; t <= 1; t += 2) {
        I v[3] = {I(0.), I((D)s), pmul((D)t, PH)};
        int r[3][2] = {{0, 0}, {s, 0}, {0, t}};
        for (int i = 0; i < 3; i++) {
          N[k][(i + c) % 3] = v[i] / NR;
          raw[k][(i + c) % 3][0] = r[i][0];
          raw[k][(i + c) % 3][1] = r[i][1];
        }
        k++;
      }
  for (int i = 0; i < 12; i++)
    for (int j = 0; j < 12; j++) {
      int a = 0, b = 0;
      for (int c = 0; c < 3; c++) {
        int p = raw[i][c][1] * raw[j][c][1];
        a += raw[i][c][0] * raw[j][c][0] + p;
        b += raw[i][c][0] * raw[j][c][1] + raw[i][c][1] * raw[j][c][0] + p;
      }
      A[i][j] = (a == 0 && b == -1);
      if (A[i][j]) NB[i].push_back(j);
    }
  for (int i = 0; i < 12; i++)
    if (NB[i].size() != 5) die("graph");
}
// true if the closed box is certainly outside the triangle u phi^2 + w phi <= 1
inline bool outside(D ulo, D wlo) { return lo(I(ulo) * (PH * PH) + I(wlo) * PH) > 1; }
// ---- monomials in q variables, sorted by degree
struct Alg {
  int q, d;
  vector<array<int, 4>> M;
  vector<int> cnt;
  map<array<int, 4>, int> ix;
  vector<int> T;
  int tw, one[4];
  Alg(int q_, int d_) : q(q_), d(d_) {
    for (int s = 0; s <= 3 * d; s++) {
      array<int, 4> m = {0, 0, 0, 0};
      rec(0, s, m);
      cnt.push_back(M.size());
    }
    tw = cnt[d];
    int th = cnt[2 * d];
    T.assign((size_t)th * tw, 0);
    for (int i = 0; i < th; i++)
      for (int j = 0; j < tw; j++) {
        array<int, 4> k;
        for (int a = 0; a < 4; a++) k[a] = M[i][a] + M[j][a];
        T[(size_t)i * tw + j] = ix.at(k);
      }
    for (int a = 0; a < q; a++) {
      array<int, 4> k = {0, 0, 0, 0};
      k[a] = 1;
      one[a] = ix.at(k);
    }
  }
  void rec(int a, int s, array<int, 4> m) {
    if (a == q - 1) {
      m[a] = s;
      ix[m] = M.size();
      M.push_back(m);
      return;
    }
    for (int e = 0; e <= s; e++) {
      m[a] = e;
      rec(a + 1, s - e, m);
    }
  }
};
typedef vector<I> P; // coefficients
inline D nrm(const P &p) {
  D s = 0;
  for (I c : p) s += mag(c);
  return s;
}
// r += c * a * b (a of degree 2d or d, b of degree d; output monomials < dout kept)
inline void addmul(const Alg &al, P &r, I c, const D *a, int na, const D *b, int nb, int dout) {
  int no = r.size();
  static thread_local vector<D> n, u;
  n.assign(no, 0);
  u.assign(no, 0);
  (void)dout;
  for (int i = 0; i < na; i++) {
    D x = a[i], y = -x;
    if (x == 0) continue;
    const int *t = &al.T[(size_t)i * al.tw];
    for (int j = 0; j < nb; j++) {
      int k = t[j];
      if (k < no) {
        n[k] += y * b[j];
        u[k] += x * b[j];
      }
    }
  }
  for (int k = 0; k < no; k++) r[k] += c * I(n[k], u[k], 0);
}
inline void addmulI(const Alg &al, P &r, const P &a, const P &b) {
  int no = r.size();
  for (size_t i = 0; i < a.size(); i++) {
    const int *t = &al.T[i * al.tw];
    for (size_t j = 0; j < b.size(); j++)
      if (t[j] < no) r[t[j]] += a[i] * b[j];
  }
}
// ---- L(X;t): terms c * t_p * X_j X_k X_l  (p=-1: no parameter; index -1: absent)
struct T3 {
  I c;
  int p, j, k, l;
};
struct T2 {
  I c;
  int p, j, k;
};
struct T1 {
  I c;
  int p, j;
};
struct Ent {
  int i, j;
  vector<T1> t;
};
struct Sys {
  int n, np;
  vector<T3> L;
  vector<vector<T2>> g;
  vector<Ent> H; // np = number of primal variables: L = L(primal terms) + sum over multipliers X_mu g_mu
  void add(I c, int p, int j, int k = -1, int l = -1) { L.push_back({c, p, j, k, l}); }
  void build() {
    g.assign(n, {});
    for (auto &t : L) {
      int v[3] = {t.j, t.k, t.l};
      for (int a = 0; a < 3; a++)
        if (v[a] >= 0) {
          int r[2], m = 0;
          for (int b = 0; b < 3; b++)
            if (b != a) r[m++] = v[b];
          if (r[0] < r[1]) swap(r[0], r[1]);
          bool f = false;
          for (auto &o : g[v[a]])
            if (o.p == t.p && o.j == r[0] && o.k == r[1]) {
              o.c += t.c;
              f = true;
              break;
            }
          if (!f) g[v[a]].push_back({t.c, t.p, r[0], r[1]});
        }
    }
    H.clear();
    vector<int> id(n * n, -1);
    for (int i = 0; i < n; i++)
      for (auto &t : g[i]) {
        int v[2] = {t.j, t.k};
        for (int a = 0; a < 2; a++)
          if (v[a] >= 0) {
            int &e = id[i * n + v[a]];
            if (e < 0) {
              e = H.size();
              H.push_back({i, v[a], {}});
            }
            int o = v[1 - a];
            bool f = false;
            for (auto &s : H[e].t)
              if (s.p == t.p && s.j == o) {
                s.c += t.c;
                f = true;
                break;
              }
            if (!f) H[e].t.push_back({t.c, t.p, o});
          }
      }
  }
};
struct Val {
  bool ok;
  D Z1, Z2, y, r, rp;
  int n;
  vector<vector<D>> X;
  vector<D> w, J;
  vector<P> G;
  vector<P> Dk;
}; // X[i]: coefficients; Dk[e]: polynomial of the Hessian entry e
inline bool luinv(vector<D> &a, int n) {
  vector<D> b(n * n, 0.);
  for (int i = 0; i < n; i++) b[i * n + i] = 1;
  for (int c = 0; c < n; c++) {
    int p = c;
    for (int i = c + 1; i < n; i++)
      if (fabs(a[i * n + c]) > fabs(a[p * n + c])) p = i;
    if (!(fabs(a[p * n + c]) > 1e-12)) return false;
    if (p != c)
      for (int j = 0; j < n; j++) {
        swap(a[p * n + j], a[c * n + j]);
        swap(b[p * n + j], b[c * n + j]);
      }
    D f = 1 / a[c * n + c];
    for (int j = 0; j < n; j++) {
      a[c * n + j] *= f;
      b[c * n + j] *= f;
    }
    for (int i = 0; i < n; i++)
      if (i != c && a[i * n + c] != 0) {
        D g = -a[i * n + c];
        for (int j = 0; j < n; j++) {
          a[i * n + j] += g * a[c * n + j];
          b[i * n + j] += g * b[c * n + j];
        }
      }
  }
  a = b;
  return true;
}
inline void evalG(const Alg &al, const Sys &S, const vector<vector<D>> &X, int d, int dout, vector<P> &G) {
  int nd = al.cnt[d], no = al.cnt[dout];
  G.assign(S.n, P(no));
  for (int i = 0; i < S.n; i++)
    for (auto &t : S.g[i]) {
      if (t.j < 0) {
        int k = t.p < 0 ? 0 : al.one[t.p];
        if (k < no) G[i][k] += t.c;
      } else if (t.k < 0) {
        for (int a = 0; a < nd; a++) {
          int k = t.p < 0 ? a : al.T[(size_t)a * al.tw + al.one[t.p]];
          if (k < no) G[i][k] += t.c * I(X[t.j][a]);
        }
      } else {
        if (t.p >= 0) die("bilinear with parameter");
        addmul(al, G[i], t.c, X[t.j].data(), nd, X[t.k].data(), nd, dout);
      }
    }
}
inline void evalH(const Alg &al, const Sys &S, const vector<vector<D>> &X, int d, vector<P> &Dk) {
  int nd = al.cnt[d];
  Dk.resize(S.H.size());
  for (size_t e = 0; e < S.H.size(); e++) {
    P &p = Dk[e];
    p.assign(nd, I());
    for (auto &t : S.H[e].t) {
      if (t.j < 0) p[t.p < 0 ? 0 : al.one[t.p]] += t.c;
      else {
        if (t.p >= 0) die("H");
        for (int a = 0; a < nd; a++) p[a] += t.c * I(X[t.j][a]);
      }
    }
  }
}
// bounds B_ij >= sum_k |(I - J D_k)_ij| for the submatrix without row/column drop (J has the size of the submatrix)
inline void Bmat(const Sys &S, const vector<P> &Dk, const vector<D> &J, int n, int drop, int nd, vector<D> &B,
                 bool only0) {
  int full = S.n;
  auto id = [&](int i) { return drop < 0 ? i : (i < drop ? i : (i == drop ? -1 : i - 1)); };
  B.assign(n * n, 0.);
  vector<vector<int>> col(n);
  for (size_t e = 0; e < S.H.size(); e++) {
    int i = id(S.H[e].i), j = id(S.H[e].j);
    if (i >= 0 && j >= 0) col[j].push_back(e);
  }
  (void)full;
  vector<D> an(n), au(n);
  for (int j = 0; j < n; j++)
    for (int k = 0; k < (only0 ? 1 : nd); k++) {
      fill(an.begin(), an.end(), 0.);
      fill(au.begin(), au.end(), 0.);
      if (k == 0) {
        an[j] = -1;
        au[j] = 1;
      }
      bool any = k == 0;
      for (int e : col[j]) {
        I c = Dk[e][k];
        if (c.n == 0 && c.u == 0) continue;
        any = true;
        int m = id(S.H[e].i);
        for (int i = 0; i < n; i++) {
          I x = pmul(-J[i * n + m], c);
          an[i] += x.n;
          au[i] += x.u;
        }
      }
      if (any)
        for (int i = 0; i < n; i++) B[i * n + j] += mx(an[i], au[i]);
    }
}
inline D contr(const vector<D> &B, const vector<D> &w, int n) {
  D z = 0;
  for (int i = 0; i < n; i++) {
    D s = 0;
    for (int j = 0; j < n; j++) s += B[i * n + j] * w[j];
    z = mx(z, s / w[i]);
  }
  return z;
}
inline void perron(const vector<D> &B, vector<D> &w, int n, int it) {
  w.assign(n, 1.);
  for (; it--;) {
    vector<D> v(n);
    D m = 0, mw = 0;
    for (D x : w) mw = mx(mw, x);
    for (int i = 0; i < n; i++) {
      D s = .01 * mw;
      for (int j = 0; j < n; j++) s += B[i * n + j] * w[j];
      v[i] = s;
      m = mx(m, s);
    }
    for (int i = 0; i < n; i++) w[i] = v[i] / m;
  }
}
// Newton-Kantorovich in the l1 algebra. X0: approximate critical point at t=0.
inline Val validate(const Alg &al, const Sys &S, const vector<D> &X0, int d) {
  Val V;
  V.ok = false;
  int n = V.n = S.n, nd = al.cnt[d];
  V.X.assign(n, vector<D>(nd, 0.));
  for (int i = 0; i < n; i++) V.X[i][0] = X0[i];
  V.Z1 = 9;
  V.y = 9;
  V.r = V.rp = 0;
  auto inv0 = [&]() {
    evalH(al, S, V.X, d, V.Dk);
    V.J.assign(n * n, 0.);
    for (size_t e = 0; e < S.H.size(); e++) V.J[S.H[e].i * n + S.H[e].j] = mid(V.Dk[e][0]);
    return luinv(V.J, n);
  };
  for (int it = 0; it < 3; it++) {
    if (!inv0()) return V;
    evalG(al, S, V.X, 0, 0, V.G);
    for (int i = 0; i < n; i++) {
      D s = 0;
      for (int j = 0; j < n; j++) s -= V.J[i * n + j] * mid(V.G[j][0]);
      V.X[i][0] += s;
    }
  }
  if (!inv0()) return V;
  for (int it = 0; it < d + 3; it++) {
    evalG(al, S, V.X, d, d, V.G);
    vector<vector<D>> m(n, vector<D>(nd));
    for (int j = 0; j < n; j++)
      for (int k = 0; k < nd; k++) m[j][k] = mid(V.G[j][k]);
    for (int i = 0; i < n; i++)
      for (int j = 0; j < n; j++) {
        D f = -V.J[i * n + j];
        if (f != 0)
          for (int k = 0; k < nd; k++) V.X[i][k] += f * m[j][k];
      }
    for (int i = 0; i < n; i++)
      for (D x : V.X[i])
        if (!(fabs(x) < 1e6)) return V;
  }
  // from here on V.X and V.J are exact doubles and everything is an enclosure
  int d2 = al.cnt[2 * d];
  evalG(al, S, V.X, d, 2 * d, V.G);
  evalH(al, S, V.X, d, V.Dk);
  vector<D> y(n, 0.);
  {
    vector<D> an(d2), au(d2);
    for (int i = 0; i < n; i++) {
      fill(an.begin(), an.end(), 0.);
      fill(au.begin(), au.end(), 0.);
      for (int j = 0; j < n; j++) {
        D f = V.J[i * n + j], m = -f;
        const I *g = V.G[j].data();
        if (f >= 0)
          for (int k = 0; k < d2; k++) {
            an[k] += f * g[k].n;
            au[k] += f * g[k].u;
          }
        else
          for (int k = 0; k < d2; k++) {
            an[k] += m * g[k].u;
            au[k] += m * g[k].n;
          }
      }
      D s = 0;
      for (int k = 0; k < d2; k++) s += mx(an[k], au[k]);
      y[i] = s;
    }
  }
  vector<D> B;
  Bmat(S, V.Dk, V.J, n, -1, nd, B, false);
  perron(B, V.w, n, 12);
  V.Z1 = contr(B, V.w, n);
  vector<D> q2(n, 0.);
  for (int i = 0; i < n; i++)
    for (auto &t : S.g[i])
      if (t.k >= 0) q2[i] += mag(t.c) * V.w[t.j] * V.w[t.k];
  V.Z2 = 0;
  V.y = 0;
  for (int i = 0; i < n; i++) {
    D s = 0;
    for (int j = 0; j < n; j++) s += fabs(V.J[i * n + j]) * q2[j];
    V.Z2 = mx(V.Z2, s / V.w[i]);
    V.y = mx(V.y, y[i] / V.w[i]);
  }
  if (!(V.Z1 < 1)) return V;
  D om = -(V.Z1 - 1.0), r = 2 * V.y / (om + sqrt(mx(0., om * om - 4 * V.Z2 * V.y))) * (1 + 1e-9) + 1e-300;
  if (!(V.y + V.Z1 * r + V.Z2 * r * r <= r) || !(V.Z1 + 2 * V.Z2 * r < 1)) return V;
  V.r = r;
  V.rp = .999 * om / (2 * V.Z2);
  while (!(V.Z1 + 2 * V.Z2 * V.rp < 1)) V.rp *= .99;
  V.rp = mx(V.rp, r);
  V.ok = true;
  return V;
}
// is the Hessian (without row/column drop) invertible on the patch for every X within r?  z: bound of |1-J DG| in the weighted norm; Js: approximate inverse
inline bool nonsing(const Alg &al, const Sys &S, const Val &V, int d, int drop, bool only0, vector<D> &J,
                    vector<D> &w, D &z) {
  int n = S.n - (drop >= 0), nd = al.cnt[d];
  auto id = [&](int i) { return drop < 0 ? i : (i < drop ? i : (i == drop ? -1 : i - 1)); };
  J.assign(n * n, 0.);
  for (size_t e = 0; e < S.H.size(); e++) {
    int i = id(S.H[e].i), j = id(S.H[e].j);
    if (i >= 0 && j >= 0) J[i * n + j] = mid(V.Dk[e][0]);
  }
  if (!luinv(J, n)) return false;
  vector<D> B;
  Bmat(S, V.Dk, J, n, drop, nd, B, only0);
  for (size_t e = 0; e < S.H.size(); e++) {
    int i = id(S.H[e].i), j = id(S.H[e].j);
    if (i < 0 || j < 0) continue;
    D R = 0;
    for (auto &t : S.H[e].t)
      if (t.j >= 0) R += mag(t.c) * V.w[t.j] * V.r;
    if (R > 0)
      for (int a = 0; a < n; a++) B[a * n + j] += fabs(J[a * n + i]) * R;
  }
  perron(B, w, n, 15);
  z = contr(B, w, n);
  return z < 1;
}
// ---- Cholesky in intervals: is the symmetric matrix positive definite?
inline bool cholpd(vector<I> a, int n) {
  for (int i = 0; i < n; i++)
    for (int j = 0; j <= i; j++) {
      I s = a[i * n + j];
      for (int k = 0; k < j; k++) s += -(a[i * n + k] * a[j * n + k]);
      if (i == j) {
        if (!pos(s)) return false;
        a[i * n + i] = isqrt(s);
      } else a[i * n + j] = s / a[j * n + j];
    }
  return true;
}
inline D norm2(const vector<I> &c, int n) {
  D f = 0;
  vector<D> a(n * n);
  for (int i = 0; i < n * n; i++) {
    a[i] = mag(c[i]);
    f += a[i] * a[i];
  }
  D inf = 0;
  for (int i = 0; i < n; i++) {
    D s = 0;
    for (int j = 0; j < n; j++) s += a[i * n + j];
    inf = mx(inf, s);
  }
  D best = mx(0., -mx(-sqrt(f), -inf));
  // |C|_2 <= |C C|_inf^(1/2) (C symmetric)
  D i2 = 0;
  for (int i = 0; i < n; i++) {
    D s = 0;
    for (int j = 0; j < n; j++) {
      I p;
      for (int k = 0; k < n; k++) p += c[i * n + k] * c[k * n + j];
      s += mag(p);
    }
    i2 = mx(i2, s);
  }
  return -mx(-best, -sqrt(i2));
}
