// (X): exclusion of all (h,u,w,alpha) outside the tube, by boxes with one multiplier vector each. Interval arithmetic for every accepted box.
// usage: x h0 h1 cutflag tubewidth out.bin      The floating-point part (solve, check, choice of the split) only proposes; checkI() decides.
// output: DFS record of the bisection: codes 0-3 split in dimension d (then the upper half is visited first), S outside the triangle, A alpha too large,
// T tube box, O accepted with 12 int16 multipliers lam=k/2^10, Q accepted with 12 int32 multipliers k/2^20.  Root boxes: h slab x 4 (u) x 4 (w) x 12 (alpha), order in main().
#include "f3.hpp"
static D NF[12][3], QF[12][11];
static I QI[12][11], MS[12];
static const double ph = (1 + sqrt(5.0)) / 2;
bool chol(D *a, int n, D sh) {
  for (int i = 0; i < n; i++)
    for (int j = 0; j <= i; j++) {
      D s = a[i * n + j] - (i == j ? sh : 0);
      for (int k = 0; k < j; k++) s -= a[i * n + k] * a[j * n + k];
      if (i == j) {
        if (!(s > 0)) return false;
        a[i * n + i] = sqrt(s);
      } else a[i * n + j] = s / a[j * n + j];
    }
  return true;
}
// Q: exact orthonormal basis of m*^perp, m*_v=N_v3. Vertices: g1 (0,s,t phi), g2 (t phi,0,s), g3 (s,t phi,0) with v=4c+2(s>0)+(t>0); m* = t phi/nr, s/nr, 0
void setupQ() {
  int col = 0;
  auto put = [&](int c, int ps, int pt) {
    for (int i = 0; i < 4; i++) {
      int s = i >> 1 ? 1 : -1, t = i & 1 ? 1 : -1;
      QI[4 * c + i][col] = I(.5 * (ps ? s : 1) * (pt ? t : 1));
    }
    col++;
  };
  for (int c = 0; c < 3; c++)
    for (int e = 0; e < 4; e++) {
      int ps = e >> 1, pt = e & 1;
      if (c == 0 && !ps && pt) continue;
      if (c == 1 && ps && !pt) continue;
      put(c, ps, pt);
    }
  I h = pmul(.5, inv(NR));
  for (int i = 0; i < 4; i++) {
    int s = i >> 1 ? 1 : -1, t = i & 1 ? 1 : -1;
    QI[i][col] = pmul(t, h);
    QI[4 + i][col] = pmul(-s, PH * h);
  }
  col++;
  if (col != 11) die("Q");
  for (int v = 0; v < 12; v++) {
    MS[v] = N[v][2];
    for (int c = 0; c < 3; c++) NF[v][c] = mid(N[v][c]);
    for (int j = 0; j < 11; j++) QF[v][j] = mid(QI[v][j]);
  }
  for (int j = 0; j < 11; j++)
    for (int k = 0; k <= j; k++) {
      I s, m;
      for (int v = 0; v < 12; v++) {
        s += QI[v][j] * QI[v][k];
        m += QI[v][j] * MS[v];
      }
      if (mag(s - I(j == k)) > 1e-14 || mag(m) > 1e-14) die("Q check");
    }
}
// ---- test state of 4-theta type near the critical one: F>=its energy, M encloses its magnetization (cos, sin from q=tan(t/2), so it is an exact state)
struct Test {
  I F, M;
  D f, m;
};
static const Test &teststate(D h) {
  static map<D, Test> cache;
  auto it = cache.find(h);
  if (it != cache.end()) return it->second;
  static Axis ax = axis();
  vector<D> X;
  if (!redpoint(ax, h, X)) die("test state");
  I c[4], s[4], E, M;
  for (int i = 0; i < 4; i++) {
    I q(X[4 + i] / (1 + X[i])), d = inv(I(1.) + sqr(q));
    c[i] = (I(1.) - sqr(q)) * d;
    s[i] = pmul(2, q) * d;
    M += pmul(3, c[i]);
  }
  for (int i = 0; i < 4; i++)
    for (int j = 0; j < 4; j++) E += pmul(1.5 * JJ[i][j], c[i] * c[j]) + pmul(1.5 * KK[i][j], s[i] * s[j]);
  Test t;
  t.F = E - pmul(h, M);
  t.M = M;
  t.f = mid(t.F);
  t.m = mid(M);
  return cache[h] = t;
}
// ---- barrier at a point: returns lam and value
struct Pt {
  D h, u, w, a;
};
bool gj(D *H, D *g, int n) {
  for (int i = 0; i < n; i++) H[i * n + i] += 1e-13;
  if (!chol(H, n, 0)) return false;
  for (int i = 0; i < n; i++) {
    D s = g[i];
    for (int k = 0; k < i; k++) s -= H[i * n + k] * g[k];
    g[i] = s / H[i * n + i];
  }
  for (int i = n - 1; i >= 0; i--) {
    D s = g[i];
    for (int k = i + 1; k < n; k++) s -= H[k * n + i] * g[k];
    g[i] = s / H[i * n + i];
  }
  return true;
}
// evaluate: penal form uses C=A+L+tau m m^T with tau large is ill conditioned; use Householder basis of m_e^perp
bool evalpt(const D *lam, const D (*P)[11], const D *c, D h, D mu, D &f, D &val, D *z, D (*G)[12]) {
  D S[12][11], B[121];
  for (int i = 0; i < 12; i++)
    for (int j = 0; j < 11; j++) {
      D s = lam[i] * P[i][j];
      for (int k = 0; k < 12; k++) s += A[i][k] * P[k][j];
      S[i][j] = s;
    }
  for (int i = 0; i < 11; i++)
    for (int j = 0; j <= i; j++) {
      D s = 0;
      for (int k = 0; k < 12; k++) s += P[k][i] * S[k][j];
      B[i * 11 + j] = B[j * 11 + i] = s;
    }
  if (!chol(B, 11, 0)) return false;
  D ld = 0;
  for (int i = 0; i < 11; i++) ld += 2 * log(B[i * 11 + i]);
  D W[11][12];
  for (int v = 0; v < 12; v++)
    for (int i = 0; i < 11; i++) {
      D s = P[v][i];
      for (int k = 0; k < i; k++) s -= B[i * 11 + k] * W[k][v];
      W[i][v] = s / B[i * 11 + i];
    }
  for (int v = 0; v < 12; v++)
    for (int x = 0; x <= v; x++) {
      D s = 0;
      for (int i = 0; i < 11; i++) s += W[i][v] * W[i][x];
      G[v][x] = G[x][v] = s;
    }
  D Ac[12], cc = 0, sc = 0, tr = 0;
  for (int i = 0; i < 12; i++) {
    D s = lam[i] * c[i];
    for (int k = 0; k < 12; k++) s += A[i][k] * c[k];
    Ac[i] = s;
    cc += s * c[i];
    sc += c[i];
    tr += lam[i];
  }
  D gy = 0;
  for (int i = 0; i < 12; i++) {
    D s = 0;
    for (int k = 0; k < 12; k++) s -= G[i][k] * (Ac[k] - h);
    z[i] = c[i] + s;
    gy += s * (Ac[i] - h);
  }
  val = -.5 * tr + .5 * cc - h * sc + .5 * gy;
  f = val + mu * ld;
  return true;
}
int newtons = 0;
bool solve(Pt p, D U, D *lam, D &val, D *z) { // stops once mu small compared with val-U ; false if hopeless
  D m[12], nn = 0;
  for (int i = 0; i < 12; i++) {
    m[i] = NF[i][0] * p.u + NF[i][1] * p.w + NF[i][2];
    nn += m[i] * m[i];
  }
  D c[12];
  for (int i = 0; i < 12; i++) c[i] = p.a * m[i] / nn;
  D P[12][11];
  {
    D n = sqrt(nn), s = m[0] > 0 ? 1 : -1;
    D v[12];
    for (int i = 0; i < 12; i++) v[i] = m[i] / n;
    v[0] += s;
    D vv = 0;
    for (D x : v) vv += x * x;
    for (int i = 0; i < 12; i++)
      for (int j = 0; j < 11; j++) P[i][j] = (i == j + 1) - 2 * v[i] * v[j + 1] / vv;
  }
  for (int i = 0; i < 12; i++) lam[i] = 6;
  D mu = .3, f, G[12][12];
  if (!evalpt(lam, P, c, p.h, mu, f, val, z, G)) return false;
  for (int st = 0; st < 60; st++) {
    for (int it = 0; it < 30; it++) {
      newtons++;
      D g[12], H[144], g0[12];
      for (int i = 0; i < 12; i++) {
        g0[i] = g[i] = .5 * (z[i] * z[i] - 1) + mu * G[i][i];
        for (int j = 0; j < 12; j++) H[i * 12 + j] = G[i][j] * z[i] * z[j] + mu * G[i][j] * G[i][j];
      }
      if (!gj(H, g, 12)) return false;
      D dec = 0;
      for (int i = 0; i < 12; i++) dec += g[i] * g0[i];
      D t = 1, l2[12], f2, v2;
      bool ok = false;
      for (int ls = 0; ls < 30; ls++) {
        for (int i = 0; i < 12; i++) l2[i] = lam[i] + t * g[i];
        if (evalpt(l2, P, c, p.h, mu, f2, v2, z, G) && f2 >= f + .1 * t * dec - 1e-12) {
          ok = true;
          break;
        }
        t /= 2;
      }
      if (!ok) {
        evalpt(lam, P, c, p.h, mu, f, val, z, G);
        break;
      }
      memcpy(lam, l2, sizeof l2);
      f = f2;
      val = v2;
      if (val > U + 1.5) return true;
      if (dec < .05 * mu) break;
    }
    if (val - U > 12 * mu) return true;
    if (mu < 1e-6) return false;
    mu *= .3;
    evalpt(lam, P, c, p.h, mu, f, val, z, G);
  }
  return false;
}
struct Box {
  D c[4], r[4];
};
D cut; // extra energy that must be beaten
bool check(const Box &b, const D *lam, const D *zc, D Fc, D Mc, D *worst,
           D *eff) { // eff: spread of min slack per dimension (heuristic)
  D L[12][12];
  for (int i = 0; i < 12; i++)
    for (int j = 0; j < 12; j++) L[i][j] = A[i][j] + (i == j ? lam[i] : 0);
  D ms[12], Lm[12], kap = 0, tr = 0, q[11], B0[11][11], o[11];
  for (int i = 0; i < 12; i++) ms[i] = NF[i][2];
  for (int i = 0; i < 12; i++) {
    Lm[i] = 0;
    for (int k = 0; k < 12; k++) Lm[i] += L[i][k] * ms[k];
    kap += Lm[i] * ms[i];
    tr += lam[i];
  }
  D T[12][11];
  for (int i = 0; i < 12; i++)
    for (int j = 0; j < 11; j++) {
      T[i][j] = 0;
      for (int k = 0; k < 12; k++) T[i][j] += L[i][k] * QF[k][j];
    }
  for (int j = 0; j < 11; j++) {
    q[j] = o[j] = 0;
    for (int k = 0; k < 12; k++) {
      q[j] += QF[k][j] * Lm[k];
      o[j] += QF[k][j];
    }
    for (int i = 0; i < 11; i++) {
      B0[i][j] = 0;
      for (int k = 0; k < 12; k++) B0[i][j] += QF[k][i] * T[k][j];
    }
  }
  D dc[11];
  for (int j = 0; j < 11; j++) {
    dc[j] = 0;
    for (int i = 0; i < 12; i++) dc[j] += QF[i][j] * (NF[i][0] * b.c[1] + NF[i][1] * b.c[2]);
  }
  bool all = true;
  *worst = 1e9;
  D sl[16];
  for (int k = 0; k < 16; k++) {
    D p[4];
    for (int d = 0; d < 4; d++) p[d] = b.c[d] + ((k >> d & 1) ? 1 : -1) * b.r[d];
    D dm[11];
    for (int j = 0; j < 11; j++) {
      dm[j] = 0;
      for (int i = 0; i < 12; i++) dm[j] += QF[i][j] * (NF[i][0] * p[1] + NF[i][1] * p[2]);
    }
    D U = Fc - (p[0] - b.c[0]) * Mc + cut, M[144], lin[11], c0;
    // kappa/32 (a-dm.y)^2: exact if kappa<=0; if kappa>0 use X^2 >= 2 X Xc - Xc^2 with Xc = ac - dmc.y (affine in the parameters for each y)
    for (int i = 0; i < 11; i++)
      for (int j = 0; j <= i; j++)
        M[i * 12 + j] = B0[i][j] - (dm[i] * q[j] + q[i] * dm[j]) / 4 +
                        kap / 16 * (kap <= 0 ? dm[i] * dm[j] : dm[i] * dc[j] + dc[i] * dm[j] - dc[i] * dc[j]);
    if (kap <= 0) {
      for (int j = 0; j < 11; j++) lin[j] = -kap * p[3] / 16 * dm[j];
      c0 = kap * p[3] * p[3] / 32;
    } else {
      for (int j = 0; j < 11; j++) lin[j] = -kap / 16 * (p[3] * dc[j] + b.c[3] * dm[j] - b.c[3] * dc[j]);
      c0 = kap / 32 * (2 * p[3] * b.c[3] - b.c[3] * b.c[3]);
    }
    D g[11];
    for (int j = 0; j < 11; j++) g[j] = p[3] / 4 * q[j] - p[0] * o[j] + lin[j];
    D cst = 2 * (c0 - .5 * tr - U);
    // slack = cst - g^T B^-1 g
    for (int i = 0; i < 11; i++)
      for (int j = 0; j < i; j++) M[j * 12 + i] = 0;
    for (int j = 0; j < 11; j++) M[11 * 12 + j] = g[j];
    M[143] = cst;
    D X[121];
    for (int i = 0; i < 11; i++)
      for (int j = 0; j < 11; j++) X[i * 11 + j] = M[i * 12 + j];
    if (!chol(X, 11, 1e-7)) {
      sl[k] = -1e3;
      all = false;
      *worst = -1e3;
      continue;
    }
    D y[11], ss = 0;
    for (int i = 0; i < 11; i++) {
      D s = g[i];
      for (int kk = 0; kk < i; kk++) s -= X[i * 11 + kk] * y[kk];
      y[i] = s / X[i * 11 + i];
      ss += y[i] * y[i];
    }
    sl[k] = .5 * (cst - ss);
    *worst = min(*worst, sl[k]);
    if (!(sl[k] > 1e-6)) all = false;
  }
  for (int d = 0; d < 4; d++) {
    D s = 0;
    for (int k = 0; k < 16; k++)
      if (!(k >> d & 1)) s += min(1., fabs(max(sl[k], -1.) - max(sl[k | 1 << d], -1.)));
    eff[d] = s;
  }
  return all;
}
// rigorous version: every corner matrix [[B,g],[g^T,cst]] is positive definite, so for all y in m*^perp the form is >0 at the corners and, by concavity in
// (h,u,w,alpha) for fixed y, on the whole box: no state of the class in the box has energy <= U(h).  F>=energy of the test state, M encloses its magnetization.
static bool checkI(const Box &b, const D *lam, const Test &T) {
  I Lm[12], kap, tr, q[11], o[11], B0[11][11], TT[12][11], LL[12];
  for (int i = 0; i < 12; i++) {
    Lm[i] = pmul(lam[i], MS[i]);
    for (int k : NB[i]) Lm[i] += MS[k];
    kap += Lm[i] * MS[i];
    tr += I(lam[i]);
  }
  int sg = hi(kap) <= 0 ? -1 : (lo(kap) >= 0 ? 1 : 0);
  if (!sg) return false;
  for (int j = 0; j < 11; j++) {
    for (int i = 0; i < 12; i++) {
      TT[i][j] = pmul(lam[i], QI[i][j]);
      for (int k : NB[i]) TT[i][j] += QI[k][j];
      q[j] += QI[i][j] * Lm[i];
      o[j] += QI[i][j];
    }
  }
  for (int i = 0; i < 11; i++)
    for (int j = 0; j <= i; j++)
      for (int k = 0; k < 12; k++)
        if (QI[k][i].u != 0 || QI[k][i].n != 0) B0[i][j] += QI[k][i] * TT[k][j];
  static I DU[11], DW[11];
  static bool init = false;
  if (!init) {
    init = true;
    for (int j = 0; j < 11; j++)
      for (int i = 0; i < 12; i++) {
        DU[j] += QI[i][j] * N[i][0];
        DW[j] += QI[i][j] * N[i][1];
      }
  }
  I dc[11], k16 = pmul(1. / 16, kap);
  for (int j = 0; j < 11; j++) dc[j] = pmul(b.c[1], DU[j]) + pmul(b.c[2], DW[j]);
  I M0[144];
  for (int uw = 0; uw < 4; uw++) {
    D pu = b.c[1] + ((uw & 1) ? 1 : -1) * b.r[1], pw = b.c[2] + ((uw & 2) ? 1 : -1) * b.r[2];
    I dm[11], R[144];
    for (int j = 0; j < 11; j++) dm[j] = pmul(pu, DU[j]) + pmul(pw, DW[j]);
    for (int i = 0; i < 11; i++)
      for (int j = 0; j <= i; j++)
        R[i * 12 + j] = B0[i][j] - pmul(.25, dm[i] * q[j] + q[i] * dm[j]) +
                        k16 * (sg < 0 ? dm[i] * dm[j] : dm[i] * dc[j] + dc[i] * dm[j] - dc[i] * dc[j]);
    // Cholesky factor of the 11x11 block, shared by the four (h,alpha) corners
    I iv_[11];
    for (int i = 0; i < 11; i++)
      for (int j = 0; j <= i; j++) {
        I s = R[i * 12 + j];
        for (int k = 0; k < j; k++) s += -(R[i * 12 + k] * R[j * 12 + k]);
        if (i == j) {
          if (!pos(s)) return false;
          iv_[i] = inv(isqrt(s));
        } else R[i * 12 + j] = s * iv_[j];
      }
    for (int ha = 0; ha < 4; ha++) {
      D ph_ = b.c[0] + ((ha & 1) ? 1 : -1) * b.r[0], pa = b.c[3] + ((ha & 2) ? 1 : -1) * b.r[3];
      I c0, cst, g[11], ss;
      if (sg < 0) {
        c0 = pmul(.5, sqr(I(pa)) * k16);
      } else c0 = pmul(.5, k16 * (pmul(2 * pa, I(b.c[3])) - pmul(b.c[3], I(b.c[3]))));
      I U = T.F - (I(ph_) - I(b.c[0])) * T.M + I(cut);
      cst = pmul(2, c0 - U) - tr;
      for (int j = 0; j < 11; j++) {
        g[j] = pmul(pa / 4, q[j]) - pmul(ph_, o[j]);
        if (sg < 0) g[j] += -(k16 * pmul(pa, dm[j]));
        else g[j] += -(k16 * (pmul(pa, dc[j]) + pmul(b.c[3], dm[j] - dc[j])));
      }
      for (int i = 0; i < 11; i++) {
        I s = g[i];
        for (int k = 0; k < i; k++) s += -(R[i * 12 + k] * g[k]);
        g[i] = s * iv_[i];
        ss += sqr(g[i]);
      }
      if (!pos(cst - ss)) return false;
    }
  }
  (void)M0;
  (void)LL;
  return true;
}
D tab[9][9][31];
D al0(D h, D u, D w) {
  D x = min(max(h / .1, 0.), 29.999), y = min(max(u * ph * ph * 8, 0.), 7.999), z = min(max(w * ph * 8, 0.), 7.999);
  int i = x, j = y, k = z;
  x -= i;
  y -= j;
  z -= k;
  D s = 0;
  for (int a = 0; a < 2; a++)
    for (int b = 0; b < 2; b++)
      for (int c = 0; c < 2; c++) s += (a ? x : 1 - x) * (b ? y : 1 - y) * (c ? z : 1 - z) * tab[j + b][k + c][i + a];
  return s;
}
D dT =
    .2; // tube half width; which boxes are called tube boxes is a free choice here, glue.py proves that they lie in T columns
bool tube(const Box &b) {
  D dT = b.c[2] + b.r[2] <= .3125 ? ::dT : min(::dT, .2);
  for (int k = 0; k < 8; k++) {
    D q = al0(b.c[0] + ((k & 1) ? 1 : -1) * b.r[0], b.c[1] + ((k & 2) ? 1 : -1) * b.r[1],
              b.c[2] + ((k & 4) ? 1 : -1) * b.r[2]);
    if (fabs(b.c[3] + b.r[3] - q) > dT || fabs(b.c[3] - b.r[3] - q) > dT) return false;
  }
  return true;
}
static bool alphaout(const Box &b) {
  D am = 0;
  for (int k = 0; k < 4; k++) {
    D s = 0;
    for (int i = 0; i < 12; i++)
      s += mag(pmul(b.c[1] + ((k & 1) ? 1 : -1) * b.r[1], N[i][0]) +
               pmul(b.c[2] + ((k & 2) ? 1 : -1) * b.r[2], N[i][1]) + N[i][2]);
    am = mx(am, s);
  }
  return b.c[3] - b.r[3] > am;
} // |alpha|<=sum|m_v|, convex in (u,w)
int main(int ac, char **av) {
  start();
  setupQ();
  if (ac < 6) return 1;
  {
    FILE *f = fopen(getenv("TAB") ? getenv("TAB") : "tab.txt", "r");
    if (!f) die("tab");
    for (int i = 0; i < 9; i++)
      for (int j = 0; j < 9; j++)
        for (int k = 0; k < 31; k++)
          if (fscanf(f, "%lf", &tab[i][j][k]) != 1) return 1;
  }
  D h0 = atof(av[1]), h1 = atof(av[2]);
  bool cf = av[3][0] == 'c';
  dT = atof(av[4]);
  cut = cf ? .0036 : 0;
  D tmax = ac > 6 ? atof(av[6]) : 1e9;
  D minA = .0005;
  const D U = 49. / 128, W = 5. / 8;
  D cutneed = 0;
  D hc = (h0 + h1) / 2, hr = (h1 - h0) / 2;
  {
    I c = pmul(.5, I(h0) + I(h1)), r = pmul(.5, I(h1) - I(h0));
    if (lo(c) != hi(c) || lo(r) != hi(r)) die("slab ends not exact");
  }
  vector<Box> st;
  for (int a = 0; a < 4; a++)
    for (int b = 0; b < 4; b++)
      for (int k = 0; k < 12; k++) {
        Box x;
        x.c[0] = hc;
        x.r[0] = hr;
        x.r[1] = U / 8;
        x.c[1] = x.r[1] * (2 * a + 1);
        x.r[2] = W / 8;
        x.c[2] = x.r[2] * (2 * b + 1);
        x.r[3] = .375;
        x.c[3] = .375 * (2 * k + 1);
        st.push_back(x);
      }
  {
    D V[3][2] = {{0, 0}, {U, 0}, {0, W}};
    for (auto &v : V) {
      D q = 0;
      for (int i = 0; i < 12; i++) q += mag(pmul(v[0], N[i][0]) + pmul(v[1], N[i][1]) + N[i][2]);
      if (!(q < 9)) die("alpha range");
    }
  } // the triangle lies in the hull of these corners
  vector<char> code;
  vector<int> L16, L32;
  long ok = 0, skip = 0, tot = 0, ntube = 0, ifail = 0;
  clock_t t0 = clock();
  const char *res = "OK";
  while (!st.empty()) {
    Box b = st.back();
    st.pop_back();
    if (outside(b.c[1] - b.r[1], b.c[2] - b.r[2])) {
      skip++;
      code.push_back('S');
      continue;
    }
    if (alphaout(b)) {
      skip++;
      code.push_back('A');
      continue;
    }
    if (tube(b)) {
      ntube++;
      code.push_back('T');
      continue;
    }
    tot++;
    const Test &T = teststate(b.c[0]);
    D F = T.f, M = T.m;
    D lam[12], val, z[12], worst, eff[4] = {0, 0, 0, 0};
    bool s = solve({b.c[0], b.c[1], b.c[2], b.c[3]}, F + cut, lam, val, z);
    if (s) {
      D full[12];
      memcpy(full, lam, sizeof full);
      bool done = false; // multipliers are rounded to k/2^10 if that is good enough, else to k/2^20
      for (int fine = 0; fine < 2 && !done; fine++) {
        D sc = fine ? 0x1p20 : 0x1p10;
        int l32[12];
        bool rg = true;
        for (int i = 0; i < 12; i++) {
          D k = floor(full[i] * sc + .5);
          if (!(fabs(k) < (fine ? 2e9 : 32000.))) {
            rg = false;
            break;
          }
          l32[i] = (int)k;
          lam[i] = l32[i] / sc;
        }
        if (!rg) {
          if (fine) s = false;
          continue;
        }
        if (check(b, lam, z, F, M, &worst, eff)) {
          if (cf)
            cutneed = mx(cutneed, hi((pmul(293808, inv(I(100000.))) - I(h1)) * (pmul(47228, inv(I(10000.))) - T.M)));
          if (checkI(b, lam, T)) {
            done = true;
            ok++;
            code.push_back(fine ? 'Q' : 'O');
            vector<int> &V = fine ? L32 : L16;
            V.insert(V.end(), l32, l32 + 12);
          } else ifail++;
        }
      }
      if (done) continue;
    }
    int d = 0;
    if (!s) {
      D nat[4] = {.3, 1.5, 1.5, 1};
      for (int i = 1; i < 4; i++)
        if (b.r[i] * nat[i] > b.r[d] * nat[d]) d = i;
    } else {
      D lo = 1e18, w3[4];
      for (int i = 0; i < 4; i++) {
        Box x = b;
        for (int j = 0; j < 4; j++)
          if (j != i) x.r[j] = 0;
        D ig[4];
        check(x, lam, z, F, M, &w3[i], ig);
      }
      if (worst <= -999) {
        D bu = b.r[1] * (w3[1] <= -999 ? 100 : 1), bw = b.r[2] * (w3[2] <= -999 ? 100 : 1);
        d = bu >= bw ? 1 : 2;
      } else
        for (int i = 0; i < 4; i++)
          if (w3[i] < lo) {
            lo = w3[i];
            d = i;
          }
    }
    if (fabs(b.c[3] - al0(b.c[0], b.c[1], b.c[2])) < dT + b.r[3] && (d == 1 || d == 2) && b.r[3] > 3 * b.r[d]) d = 3;
    if (b.r[3] < .004 && max(b.r[1], b.r[2]) > .0002) d = b.r[1] > b.r[2] ? 1 : 2;
    if ((b.r[3] < minA && max(b.r[1], b.r[2]) <= .0002) || tot > 9000000) {
      res = "UNDECIDED";
      printf("undecided box h %.9g u %.9g w %.9g alpha %.9g; ", b.c[0], b.c[1], b.c[2], b.c[3]);
      break;
    }
    code.push_back('0' + d);
    Box x = b;
    x.r[d] /= 2;
    x.c[d] -= x.r[d];
    st.push_back(x);
    x.c[d] += 2 * x.r[d];
    st.push_back(x);
    if ((double)(clock() - t0) / CLOCKS_PER_SEC > tmax) {
      res = "TIMEOUT";
      break;
    }
  }
  if (cf) {
    printf("cut %.6g needed %.6g; ", cut, cutneed);
    if (!(cut >= cutneed)) res = "CUT TOO SMALL";
  }
  noexceptions();
  bool good = !strcmp(res, "OK");
  printf("X [%.17g,%.17g] cut %g tube %g: %s boxes ok %ld tried %ld tube %ld skipped %ld interval-refused %ld time "
         "%.1f\n",
         h0, h1, cut, dT, res, ok, tot, ntube, skip, ifail, (double)(clock() - t0) / CLOCKS_PER_SEC);
  if (good) {
    string t = string(av[5]) + ".part";
    FILE *f = fopen(t.c_str(), "wb");
    long n[3] = {(long)code.size(), (long)L16.size(), (long)L32.size()};
    D hd[4] = {h0, h1, cut, dT};
    fwrite(hd, 8, 4, f);
    fwrite(n, 8, 3, f);
    fwrite(code.data(), 1, code.size(), f);
    for (int by = 0; by < 2; by++)
      for (int i = 0; i < 12; i++)
        for (size_t k = i; k < L16.size(); k += 12) fputc((L16[k] >> (8 * by)) & 255, f);
    for (int by = 0; by < 4; by++)
      for (int i = 0; i < 12; i++)
        for (size_t k = i; k < L32.size(); k += 12) fputc((L32[k] >> (8 * by)) & 255, f);
    fclose(f);
    rename(t.c_str(), av[5]);
  }
  return !good;
}
