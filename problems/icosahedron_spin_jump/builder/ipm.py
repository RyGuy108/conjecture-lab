# small dense primal-dual interior point solver (HKM direction, Mehrotra predictor-corrector)
import numpy as np, scipy.linalg as sl
def tens(M,m):
    """M: K x svec -> K x m x m symmetric"""
    T=np.zeros((M.shape[0],m,m)); t=0
    for j in range(m):
        for i in range(j+1):
            v=M[:,t]/(1 if i==j else 2**.5); T[:,i,j]=v; T[:,j,i]=v; t+=1
    return T
def stepmax(X,dX):
    L=np.linalg.cholesky(X); W=sl.solve_triangular(L,dX,lower=True); W=sl.solve_triangular(L,W.T,lower=True)
    e=np.linalg.eigvalsh((W+W.T)/2)[0]; return 1e9 if e>=0 else -1/e
def ipm(c,F,F0,maxit=80,tol=1e-12,verbose=True,x=None,lam=None,stop=None):
    """min c.x : X=sum x_i F_i - F0 >=0 ; max <F0,Y>: <F_i,Y>=c_i, Y>=0.  F: list of K x m x m"""
    K=len(c); nb=len(F); N=sum(f.shape[1] for f in F); I=[np.eye(f.shape[1]) for f in F]
    lam=lam or 10*max(1,abs(c).max()); X=[lam*i for i in I]; Y=[lam*i for i in I]; x=np.zeros(K) if x is None else x
    best=None
    for it in range(maxit):
        Rp=[np.tensordot(x,f,1)-f0-X_ for f,f0,X_ in zip(F,F0,X)]
        rd=c-sum(np.tensordot(f,Y_,2) for f,Y_ in zip(F,Y))
        mu=sum(np.sum(a*b) for a,b in zip(X,Y))/N
        p=c@x; d=sum(np.sum(a*b) for a,b in zip(F0,Y)); perr=max(abs(r).max() for r in Rp); derr=abs(rd).max()
        if verbose: print(f'{it:3d} p {p:.10f} d {d:.10f} mu {mu:.2e} perr {perr:.1e} derr {derr:.1e}',flush=True)
        if stop is not None and d>stop and derr<1e-6 and perr<1e-8: break
        if mu<tol and perr<1e-9 and derr<1e-9: break
        Xi=[np.linalg.inv(a) for a in X]; Xi=[(a+a.T)/2 for a in Xi]
        B=np.zeros((K,K))
        for f,xi,y in zip(F,Xi,Y):
            G=np.matmul(np.matmul(xi,f),y); G=(G+G.transpose(0,2,1))/2; m=f.shape[1]; B+=f.reshape(K,m*m)@G.reshape(K,m*m).T
        B=(B+B.T)/2; sc=1/np.sqrt(np.diag(B)); Bs=B*sc[:,None]*sc[None]
        try: cf=sl.cho_factor(Bs+1e-15*np.eye(K))
        except Exception: 
            try: cf=sl.cho_factor(Bs+1e-12*np.eye(K))
            except Exception: print('schur fail'); break
        def solve(r):
            z=sl.cho_solve(cf,r*sc)*sc
            for _ in range(3): z=z+sl.cho_solve(cf,(r-B@z)*sc)*sc
            return z
        def direction(R):
            # X dY + dX Y = R (sym), dX=sum dx F + Rp  ; dY = X^-1(R - dX Y)
            T=[xi@(r-rp@y) for xi,r,rp,y in zip(Xi,R,Rp,Y)]; T=[(t+t.T)/2 for t in T]
            dx=solve(-rd+sum(np.tensordot(f,t,2) for f,t in zip(F,T)))
            dX=[np.tensordot(dx,f,1)+rp for f,rp in zip(F,Rp)]
            dY=[xi@(r-dx_@y) for xi,r,dx_,y in zip(Xi,R,dX,Y)]; return dx,dX,[(t+t.T)/2 for t in dY]
        try:
            dx,dX,dY=direction([-a@b for a,b in zip(X,Y)])
            ap=min(1,min(stepmax(a,b) for a,b in zip(X,dX))); ad=min(1,min(stepmax(a,b) for a,b in zip(Y,dY)))
            mu2=sum(np.sum((a+ap*da)*(b+ad*db)) for a,da,b,db in zip(X,dX,Y,dY))/N; sg=min(1,max((mu2/mu)**2,1e-3 if perr<1e-8 and derr<1e-8 else .05))
            dx,dX,dY=direction([sg*mu*i-a@b-da@db for i,a,b,da,db in zip(I,X,Y,dX,dY)])
            ap=min(1,.95*min(stepmax(a,b) for a,b in zip(X,dX))); ad=min(1,.95*min(stepmax(a,b) for a,b in zip(Y,dY)))
        except np.linalg.LinAlgError: print('step fail'); break
        x=x+ap*dx; X=[a+ap*b for a,b in zip(X,dX)]; Y=[a+ad*b for a,b in zip(Y,dY)]
    return x,X,Y,p,d
def sdp(f,Ms,sizes,**k):
    """max g: f - g*e0 = sum_blocks <M,Z>;  moments y (y0=1).  returns primal,dual,y,Z"""
    T=[tens(M,m) for M,m in zip(Ms,sizes)]
    # orthonormalise the classes for conditioning
    x,X,Y,p,d=ipm(f[1:],[t[1:] for t in T],[-t[0] for t in T],**k)
    return p+f[0],d+f[0],np.concatenate([[1],x]),Y
if __name__=='__main__':
    from sos import *; import sys,time
    s=SOS(2 if sys.argv[1]=='l2' else 3,FILT[sys.argv[1]]); Ms=s.matrices(); t=time.time()
    r=sdp(s.poly_vec(target(2.938,.5,4.925)),Ms,[B['U'].shape[1] for B in s.blk]); print(r[0],r[1],time.time()-t)
