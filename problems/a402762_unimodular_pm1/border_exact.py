# Exact decision for lines "B e0 e1 ... en" printed by the C programs: is |f(z)|>=1 for all |z|=1?
# Written by the search helper (as exact.py, 2026-12-18); search-side code, not used by verify.py.
# G(x) = |f(e^it)|^2 - 1 in x = cos t (exact integer Chebyshev expansion). G>=0 on [-1,1] iff the
# product O of its odd-multiplicity squarefree factors (Yun decomposition over Q) has no root in
# (-1,1) (Sturm count) and G is positive at some rational point of (-1,1).
import sys
from fractions import Fraction as F
def cheb(n):
    T=[[1],[0,1]]
    for k in range(2,n+1):
        a=[0]+[2*x for x in T[k-1]]; b=T[k-2]+[0]*(len(a)-len(T[k-2]))
        T.append([x-y for x,y in zip(a,b)])
    return T
def trim(p):
    p=list(p)
    while len(p)>1 and p[-1]==0: p.pop()
    return p
def iszero(p): return len(p)==1 and p[0]==0
def ev(p,x):
    s=F(0)
    for a in reversed(p): s=s*x+a
    return s
def deriv(p): return trim([i*p[i] for i in range(1,len(p))]) if len(p)>1 else [F(0)]
def divmod_(a,b):
    a=[F(x) for x in a]; b=trim([F(x) for x in b]); q=[F(0)]*max(1,len(a)-len(b)+1)
    while len(a)>=len(b) and not iszero(a):
        c=a[-1]/b[-1]; d=len(a)-len(b); q[d]=c
        for i in range(len(b)): a[i+d]-=c*b[i]
        a=trim(a[:-1]) if len(a)>1 else [F(0)]
    return trim(q),trim(a) if a else [F(0)]
def monic(p): p=trim(p); return [x/p[-1] for x in p]
def gcd(a,b):
    a=trim([F(x) for x in a]); b=trim([F(x) for x in b])
    while not iszero(b): a,b=b,divmod_(a,b)[1]
    return monic(a)
def sub(a,b):
    m=max(len(a),len(b)); a=a+[0]*(m-len(a)); b=b+[0]*(m-len(b)); return trim([x-y for x,y in zip(a,b)])
def mul(a,b):
    r=[F(0)]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b): r[i+j]+=x*y
    return trim(r)
def yun(f):
    f=monic(f); fp=deriv(f); a0=gcd(f,fp)
    b=divmod_(f,a0)[0]; c=divmod_(fp,a0)[0]; d=sub(c,deriv(b)); out=[]; i=1
    while not (len(b)==1):
        a=gcd(b,d); out.append((i,a)); b=divmod_(b,a)[0]; c=divmod_(d,a)[0]; d=sub(c,deriv(b)); i+=1
    return out
def sturm_count(p,lo,hi):  # distinct roots in (lo,hi], p squarefree with p(lo)!=0
    S=[p,deriv(p)]
    while len(S[-1])>1:
        r=divmod_(S[-2],S[-1])[1]
        if iszero(r): break
        S.append([-x for x in r])
    def V(x):
        v=[ev(s,x) for s in S]; v=[t for t in v if t!=0]
        return sum(1 for i in range(1,len(v)) if (v[i]>0)!=(v[i-1]>0))
    return V(lo)-V(hi)
def nonneg(G):
    G=trim([F(x) for x in G])
    if iszero(G): return True
    if len(G)==1: return G[0]>0
    O=[F(1)]
    for i,a in yun(G):
        if i%2==1: O=mul(O,a)
    for r in (F(1),F(-1)):
        while len(O)>1 and ev(O,r)==0: O=divmod_(O,[-r,F(1)])[0]
    if len(O)>1 and sturm_count(O,F(-1),F(1))>0: return False
    for k in range(1,200):
        x=F(k,201)*2-1
        v=ev(G,x)
        if v!=0: return v>0
    raise Exception("no sample")
T=cheb(80)
def decide(line):
    """True iff the polynomial on a line "B e0 ... en" has |f(z)| >= 1 on the whole unit circle."""
    e=list(map(int,line.split()[1:])); n=len(e)-1
    c=[sum(e[i]*e[i+k] for i in range(n+1-k)) for k in range(n+1)]
    G=[0]*(n+1); G[0]+=c[0]-1
    for k in range(1,n+1):
        for i,t in enumerate(T[k]): G[i]+=2*c[k]*t
    return nonneg(G)
if __name__=="__main__":
    good=bad=0
    for line in open(sys.argv[1]):
        if not line.startswith('B'): continue
        if decide(line): good+=1
        else: bad+=1
    print(sys.argv[1],"border good",good,"bad",bad)
