# exact set-up over Q(sqrt5): symmetry adapted forms, facial reduction, linear system.  numbers are pairs (a,b)=a+b*sqrt5
import numpy as np, itertools, pickle, time, math
from fractions import Fraction as F
from sos import G,A,n,edges,monos,mul,conj,FILT,D
t0=time.time()
class Q5:
    __slots__=('a','b')
    def __init__(s,a=0,b=0): s.a=F(a); s.b=F(b)
    def __add__(s,o): o=q(o); return Q5(s.a+o.a,s.b+o.b)
    __radd__=__add__
    def __neg__(s): return Q5(-s.a,-s.b)
    def __sub__(s,o): return s+(-q(o))
    def __rsub__(s,o): return q(o)-s
    def __mul__(s,o): o=q(o); return Q5(s.a*o.a+5*s.b*o.b,s.a*o.b+s.b*o.a)
    __rmul__=__mul__
    def inv(s): d=s.a*s.a-5*s.b*s.b; return Q5(s.a/d,-s.b/d)
    def __truediv__(s,o): return s*q(o).inv()
    def __bool__(s): return s.a!=0 or s.b!=0
    def __eq__(s,o): o=q(o); return s.a==o.a and s.b==o.b
    def __float__(s): return float(s.a)+float(s.b)*5**.5
    def __repr__(s): return f'({s.a}+{s.b}r5)'
    def conj5(s): return Q5(s.a,-s.b)
def q(x): return x if isinstance(x,Q5) else Q5(x)
r5=Q5(0,1); phi=(1+r5)/2
# group: order and rotation part.  rotations = even part = commutator subgroup
def comp(g,h): return tuple(g[h[i]] for i in range(12))
E=tuple(range(12)); inv=next(g for g in G if comp(g,g)==E and all(D[i,g[i]]==3 for i in range(12)))
def order(g):
    k=1;h=g
    while h!=E: h=comp(h,g);k+=1
    return k
sq={comp(g,g) for g in G}; Rot=set(sq)
while True:
    new={comp(a,b) for a in Rot for b in sq}|Rot
    if len(new)==len(Rot): break
    Rot=new
assert len(Rot)==60 and inv not in Rot
# character of the 3-dim rep on eigenspace sqrt5 of A: trace g*P, P=projector on the sqrt5 eigenspace: P = 1/4(I + A/sqrt5*... ) by distances
# <pos_i,pos_j> = 1, 1/sqrt5, -1/sqrt5, -1 for distance 0..3 ; P_ij = that /4
val=[q(1),r5/5,-(r5/5),q(-1)]
def chi3(g):
    s=q(0)
    for i in range(12): s=s+val[D[i,g[i]]]
    return s/4
ch={}
for g in Rot:
    o=order(g); c3=chi3(g); assert c3==( {1:q(3),2:q(-1),3:q(0)}.get(o,c3)); 
    if o==5: assert c3==phi or c3==1-phi
    ch[g]=dict(A=q(1),T1=c3,T2=c3.conj5(),G=q({1:4,2:0,3:1,5:-1}[o]),H=q({1:5,2:1,3:-1,5:0}[o]))
dim=dict(A=1,T1=3,T2=3,G=4,H=5)
D5=[g for g in Rot if g[0] in (0,11)]; assert len(D5)==10
invs=[g for g in Rot if order(g)==2]
a=invs[0]; V4=[E]+[g for g in invs if comp(g,a)==comp(a,g)]; assert len(V4)==4
def ginv(g):
    h=[0]*12
    for i,x in enumerate(g): h[x]=i
    return tuple(h)
A4=[g for g in Rot if all(comp(comp(g,v),ginv(g)) in V4 for v in V4)]; assert len(A4)==12
K=dict(A=[(E,1)],T1=[(g,1 if g[0]==0 else -1) for g in D5],T2=[(g,1 if g[0]==0 else -1) for g in D5],G=[(g,1) for g in A4],H=[(g,1) for g in D5])
alg={}
for ir in dim:
    c={}
    for g in Rot:
        x=ch[g][ir]
        if not x: continue
        for k,s in K[ir]:
            h=comp(g,k); c[h]=c.get(h,q(0))+x*s
    alg[ir]={g:v for g,v in c.items() if v}
# decagon state: apex 0,11 up; ring sites with azimuth multiples of 36 degrees
az={}
def E0(az): # exact energy at t=0: sum cos over ring edges
    c36=[q(1),phi/2,(phi-1)/2,(1-phi)/2,-phi/2,q(-1),-phi/2,(1-phi)/2,(phi-1)/2,phi/2]
    s=q(0)
    for a,b in edges:
        if a in az and b in az: s=s+c36[(az[a]-az[b])%10]
    return s
for off in range(10):
    az={1+k:(4*k)%10 for k in range(5)}; az.update({6+k:(4*k+off)%10 for k in range(5)})
    if E0(az)==-5*r5: break
else: raise SystemExit('no decagon')
print('azimuths/36deg',az)
c36=[q(1),phi/2,(phi-1)/2,(1-phi)/2,-phi/2,q(-1),-phi/2,(1-phi)/2,(phi-1)/2,phi/2]
s36=[q(0),q(1),phi,phi,q(1),q(0),q(-1),-phi,-phi,q(-1)] # sin / sin36
def decval(m,g):
    """monomial at decagon state composed with g: site i has spin of g[i]: list of (power t, coefficient) , phase index.  r^charge factored out"""
    p=0;ph=0;sq=0;cg=0
    for i,a,k in m:
        j=g[i]
        if j in (0,11):
            if k: return None
        else: p+=a; ph+=k*az[j]; sq+=abs(k); cg+=k
    return p,ph%10,(sq-abs(cg))//2
def rref(rows,ncol,pivpref=None):
    """reduced row echelon over Q5; rows list of lists; returns (rows, pivots)"""
    rows=[r[:] for r in rows]; piv=[];out=[]
    order=pivpref or list(range(ncol))
    for c in order:
        k=next((i for i,r in enumerate(rows) if r[c]),None)
        if k is None: continue
        r=rows.pop(k); iv=r[c].inv(); r=[x*iv if x else x for x in r]
        for L in (rows,out):
            for i,s in enumerate(L):
                if s[c]: f=s[c]; L[i]=[x-f*y if y else x for x,y in zip(s,r)]
        out.append(r);piv.append(c); rows=[s for s in rows if any(s)]
        if not rows: break
    return out,piv
def ints(vec):
    """scale a Q5 vector to integers a+b sqrt5, content removed (allow factor from halves)"""
    L=1
    for x in vec: L=math.lcm(L,x.a.denominator,x.b.denominator)
    v=[(int(x.a*L),int(x.b*L)) for x in vec]; g=0
    for a,b in v: g=math.gcd(g,a,b)
    return [(a//g,b//g) for a,b in v]
def blocks(B,tag):
    out=[]
    for c,b in sorted(B.items()):
        N=len(b); idx={m:i for i,m in enumerate(b)}
        perm={g:[idx[tuple(sorted((g[i],a,k) for i,a,k in m))] for m in b] for g in G}
        cj=[idx[conj(m)] for m in b] if c==0 else None
        # orbits of monomials
        seen=[False]*N; orbs=[]
        for i in range(N):
            if seen[i]: continue
            o={perm[g][i] for g in G}
            if cj: o|={cj[j] for j in o}
            for j in o: seen[j]=True
            orbs.append(sorted(o))
        tot=0
        dv=[[decval(m,g) for g in G] for m in b]
        for ir in dim:
            for par in (1,-1):
                for cp in ((1,-1) if cj else (0,)):
                    U=[]
                    for o in orbs:
                        pos={j:t for t,j in enumerate(o)}; rows=[]
                        for m in o:
                            v=[q(0)]*len(o)
                            for g,x in alg[ir].items():
                                for h,s in ((g,1),(comp(g,inv),par)):
                                    j=perm[h][m]; v[pos[j]]=v[pos[j]]+x*s
                                    if cj: v[pos[cj[j]]]=v[pos[cj[j]]]+x*(s*cp)
                            if any(v) and v not in rows and [-x for x in v] not in rows: rows.append(v)
                        if rows:
                            R,_=rref(rows,len(o))
                            for r in R:
                                w=ints(r); U.append({o[t]:x for t,x in enumerate(w) if x!=(0,0)})
                    if not U: continue
                    mlt=len(U); tot+=dim[ir]*mlt
                    # kernel: evaluate forms at all g-images of the decagon family
                    Krows=[]; seenv=set()
                    for gi,g in enumerate(G):
                        cols=[]
                        for w in U:
                            d={}
                            for i,(a,b_) in w.items():
                                e=dv[i][gi]
                                if e is None: continue
                                p,ph,sq_=e; x=Q5(a,b_)
                                for t in range(sq_+1):
                                    cf=x*(math.comb(sq_,t)*(-1)**t)
                                    for ri,tab in ((0,c36),(1,s36)):
                                        if tab[ph]: d[(p+2*t,ri)]=d.get((p+2*t,ri),q(0))+cf*tab[ph]
                            cols.append(d)
                        for key in {k for d in cols for k in d}:
                            row=[d.get(key,q(0)) for d in cols]
                            kk=tuple((x.a,x.b) for x in row)
                            if any(row) and kk not in seenv: seenv.add(kk); Krows.append(row)
                    # null space; pivots prefer forms late (dense) in the list
                    pref=sorted(range(mlt),key=lambda j:-len(U[j]))
                    KR,pv=rref(Krows,mlt,pref) if Krows else ([],[])
                    free=[j for j in range(mlt) if j not in pv]; W=[]
                    for j in free:
                        v=[q(0)]*mlt; v[j]=q(1)
                        for r,p in zip(KR,pv): v[p]=-r[j]
                        w={}
                        for jj,x in enumerate(v):
                            if x:
                                for i,(a,b_) in U[jj].items(): w[i]=w.get(i,q(0))+x*Q5(a,b_)
                        ks=sorted(k for k in w if w[k]); W.append(dict(zip(ks,ints([w[k] for k in ks]))))
                    out.append(dict(tag=tag,ch=c,ir=ir,par=par,cp=cp,d=dim[ir],m0=mlt,rk=len(pv),W=W,mx=max((abs(a)+abs(b_) for w in W for a,b_ in w.values()),default=0)))
                    print(tag,c,ir,par,cp,'mult',mlt,'kernel',len(pv),'forms',len(W),'max coef',out[-1]['mx'],'nnz',sum(map(len,W)),round(time.time()-t0,1),flush=True)
        assert tot==N,(tot,N)
    return out
if __name__=='__main__':
    BS=monos(3,FILT['tri']); BL=monos(2,FILT['l2'])
    S=blocks(BS,'S'); L=blocks(BL,'L')
    pickle.dump(dict(BS=BS,BL=BL,S=S,L=L,az=az),open('forms.pkl','wb'))
    print('unknowns',sum(len(b['W'])*(len(b['W'])+1)//2 for b in S+L),'t',time.time()-t0)
