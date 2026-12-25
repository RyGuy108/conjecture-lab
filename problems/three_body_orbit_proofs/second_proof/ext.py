# outside check: mpmath odefun (own Taylor code) on one segment, scipy DOP853 on the whole half period
import sys, mpmath as mp, numpy as np
from scipy.integrate import solve_ivp
mp.mp.dps=70
L=open(sys.argv[1]).read().split('\n'); seed=sys.argv[2:5]
h=None; rows=[]
for l in L:
    if l.startswith('END'): end=[float(a) for a in l.split()[1:]]
    elif l.startswith('SEG'): h=mp.mpf(float(l.split('=')[1]))
    elif h is not None and l.strip(): rows.append([mp.mpf(a) for a in l.split()])
# full Newtonian equations for r1,r2,r3 (not the relative form used in cap.c)
def f(t,s):
    r=[s[0:2],s[2:4],s[4:6]]; out=list(s[6:12])
    for i in range(3):
        a=[0,0]
        for j in range(3):
            if j!=i:
                dx=[r[j][c]-r[i][c] for c in (0,1)]; q=(dx[0]**2+dx[1]**2); q=q*q**0.5 if not isinstance(q,mp.mpf) else q*mp.sqrt(q)
                a=[a[c]+dx[c]/q for c in (0,1)]
        out+=a
    return out
def bary(z): # d1=r3-r2,d2=r1-r3 ; r1=(d2-d3)/3 ...
    res=[]
    for o in (0,4):
        d1=z[o:o+2]; d2=z[o+2:o+4]; d3=[-(a+b) for a,b in zip(d1,d2)]
        res+=[(d2[c]-d3[c])/3 for c in (0,1)]+[(d3[c]-d1[c])/3 for c in (0,1)]+[(d1[c]-d2[c])/3 for c in (0,1)]
    return res
def rel(s): 
    r=lambda i,o:s[o+2*i:o+2*i+2]
    out=[]
    for o in (0,6): out+=[r(2,o)[c]-r(1,o)[c] for c in(0,1)]+[r(0,o)[c]-r(2,o)[c] for c in(0,1)]
    return out
z0=[r[0] for r in rows]; z1=[r[1] for r in rows]
sol=mp.odefun(f,0,bary(z0),tol=mp.mpf(10)**-62)
e=rel(sol(h)); print('segment: max diff to mpmath odefun', mp.nstr(max(abs(a-b) for a,b in zip(e,z1)),5))
x,y,T=[float(a) for a in seed]
s=solve_ivp(lambda t,s:f(t,list(s)),(0,T/2),bary([1.,0.,x-.5,y,0.,0.,0.,0.]),method='DOP853',rtol=1e-13,atol=1e-14)
print('half period: max diff to DOP853 (double)', max(abs(a-b) for a,b in zip(rel(list(s.y[:,-1])),end)))
