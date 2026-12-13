"""Block-move local search on integer instances (denominator 16*K) built from segments of the known 9/8
instances, on the Mobius circle (alpha is invariant under moving the last pair to the front with u, v
swapped). With K > 1 also +-1..3 moves on single coordinates. Every move is evaluated exactly
(integer DFS, alpha_int.c). Writes any alpha > 9/8 to OUT.
Usage: python motif_search.py SEED SECONDS MLO MHI TEMP OUT.jsonl [K]
"""
import sys,ctypes,json,time,numpy as np
import subprocess, tempfile
from pathlib import Path
HERE = Path(__file__).parent
GOOD = HERE.parent / "controls/verify/good"
def _build(c_name):
    d = tempfile.mkdtemp(prefix="ringlp_")
    so = f"{d}/lib.so"
    subprocess.run(["gcc", "-O2", "-shared", "-fPIC", "-o", so, str(HERE / c_name)], check=True)
    return so
lib=ctypes.CDLL(_build('alpha_int.c')); lib.alpha_int.restype=ctypes.c_longlong
def ev(seq):
    m=len(seq); U=(ctypes.c_int*m)(*[p[0] for p in seq]); V=(ctypes.c_int*m)(*[p[1] for p in seq]); c=ctypes.c_longlong()
    a=lib.alpha_int(m,U,V,ctypes.byref(c)); return a,c.value
G=str(GOOD)+'/'
seed,secs,mlo,mhi,T=int(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),float(sys.argv[5]); out=open(sys.argv[6],'a')
K=int(sys.argv[7]) if len(sys.argv)>7 else 1  # denominator 16*K
rng=np.random.default_rng(seed)
circ=[]
for f in ['maks23_m14.json','nguyen_m15.json']:
    d=json.load(open(G+f)); c=list(zip(d['u'],d['v'])); c=[(K*a,K*b) for a,b in c]; circ.append(c+[(b,a) for a,b in c])
segs=[]
for c in circ:
    L=len(c)
    for i in range(L):
        for l in range(1,9):
            s=[c[(i+j)%L] for j in range(l)]; segs.append(s); segs.append([(b,a) for a,b in s[::-1]]) if False else None
            segs.append(s[::-1])
vals=sorted(set(p for c in circ for p in c))+[(K*a,K*b) for a,b in [(0,0),(8,8),(16,0),(0,16),(4,4),(6,6),(10,6),(6,10)]]
def rot(seq,r):
    for _ in range(r): seq=[(seq[-1][1],seq[-1][0])]+seq[:-1]
    return seq
def score(a,c,m): return a - np.log(c)/(m*np.log(2)+1)
cur=[tuple(p) for p in circ[rng.integers(0,2)][:rng.choice([14,15])]] if False else None
k=rng.integers(0,2); cur=circ[k][:len(circ[k])//2]
a,c=ev(cur); best=a; sc=score(a,c,len(cur)); t0=time.time(); it=0; seen=0
while time.time()-t0<secs:
    it+=1; s=list(cur); m=len(s); mv=rng.integers(0,7 if K>1 else 5)
    s=rot(s,int(rng.integers(0,m)))
    if mv==0:  # replace a block with a library segment of same or +-1 length
        seg=segs[rng.integers(len(segs))]; i=rng.integers(0,m); l=max(1,len(seg)+rng.integers(-1,2))
        s=s[:i]+seg+s[i+l:]
    elif mv==1:  # insert a segment
        seg=segs[rng.integers(len(segs))]; i=rng.integers(0,m+1); s=s[:i]+seg[:rng.integers(1,4)]+s[i:]
    elif mv==2:  # delete a block
        i=rng.integers(0,m); s=s[:i]+s[i+rng.integers(1,3):]
    elif mv==3:  # change a pair to a vocab value
        i=rng.integers(0,m); s[i]=vals[rng.integers(len(vals))]
    elif mv>=5:  # fine move on one or two coordinates (only when K>1)
        for _ in range(rng.integers(1,3)):
            i=rng.integers(0,m); a_,b_=s[i]; d_=int(rng.integers(-3,4))
            if rng.random()<0.5: a_+=d_
            else: b_+=d_
            if rng.random()<0.3: a_-=d_  # shift between u and v
            if a_>=0 and b_>=0 and a_+b_<=16*K: s[i]=(a_,b_)
    else:  # reverse a block
        i=rng.integers(0,m-1); j=rng.integers(i+2,m+1); s=s[:i]+s[i:j][::-1]+s[j:]
    if not (mlo<=len(s)<=mhi): continue
    a2,c2=ev(s); sc2=score(a2,c2,len(s))
    if a2>best: best=a2; print(f'{time.time()-t0:.0f}s it{it} best {a2}/{16*K} m{len(s)} c{c2}',flush=True)
    if a2*1>18*K: out.write(json.dumps(dict(a=a2,c=c2,seq=s))+'\n'); out.flush(); print('ABOVE',a2,s,flush=True)
    if sc2>=sc or rng.random()<np.exp((sc2-sc)/T): cur,sc=s,sc2
print('done',it,'best',best,flush=True)
