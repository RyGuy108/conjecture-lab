# Exact decision for disks left uncertified by ns_disk.c, using the hub decomposition.
# D = vertices with deg_Q(v) > |L(v)| (|L| = 3 on the boundary, 4 inside). Requirements checked:
# every other vertex has |L(v)| = deg_Q(v), and every component of Q - D is a triangle whose
# vertices see hub sets of shape "side" {x},{y},{x,y} or "centre" {x,y},{x,w},{y,w}.
# Colour D first (phi, proper from the hub lists); each triangle keeps lists of size >= 2 = its
# degree, so (Erdos-Rubin-Taylor / Borodin) it is uncolourable only if all three reduced lists are
# one 2-set. Lemma (tri_cover.py part 1): a side triangle blocks at most one value pair on {x,y}
# and a centre triangle at most one value triple on {x,y,w}. So a bad list assignment gives hub
# lists and one pattern per triangle such that every proper phi matches some triangle's pattern.
# SAT: hub lists over K = sum of hub list sizes colours (fully general), patterns per triangle,
# one clause per candidate phi. UNSAT proves Q colourable from every list assignment.
import sys, itertools
from pysat.solvers import Cadical153
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
def analyse(L):
    E=[tuple(map(int,e.split('-'))) for e in L.split('edges=')[1].split(' ')[0].strip(',').split(',')]
    Bd=set(int(x) for x in L.split('boundary=')[1].strip().strip(',').split(','))
    n=1+max(max(e) for e in E); adj=[set() for _ in range(n)]
    for a,b in E: adj[a].add(b); adj[b].add(a)
    size=[3 if v in Bd else 4 for v in range(n)]
    D=sorted(v for v in range(n) if len(adj[v])>size[v]); Ds=set(D)
    H=set(range(n))-Ds
    assert all(size[v]==len(adj[v]) for v in H), "slack vertex"
    seen=set(); comps=[]
    for s in sorted(H):
        if s in seen: continue
        st=[s]; c=[]; seen.add(s)
        while st:
            u=st.pop(); c.append(u)
            for w in adj[u]:
                if w in H and w not in seen: seen.add(w); st.append(w)
        comps.append(c)
    tri=[]; single=[]
    for c in comps:
        if len(c)==1:
            v=c[0]; N=tuple(sorted(adj[v]&Ds)); assert len(N)==size[v]; single.append(N); continue
        assert len(c)==3 and all(len(adj[u]&set(c))==2 for u in c), "component not a triangle"
        hs=[frozenset(adj[u]&Ds) for u in c]
        allh=frozenset().union(*hs)
        sizes=sorted(len(h) for h in hs)
        # exact shapes only: side {x},{y},{x,y} with x != y; centre {x,y},{x,w},{y,w} all distinct
        if sizes==[1,1,2] and len(allh)==2 and len(set(hs))==3: tri.append(tuple(sorted(allh)))
        elif sizes==[2,2,2] and len(allh)==3 and len(set(hs))==3: tri.append(tuple(sorted(allh)))
        else: raise AssertionError("triangle of unknown shape")
    Dedges={(a,b) for a in D for b in D if a<b and b in adj[a]}
    return D, {x:size[x] for x in D}, Dedges, tri, single
def decide(L):
    D,hs,Dedges,tri,single=analyse(L)
    K=sum(hs.values())
    pool=IDPool(); X=lambda x,k: pool.id(('L',x,k)); Pv=lambda t,x,k: pool.id(('p',t,x,k))
    S=Cadical153()
    for x in D:
        for cl in CardEnc.equals([X(x,k) for k in range(K)],bound=hs[x],vpool=pool,encoding=EncType.seqcounter).clauses: S.add_clause(cl)
    for t,N in enumerate(tri):
        for x in N:
            for cl in CardEnc.equals([Pv(t,x,k) for k in range(K)],bound=1,vpool=pool,encoding=EncType.pairwise).clauses: S.add_clause(cl)
    # a single vertex v with |L(v)| hub neighbours is blocked iff the hubs show exactly L(v):
    # set variables Q(s,k), exactly |N| colours, match iff phi is injective on N with values in it
    Qv=lambda s_,k: pool.id(('q',s_,k))
    for si,N in enumerate(single):
        for cl in CardEnc.equals([Qv(si,k) for k in range(K)],bound=len(N),vpool=pool,encoding=EncType.seqcounter).clauses: S.add_clause(cl)
    # value precedence on hub lists (colours interchangeable)
    for i,x in enumerate(D):
        for k in range(1,K):
            S.add_clause([-X(x,k)]+[X(y,k-1) for y in D[:i+1]])
    def match(t,phi):
        N=tri[t]; key=('m',t)+tuple(phi[x] for x in N)
        if key in pool.obj2id: return pool.obj2id[key]
        a=pool.id(key)
        for x in N: S.add_clause([-a,Pv(t,x,phi[x])])
        return a
    nclauses=0
    for vals in itertools.product(range(K),repeat=len(D)):
        phi=dict(zip(D,vals))
        if any(phi[a]==phi[b] for a,b in Dedges): continue
        sm=[]
        for si,N in enumerate(single):
            vals_=[phi[x] for x in N]
            if len(set(vals_))<len(N): continue
            key=('ms',si)+tuple(sorted(vals_))
            if key in pool.obj2id: sm.append(pool.obj2id[key]); continue
            a=pool.id(key)
            for k in set(vals_): S.add_clause([-a,Qv(si,k)])
            sm.append(a)
        S.add_clause([-X(x,phi[x]) for x in D]+[match(t,phi) for t in range(len(tri))]+sm); nclauses+=1
    r=S.solve()
    return r, K, len(tri)+len(single), nclauses
if __name__ == "__main__":
    for i,L in enumerate(open(sys.argv[1]).read().splitlines()):
        r,K,nt,nc=decide(L)
        print(i, "a bad list assignment exists" if r else "colourable from every list assignment", f"K={K} pieces={nt} phis={nc}", flush=True)
