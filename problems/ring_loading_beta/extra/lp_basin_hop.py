"""Basin hopping with lp_ascent: perturb (jitter, resample pairs, insert/delete/swap pairs, Mobius rotation
+ block jitter), ascend, Metropolis on alpha. Writes any alpha > 9/8 + 1e-7 to OUT.
Usage: python lp_basin_hop.py {START.json|random} SEED MLO MHI SECONDS TEMP OUT.jsonl
"""
"""basin hopping: perturb + LP/MILP ascent, Metropolis on alpha, variable m in [mlo, mhi]."""
import sys,time,json,numpy as np
sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent))
from lp_ascent import *
G=str(GOOD)+'/'
start,seed,mlo,mhi,secs,T=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),float(sys.argv[5]),float(sys.argv[6])
out=open(sys.argv[7],'a')
rng=np.random.default_rng(seed)
def fix(u,v):
    u=np.clip(u,0,1); v=np.clip(v,0,1); s=u+v; u[s>1]/=s[s>1]; v[s>1]/=s[s>1]; return u,v
if start=='random':
    m=mlo; w=rng.random(m); s=rng.random(m); u,v=w*s,(1-w)*s
else:
    d=json.load(open(G+start)); u=np.array(d['u'])/16; v=np.array(d['v'])/16
u,v,a,c=ascend(u,v,r=0.05,rmin=1e-6)
best=a; cur=(u,v,a); t0=time.time(); it=0; hist={}
while time.time()-t0<secs:
    it+=1
    u,v,a=cur; u=u.copy(); v=v.copy(); m=len(u)
    mv=rng.integers(0,6)
    if mv==0:  # jitter all
        sg=rng.choice([0.01,0.03,0.08]); u=u+sg*rng.standard_normal(m); v=v+sg*rng.standard_normal(m)
    elif mv==1:  # resample k pairs
        for i in rng.choice(m,min(m,rng.integers(1,4)),replace=False):
            s=rng.random(); w=rng.random(); u[i]=w*s; v[i]=(1-w)*s
    elif mv==2 and m<mhi:  # insert pair
        p=rng.integers(0,m+1); s=rng.random(); w=rng.random(); u=np.insert(u,p,w*s); v=np.insert(v,p,(1-w)*s)
    elif mv==3 and m>mlo:  # delete pair
        p=rng.integers(0,m); u=np.delete(u,p); v=np.delete(v,p)
    elif mv==4:  # swap two pairs
        i,j=rng.choice(m,2,replace=False); u[[i,j]]=u[[j,i]]; v[[i,j]]=v[[j,i]]
    else:  # mobius rotate then jitter a block
        r=rng.integers(1,m)
        for _ in range(r): u,v=np.r_[v[-1],u[:-1]],np.r_[u[-1],v[:-1]]
        i=rng.integers(0,m); L=rng.integers(2,6); idx=np.arange(i,i+L)%m
        u[idx]+=0.05*rng.standard_normal(L); v[idx]+=0.05*rng.standard_normal(L)
    u,v=fix(u,v)
    u2,v2,a2,c2=ascend(u,v,r=0.05,rmin=1e-6,maxit=300)
    k=round(a2,4); hist[k]=hist.get(k,0)+1
    if a2>=a-1e-9 or rng.random()<np.exp((a2-a)/T):
        cur=(u2,v2,a2)
    if a2>best+1e-9:
        best=a2; print(f'{time.time()-t0:.0f}s it{it} m{len(u2)} best {a2:.9f} c{c2}',flush=True)
    if a2>1.125+1e-7:
        out.write(json.dumps(dict(a=a2,c=c2,u=list(u2),v=list(v2)))+'\n'); out.flush()
        print('ABOVE 9/8',a2,flush=True)
print('done its',it,'best',best,'hist',sorted(hist.items())[-8:],flush=True)
