# independent numerics: icosahedron built combinatorially (apex, two 5-rings, apex), not from coordinates
import numpy as np
from scipy.optimize import minimize
n=12; edges=set()
def e(a,b): edges.add((min(a,b),max(a,b)))
for i in range(5):
    e(0,1+i); e(11,6+i); e(1+i,1+(i+1)%5); e(6+i,6+(i+1)%5); e(1+i,6+i); e(1+i,6+(i+1)%5)
assert len(edges)==30
A=np.zeros((12,12))
for a,b in edges: A[a,b]=A[b,a]=1
assert (A.sum(0)==5).all()
if __name__=='__main__': print(np.round(np.linalg.eigvalsh(A),6))
def en(x,h,c,m):
    X=x.reshape(n,3); r=np.linalg.norm(X,axis=1)[:,None]; S=X/r
    M=S[:,2].sum(); AS=A@S; E=.5*(S*AS).sum()-h*M+c*(M-m)**2
    G=AS.copy(); G[:,2]+=-h+2*c*(M-m); G=(G-(G*S).sum(1)[:,None]*S)/r
    return E,G.ravel()
def mini(h,c=0,m=0,tries=100,seed=0,starts=None):
    rng=np.random.default_rng(seed); best=(1e9,None); hits=[]
    for t in range(tries if starts is None else len(starts)):
        x=rng.normal(size=36) if starts is None else starts[t].ravel()
        r=minimize(en,x,args=(h,c,m),jac=True,method='L-BFGS-B',options=dict(maxiter=5000,ftol=1e-15,gtol=1e-10))
        hits.append(r.fun)
        if r.fun<best[0]: X=r.x.reshape(n,3); best=(r.fun,X/np.linalg.norm(X,axis=1)[:,None])
    return best[0],best[1],np.array(hits)
if __name__=='__main__':
    h0=2.938
    f,S,H=mini(h0,tries=1500,seed=11)
    print('h0 min',f,'M',S[:,2].sum(),'distinct low values',np.unique(np.round(H,6))[:12])
    fd=-5*5**.5-2*h0-5*(h0-1)**2/(4+5**.5); print('decagon',fd,'M2',2+10*(h0-1)/(4+5**.5))
    f1,S1,_=mini(2.5,tries=50); f1,S1,_=mini(h0,starts=[S1]); print('4theta at h0',f1,S1[:,2].sum(),np.sort(S1[:,2]))
    e0=max(f1,fd)
    for m in np.arange(4.6,5.31,.05):
        out=[]
        for c in (.2,.5,2,1000.):
            g,S,_=mini(h0,c,m,tries=60 if c<100 else 200,seed=3); out.append((g-e0,S[:,2].sum()))
        print(f'm={m:.2f}',' '.join(f'c:{a:.6f}(M={b:.3f})' for a,b in out),flush=True)
