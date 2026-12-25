/* cap.c -- computer-assisted proof of periodic free-fall three-body orbits.
 *
 * Krawczyk test on the full multiple-shooting system (all node states +
 * x, y, Theta at once).  Theory, with numbered statements, in notes.md.
 * State u = (d1x,d1y,d2x,d2y,v1x,v1y,v2x,v2y),
 *   d1 = r3-r2, d2 = r1-r3, d3 = r2-r1 = -(d1+d2), v = d'.
 *   d_k'' = F1+F2+F3 - 3 F_k,  F_k = d_k/|d_k|^3.
 *
 * Phase 1 (gen_*)  : NOT rigorous, makes the certificate
 * Phase 2 (chk_*)  : rigorous, reads only the certificate, one segment at a time,
 *                    in any order; every inequality is decided by arb_lt/arb_gt.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <time.h>
#include <omp.h>
#include <flint/flint.h>
#include <flint/arf.h>
#include <flint/arb.h>
#include <flint/arb_mat.h>

enum { BRAKE = 0, SYZYGY = 1, ISOSCELES = 2 };
static const char *TNAME[3] = {"brake", "syzygy", "isosceles"};

/* ------------------------------------------------------------------ */
/* certificate                                                         */
typedef struct {
    int type, idx;          /* idx: brake -> which of v2x(0)/v2y(1) is imposed; isosceles -> apex 1..3 */
    slong prec; int n;      /* working precision, Taylor length (state) */
    slong pv; int nv;       /* the same for the 8 columns of the variational equation, nv <= n */
    slong N;                /* number of segments */
    arb_t x, y, Theta;      /* centre (exact) */
    double *h;              /* h[0..N-2]; the last one is exact arb hlast */
    arb_t hlast;
    double *H, *sq, *eta;   /* complex-time radius, position radius s_q, eta[3*i+k]; index 0..N */
    arb_ptr z;              /* 8*(N+1), exact */
    arb_ptr Psi;            /* 64*(N+1), exact, row-major */
    double M[9];            /* preconditioner of the boundary block */
    double rho;             /* radius for x, y, Theta */
    double r0;              /* radius of w_i is r0*i/N */
} cert_t;

/* ------------------------------------------------------------------ */
/* Taylor coefficients of the solution and of the 8 columns of the      */
/* variational equation                                                */
typedef struct {
    int n, nv; slong pv;
    arb_ptr d[3][2], xx[3], xy[3], yy[3], rh[3], jrh[3], g[3], q[3], Gxx[3], Gxy[3], Gyy[3];
    arb_ptr D[3][2][8];
    arb_ptr F[3][2];
} ws_t;

static void ws_init(ws_t *w, const cert_t *C)
{
    int n = C->n; w->n = n; w->nv = C->nv; w->pv = C->pv; slong L = n + 3;
    for (int k = 0; k < 3; k++) {
        for (int c = 0; c < 2; c++) {
            w->d[k][c] = _arb_vec_init(L); w->F[k][c] = _arb_vec_init(L);
            for (int j = 0; j < 8; j++) w->D[k][c][j] = _arb_vec_init(L);
        }
        w->xx[k]=_arb_vec_init(L); w->xy[k]=_arb_vec_init(L); w->yy[k]=_arb_vec_init(L);
        w->rh[k]=_arb_vec_init(L); w->jrh[k]=_arb_vec_init(L);
        w->g[k]=_arb_vec_init(L); w->q[k]=_arb_vec_init(L);
        w->Gxx[k]=_arb_vec_init(L); w->Gxy[k]=_arb_vec_init(L); w->Gyy[k]=_arb_vec_init(L);
    }
}
static void ws_clear(ws_t *w)
{
    slong L = w->n + 3;
    for (int k = 0; k < 3; k++) {
        for (int c = 0; c < 2; c++) {
            _arb_vec_clear(w->d[k][c],L); _arb_vec_clear(w->F[k][c],L);
            for (int j = 0; j < 8; j++) _arb_vec_clear(w->D[k][c][j],L);
        }
        _arb_vec_clear(w->xx[k],L); _arb_vec_clear(w->xy[k],L); _arb_vec_clear(w->yy[k],L);
        _arb_vec_clear(w->rh[k],L); _arb_vec_clear(w->jrh[k],L);
        _arb_vec_clear(w->g[k],L); _arb_vec_clear(w->q[k],L);
        _arb_vec_clear(w->Gxx[k],L); _arb_vec_clear(w->Gxy[k],L); _arb_vec_clear(w->Gyy[k],L);
    }
}
/* res = sum_{j=0}^m a_j b_{m-j} */
static inline void conv(arb_t res, arb_srcptr a, arb_srcptr b, slong m, slong prec)
{ arb_dot(res, NULL, 0, a, 1, b + m, -1, m + 1, prec); }

/* g = rho^{-p2/2}, coefficient m >= 1:
   m rho_0 g_m = - sum_{j=1}^m ( m + (p2/2 - 1) j ) rho_j g_{m-j} */
static void powrec(arb_ptr g, arb_srcptr rh, arb_srcptr jrh, int p2, slong m, const arb_t irho0, slong prec)
{
    arb_t a, b; arb_init(a); arb_init(b);
    arb_dot(a, NULL, 0, rh + 1, 1, g + m - 1, -1, m, prec);
    arb_dot(b, NULL, 0, jrh + 1, 1, g + m - 1, -1, m, prec);
    arb_mul_si(a, a, 2*m, prec); arb_addmul_si(a, b, p2 - 2, prec);
    arb_mul(a, a, irho0, prec); arb_div_si(a, a, -2*m, prec);
    arb_set(g + m, a);
    arb_clear(a); arb_clear(b);
}

/* z: 8 state balls; Psi: 64 (row-major) or NULL.
   Fills coefficients d_0..d_n (positions), hence velocity coefficients 0..n-1;
   the columns get coefficients 0..nv at precision pv */
static void taylor(ws_t *w, arb_srcptr z, arb_srcptr Psi, slong prec)
{
    int n = w->n, nc = Psi ? 8 : 0, nc0 = nc; slong pv = w->pv;
    arb_t t, ir[3], S; arb_init(t); arb_init(S);
    for (int k = 0; k < 3; k++) arb_init(ir[k]);
    for (int c = 0; c < 2; c++) {
        for (int k = 0; k < 2; k++) {
            arb_set(w->d[k][c] + 0, z + 2*k + c); arb_set(w->d[k][c] + 1, z + 4 + 2*k + c);
            for (int j = 0; j < nc; j++) {
                arb_set(w->D[k][c][j] + 0, Psi + 8*(2*k + c) + j);
                arb_set(w->D[k][c][j] + 1, Psi + 8*(4 + 2*k + c) + j);
            }
        }
        for (int m = 0; m < 2; m++) {
            arb_add(w->d[2][c] + m, w->d[0][c] + m, w->d[1][c] + m, prec); arb_neg(w->d[2][c] + m, w->d[2][c] + m);
            for (int j = 0; j < nc; j++) {
                arb_add(w->D[2][c][j] + m, w->D[0][c][j] + m, w->D[1][c][j] + m, prec);
                arb_neg(w->D[2][c][j] + m, w->D[2][c][j] + m);
            }
        }
    }
    for (slong m = 0; m + 2 <= n; m++) {
        nc = m + 2 <= w->nv ? nc0 : 0;
        for (int k = 0; k < 3; k++) {
            arb_ptr X = w->d[k][0], Y = w->d[k][1];
            conv(w->xx[k] + m, X, X, m, prec); conv(w->xy[k] + m, X, Y, m, prec); conv(w->yy[k] + m, Y, Y, m, prec);
            arb_add(w->rh[k] + m, w->xx[k] + m, w->yy[k] + m, prec);
            arb_mul_si(w->jrh[k] + m, w->rh[k] + m, m, prec);
            if (m == 0) {
                arb_inv(ir[k], w->rh[k], prec);
                arb_rsqrt(t, w->rh[k], prec);
                arb_mul(w->g[k], t, ir[k], prec); arb_mul(w->q[k], w->g[k], ir[k], prec);
            } else {
                powrec(w->g[k], w->rh[k], w->jrh[k], 3, m, ir[k], prec);
                if (nc) powrec(w->q[k], w->rh[k], w->jrh[k], 5, m, ir[k], pv);
            }
            conv(w->F[k][0] + m, w->g[k], X, m, prec); conv(w->F[k][1] + m, w->g[k], Y, m, prec);
            if (nc) {  /* DF = g I - 3 q d d^T */
                conv(t, w->q[k], w->xx[k], m, pv); arb_mul_si(t, t, -3, pv); arb_add(w->Gxx[k] + m, t, w->g[k] + m, pv);
                conv(t, w->q[k], w->yy[k], m, pv); arb_mul_si(t, t, -3, pv); arb_add(w->Gyy[k] + m, t, w->g[k] + m, pv);
                conv(t, w->q[k], w->xy[k], m, pv); arb_mul_si(w->Gxy[k] + m, t, -3, pv);
            }
        }
        for (int c = 0; c < 2; c++) {
            arb_add(S, w->F[0][c] + m, w->F[1][c] + m, prec); arb_add(S, S, w->F[2][c] + m, prec);
            for (int k = 0; k < 2; k++) {
                arb_set(t, S); arb_submul_si(t, w->F[k][c] + m, 3, prec);
                arb_div_si(w->d[k][c] + m + 2, t, (m + 1)*(m + 2), prec);
            }
            arb_add(w->d[2][c] + m + 2, w->d[0][c] + m + 2, w->d[1][c] + m + 2, prec);
            arb_neg(w->d[2][c] + m + 2, w->d[2][c] + m + 2);
        }
        for (int j = 0; j < nc; j++) {
            arb_t f[3][2]; for (int k = 0; k < 3; k++) for (int c = 0; c < 2; c++) arb_init(f[k][c]);
            for (int k = 0; k < 3; k++) {
                conv(f[k][0], w->Gxx[k], w->D[k][0][j], m, pv);
                arb_dot(f[k][0], f[k][0], 0, w->Gxy[k], 1, w->D[k][1][j] + m, -1, m + 1, pv);
                conv(f[k][1], w->Gxy[k], w->D[k][0][j], m, pv);
                arb_dot(f[k][1], f[k][1], 0, w->Gyy[k], 1, w->D[k][1][j] + m, -1, m + 1, pv);
            }
            for (int c = 0; c < 2; c++) {
                arb_add(S, f[0][c], f[1][c], pv); arb_add(S, S, f[2][c], pv);
                for (int k = 0; k < 2; k++) {
                    arb_set(t, S); arb_submul_si(t, f[k][c], 3, pv);
                    arb_div_si(w->D[k][c][j] + m + 2, t, (m + 1)*(m + 2), pv);
                }
                arb_add(w->D[2][c][j] + m + 2, w->D[0][c][j] + m + 2, w->D[1][c][j] + m + 2, pv);
                arb_neg(w->D[2][c][j] + m + 2, w->D[2][c][j] + m + 2);
            }
            for (int k = 0; k < 3; k++) for (int c = 0; c < 2; c++) arb_clear(f[k][c]);
        }
    }
    arb_clear(t); arb_clear(S); for (int k = 0; k < 3; k++) arb_clear(ir[k]);
}
/* p = sum_{m=0}^n c_m h^m, v = sum_{m=0}^{n-1} (m+1) c_{m+1} h^m */
static void evalpv(arb_t p, arb_t v, arb_srcptr c, int n, const arb_t h, slong prec)
{
    arb_t P, V; arb_init(P); arb_init(V);
    for (int m = n; m >= 0; m--) {
        arb_mul(V, V, h, prec); arb_add(V, V, P, prec);
        arb_mul(P, P, h, prec); arb_add(P, P, c + m, prec);
    }
    arb_set(p, P); arb_set(v, V); arb_clear(P); arb_clear(V);
}
static void segment_poly(ws_t *w, arb_ptr zend, arb_ptr W, arb_srcptr z, arb_srcptr Psi, const arb_t h, slong prec)
{
    taylor(w, z, Psi, prec);
    for (int k = 0; k < 2; k++) for (int c = 0; c < 2; c++) {
        evalpv(zend + 2*k + c, zend + 4 + 2*k + c, w->d[k][c], w->n, h, prec);
        if (Psi) for (int j = 0; j < 8; j++)
            evalpv(W + 8*(2*k + c) + j, W + 8*(4 + 2*k + c) + j, w->D[k][c][j], w->nv, h, w->pv);
    }
}

/* ------------------------------------------------------------------ */
/* vector field and boundary functions in ball arithmetic               */
static void accel(arb_ptr a /*4*/, arb_srcptr z, slong prec)
{
    arb_t f[3][2], r, t, d[2], S; arb_init(r); arb_init(t); arb_init(d[0]); arb_init(d[1]); arb_init(S);
    for (int k = 0; k < 3; k++) {
        for (int c = 0; c < 2; c++) {
            arb_init(f[k][c]);
            if (k < 2) arb_set(d[c], z + 2*k + c); else { arb_add(d[c], z + c, z + 2 + c, prec); arb_neg(d[c], d[c]); }
        }
        arb_sqr(r, d[0], prec); arb_sqr(t, d[1], prec); arb_add(r, r, t, prec);
        arb_rsqrt(t, r, prec); arb_div(t, t, r, prec);
        for (int c = 0; c < 2; c++) arb_mul(f[k][c], t, d[c], prec);
    }
    for (int c = 0; c < 2; c++) {
        arb_add(S, f[0][c], f[1][c], prec); arb_add(S, S, f[2][c], prec);
        for (int k = 0; k < 2; k++) { arb_set(a + 2*k + c, S); arb_submul_si(a + 2*k + c, f[k][c], 3, prec); }
    }
    for (int k = 0; k < 3; k++) for (int c = 0; c < 2; c++) arb_clear(f[k][c]);
    arb_clear(r); arb_clear(t); arb_clear(d[0]); arb_clear(d[1]); arb_clear(S);
}
/* three boundary functions Gam (3) and gradient dGam (3x8).
   Bilinear ones: A.B or A x B with A = sum a_l e_l, B = sum b_l e_l over e = (d1,d2,v1,v2) */
typedef struct { int cross; int a[4], b[4]; } bil_t;
static void bil_eval(arb_t G, arb_ptr dG, const bil_t *q, arb_srcptr z, slong prec)
{
    arb_t A[2], B[2], t; arb_init(t);
    for (int c = 0; c < 2; c++) {
        arb_init(A[c]); arb_init(B[c]);
        for (int l = 0; l < 4; l++) { arb_addmul_si(A[c], z + 2*l + c, q->a[l], prec); arb_addmul_si(B[c], z + 2*l + c, q->b[l], prec); }
    }
    _arb_vec_zero(dG, 8);
    if (!q->cross) {
        arb_mul(G, A[0], B[0], prec); arb_addmul(G, A[1], B[1], prec);
        for (int l = 0; l < 4; l++) for (int c = 0; c < 2; c++) {
            arb_addmul_si(dG + 2*l + c, B[c], q->a[l], prec); arb_addmul_si(dG + 2*l + c, A[c], q->b[l], prec); }
    } else {
        arb_mul(G, A[0], B[1], prec); arb_submul(G, A[1], B[0], prec);
        for (int l = 0; l < 4; l++) {
            arb_addmul_si(dG + 2*l + 0, B[1], q->a[l], prec);  arb_addmul_si(dG + 2*l + 1, B[0], -q->a[l], prec);
            arb_addmul_si(dG + 2*l + 1, A[0], q->b[l], prec);  arb_addmul_si(dG + 2*l + 0, A[1], -q->b[l], prec);
        }
    }
    for (int c = 0; c < 2; c++) { arb_clear(A[c]); arb_clear(B[c]); } arb_clear(t);
}
/* d_k as combination of (d1,d2): */
static const int DK[3][2] = {{1,0},{0,1},{-1,-1}};
static void boundary(arb_ptr G, arb_ptr dG, int type, int idx, arb_srcptr z, slong prec)
{
    if (type == BRAKE) {
        int comp[3] = {4, 5, 6 + idx};
        _arb_vec_zero(dG, 24);
        for (int i = 0; i < 3; i++) { arb_set(G + i, z + comp[i]); arb_one(dG + 8*i + comp[i]); }
        return;
    }
    bil_t q[3]; memset(q, 0, sizeof q);
    if (type == SYZYGY) {          /* d1 x d2, d1.v1, d1.v2 */
        q[0].cross = 1; q[0].a[0] = 1; q[0].b[1] = 1;
        q[1].a[0] = 1; q[1].b[2] = 1;
        q[2].a[0] = 1; q[2].b[3] = 1;
    } else {                       /* b = d_k, a = d_{k+1}-d_{k+2}:  a.b, b.b', a.a' */
        int k = idx - 1, i = (k + 1) % 3, j = (k + 2) % 3;
        for (int l = 0; l < 2; l++) {
            int bb = DK[k][l], aa = DK[i][l] - DK[j][l];
            q[0].a[l] = aa; q[0].b[l] = bb;
            q[1].a[l] = bb; q[1].b[2 + l] = bb;
            q[2].a[l] = aa; q[2].b[2 + l] = aa;
        }
    }
    for (int i = 0; i < 3; i++) bil_eval(G + i, dG + 8*i, &q[i], z, prec);
}

/* ------------------------------------------------------------------ */
/* Phase 1: a-priori parameters in double (nothing here is trusted)     */
static void norms(arb_srcptr z, double r[3], double V[3])
{
    double e[8]; for (int i = 0; i < 8; i++) e[i] = arf_get_d(arb_midref(z + i), ARF_RND_NEAR);
    /* d3 in high precision, close pairs cancel */
    arb_t t; arb_init(t);
    double d3[4]; for (int c = 0; c < 4; c++) { int o = c < 2 ? c : c + 2; arb_add(t, z + o, z + o + 2, 128); d3[c] = arf_get_d(arb_midref(t), ARF_RND_NEAR); }
    arb_clear(t);
    r[0] = hypot(e[0], e[1]); r[1] = hypot(e[2], e[3]); r[2] = hypot(d3[0], d3[1]);
    V[0] = hypot(e[4], e[5]); V[1] = hypot(e[6], e[7]); V[2] = hypot(d3[2], d3[3]);
}
#define EPSQ 0.01
static int tryH(double H, const double r[3], const double V[3], double eta[3])
{
    double rm = fmin(r[0], fmin(r[1], r[2])), sq = EPSQ*rm, sv = sq/H, s2 = sqrt(2.0);
    double sg[3] = {s2*sq, s2*sq, 2*s2*sq}, tau[3] = {s2*sv, s2*sv, 2*s2*sv};
    eta[0] = eta[1] = eta[2] = 0;
    for (int it = 0, final = 0; it < 200; it++) {
        double B[3], S = 0, dm = 0; int strict = 1;
        for (int k = 0; k < 3; k++) {
            double u = 1 - 2*eta[k] - eta[k]*eta[k]; if (u <= 0.05) return 0;
            B[k] = (1 + eta[k])/(u*sqrt(u))/(r[k]*r[k]); S += B[k];
        }
        for (int k = 0; k < 3; k++) {
            double e = (sg[k] + H*(V[k] + tau[k]) + 0.5*H*H*(S + B[k]))/r[k];
            dm = fmax(dm, fabs(e - eta[k])); if (!(e < eta[k]*(1 - 1e-7))) strict = 0; if (!final) eta[k] = e;
            if (e > 0.41) return 0;
        }
        if (final) return strict;          /* (S2) holds with room at the inflated eta */
        if (dm < 1e-6) { for (int k = 0; k < 3; k++) eta[k] = eta[k]*(1 + 1e-4) + 1e-5; final = 1; }
    }
    return 0;
}
static double gen_apriori(arb_srcptr z, double *sq, double eta[3])
{
    double r[3], V[3], e[3]; norms(z, r, V);
    double rm = fmin(r[0], fmin(r[1], r[2])), lo = 1e-3*pow(rm, 1.5), hi = 10*pow(rm, 1.5) + 1;
    while (!tryH(lo, r, V, e)) lo /= 2;
    for (int i = 0; i < 40; i++) { double m = sqrt(lo*hi); if (tryH(m, r, V, e)) lo = m; else hi = m; }
    for (int i = 0; i < 20; i++) { lo *= 0.99; if (tryH(lo, r, V, eta)) break; } *sq = EPSQ*rm; return lo;
}

static void cert_init(cert_t *C) { memset(C, 0, sizeof *C); arb_init(C->x); arb_init(C->y); arb_init(C->Theta); arb_init(C->hlast); }
static void cert_free_nodes(cert_t *C)
{
    if (C->z) { _arb_vec_clear(C->z, 8*(C->N + 1)); _arb_vec_clear(C->Psi, 64*(C->N + 1)); free(C->h); free(C->H); free(C->sq); free(C->eta); C->z = NULL; }
}
static void mid(arb_t a) { mag_zero(arb_radref(a)); }

/* integrate from the centre and store nodes; q = h/H */
static slong MAXN = 100000;
static void gen_nodes(cert_t *C, double q)
{
    cert_free_nodes(C);
    slong cap = 4096, prec = C->prec, i;
    ws_t w; ws_init(&w, C);
    C->z = _arb_vec_init(8*cap); C->Psi = _arb_vec_init(64*cap);
    C->h = malloc(cap*sizeof(double)); C->H = malloc(cap*sizeof(double)); C->sq = malloc(cap*sizeof(double)); C->eta = malloc(3*cap*sizeof(double));
    arb_one(C->z); arb_set_d(C->z + 2, 0.5); arb_sub(C->z + 2, C->x, C->z + 2, ARF_PREC_EXACT); arb_set(C->z + 3, C->y);
    for (int a = 0; a < 8; a++) arb_one(C->Psi + 9*a);
    arb_t left, h; arb_init(left); arb_init(h); arb_set(left, C->Theta);
    arb_ptr zz = _arb_vec_init(8), W = _arb_vec_init(64);
    for (i = 0; ; i++) {
        C->H[i] = gen_apriori(C->z + 8*i, C->sq + i, C->eta + 3*i);
        double hh = C->H[i]*q; int last = arf_cmp_d(arb_midref(left), hh) <= 0;
        if (last) { arb_set(C->hlast, left); C->h[i] = arf_get_d(arb_midref(left), ARF_RND_NEAR); }
        else { double rem = arf_get_d(arb_midref(left), ARF_RND_DOWN); if (rem < 2*hh) hh = rem*0.5; C->h[i] = hh; }
        if (last) arb_set(h, C->hlast); else { arb_set_d(h, C->h[i]); arb_sub(left, left, h, ARF_PREC_EXACT); }
        segment_poly(&w, zz, W, C->z + 8*i, C->Psi + 64*i, h, prec);
        if (i + 2 > cap) {
            slong nc = cap*2;
            C->z = realloc(C->z, 8*nc*sizeof(arb_struct)); C->Psi = realloc(C->Psi, 64*nc*sizeof(arb_struct));
            for (slong a = 8*cap; a < 8*nc; a++) arb_init(C->z + a);
            for (slong a = 64*cap; a < 64*nc; a++) arb_init(C->Psi + a);
            C->h = realloc(C->h, nc*sizeof(double)); C->H = realloc(C->H, nc*sizeof(double)); C->sq = realloc(C->sq, nc*sizeof(double)); C->eta = realloc(C->eta, 3*nc*sizeof(double));
            cap = nc;
        }
        for (int a = 0; a < 8; a++) { arb_set(C->z + 8*(i+1) + a, zz + a); mid(C->z + 8*(i+1) + a); }
        for (int a = 0; a < 64; a++) { arb_set(C->Psi + 64*(i+1) + a, W + a); mid(C->Psi + 64*(i+1) + a); }
        if (last) { i++; break; }
        if (i > MAXN || !(C->H[i] > 1e-30)) { printf("  NOT_PROVED: step limit reached at i=%ld, H=%g (collision?)\n", (long)i, C->H[i]); exit(3); }
    }
    C->N = i;
    for (slong a = 8*(i+1); a < 8*cap; a++) arb_clear(C->z + a);
    for (slong a = 64*(i+1); a < 64*cap; a++) arb_clear(C->Psi + a);
    C->H[i] = gen_apriori(C->z + 8*i, C->sq + i, C->eta + 3*i);
    _arb_vec_clear(zz, 8); _arb_vec_clear(W, 64); arb_clear(left); arb_clear(h); ws_clear(&w);
}
/* Jacobian of the end condition wrt (x,y,Theta) at the centre, residual, Newton correction */
static int gen_newton(cert_t *C, arb_ptr corr, double *Kw)
{
    slong prec = C->prec; arb_ptr zN = C->z + 8*C->N, PN = C->Psi + 64*C->N;
    arb_ptr G = _arb_vec_init(3), dG = _arb_vec_init(24), f = _arb_vec_init(8);
    if (C->type == BRAKE) { /* impose the component whose omission is safe: coefficient of the other one is (d1+2 d2) */
        double e[4]; for (int a = 0; a < 4; a++) e[a] = arf_get_d(arb_midref(zN + a), ARF_RND_NEAR);
        /* v2y follows if (d1+2d2)_x != 0 ; v2x follows if (d1+2d2)_y != 0 */
        C->idx = fabs(e[0] + 2*e[2]) >= fabs(e[1] + 2*e[3]) ? 0 : 1;
    }
    if (C->type == ISOSCELES && C->idx == 0) { /* guess the apex: the two sides at body k are |d_{k+1}|, |d_{k+2}| */
        double r[3], V[3], bd = INFINITY; norms(zN, r, V);
        for (int k = 0; k < 3; k++) { double e = fabs(r[(k+1)%3] - r[(k+2)%3]); if (e < bd) { bd = e; C->idx = k + 1; } }
    }
    boundary(G, dG, C->type, C->idx, zN, prec);
    for (int a = 0; a < 4; a++) arb_set(f + a, zN + 4 + a);
    accel(f + 4, zN, prec);
    arb_mat_t J, Ji, R, X; arb_mat_init(J, 3, 3); arb_mat_init(Ji, 3, 3); arb_mat_init(R, 3, 1); arb_mat_init(X, 3, 1);
    for (int i = 0; i < 3; i++) {
        arb_dot(arb_mat_entry(J, i, 0), NULL, 0, dG + 8*i, 1, PN + 2, 8, 8, prec);
        arb_dot(arb_mat_entry(J, i, 1), NULL, 0, dG + 8*i, 1, PN + 3, 8, 8, prec);
        arb_dot(arb_mat_entry(J, i, 2), NULL, 0, dG + 8*i, 1, f, 1, 8, prec);
        arb_set(arb_mat_entry(R, i, 0), G + i);
    }
    int ok = arb_mat_inv(Ji, J, prec);
    if (ok) {
        arb_mat_mul(X, Ji, R, prec);
        for (int i = 0; i < 3; i++) { arb_neg(corr + i, arb_mat_entry(X, i, 0)); mid(corr + i); }
        for (int i = 0; i < 9; i++) C->M[i] = arf_get_d(arb_midref(arb_mat_entry(Ji, i/3, i%3)), ARF_RND_NEAR);
        double best = 0; arb_t t; arb_init(t);
        for (int i = 0; i < 3; i++) { double s = 0;
            for (int m = 0; m < 8; m++) { double e = 0;
                for (int l = 0; l < 3; l++) { arb_dot(t, NULL, 0, dG + 8*l, 1, PN + m, 8, 8, prec); e += C->M[3*i + l]*arf_get_d(arb_midref(t), ARF_RND_NEAR); }
                s += fabs(e); }
            best = fmax(best, s); }
        *Kw = best; arb_clear(t);
    }
    arb_mat_clear(J); arb_mat_clear(Ji); arb_mat_clear(R); arb_mat_clear(X);
    _arb_vec_clear(G, 3); _arb_vec_clear(dG, 24); _arb_vec_clear(f, 8);
    return ok;
}

/* ------------------------------------------------------------------ */
/* Phase 2: rigorous                                                    */
typedef struct {
    int ok;                /* all checks of this segment */
    int why;               /* first failed check */
    int moving;            /* some |v_k| > 0 on the whole segment */
    int sgn[4];            /* sign of the 4 acceleration components on the segment tube, 0 = unknown */
    double margin;         /* (bound on K row)/(radius) */
    double dmin[3];        /* rigorous lower bounds of |d_k| on the real segment */
} segres_t;

typedef struct { arb_t s[8], B[8], H, A[3], tau[3], sig[3], r[3], V[3]; } apri_t;
static void apri_init(apri_t *a) { arb_init(a->H); for (int i=0;i<8;i++){arb_init(a->s[i]);arb_init(a->B[i]);} for(int k=0;k<3;k++){arb_init(a->A[k]);arb_init(a->tau[k]);arb_init(a->sig[k]);arb_init(a->r[k]);arb_init(a->V[k]);} }
static void apri_clear(apri_t *a) { arb_clear(a->H); for (int i=0;i<8;i++){arb_clear(a->s[i]);arb_clear(a->B[i]);} for(int k=0;k<3;k++){arb_clear(a->A[k]);arb_clear(a->tau[k]);arb_clear(a->sig[k]);arb_clear(a->r[k]);arb_clear(a->V[k]);} }

/* Lemma S (notes.md): decide hypotheses (S1)-(S3) for centre z, radii H, s_q, s_v = s_q/H, eta.  Returns 1 iff proved. */
static int chk_apriori(apri_t *P, arb_srcptr z, double Hd, double sqd, const double *etad)
{
    slong pr = 128; int ok = 1;
    if (!(isfinite(Hd) && Hd > 0 && isfinite(sqd) && sqd > 0)) return 0;
    arb_t s2, sv, sq, t, u, S, k3[3], eta; arb_init(s2); arb_init(sv); arb_init(sq); arb_init(t); arb_init(u); arb_init(S); arb_init(eta);
    for (int k = 0; k < 3; k++) arb_init(k3[k]);
    arb_set_d(P->H, Hd); arb_set_d(sq, sqd); arb_div(sv, sq, P->H, pr); arb_sqrt_ui(s2, 2, pr);
    for (int i = 0; i < 4; i++) { arb_set(P->s[i], sq); arb_set(P->s[4 + i], sv); }
    for (int k = 0; k < 3; k++) {
        arb_t c[4]; for (int i = 0; i < 4; i++) arb_init(c[i]);
        for (int i = 0; i < 2; i++) for (int l = 0; l < 2; l++) {          /* c[0..1] = d_k, c[2..3] = v_k */
            arb_addmul_si(c[i], z + 2*l + i, DK[k][l], ARF_PREC_EXACT); arb_addmul_si(c[2 + i], z + 4 + 2*l + i, DK[k][l], ARF_PREC_EXACT); }
        arb_sqr(t, c[0], pr); arb_addmul(t, c[1], c[1], pr); arb_sqrt(P->r[k], t, pr);
        arb_sqr(t, c[2], pr); arb_addmul(t, c[3], c[3], pr); arb_sqrt(P->V[k], t, pr);
        for (int i = 0; i < 4; i++) arb_clear(c[i]);
        ok &= arb_is_positive(P->r[k]);
        arb_mul_ui(P->sig[k], s2, k == 2 ? 2 : 1, pr); arb_mul(P->tau[k], P->sig[k], sv, pr); arb_mul(P->sig[k], P->sig[k], sq, pr);
        /* (S1) 0 < eta, 1 - 2 eta - eta^2 > 0 ; kappa/r^2 */
        ok &= isfinite(etad[k]) && etad[k] > 0;
        arb_set_d(eta, etad[k]); arb_mul_ui(t, eta, 2, pr); arb_addmul(t, eta, eta, pr); arb_sub_ui(t, t, 1, pr); arb_neg(t, t);
        ok &= arb_is_positive(t);
        if (!ok) break;
        arb_sqrt(u, t, pr); arb_mul(u, u, t, pr); arb_mul(u, u, P->r[k], pr); arb_mul(u, u, P->r[k], pr);
        arb_add_ui(t, eta, 1, pr); arb_div(k3[k], t, u, pr); arb_add(S, S, k3[k], pr);
    }
    if (ok) for (int k = 0; k < 3; k++) {
        arb_add(P->A[k], S, k3[k], pr);
        /* (S2) sigma + H (V + tau) + H^2 A/2 < eta r */
        arb_add(t, P->V[k], P->tau[k], pr); arb_mul(t, t, P->H, pr); arb_add(t, t, P->sig[k], pr);
        arb_mul(u, P->A[k], P->H, pr); arb_mul(u, u, P->H, pr); arb_mul_2exp_si(u, u, -1); arb_add(t, t, u, pr);
        arb_set_d(eta, etad[k]); arb_mul(eta, eta, P->r[k], pr);
        ok &= arb_lt(t, eta);
        if (k < 2) {   /* B_j: bounds for |Phi_j - z_j| on the polydisc */
            arb_mul(u, P->A[k], P->H, pr); arb_add(u, u, P->tau[k], pr);
            for (int c = 0; c < 2; c++) { arb_set(P->B[2*k + c], eta); arb_set(P->B[4 + 2*k + c], u); }
        }
    }
    arb_clear(s2); arb_clear(sv); arb_clear(sq); arb_clear(t); arb_clear(u); arb_clear(S); arb_clear(eta); for (int k = 0; k < 3; k++) arb_clear(k3[k]);
    return ok;
}
/* kinetic / distance information on the real time interval |t| <= h (h ball, upper bound used) */
static void chk_tube(segres_t *R, const apri_t *P, arb_srcptr z, const arb_t h)
{
    slong pr = 128; arb_t t, u, b[3]; arb_init(t); arb_init(u);
    R->moving = 0;
    for (int k = 0; k < 3; k++) {
        arb_init(b[k]);
        arb_mul(t, P->A[k], h, pr); arb_add(t, t, P->tau[k], pr);
        if (arb_gt(P->V[k], t)) R->moving = 1;
        arb_mul(t, P->A[k], h, pr); arb_mul_2exp_si(t, t, -1); arb_add(t, t, P->V[k], pr); arb_add(t, t, P->tau[k], pr);
        arb_mul(t, t, h, pr); arb_add(b[k], t, P->sig[k], pr);       /* |d_k(t) - dhat_k| <= b_k */
        arb_sub(u, P->r[k], b[k], pr);
        arf_t lo; arf_init(lo); arb_get_lbound_arf(lo, u, 64); R->dmin[k] = arf_get_d(lo, ARF_RND_FLOOR); arf_clear(lo);
    }
    /* acceleration signs on the tube; needs |d_k - dhat_k| <= b_k for k = 1,2,3 : use separate enclosures per pair */
    arb_t f[3][2], d[2], r, S;  arb_init(d[0]); arb_init(d[1]); arb_init(r); arb_init(S);
    int fin = 1;
    for (int k = 0; k < 3; k++) {
        for (int c = 0; c < 2; c++) { arb_init(f[k][c]); arb_zero(d[c]);
            for (int l = 0; l < 2; l++) arb_addmul_si(d[c], z + 2*l + c, DK[k][l], ARF_PREC_EXACT);
            arb_add_error(d[c], b[k]); }
        arb_sqr(r, d[0], pr); arb_sqr(t, d[1], pr); arb_add(r, r, t, pr);
        if (!arb_is_positive(r)) { fin = 0; continue; }
        arb_rsqrt(t, r, pr); arb_div(t, t, r, pr);
        for (int c = 0; c < 2; c++) arb_mul(f[k][c], t, d[c], pr);
    }
    for (int c = 0; c < 2; c++) for (int k = 0; k < 2; k++) {
        R->sgn[2*k + c] = 0; if (!fin) continue;
        arb_add(S, f[0][c], f[1][c], pr); arb_add(S, S, f[2][c], pr); arb_submul_si(S, f[k][c], 3, pr);
        R->sgn[2*k + c] = arb_is_positive(S) ? 1 : arb_is_negative(S) ? -1 : 0;
    }
    for (int k = 0; k < 3; k++) { arb_clear(b[k]); arb_clear(f[k][0]); arb_clear(f[k][1]); }
    arb_clear(t); arb_clear(u); arb_clear(d[0]); arb_clear(d[1]); arb_clear(r); arb_clear(S);
}
static void w_radius(arb_t r, const cert_t *C, slong i, slong pr) { arb_set_d(r, C->r0); arb_mul_si(r, r, i, pr); arb_div_si(r, r, C->N, pr); }
/* theta-box radii: theta = iota dp + w_i */
static void theta_radius(arb_ptr th, const cert_t *C, slong i, slong pr)
{
    arb_t r; arb_init(r); w_radius(r, C, i, pr);
    for (int m = 0; m < 8; m++) arb_set(th + m, r);
    arb_set_d(r, C->rho); arb_add(th + 2, th + 2, r, pr); arb_add(th + 3, th + 3, r, pr);
    arb_clear(r);
}

static void chk_segment(segres_t *R, const cert_t *C, slong i, ws_t *w)
{
    slong prec = C->prec, pr = 128;
    memset(R, 0, sizeof *R);
    arb_srcptr z = C->z + 8*i, Z1 = z + 8, Ps = C->Psi + 64*i, Ps1 = Ps + 64;
    apri_t P; apri_init(&P);
    arb_t h, q, rem, remv, t, u; arb_init(h); arb_init(q); arb_init(rem); arb_init(remv); arb_init(t); arb_init(u);
    arb_ptr e = _arb_vec_init(8), W = _arb_vec_init(64), th = _arb_vec_init(8), De = _arb_vec_init(8), aPs = _arb_vec_init(64), colS = _arb_vec_init(8);
    arb_mat_t MP, MPi, MW, ME, MQ, MR; arb_mat_init(MP,8,8); arb_mat_init(MPi,8,8); arb_mat_init(MW,8,8); arb_mat_init(MQ,8,8); arb_mat_init(ME,8,1); arb_mat_init(MR,8,1);
    int ok = 0;
    if (i == C->N - 1) arb_set(h, C->hlast); else arb_set_d(h, C->h[i]);
    R->why = 1; if (!arb_is_positive(h) || !arb_is_exact(h)) goto done;
    R->why = 2; if (!chk_apriori(&P, z, C->H[i], C->sq[i], C->eta + 3*i)) goto done;
    R->why = 3; arb_div(q, h, P.H, pr); arb_set_d(t, 0.999); if (!arb_lt(q, t)) goto done;
    chk_tube(R, &P, z, h);
    /* rem = q^n/(1-q), remv = q^nv/(1-q) */
    arb_sub_ui(t, q, 1, pr); arb_neg(t, t);
    arb_pow_ui(rem, q, C->n, pr); arb_div(rem, rem, t, pr);
    arb_pow_ui(remv, q, C->nv, pr); arb_div(remv, remv, t, pr);
    theta_radius(th, C, i, pr);
    for (int a = 0; a < 64; a++) arb_abs(aPs + a, Ps + a);
    R->why = 4;   /* Delta_l <= s_l/2 */
    for (int l = 0; l < 8; l++) { arb_dot(De + l, NULL, 0, aPs + 8*l, 1, th, 1, 8, pr); arb_mul_2exp_si(t, P.s[l], -1); if (!arb_lt(De + l, t)) goto done; }
    segment_poly(w, e, W, z, Ps, h, prec);
    /* colS_m = sum_k |Psi|_{km}/s_k ;  sigD = sum_l Delta_l/s_l */
    arb_zero(u); for (int l = 0; l < 8; l++) { arb_div(t, De + l, P.s[l], pr); arb_add(u, u, t, pr); }
    arb_mul_2exp_si(u, u, 3); arb_add(u, u, remv, pr);                /* 8 sum Delta_l/s_l + remv */
    for (int m = 0; m < 8; m++) for (int k = 0; k < 8; k++) { arb_div(t, aPs + 8*k + m, P.s[k], pr); arb_add(colS + m, colS + m, t, pr); }
    for (int j = 0; j < 8; j++) {
        arb_mul(t, P.B[j], rem, pr); arb_add_error(e + j, t); arb_sub(e + j, e + j, Z1 + j, prec);
        arb_set(arb_mat_entry(ME, j, 0), e + j);
        for (int m = 0; m < 8; m++) { arb_mul(t, P.B[j], u, pr); arb_mul(t, t, colS + m, pr); arb_add_error(W + 8*j + m, t); arb_set(arb_mat_entry(MW, j, m), W + 8*j + m); }
    }
    for (int j = 0; j < 8; j++) for (int m = 0; m < 8; m++) { arb_set(arb_mat_entry(MP, j, m), Ps1 + 8*j + m); if (!arb_is_exact(Ps1 + 8*j + m)) { R->why = 5; goto done; } }
    R->why = 6; if (!arb_mat_inv(MPi, MP, prec)) goto done;
    arb_mat_mul(MR, MPi, ME, prec); arb_mat_mul(MQ, MPi, MW, prec);
    for (int j = 0; j < 8; j++) arb_sub_ui(arb_mat_entry(MQ, j, j), arb_mat_entry(MQ, j, j), 1, prec);
    ok = 1; R->why = 7;
    { arb_t ri, r1, b; arb_init(ri); arb_init(r1); arb_init(b); w_radius(ri, C, i, pr); w_radius(r1, C, i + 1, pr);
      for (int j = 0; j < 8; j++) {
        arb_abs(b, arb_mat_entry(MR, j, 0));
        for (int m = 0; m < 8; m++) { arb_abs(t, arb_mat_entry(MQ, j, m)); arb_addmul(b, t, th + m, pr); }
        /* need  b + r_i < r_{i+1} */
        arb_add(t, b, ri, pr); if (!arb_lt(t, r1)) ok = 0;
        arb_sub(t, r1, ri, pr); arb_div(t, b, t, pr); arf_t ub; arf_init(ub); arb_get_ubound_arf(ub, t, 30); double mm = arf_get_d(ub, ARF_RND_CEIL); arf_clear(ub);
        if (!(mm <= R->margin)) R->margin = mm;
      } arb_clear(ri); arb_clear(r1); arb_clear(b); }
    if (ok) R->why = 0;
done:
    R->ok = ok;
    arb_mat_clear(MP); arb_mat_clear(MPi); arb_mat_clear(MW); arb_mat_clear(MQ); arb_mat_clear(ME); arb_mat_clear(MR);
    _arb_vec_clear(e,8); _arb_vec_clear(W,64); _arb_vec_clear(th,8); _arb_vec_clear(De,8); _arb_vec_clear(aPs,64); _arb_vec_clear(colS,8);
    arb_clear(h); arb_clear(q); arb_clear(rem); arb_clear(remv); arb_clear(t); arb_clear(u); apri_clear(&P);
}

/* boundary block: K row for (dx,dy,dTheta), nondegeneracy; R gets tube info for |t| <= rho at the last node */
static int chk_end(segres_t *R, double *margin, int *why, const cert_t *C)
{
    slong prec = C->prec, pr = 128, N = C->N; int ok = 0;
    arb_srcptr z = C->z + 8*N, Ps = C->Psi + 64*N;
    memset(R, 0, sizeof *R);
    apri_t P; apri_init(&P);
    arb_t t, u, rho, rw, sg; arb_init(t); arb_init(u); arb_init(rho); arb_init(rw); arb_init(sg);
    arb_ptr th = _arb_vec_init(8), De = _arb_vec_init(8), box = _arb_vec_init(8), f = _arb_vec_init(8), G = _arb_vec_init(3), G0 = _arb_vec_init(3), dG = _arb_vec_init(24), dG0 = _arb_vec_init(24);
    arb_mat_t J9, L, Jx, M, MJ; arb_mat_init(J9, 8, 9); arb_mat_init(L, 3, 9); arb_mat_init(Jx, 3, 11); arb_mat_init(M, 3, 3); arb_mat_init(MJ, 3, 11);
    arb_set_d(rho, C->rho); w_radius(rw, C, N, pr);
    *why = 2; if (!chk_apriori(&P, z, C->H[N], C->sq[N], C->eta + 3*N)) goto done;
    *why = 3; arb_mul_2exp_si(t, P.H, -1); if (!arb_lt(rho, t)) goto done;
    chk_tube(R, &P, z, rho);
    theta_radius(th, C, N, pr);
    *why = 4;
    arb_div(sg, rho, P.H, pr);
    for (int l = 0; l < 8; l++) {
        for (int m = 0; m < 8; m++) { arb_abs(t, Ps + 8*l + m); arb_addmul(De + l, t, th + m, pr); }
        arb_mul_2exp_si(t, P.s[l], -1); if (!arb_lt(De + l, t)) goto done;
        arb_div(t, De + l, P.s[l], pr); arb_add(sg, sg, t, pr);
    }
    arb_mul_2exp_si(sg, sg, 3);      /* 8 ( rho/H + sum Delta_l/s_l ) */
    for (int a = 0; a < 4; a++) arb_set(f + a, z + 4 + a);
    accel(f + 4, z, prec);
    /* J9: d Phi/d(t,u) = [f | I] +- B_j * sg / s_a */
    for (int j = 0; j < 8; j++) for (int a = 0; a < 9; a++) {
        arb_ptr E = arb_mat_entry(J9, j, a);
        if (a == 0) arb_set(E, f + j); else arb_set_si(E, a - 1 == j);
        arb_mul(t, P.B[j], sg, pr); arb_div(t, t, a == 0 ? P.H : P.s[a - 1], pr); arb_add_error(E, t);
    }
    for (int j = 0; j < 8; j++) {
        arb_abs(t, arb_mat_entry(J9, j, 0)); arb_mul(u, t, rho, pr);
        for (int a = 0; a < 8; a++) { arb_abs(t, arb_mat_entry(J9, j, a + 1)); arb_addmul(u, t, De + a, pr); }
        arb_set(box + j, z + j); arb_add_error(box + j, u);
    }
    boundary(G0, dG0, C->type, C->idx, z, prec);       /* at the centre */
    boundary(G, dG, C->type, C->idx, box, prec);       /* gradient on the box */
    for (int i = 0; i < 3; i++) for (int a = 0; a < 9; a++) for (int j = 0; j < 8; j++)
        arb_addmul(arb_mat_entry(L, i, a), dG + 8*i + j, arb_mat_entry(J9, j, a), prec);
    /* columns: 0,1 = dx,dy ; 2 = dTheta ; 3..10 = w_N */
    for (int i = 0; i < 3; i++) for (int m = 0; m < 11; m++) {
        arb_ptr E = arb_mat_entry(Jx, i, m);
        if (m == 2) { arb_set(E, arb_mat_entry(L, i, 0)); continue; }
        int col = m < 2 ? 2 + m : m - 3;
        for (int j = 0; j < 8; j++) arb_addmul(E, arb_mat_entry(L, i, j + 1), Ps + 8*j + col, prec);
    }
    for (int i = 0; i < 9; i++) arb_set_d(arb_mat_entry(M, i/3, i%3), C->M[i]);
    *why = 5; arb_mat_det(t, M, prec); if (arb_contains_zero(t) || !arb_is_finite(t)) goto done;
    arb_mat_mul(MJ, M, Jx, prec);
    ok = 1; *why = 7; *margin = 0;
    for (int i = 0; i < 3; i++) {
        arb_zero(u); for (int l = 0; l < 3; l++) arb_addmul(u, arb_mat_entry(M, i, l), G0 + l, prec);
        arb_abs(u, u);
        for (int m = 0; m < 11; m++) {
            arb_set_si(t, m == i); arb_sub(t, t, arb_mat_entry(MJ, i, m), prec); arb_abs(t, t);
            arb_addmul(u, t, m < 3 ? rho : rw, pr);
        }
        if (!arb_lt(u, rho)) ok = 0;
        arb_div(t, u, rho, pr); arf_t ub; arf_init(ub); arb_get_ubound_arf(ub, t, 30); double mm = arf_get_d(ub, ARF_RND_CEIL); arf_clear(ub); if (!(mm <= *margin)) *margin = mm;
    }
    if (!ok) goto done;
    /* nondegeneracy of the symmetry lemmas on the box of the end state */
    *why = 8;
    if (C->type == BRAKE) {        /* (d1 + 2 d2)_c != 0 : c = x if v2x is imposed, y if v2y is imposed */
        int c = C->idx; arb_mul_ui(t, box + 2 + c, 2, pr); arb_add(t, t, box + c, pr);
        if (arb_contains_zero(t)) ok = 0;
    } else if (C->type == ISOSCELES) { /* a = d_i - d_j != 0 (b = d_k != 0 is in the tube) */
        int k = C->idx - 1, i = (k + 1) % 3, j = (k + 2) % 3; int nz = 0;
        for (int c = 0; c < 2; c++) { arb_zero(t); for (int l = 0; l < 2; l++) arb_addmul_si(t, box + 2*l + c, DK[i][l] - DK[j][l], pr); if (!arb_contains_zero(t)) nz = 1; }
        ok = nz;
    }
    /* SYZYGY needs only d1 != 0, which is dmin > 0 */
    for (int k = 0; k < 3; k++) if (!(R->dmin[k] > 0)) ok = 0;
    if (ok) *why = 0;
done:
    arb_mat_clear(J9); arb_mat_clear(L); arb_mat_clear(Jx); arb_mat_clear(M); arb_mat_clear(MJ);
    _arb_vec_clear(th,8); _arb_vec_clear(De,8); _arb_vec_clear(box,8); _arb_vec_clear(f,8); _arb_vec_clear(G,3); _arb_vec_clear(G0,3); _arb_vec_clear(dG,24); _arb_vec_clear(dG0,24);
    arb_clear(t); arb_clear(u); arb_clear(rho); arb_clear(rw); arb_clear(sg); apri_clear(&P);
    R->ok = ok; return ok;
}

typedef struct { int proved, leastperiod; double seg_margin, end_margin, dmin; slong bad; int why; } verdict_t;

static void check(verdict_t *V, const cert_t *C)
{
    memset(V, 0, sizeof *V); V->bad = -1;
    slong N = C->N;
    /* structure of the certificate */
    int ok = N >= 1 && C->type >= 0 && C->type <= 2 && C->nv >= 2 && C->n >= C->nv && C->pv >= 32 && C->prec >= C->pv && C->rho > 0 && C->r0 > 0 && isfinite(C->rho) && isfinite(C->r0)
        && (C->type != BRAKE || C->idx == 0 || C->idx == 1) && (C->type != ISOSCELES || (C->idx >= 1 && C->idx <= 3))
        && arb_is_exact(C->x) && arb_is_exact(C->y) && arb_is_exact(C->Theta) && arb_is_positive(C->Theta);
    if (!ok) { V->why = 100; return; }
    { /* first node, Psi_0 = I, exactness, sum of the steps = Theta exactly */
        arb_t t, s; arb_init(t); arb_init(s);
        ok &= arb_is_one(C->z + 0) && arb_is_zero(C->z + 1) && arb_equal(C->z + 3, C->y);
        arb_set_d(t, 0.5); arb_add(t, t, C->z + 2, ARF_PREC_EXACT); ok &= arb_equal(t, C->x);
        for (int a = 4; a < 8; a++) ok &= arb_is_zero(C->z + a);
        for (int a = 0; a < 64; a++) ok &= (a % 9 == 0) ? arb_is_one(C->Psi + a) : arb_is_zero(C->Psi + a);
        for (slong a = 0; a < 8*(N+1); a++) ok &= arb_is_exact(C->z + a) && arb_is_finite(C->z + a);
        for (slong a = 0; a < 64*(N+1); a++) ok &= arb_is_exact(C->Psi + a) && arb_is_finite(C->Psi + a);
        for (slong i = 0; i < N - 1; i++) { ok &= isfinite(C->h[i]) && C->h[i] > 0; if (!ok) break; arb_set_d(t, C->h[i]); arb_add(s, s, t, ARF_PREC_EXACT); }
        arb_add(s, s, C->hlast, ARF_PREC_EXACT); ok &= arb_equal(s, C->Theta);
        arb_clear(t); arb_clear(s);
        if (!ok) { V->why = 101; return; }
    }
    segres_t *R = calloc(N + 1, sizeof *R);
    int fail = 0;
#pragma omp parallel
    {
        ws_t w; ws_init(&w, C);
#pragma omp for schedule(dynamic, 16)
        for (slong i = 0; i < N; i++) { int stop;
#pragma omp atomic read
            stop = fail;
            if (stop) continue;
            chk_segment(&R[i], C, i, &w); if (!R[i].ok) {
#pragma omp atomic write
            fail = 1; } }
        ws_clear(&w); flint_cleanup();
    }
    slong good = 0; V->dmin = INFINITY;
    for (slong i = 0; i < N; i++) {
        if (R[i].ok) good++; else if (V->bad < 0 && R[i].why) { V->bad = i; V->why = R[i].why; V->seg_margin = R[i].margin; }
        if (R[i].ok) { V->seg_margin = fmax(V->seg_margin, R[i].margin); for (int k = 0; k < 3; k++) { if (!(R[i].dmin[k] > 0)) ok = 0; V->dmin = fmin(V->dmin, R[i].dmin[k]); } }
    }
    int why = 0; int eok = chk_end(&R[N], &V->end_margin, &why, C);
    for (int k = 0; k < 3; k++) V->dmin = fmin(V->dmin, R[N].dmin[k]);
    if (!eok && !V->why) { V->bad = N; V->why = why; }
    V->proved = ok && good == N && eok && V->dmin > 0;
    /* K > 0 on (0,Theta) (brake) resp. (0,Theta] (others): sign chains at the ends + moving segments between */
    if (V->proved) {
        slong a = 0, b = N + 1;
        for (int c = 0; c < 4; c++) { slong i = 0; if (R[0].sgn[c]) while (i < N && R[i].sgn[c] == R[0].sgn[c]) i++; if (i > a) a = i; }
        if (C->type == BRAKE) for (int c = 0; c < 4; c++) { slong i = N + 1; if (R[N].sgn[c]) while (i > 0 && R[i-1].sgn[c] == R[N].sgn[c]) i--; if (i < b) b = i; }
        int m = 1; for (slong i = a; i < b; i++) m &= R[i].moving;
        V->leastperiod = m && a > 0;
        /* and position(T/2) != position(0) */
        if (C->type == BRAKE) {   /* |d_2| or d_1 differ: compare final box with initial box, crude radius 2^-60 */
            arb_t t, e; arb_init(t); arb_init(e); int nz = 0;
            for (int j = 0; j < 4; j++) {   /* final state within B-tube of the last node: use |Phi_N - z_N| <= B via dmin-type bound: recompute */
                apri_t P; apri_init(&P); if (chk_apriori(&P, C->z + 8*N, C->H[N], C->sq[N], C->eta + 3*N)) {
                    arb_sub(t, C->z + 8*N + j, C->z + j, 128); arb_add_error(t, P.B[j]); arb_set_d(e, C->rho); arb_add_error(t, e);
                    if (!arb_contains_zero(t)) nz = 1; } apri_clear(&P); }
            V->leastperiod &= nz; arb_clear(t); arb_clear(e);
        } else {
            arb_t t, e, x, y; arb_init(t); arb_init(e); arb_init(x); arb_init(y); arb_set_d(e, C->rho);
            arb_set(x, C->x); arb_add_error(x, e); arb_set(y, C->y); arb_add_error(y, e);
            if (C->type == SYZYGY) V->leastperiod &= !arb_contains_zero(y);
            else { /* squared sides opposite to body 1,2,3 : |d1|^2 = 1, |d2|^2, |d3|^2 ; apex k: sides k+1,k+2 must differ */
                arb_t s[3], hf; arb_init(hf); arb_set_d(hf, 0.5); for (int k = 0; k < 3; k++) arb_init(s[k]);
                arb_one(s[0]); arb_sub(t, x, hf, 128); arb_sqr(s[1], t, 128); arb_addmul(s[1], y, y, 128);
                arb_add(t, x, hf, 128); arb_sqr(s[2], t, 128); arb_addmul(s[2], y, y, 128);
                int k = C->idx - 1; arb_sub(t, s[(k+1)%3], s[(k+2)%3], 128); V->leastperiod &= !arb_contains_zero(t);
                for (int k2 = 0; k2 < 3; k2++) arb_clear(s[k2]);
                arb_clear(hf); }
            arb_clear(t); arb_clear(e); arb_clear(x); arb_clear(y);
        }
    }
    free(R);
}

/* ------------------------------------------------------------------ */
static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + 1e-9*t.tv_nsec; }
static double amag(const arb_t a) { return fabs(arf_get_d(arb_midref(a), ARF_RND_NEAR)); }

int main(int argc, char **argv)
{
    if (argc < 6) { fprintf(stderr, "usage: cap name type[:idx] x y T [prec=256] [n=72] [pv=128] [nv=36] [logrho=-130] [q=0.135] [newton=3] [shift=0] [frac=0] [tamper=-1] [scaleT=1] [maxn=100000]\n"); return 2; }
    slong prec = 256, pv = 128; int n = 72, nv = 36, newton = 3, frac = 0; double lrho = -130, q = 0.135, shift = 0; slong tamper = -1; double scaleT = 1;
    for (int i = 6; i < argc; i++) {
        char *e = strchr(argv[i], '='); if (!e) { fprintf(stderr, "bad option %s\n", argv[i]); return 2; }
        double v = atof(e + 1); *e = 0;
        if (!strcmp(argv[i], "prec")) prec = v; else if (!strcmp(argv[i], "n")) n = v; else if (!strcmp(argv[i], "pv")) pv = v; else if (!strcmp(argv[i], "nv")) nv = v; else if (!strcmp(argv[i], "logrho")) lrho = v;
        else if (!strcmp(argv[i], "q")) q = v; else if (!strcmp(argv[i], "newton")) newton = v; else if (!strcmp(argv[i], "shift")) shift = v;
        else if (!strcmp(argv[i], "frac")) frac = v; else if (!strcmp(argv[i], "tamper")) tamper = v; else if (!strcmp(argv[i], "scaleT")) scaleT = v;
        else if (!strcmp(argv[i], "maxn")) MAXN = v;
        else { fprintf(stderr, "bad option %s\n", argv[i]); return 2; }
    }
    cert_t C; cert_init(&C); C.prec = prec; C.n = n; C.pv = pv; C.nv = nv;
    char ty[32]; strncpy(ty, argv[2], 31); ty[31] = 0; char *co = strchr(ty, ':'); if (co) { *co = 0; C.idx = atoi(co + 1); }
    C.type = -1; for (int i = 0; i < 3; i++) if (!strcmp(ty, TNAME[i])) C.type = i;
    if (C.type < 0) { fprintf(stderr, "bad type\n"); return 2; }
    int fr = C.type == BRAKE ? 2 : 4;
    arb_t sx, sy, sT, t; arb_init(sx); arb_init(sy); arb_init(sT); arb_init(t);
    if (arb_set_str(sx, argv[3], prec) || arb_set_str(sy, argv[4], prec) || arb_set_str(sT, argv[5], prec)) { fprintf(stderr, "parse error\n"); return 2; }
    arb_set(C.x, sx); mid(C.x); arb_set(C.y, sy); mid(C.y); arb_div_ui(C.Theta, sT, frac ? frac : fr, prec); mid(C.Theta);
    arb_set_d(t, scaleT); arb_mul(C.Theta, C.Theta, t, prec); mid(C.Theta);
    if (shift != 0) { arb_set_d(t, shift); arb_add(C.x, C.x, t, prec); mid(C.x); }
    printf("== %s type=%s:%d prec=%ld n=%d pv=%ld nv=%d q=%g logrho=%g newton=%d shift=%g frac=%d scaleT=%g tamper=%ld\n", argv[1], TNAME[C.type], C.idx, (long)prec, n, (long)pv, nv, q, lrho, newton, shift, frac, scaleT, (long)tamper); fflush(stdout);
    double t0 = now(), Kw = 1; arb_ptr corr = _arb_vec_init(3); int ok = 1;
    for (int it = 0; ; it++) {
        gen_nodes(&C, q); ok = gen_newton(&C, corr, &Kw);
        double cm = fmax(amag(corr), fmax(amag(corr + 1), amag(corr + 2)));
        double pm = 0; for (int a = 0; a < 64; a++) pm = fmax(pm, amag(C.Psi + 64*C.N + a));
        printf("  gen %d: N=%ld newton_corr=2^%.1f |Psi_N|=2^%.1f Kw=%.3g idx=%d t=%.1fs\n", it, (long)C.N, log2(cm), log2(pm), Kw, C.idx, now() - t0); fflush(stdout);
        if (!ok || !(cm > ldexp(1, lrho)/16) || it >= newton) break;
        arb_add(C.x, C.x, corr, prec); mid(C.x); arb_add(C.y, C.y, corr + 1, prec); mid(C.y); arb_add(C.Theta, C.Theta, corr + 2, prec); mid(C.Theta);
    }
    C.rho = ldexp(1, (int)lrho); C.r0 = C.rho/(4*Kw);
    if (tamper >= 0) { slong nn = tamper % (C.N - 1) + 1; arb_set_d(t, ldexp(1, -100)); arb_add(C.z + 8*nn + 5, C.z + 8*nn + 5, t, prec); mid(C.z + 8*nn + 5); }
    double t1 = now(); verdict_t V; check(&V, &C); double t2 = now();
    /* relation to the seed */
    arb_t bx; arb_init(bx); arb_t b90; arb_init(b90); arb_set_d(b90, ldexp(1, -90)); int near = 1; arb_t rr; arb_init(rr); arb_set_d(rr, C.rho);
    arb_sub(bx, C.x, sx, prec); arb_add_error(bx, rr); arb_abs(bx, bx); near &= arb_lt(bx, b90);
    arb_sub(bx, C.y, sy, prec); arb_add_error(bx, rr); arb_abs(bx, bx); near &= arb_lt(bx, b90);
    arb_mul_ui(bx, C.Theta, fr, prec); arb_sub(bx, bx, sT, prec); arb_mul_ui(t, rr, fr, prec); arb_add_error(bx, t); arb_abs(bx, bx); near &= arb_lt(bx, b90);
    /* J = T |E|^{3/2} */
    arb_t E, J, X, Y; arb_init(E); arb_init(J); arb_init(X); arb_init(Y); arb_set(X, C.x); arb_add_error(X, rr); arb_set(Y, C.y); arb_add_error(Y, rr);
    arb_one(E); for (int s = -1; s <= 1; s += 2) { arb_set_d(t, 0.5*s); arb_add(t, t, X, prec); arb_sqr(t, t, prec); arb_addmul(t, Y, Y, prec); arb_rsqrt(t, t, prec); arb_add(E, E, t, prec); }
    arb_sqrt(J, E, prec); arb_mul(J, J, E, prec); arb_set(t, C.Theta); arb_add_error(t, rr); arb_mul_ui(t, t, fr, prec); arb_mul(J, J, t, prec);
    printf("  check: %s why=%d bad_segment=%ld seg_margin=%.3g end_margin=%.3g dmin>=%.6g least_period=%s within_2^-90_of_seed=%s time_check=%.1fs\n",
        V.proved ? "PROVED" : "NOT_PROVED", V.why, (long)V.bad, V.seg_margin, V.end_margin, V.dmin, V.leastperiod ? "PROVED" : "no", near ? "yes" : "NO", t2 - t1);
    char *a1 = arb_get_str(C.x, 100, ARB_STR_MORE), *a2 = arb_get_str(C.y, 100, ARB_STR_MORE); arb_mul_ui(t, C.Theta, fr, prec); char *a3 = arb_get_str(t, 100, ARB_STR_MORE), *a4 = arb_get_str(J, 30, 0);
    printf("RESULT {\"name\":\"%s\",\"type\":\"%s\",\"idx\":%d,\"verdict\":\"%s\",\"within_2^-90_of_seed\":%s,\"least_period\":%s,\"N\":%ld,\"n\":%d,\"prec\":%ld,\"nv\":%d,\"pv\":%ld,\"q\":%g,\"log2_radius_xy\":%d,\"log2_radius_T\":%d,\"r0\":%.6g,\"dmin_lower\":%.8g,\"seg_margin\":%.4g,\"end_margin\":%.4g,\"x\":\"%s\",\"y\":\"%s\",\"T\":\"%s\",\"J_T_absE_3_2\":\"%s\",\"sec_gen\":%.1f,\"sec_check\":%.1f}\n",
        argv[1], TNAME[C.type], C.idx, V.proved ? "PROVED" : "NOT_PROVED", near ? "true" : "false", V.leastperiod ? "true" : "false", (long)C.N, n, (long)prec, nv, (long)pv, q, (int)lrho, (int)lrho + (fr == 2 ? 1 : 2), C.r0, V.dmin, V.seg_margin, V.end_margin, a1, a2, a3, a4, t1 - t0, t2 - t1);
    /* exit status 0 only if everything is proved: orbit, least period, distance to the seed */
    return V.proved && V.leastperiod && near ? 0 : 1;
}
