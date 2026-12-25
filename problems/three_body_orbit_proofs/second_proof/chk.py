"""chk.py CERT [first last]: second checker for a certificate written by dump_cert, in python-flint (its own, newer FLINT).
Written from notes.md sections 2 and 3, not translated from cap.c: power series by Picard iteration on arb_series,
matrices by arb_mat.  Prints VERIFIED or FAILED and the largest ratios k_l/R_l."""
import sys, time
import flint
from flint import arb, arb_series, arb_mat, ctx
PREC = 320; ctx.prec = PREC
f = open(sys.argv[1]); typ, idx, n, nv, N = f.readline().split(); idx, n, nv, N = int(idx), int(n), int(nv), int(N)
def rd():
    m, e = map(int, f.readline().split()); ctx.prec = 2000; a = arb(m) * arb(2)**e; ctx.prec = PREC
    assert a.is_exact(); return a
x, y, Th, rho, r0 = (rd() for _ in range(5)); M = [[rd() for _ in range(3)] for _ in range(3)]
nodes = []
for i in range(N + 1):
    h = rd() if i < N else None; H = rd(); sq = rd(); eta = [rd() for _ in range(3)]; u = [rd() for _ in range(8)]
    P = [[rd() for _ in range(8)] for _ in range(8)]; nodes.append((h, H, sq, eta, u, P))
assert f.read() == ''
def need(c, msg):
    if not c: print('FAILED', msg); sys.exit(1)
# exact data
ctx.prec = 4000
need(typ in ('brake', 'syzygy', 'isosceles') and N >= 1 and rho > 0 and r0 > 0, 'shape')
s = arb(0)
for q in nodes[:-1]: need(q[0] > 0, 'h'); s += q[0]
def same(a, b): d = a - b; return d.is_exact() and d == 0
need(same(s, Th), 'sum of steps')
u0 = [arb(1), arb(0), x - arb(0.5), y] + [arb(0)]*4
need(all(same(a, b) for a, b in zip(nodes[0][4], u0)), 'start'); need(all(same(nodes[0][5][i][j], arb(int(i == j))) for i in range(8) for j in range(8)), 'Psi0')
ctx.prec = PREC
def vec3(u, o): a = u[o:o+2]; b = u[o+2:o+4]; return [a, b, [-(a[0]+b[0]), -(a[1]+b[1])]]
def norm(v): return (v[0]*v[0] + v[1]*v[1]).sqrt()
def lemmaS(u, H, sq, eta):
    """returns s (8 radii), B (8 bounds), and the tube data"""
    need(H > 0 and sq > 0, 'H,sq'); sv = sq/H; r2 = arb(2).sqrt()
    r = [norm(d) for d in vec3(u, 0)]; V = [norm(v) for v in vec3(u, 4)]; sg = [r2*sq, r2*sq, 2*r2*sq]; ta = [a/H for a in sg]
    K = []
    for k in range(3):
        w = 1 - 2*eta[k] - eta[k]**2; need(r[k] > 0 and eta[k] > 0 and w > 0, 'S1'); K.append((1 + eta[k])/(w*w.sqrt())/r[k]**2)
    A = [2*K[0]+K[1]+K[2], K[0]+2*K[1]+K[2], K[0]+K[1]+2*K[2]]
    for k in range(3): need(sg[k] + H*(V[k] + ta[k]) + H*H*A[k]/2 < eta[k]*r[k], 'S2')
    B = [eta[0]*r[0]]*2 + [eta[1]*r[1]]*2 + [ta[0] + H*A[0]]*2 + [ta[1] + H*A[1]]*2
    return [sq]*4 + [sv]*4, B
def pm(a): a = abs(a).upper(); return arb(0, a)
def series(u, n):
    """positions as series to O(t^{n+1}) by Picard iteration"""
    c = [[u[j], u[4+j]] for j in range(4)]; L = 2
    while L < n + 1:
        L = min(L + 2, n + 1); ctx.cap = L
        d = [arb_series(ci, L) for ci in c]; D = vec3(d, 0); F = forces(D)
        for k in range(2):
            for a in range(2):
                acc = F[0][a] + F[1][a] + F[2][a] - 3*F[k][a]
                q = acc.integral().integral() if hasattr(acc, 'integral') else None
                cc = [q[m] for m in range(L)]; cc[0] = u[2*k+a]; cc[1] = u[4+2*k+a]; c[2*k+a] = cc
    return c
def forces(D):
    out = []
    for d in D: w = (d[0]*d[0] + d[1]*d[1]); w = 1/(w*w.sqrt()); out.append([w*d[0], w*d[1]])
    return out
def horner(c, h):
    s = arb(0)
    for a in reversed(c): s = s*h + a
    return s
def deriv(c): return [(m+1)*c[m+1] for m in range(len(c)-1)]
def columns(c, Psi, nv):
    """linearised equation along the series c, initial columns Psi, to O(t^{nv+1})"""
    L = nv + 1; ctx.cap = L; d = [arb_series(ci[:L], L) for ci in c]; G = []
    for e in vec3(d, 0):
        w = e[0]*e[0] + e[1]*e[1]; g = 1/(w*w.sqrt()); q = 3*g/w
        G.append((g - q*e[0]*e[0], -q*e[0]*e[1], g - q*e[1]*e[1]))
    out = []
    for m in range(8):
        cc = [[Psi[j][m], Psi[4+j][m]] for j in range(4)]; L = 2
        while L < nv + 1:
            L = min(L + 2, nv + 1); ctx.cap = L
            E = vec3([arb_series(a, L) for a in cc], 0)
            F = [[g[0]*e[0] + g[1]*e[1], g[1]*e[0] + g[2]*e[1]] for g, e in zip(G, E)]
            for k in range(2):
                for a in range(2):
                    q = (F[0][a] + F[1][a] + F[2][a] - 3*F[k][a]).integral().integral()
                    z = [q[j] for j in range(L)]; z[0] = Psi[2*k+a][m]; z[1] = Psi[4+2*k+a][m]; cc[2*k+a] = z
        out.append(cc)
    return out
def Rw(i): return r0*i/N
def thr(i): t = [Rw(i)]*8; t[2] = t[2] + rho; t[3] = t[3] + rho; return t
first, last = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, N)
worst = 0.0; t0 = time.time()
for i in range(first, min(last, N)):
    h, H, sq, eta, u, Psi = nodes[i]; u1, Psi1 = nodes[i+1][4:6]
    s, B = lemmaS(u, H, sq, eta); q = h/H; need(q < 1, 'h<H')
    th = thr(i); De = [sum((abs(Psi[l][m])*th[m] for m in range(8)), arb(0)) for l in range(8)]
    for l in range(8): need(De[l] <= s[l]/2, 'Delta %d' % i)
    c = series(u, n); T0 = q**n/(1-q); T1 = q**nv/(1-q); S5 = 8*sum((a/b for a, b in zip(De, s)), arb(0))
    end = [horner(a, h) for a in c] + [horner(deriv(a), h) for a in c]
    e = arb_mat([[end[j] + pm(B[j]*T0) - u1[j]] for j in range(8)])
    C = columns(c, Psi, nv); W = [[None]*8 for _ in range(8)]
    for m in range(8):
        cs = sum((abs(Psi[k][m])/s[k] for k in range(8)), arb(0))
        val = [horner(a, h) for a in C[m]] + [horner(deriv(a), h) for a in C[m]]
        for j in range(8): W[j][m] = val[j] + pm(B[j]*cs*(T1 + S5))
    Pi = arb_mat(Psi1).inv(); a = Pi*e; Q = Pi*arb_mat(W)
    room = Rw(i+1) - Rw(i)
    for j in range(8):
        k = abs(a[j, 0]) + sum((abs(Q[j, m] - int(j == m))*th[m] for m in range(8)), arb(0))
        need(k < room, 'row w_%d' % (i+1)); worst = max(worst, float((k/room).upper()))
    if i % 100 == 0: print(i, 'ok', '%.1fs' % (time.time()-t0), flush=True)
# boundary block
_, H, sq, eta, u, Psi = nodes[N]; s, B = lemmaS(u, H, sq, eta); need(rho <= H/2, 'rho<=H/2')
th = thr(N); De = [sum((abs(Psi[l][m])*th[m] for m in range(8)), arb(0)) for l in range(8)]
for l in range(8): need(De[l] <= s[l]/2, 'Delta N')
S5 = 8*(rho/H + sum((a/b for a, b in zip(De, s)), arb(0))); F = forces(vec3(u, 0))
fld = u[4:] + [F[0][a]+F[1][a]+F[2][a]-3*F[k][a] for k in range(2) for a in range(2)]
J9 = [[fld[j] + pm(B[j]*S5/H)] + [int(a == j) + pm(B[j]*S5/s[a]) for a in range(8)] for j in range(8)]
box = [u[j] + pm(abs(J9[j][0])*rho + sum((abs(J9[j][a+1])*De[a] for a in range(8)), arb(0))) for j in range(8)]
def cross(a, b): return a[0]*b[1] - a[1]*b[0]
def dot(a, b): return a[0]*b[0] + a[1]*b[1]
def Gam(u):
    d = vec3(u, 0); v = vec3(u, 4)
    if typ == 'brake': return [u[4], u[5], u[6+idx]]
    if typ == 'syzygy': return [cross(d[0], d[1]), dot(d[0], v[0]), dot(d[0], v[1])]
    k = idx-1; i, j = (k+1) % 3, (k+2) % 3; a = [d[i][c]-d[j][c] for c in (0, 1)]; a1 = [v[i][c]-v[j][c] for c in (0, 1)]
    return [dot(a, d[k]), dot(d[k], v[k]), dot(a, a1)]
def dGam(u):   # Gam is quadratic: exact derivative = (Gam(u+e)-Gam(u-e))/2
    out = []
    for l in range(8):
        p = list(u); p[l] = p[l] + 1; m = list(u); m[l] = m[l] - 1
        out.append([(a-b)/2 for a, b in zip(Gam(p), Gam(m))])
    return [[out[l][g] for l in range(8)] for g in range(3)]
G0 = Gam(u); L9 = arb_mat(dGam(box))*arb_mat(J9); LP = arb_mat([[L9[g, a+1] for a in range(8)] for g in range(3)])*arb_mat(Psi)
Jx = arb_mat([[LP[g, 2], LP[g, 3], L9[g, 0]] + [LP[g, m] for m in range(8)] for g in range(3)]); Mm = arb_mat(M); MJ = Mm*Jx
need(abs(Mm.det()) > 0, 'det M'); a = Mm*arb_mat([[g] for g in G0]); w2 = 0.0
for g in range(3):
    k = abs(a[g, 0]) + sum((abs(int(g == m) - MJ[g, m])*(rho if m < 3 else Rw(N)) for m in range(11)), arb(0))
    need(k < rho, 'end row %d' % g); w2 = max(w2, float((k/rho).upper()))
d = vec3(box, 0)
if typ == 'brake': need(abs(d[0][idx] + 2*d[1][idx]) > 0, 'nondegenerate')
elif typ == 'syzygy': need(norm(d[0]) > 0, 'nondegenerate')
else:
    k = idx-1; need(any(abs(d[(k+1) % 3][c] - d[(k+2) % 3][c]) > 0 for c in (0, 1)) and norm(d[k]) > 0, 'nondegenerate')
print('VERIFIED' if (first, last) == (0, N) else 'VERIFIED PART %d..%d' % (first, last), typ, 'N=%d' % N, 'largest k/R: segments %.4g, end %.4g' % (worst, w2),
      'log2 rho', float(rho.log()/arb(2).log()), 'FLINT', flint.__FLINT_VERSION__, '%.0fs' % (time.time()-t0))
