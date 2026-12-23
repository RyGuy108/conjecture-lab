# Independent cross-check of ns_disk.c on small graphs: expands the graph polynomial exactly
# (exponents capped at 0 for the apex and 3 elsewhere) and lists the (graph, apex) pairs with no
# admissible monomial. Agrees with ns_disk.c on every triangulation with 5 to 9 vertices.
# Independent check: expand the graph polynomial exactly and test for an admissible monomial.
import sys
def read(data):
    assert data[:15]==b">>planar_code<<"; i=15; out=[]
    while i<len(data):
        N=data[i]; i+=1; nb=[]
        for v in range(N):
            l=[]
            while data[i]!=0: l.append(data[i]-1); i+=1
            i+=1; nb.append(l)
        out.append(nb)
    return out
def certified(nb,z):
    N=len(nb); E=sorted({(min(u,v),max(u,v)) for u in range(N) for v in nb[u]})
    cap=[3]*N; cap[z]=0
    poly={tuple([0]*N):1}
    for (u,v) in E:
        new={}
        for mon,c in poly.items():
            for w,s in ((u,1),(v,-1)):
                if mon[w]+1>cap[w]: continue
                m=list(mon); m[w]+=1; m=tuple(m)
                new[m]=new.get(m,0)+s*c
        poly={m:c for m,c in new.items() if c}
    return any(c for c in poly.values())
def uncertified(data):
    return [(g,z) for g,nb in enumerate(read(data),1) for z in range(len(nb)) if not certified(nb,z)]
if __name__ == "__main__":
    data=sys.stdin.buffer.read()
    print(len(read(data)), "uncertified:", uncertified(data))
