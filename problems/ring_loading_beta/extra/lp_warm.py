"""Warm starts for lp_ascent: the 9/8 instances with one (mode one) or two (mode two) free extra pairs,
or scaled by 0.8-0.95 with 1-3 random extra pairs (mode scale); each start is ascended once.
Usage: python lp_warm.py {one|two|scale} SEED OUT.jsonl   (float heuristic; candidates need verify.py)
"""
import sys,time,json,numpy as np
sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent))
from lp_ascent import *
G=str(GOOD)+'/'
bases={n:json.load(open(G+f)) for n,f in [('maks14','maks23_m14.json'),('nguyen15','nguyen_m15.json')]}
mode=sys.argv[1]; seed=int(sys.argv[2]); out=open(sys.argv[3],'a')
rng=np.random.default_rng(seed)
best=0
def rec(**kw):
    global best
    out.write(json.dumps(kw)+'\n'); out.flush()
    if kw['a']>best: best=kw['a']; print('best',kw['a'],kw.get('tag'),flush=True)
def randpair(scale):
    s=rng.random()*scale; w=rng.random(); return w*s,(1-w)*s
t0=time.time()
for name,d in bases.items():
    U=np.array(d['u'])/16; V=np.array(d['v'])/16; m=len(U)
    if mode=='one':
        for p in range(m+1):
            for scale in (0.05,0.2,0.5,1.0):
                for rep in range(3):
                    pu,pv=randpair(scale)
                    u=np.insert(U,p,pu); v=np.insert(V,p,pv)
                    a0=alpha(u,v)
                    u2,v2,a,c=ascend(u,v,r=0.05,rmin=1e-6,maxit=300)
                    rec(tag=f'{name} one p{p} s{scale}',a0=a0,a=a,c=c,u=list(u2),v=list(v2))
    elif mode=='two':
        for rep in range(150):
            p1,p2=sorted(rng.integers(0,m+1,2)); scale=rng.choice([0.1,0.3,1.0])
            u=U.copy(); v=V.copy()
            for p in (p2,p1):
                pu,pv=randpair(scale); u=np.insert(u,p,pu); v=np.insert(v,p,pv)
            jit=rng.choice([0,0.01,0.03])
            u=np.clip(u+jit*rng.standard_normal(len(u)),0,1); v=np.clip(v+jit*rng.standard_normal(len(v)),0,1)
            s=u+v; u[s>1]/=s[s>1]; v[s>1]/=s[s>1]
            a0=alpha(u,v)
            u2,v2,a,c=ascend(u,v,r=0.05,rmin=1e-6,maxit=400)
            rec(tag=f'{name} two p{p1},{p2} s{scale} j{jit}',a0=a0,a=a,c=c,u=list(u2),v=list(v2))
    elif mode=='scale':
        for rep in range(120):
            lam=rng.choice([0.8,0.9,0.95]); k=rng.integers(1,4)
            u=U*lam; v=V*lam
            for _ in range(k):
                p=rng.integers(0,len(u)+1); pu,pv=randpair(1.0); u=np.insert(u,p,pu); v=np.insert(v,p,pv)
            a0=alpha(u,v)
            u2,v2,a,c=ascend(u,v,r=0.05,rmin=1e-6,maxit=400)
            rec(tag=f'{name} scale{lam} k{k}',a0=a0,a=a,c=c,u=list(u2),v=list(v2))
print('done',time.time()-t0,'best',best)
