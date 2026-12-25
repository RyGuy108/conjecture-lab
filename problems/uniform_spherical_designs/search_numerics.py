"""Double-precision search for G-invariant t-designs (G = T, O, I; k generic orbits + special orbits).
Residual: orthonormal G-invariant harmonics; unknowns: local tangent charts; Levenberg-Marquardt."""
import os
os.environ.setdefault('OMP_NUM_THREADS','1'); os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import numpy as np, scipy.linalg as sl, scipy.sparse as sp, numba as nb, sys, json, time
from search_table import dims, E, gen
PHI=(1+5**.5)/2
def group(G):
    c=np.array([[0,0,1.],[1,0,0],[0,1,0]])
    if G=='T': gs=[np.diag([-1.,-1,1]),c]
    if G=='O': gs=[np.array([[0,-1.,0],[1,0,0],[0,0,1]]),c]
    if G=='I': gs=[.5*np.array([[1,PHI,PHI-1],[-PHI,PHI-1,1],[PHI-1,-1,PHI]]),c]
    el=[np.eye(3)]; i=0
    while i<len(el):
        for g in gs:
            h=el[i]@g
            if not any(np.abs(h-e).max()<1e-9 for e in el): el.append(h)
        i+=1
    assert len(el)==gen[G][0]; return np.array(el)
SPEC={'T':[(1,1,1),(-1,-1,-1),(1,0,0)],'O':[(1,0,0),(1,1,1),(1,1,0)],'I':[(0,PHI,1),(1,1,1),(1,0,0)]}
def orbit(M,v):
    v=np.array(v,float); v/=np.linalg.norm(v); out=[]
    for g in M:
        w=g@v
        if not any(np.abs(w-o).max()<1e-9 for o in out): out.append(w)
    return np.array(out)
@nb.njit(cache=True)
def ylm(X,t,grad):
    """real orthonormal (mean Y^2=1) harmonics as polynomials homogeneous-free in x,y,z with ambient gradient
    index l*l + (0: m=0, 2m-1: cos, 2m: sin)"""
    n=X.shape[0]; L=(t+1)**2
    V=np.zeros((n,L)); D=np.zeros((3 if grad else 0,n,L))
    for p in range(n):
        x,y,z=X[p]; c=1.;s=0.; cm=0.;sm=0.; qmm=1.
        for m in range(t+1):
            if m==1: qmm=np.sqrt(3.)
            elif m>=2: qmm=qmm*np.sqrt((2*m+1)/(2*m))
            if m>0:
                cm=c;sm=s
                c,s=x*cm-y*sm, x*sm+y*cm
            q2=0.;q1=qmm; d2=0.;d1=0.
            for l in range(m,t+1):
                if l>m:
                    if l==m+1:
                        a=np.sqrt(2*m+3.); b=0.
                    else:
                        a=np.sqrt((4.*l*l-1)/(l*l-m*m)); b=np.sqrt(((l-1.)**2-m*m)*(2*l+1)/((l*l-m*m)*(2*l-3.)))
                    q=a*z*q1-b*q2; d=a*(q1+z*d1)-b*d2
                    q2=q1;q1=q;d2=d1;d1=d
                if m==0:
                    V[p,l*l]=q1
                    if grad: D[2,p,l*l]=d1
                else:
                    j=l*l+2*m-1
                    V[p,j]=q1*c; V[p,j+1]=q1*s
                    if grad:
                        D[0,p,j]=q1*m*cm; D[1,p,j]=-q1*m*sm; D[2,p,j]=d1*c
                        D[0,p,j+1]=q1*m*sm; D[1,p,j+1]=q1*m*cm; D[2,p,j+1]=d1*s
    return V,D
def inv_basis(G,t):
    M=group(G); d=dims(G,t); rng=np.random.default_rng(7); mm=max(d)+4
    A=rng.normal(size=(mm,3)); A/=np.linalg.norm(A,axis=1)[:,None]
    S=np.zeros((mm,(t+1)**2))
    for g in M: S+=ylm(A@g.T,t,False)[0]
    S/=len(M); rows=[];cols=[];vals=[];r=0
    for l in range(1,t+1):
        if not d[l]: continue
        _,s,Vt=np.linalg.svd(S[:,l*l:(l+1)**2],full_matrices=False)
        assert s[d[l]-1]>1e-6 and (len(s)==d[l] or s[d[l]]<1e-8),(l,s)
        for i in range(d[l]):
            v=Vt[i]; nz=np.nonzero(np.abs(v)>1e-13)[0]
            rows+= [l*l+j for j in nz]; cols+=[r]*len(nz); vals+=list(v[nz]); r+=1
    return M,sp.csc_matrix((vals,(rows,cols)),shape=((t+1)**2,r)).tocsr()
class Sys:
    def __init__(s,G,t,spec=(0,0,0)):
        s.G,s.t,s.spec=G,t,tuple(spec); s.M,s.B=inv_basis(G,t); s.BT=s.B.T.tocsr(); s.n=s.B.shape[1]
        s.c=np.zeros(s.n); s.sp=np.zeros((0,3))
        for a,v in zip(spec,SPEC[G]):
            if a:
                o=orbit(s.M,v); s.sp=np.vstack([s.sp,o]); s.c+=(s.BT@ylm(o,t,False)[0].sum(0))/len(s.M)
    def res(s,X,jac=True):
        V,D=ylm(X,s.t,jac); r=s.BT@V.sum(0)+s.c
        if not jac: return r
        e1,e2=frames(X); J=np.zeros((s.n,2*len(X)))
        DB=[s.BT@D[a].T for a in range(3)]
        for q,e in ((0,e1),(1,e2)): J[:,q::2]=sum(DB[a]*e[:,a] for a in range(3))
        return r,J
def frames(X):
    a=np.where(np.abs(X[:,2:3])<.6,[[0,0,1.]],[[1.,0,0]]); e1=np.cross(a,X); e1/=np.linalg.norm(e1,axis=1)[:,None]
    return e1,np.cross(X,e1)
def move(X,d):
    e1,e2=frames(X); Y=X+d[0::2,None]*e1+d[1::2,None]*e2
    return Y/np.linalg.norm(Y,axis=1)[:,None]
def start(S,k,rng,cand=30):
    pts=[]; allp=S.sp.copy()
    for i in range(k):
        C=rng.normal(size=(cand,3)); C/=np.linalg.norm(C,axis=1)[:,None]
        best=-1
        for c in C:
            o=S.M@c; q=o[1:]@c; m=2-2*q.max()
            if len(allp): m=min(m,(2-2*(allp@c)).min())
            if m>best: best=m;bo=o;bc=c
        pts.append(bc); allp=np.vstack([allp,bo])
    return np.array(pts)
def lm(S,X,maxit=600,tol=1e-24,stall=60,log=None):
    lam=1e-2*S.n**0; r,J=S.res(X); f=r@r; hist=[f]
    under=J.shape[1]>J.shape[0]
    for it in range(maxit):
        A=J.T@J; g=J.T@r; dg=np.trace(A)/len(A)
        ok=False
        for _ in range(12):
            try: d=-sl.cho_solve(sl.cho_factor(A+lam*dg*np.eye(len(A)),check_finite=False),g,check_finite=False)
            except sl.LinAlgError: lam=lam*4+1e-14; continue
            m=np.abs(d).max()
            if m>.3: d*=.3/m
            Xn=move(X,d); rn=S.res(Xn,False); fn=rn@rn
            if fn<f: ok=True;break
            lam=lam*4+1e-14
        if not ok: break
        lam=max(lam/5,1e-15); X=Xn; r,J=S.res(X); f=r@r; hist.append(f)
        if f<tol: break
        if len(hist)>stall and hist[-1]>.97*hist[-stall] : break
    if f<1e-12:
        for _ in range(4):
            r,J=S.res(X); d=-np.linalg.lstsq(J,r,rcond=None)[0]; X=move(X,d)
        r,J=S.res(X); f=r@r
    return X,f,J,len(hist)
def mindist(S,X):
    P=np.vstack([(S.M@x) for x in X]+[S.sp]); m=9
    for i in range(len(X)):
        q=2-2*(P@X[i]); q[i*len(S.M)+0]=9; m=min(m,np.partition(q,0)[0])
    return max(m,0)**.5
def search(G,t,k,spec,starts,seed,tmax=1e9,verbose=True):
    S=Sys(G,t,spec); rng=np.random.default_rng(seed); t0=time.time(); best=9
    for a in range(starts):
        X,f,J,it=lm(S,start(S,k,rng)); best=min(best,f)
        if f<1e-20:
            sv=np.linalg.svd(J,compute_uv=False); md=mindist(S,X)
            print(f'FOUND {G} t={t} k={k} spec={spec} N={len(S.M)*k+len(S.sp)} start={a} f={f:.1e} it={it} smin={sv[-1]:.2e} cond={sv[0]/sv[-1]:.1e} mind={md:.3f} [{time.time()-t0:.0f}s]',flush=True)
            if sv[-1]>1e-3 and md>1e-3: return X
        elif verbose and a<5: print(f'  {G} t={t} k={k} {spec} start {a}: f={f:.2e} it={it} [{time.time()-t0:.0f}s]',flush=True)
        if time.time()-t0>tmax: break
    print(f'NONE {G} t={t} k={k} spec={spec} starts={a+1} best={best:.2e} [{time.time()-t0:.0f}s]',flush=True); return None
if __name__=='__main__':
    G,t,k=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); spec=tuple(int(c) for c in sys.argv[4])
    search(G,t,k,spec,int(sys.argv[5]),1000+t)
