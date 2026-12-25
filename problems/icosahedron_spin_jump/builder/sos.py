# independent moment/SOS code. monomial = sorted tuple of (site, a, q): z^a * u^q (q>0) or v^-q (q<0), u=x+iy, v=x-iy, uv=1-z^2
import numpy as np, itertools, scipy.sparse as sp, time, sys
from math import comb
from num import A,n,edges
def autos():
    out=[]
    nb=[set(np.nonzero(A[i])[0]) for i in range(n)]
    def rec(p):
        k=len(p)
        if k==n: out.append(tuple(p)); return
        for v in range(n):
            if v in p: continue
            if all((i in nb[k])==(p[i] in nb[v]) for i in range(k)): rec(p+[v])
    rec([]); return out
G=autos(); assert len(G)==120
def dist():
    D=np.full((n,n),9); np.fill_diagonal(D,0)
    P=np.eye(n)
    for k in range(1,4):
        P=P@(A+np.eye(n)); D[(P>0)&(D==9)]=k
    return D
D=dist(); assert D.max()==3
def conj(m): return tuple((i,a,-q) for i,a,q in m)
def mul(m1,m2):
    """product of normal-form monomials -> dict of normal-form monomials with integer coefficients"""
    d={}
    for i,a,q in m1: d[i]=(a,q)
    res=[((),1)]; fac=[]
    for i,a,q in m2:
        if i in d: fac.append((i,)+d.pop(i)+(a,q))
        else: fac.append((i,a,q,0,0))
    for i,(a,q) in d.items(): fac.append((i,a,q,0,0))
    fac.sort()
    for i,a,q,b,r in fac:
        k=min(abs(q),abs(r)) if q*r<0 else 0
        opts=[]
        for t in range(k+1): # (1-z^2)^k
            aa=a+b+2*t; qq=q+r
            opts.append(((i,aa,qq),) if (aa or qq) else ()); 
        res=[(m+o,c*comb(k,t)*(-1)**t) for m,c in res for t,o in enumerate(opts)]
    out={}
    for m,c in res: out[m]=out.get(m,0)+c
    return out
def monos(maxdeg,filt):
    """all monomials of degree<=maxdeg with the support filter in top degree 3; grouped by charge>=0"""
    B={}
    opts=[(a,q) for a in range(maxdeg+1) for q in range(-maxdeg,maxdeg+1) if 0<a+abs(q)<=maxdeg]
    for k in range(maxdeg+1):
        for S in itertools.combinations(range(n),k):
            for ch in itertools.product(opts,repeat=k):
                deg=sum(a+abs(q) for a,q in ch)
                if deg>maxdeg: continue
                if deg==3 and not filt(S): continue
                m=tuple((i,a,q) for i,(a,q) in zip(S,ch)); c=sum(q for _,_,q in m)
                if c>=0: B.setdefault(c,[]).append(m)
    for c in B: B[c].sort(key=lambda m:(sum(a+abs(q) for _,a,q in m),m))
    return B
class SOS:
    def __init__(s,maxdeg,filt=lambda S:False):
        t0=time.time(); s.cls={}; s.rep=[]; s.cid(())
        s.B=monos(maxdeg,filt); s.blk=[]
        for c,b in sorted(s.B.items()): s.addblock(c,b)
        s.nv=len(s.rep)
        print('basis sizes',{c:len(b) for c,b in s.B.items()},'classes',s.nv,'blocks',[(x['ch'],x['d'],x['U'].shape[1]) for x in s.blk],'t',round(time.time()-t0,1),flush=True)
    def cid(s,m):
        k=s.cls.get(m)
        if k is None:
            k=len(s.rep); s.rep.append(m)
            for g in G:
                mm=tuple(sorted((g[i],a,q) for i,a,q in m)); s.cls[mm]=k; s.cls[conj(mm)]=k
        return k
    def addblock(s,c,b):
        N=len(b); idx={m:i for i,m in enumerate(b)}
        perms=[np.array([idx[tuple(sorted((g[i],a,q) for i,a,q in m))] for m in b]) for g in G]
        if c==0:
            sw=np.array([idx[conj(m)] for m in b]); perms+= [sw[p] for p in perms]
        # orbits of pairs
        lab=np.full((N,N),-1); no=0; first=[]
        for i in range(N):
            for j in range(i,N):
                if lab[i,j]<0:
                    for p in perms: lab[p[i],p[j]]=no; lab[p[j],p[i]]=no
                    first.append((i,j)); no+=1
        cnt=np.bincount(lab.ravel(),minlength=no)
        # coefficient of class k in sum_ab Q_ab conj(m_a) m_b for Q = orbit indicator
        I=[];J=[];V=[]
        for o,(i,j) in enumerate(first):
            for m,cf in mul(conj(b[i]),b[j]).items(): I.append(s.cid(m));J.append(o);V.append(cf*cnt[o])
        s_=dict(ch=c,b=b,lab=lab,no=no,cnt=cnt,I=I,J=J,V=V)
        s.B[c]=b; s.__dict__.setdefault('orb',[]).append(s_)
        rng=np.random.default_rng(7+c)
        R=rng.normal(size=no)[lab]; R2=rng.normal(size=no)[lab]
        w,E=np.linalg.eigh(R); sp_=[];i=0
        while i<N:
            j=i
            while j+1<N and w[j+1]-w[j]<1e-8*abs(w).max(): j+=1
            sp_.append(E[:,i:j+1]); i=j+1
        groups=[]
        for X in sp_:
            chi=np.array([np.sum(X[p]*X) for p in perms[:]])
            for gchi,Xs in groups:
                if abs(gchi-chi).max()<1e-6: Xs.append(X); break
            else: groups.append((chi,[X]))
        tot=0
        for chi,Xs in groups:
            d=Xs[0].shape[1]; assert abs(np.mean(chi**2)-1)<1e-6,(np.mean(chi**2),d)
            cols=[Xs[0]]
            for X in Xs[1:]:
                T=Xs[0].T@R2@X; T/=np.linalg.norm(T)/np.sqrt(d); assert abs(T@T.T-np.eye(d)).max()<1e-6
                cols.append(X@T.T)
            U=np.stack(cols,2) # N x d x mult
            s.blk.append(dict(ch=c,d=d,U=U[:,0,:],Uall=U,orb=len(s.orb)-1)); tot+=d*len(Xs)
        assert tot==N
    def matrices(s):
        """per block: matrix (nclass x m(m+1)/2) mapping Z (svec) to class coefficients"""
        out=[]
        for B in s.blk:
            o=s.orb[B['orb']]; U=B['U']; m=U.shape[1]; iu=[(i,j) for j in range(m) for i in range(j+1)]
            K=sp.csr_matrix((o['V'],(o['I'],o['J'])),shape=(s.nv,o['no']))
            # U Z U^T d averaged over orbits: value on orbit = mean over orbit entries
            T=np.zeros((o['no'],len(iu)))
            for t,(i,j) in enumerate(iu):
                W=np.outer(U[:,i],U[:,j]); W=(W+W.T)/2*(1 if i==j else 2**.5)
                T[:,t]=np.bincount(o['lab'].ravel(),W.ravel(),minlength=o['no'])/o['cnt']
            M=K@T; M[abs(M)<1e-12]=0; out.append(M)
        return out
    def poly_vec(s,P):
        """class vector of an invariant polynomial, given as dict monomial->coef"""
        c=np.zeros(s.nv)
        for m,v in P.items(): c[s.cls[m]]+=v
        return c
def H_poly(h):
    P={}
    for a,b in edges:
        P[((a,1,0),(b,1,0))]=1; P[((a,0,1),(b,0,-1))]=.5; P[((a,0,-1),(b,0,1))]=.5
    for i in range(n): P[((i,1,0),)]=-h
    return P
def target(h,c,m):
    """H - h M + c (M-m)^2"""
    P=H_poly(h)
    for i in range(n):
        P[((i,1,0),)]+=-2*c*m; P[((i,2,0),)]=c
        for j in range(i): 
            k=((j,1,0),(i,1,0)); P[k]=P.get(k,0)+2*c
    P[()]=c*m*m; return P
def trianti(S): return len(S)==1 or (len(S)==2 and D[S[0],S[1]]!=2) or (len(S)==3 and max(D[S[0],S[1]],D[S[0],S[2]],D[S[1],S[2]])<=1)
def tri(S): return max([D[a,b] for a in S for b in S])<=1
def anti(S): return len(S)==1 or (len(S)==2 and D[S[0],S[1]]==3)
FILT=dict(l2=lambda S:False,trianti=trianti,tri=tri,single=lambda S:len(S)==1,edge=lambda S:len(S)<=2 and tri(S),anti=anti,all=lambda S:True)
