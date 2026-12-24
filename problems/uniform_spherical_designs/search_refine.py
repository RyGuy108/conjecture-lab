"""Double-precision solution -> dyadic certificate: chord Newton steps with verify.py's own interval functions (so the search is not
independent of verify.py; the second checker second_check.py is) and an approximate inverse from python-flint."""
import sys,json,os,numpy as np,time
import verify as V
from search_numerics import Sys,group,frames
import scipy.linalg as sl
from fractions import Fraction as Fr
from flint import arb_mat,arb,ctx,fmpz
DEN=128
def canon(M,X):
    out=[]
    for x in X:
        o=M@x; out.append(o[np.argmax(o[:,2]+1e-3*o[:,0])])
    return np.array(out)
def refine(s,DEN=DEN):
    G,t,k=s['group'],s['t'],s['k']; M=group(G); X=canon(M,np.array(s['X']))
    # sort points for a canonical look
    X=X[np.lexsort((X[:,0],-X[:,2]))]
    n=2*k-s['free']; fixed=[]
    S=Sys(G,t,s['special']); r,J=S.res(X)
    uv=X[:,:2]/(1+X[:,2:3])
    if s['free']:
        # jacobian w.r.t. (e1,e2) of the uv frame
        u,v=uv[:,0],uv[:,1]; d=1+u*u+v*v
        e1=np.stack([1+v*v-u*u,-2*u*v,-2*u],1)/d[:,None]; e2=np.stack([-2*u*v,1+u*u-v*v,-2*v],1)/d[:,None]
        f1,f2=frames(X); T=np.zeros((2*k,2*k))
        for i in range(k):
            T[2*i:2*i+2,2*i:2*i+2]=[[f1[i]@e1[i],f1[i]@e2[i]],[f2[i]@e1[i],f2[i]@e2[i]]]
        Ju=J@T; ns=sl.null_space(Ju)  # drop coordinates where null vectors are large
        _,_,piv=sl.qr(ns.T,pivoting=True); fixed=sorted(int(c) for c in piv[:s['free']])
    if G not in V._GROUPS: V._GROUPS[G]=V.Group(G)
    g=V._GROUPS[G]; ex=g.exponents(t); assert len(ex)==n
    ch=V.chebyshev(max(max(e[0],e[1]) for e in ex)); base=[]
    for b,c,e in ex:
        mu=V.r5(0)
        if e==0:
            for i,ci in enumerate(ch[b]):
                for j,cj in enumerate(ch[c]):
                    if ci and cj: mu=mu+ci*cj*g.mean(i,j)
        base.append(V.bint(-1,V.ball(mu*Fr(s['N'],V.ORDER[G]))))
    for (size,orb,inv,v),on in zip(g.special,s['special']):
        if on:
            vals=V.q_values(g,[V.bmul(V.ball(a),inv) for a in v],ex); co=V.ball(Fr(size,V.ORDER[G]))
            base=[V.badd(f,V.bmul(co,x)) for f,x in zip(base,vals)]
    num=[round(Fr(float(a))*(1<<DEN)) for a in uv.ravel()]
    keep=[c for c in range(2*k) if c not in fixed]; ctx.prec=220; Y=None
    for it in range(12):
        fc=list(base); cols=[[0]*n for _ in keep]; pos={c:i for i,c in enumerate(keep)}; dd=[]
        for i in range(k):
            u,v=Fr(num[2*i],1<<DEN),Fr(num[2*i+1],1<<DEN); d=1+u*u+v*v; dd.append(d)
            p=(2*u/d,2*v/d,(1-u*u-v*v)/d); cen=[V.ball(a) for a in p]
            fc=[V.badd(f,x) for f,x in zip(fc,V.q_values(g,cen,ex))]
            if Y is None:
                e1=((1+v*v-u*u)/d,-2*u*v/d,-2*u/d); e2=(-2*u*v/d,(1+u*u-v*v)/d,-2*v/d)
                pw=V.powers(cen,g.top); val=[V.poly_ball(c,pw) for c in g.vcoef]; grad=[[V.poly_ball(c,pw) for c in dc] for dc in g.dcoef]
                t1,d1=V.cheb_balls(val[0],max(e[0] for e in ex)); t2,d2=V.cheb_balls(val[1],max(e[1] for e in ex))
                for c,dr in ((2*i,e1),(2*i+1,e2)):
                    if c in pos:
                        dv=[V.ball(a) for a in dr]; dg=[]
                        for gr in grad:
                            q=[V.bmul(a,b)[0] for a,b in zip(gr,dv)]; dg.append((sum(q),0))
                        for q,(b,cc,e) in enumerate(ex):
                            x=V.badd(V.bmul(V.bmul(d1[b],dg[0]),t2[cc]),V.bmul(V.bmul(d2[cc],dg[1]),t1[b]))
                            if e: x=V.badd(V.bmul(x,val[2]),V.bmul(V.bmul(t1[b],t2[cc]),dg[2]))
                            cols[pos[c]][q]=x[0]
        if Y is None:
            Jm=arb_mat(n,n,[arb((cols[c][q],-V.P)) for q in range(n) for c in range(n)]); Y=Jm.mid().inv().mid()
        st=Y*arb_mat(n,1,[arb((f[0],-V.P)) for f in fc])
        mx=0
        for a,c in enumerate(keep):
            z=st[a,0].mid(); dl=int((z*(arb(2)**DEN)).mid().floor().unique_fmpz()) if True else 0
            stp=round(Fr(dl)*dd[c//2]/2); num[c]-=stp; mx=max(mx,abs(stp))
        if mx<=4: break
    else: raise RuntimeError('no convergence %d'%mx.bit_length())
    return dict(group=G,t=t,k=k,special=list(s['special']),N=s['N'],fixed=fixed,den_log2=DEN,uv_num=num),it
