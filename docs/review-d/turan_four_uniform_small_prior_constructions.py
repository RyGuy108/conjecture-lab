"""Account D review: what do Sidorenko's published constructions (arXiv:2009.12955) give on n vertices?

k = 6: expansion (Prop. 3.1) of Example 3.3 with the critical sets of Example 3.4, best over block sizes <= 8.
k = 7: induced subgraphs of G_2 = C_2[G, G] of Example 4.3 (32 vertices), found by random-start swaps
(an upper bound on the best restriction, not proved minimal).
"""
from itertools import combinations
from math import comb
import random
H=[{int(c)-1 for c in w} for w in "1234 5678 1256 3478 1278 3456 1357 2468 1368 2457 1458 2367 1467 2358".split()]
def alpha_le(n,E,a):
    return all(any(e<=set(s) for e in E) for s in combinations(range(n),a+1))
assert alpha_le(8,H,4)
S=lambda s:{int(c)-1 for c in s}
I0=[S(x) for x in "5678 5678 5678 5678 3478 3478 2468 2367".split()]
I1=[S(x) for x in "3478 3478 1278 1278 1278 1278 1368 1467".split()]
for w in range(8):
    R=set(range(8))-I0[w]-I1[w]
    assert w not in I0[w]|I1[w]
def internal(s):  # d(w)=1: every 5-subset contains an edge, Section 2 sizes (small s)
    return {0:0,1:0,2:0,3:0,4:0,5:1,6:3,7:7,8:14}[s]
def build(sz):
    V=[];p=0
    for s in sz: V.append(list(range(p,p+s))); p+=s
    E=sum(sz[a]*sz[b]*sz[c]*sz[d] for a,b,c,d in (sorted(e) for e in H))
    E+=sum(comb(sz[x],2)*comb(sz[y],2) for x,y in combinations(range(8),2))
    for w,s in enumerate(sz):
        E+=internal(s)
        if s>=3:
            k=s//2  # split k | s-k; i = parity of #triple in first part
            odd=sum(comb(k,j)*comb(s-k,3-j) for j in (1,3)); ev=comb(s,3)-odd
            a=sum(sz[x] for x in I0[w]); b=sum(sz[x] for x in I1[w])
            if s==3:  # choose the split
                E+=min(a,b)
            else: E+=ev*a+odd*b
    return E
def comps(n,k,m):
    if k==1:
        if n<=m: yield (n,)
        return
    for i in range(min(n,m)+1):
        for r in comps(n-i,k-1,m): yield (i,)+r
for n,ours in ((16,220),(17,298),(18,388),(19,493),(20,634)):
    best=min(comps(n,8,8),key=build)
    print(f"k=6 n={n}: expansion of Example 3.3/3.4 best {build(best)} sizes {best}; repo {ours}",flush=True)
# k=7: induced subgraphs of G_2 = C_2[G,G] (32 vertices, Example 4.3)
def G(z): return z[0]^z[1]^z[2]^z[3]==0
# V(G)=Z_2^3, V' = first bit 0, V'' = first bit 1
Vp,Vq=[0,1,2,3],[4,5,6,7]
verts=[(i,x,y) for i in (0,1) for x in Vp for y in Vq]
E=[]
for q in combinations(range(32),4):
    w=[verts[t] for t in q]
    fib=[len({x for i,x,y in w if i==c}) for c in (0,1)]
    idx={i for i,x,y in w}
    ok=False
    for i in (0,1):
        j=1-i
        # E1_i: inside W_i u W_{i+1}, the W_i part in one fibre, h values form an edge of G
        xs={x for c,x,y in w if c==i}
        if len(xs)==1:
            h=[y if c==i else x for c,x,y in w]
            if len(set(h))==4 and G(h): ok=True
        if idx=={i}:
            X=sorted(x for c,x,y in w)
            if X[0]==X[1]!=X[2]==X[3]: ok=True
            if len(set(X))==4 and G(X): ok=True
    if ok: E.append(q)
print("G_2 edges",len(E),"(paper: 2488)")
bm=[sum(1<<v for v in e) for e in E]
def cnt(m): return sum(1 for b in bm if b&m==b)
inc=[[b for b in bm if b>>v&1] for v in range(32)]
random.seed(1)
for n,ours in ((16,107),(17,140),(18,180),(19,228),(20,285)):
    best=10**9
    for trial in range(60):
        s=set(random.sample(range(32),n)); m=sum(1<<v for v in s); c=cnt(m)
        improved=True
        while improved:
            improved=False
            for a in list(s):
                la=sum(1 for b in inc[a] if b&m==b)
                for z in range(32):
                    if z in s: continue
                    m2=m^(1<<a)|(1<<z)
                    g=sum(1 for b in inc[z] if b&m2==b)
                    if g<la:
                        s.remove(a); s.add(z); m=m2; c+=g-la; improved=True; break
                if improved: break
        best=min(best,c)
    print(f"k=7 n={n}: best induced subgraph of G_2 found {best}; repo {ours}",flush=True)
