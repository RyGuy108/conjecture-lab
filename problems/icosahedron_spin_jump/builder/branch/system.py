# exact linear system: sum_blocks <Z_B, M_B> = f in class coordinates (class = orbit of monomials under Aut(graph) x conj, value = SUM of coefficients over orbit)
import numpy as np, pickle, time
from sos import G,n,edges,mul,conj
t0=time.time(); d=pickle.load(open('forms.pkl','rb'))
cls={};rep=[]
def cid(m):
    k=cls.get(m)
    if k is None:
        k=len(rep); rep.append(m)
        for g in G:
            mm=tuple(sorted((g[i],a,q) for i,a,q in m)); cls[mm]=k; cls[conj(mm)]=k
    return k
cid(())
def pairorbits(b,c):
    N=len(b); idx={m:i for i,m in enumerate(b)}
    perms=[np.array([idx[tuple(sorted((g[i],a,q) for i,a,q in m))] for m in b]) for g in G]
    if c==0:
        sw=np.array([idx[conj(m)] for m in b]); perms+=[sw[p] for p in perms]
    lab=np.full((N,N),-1); first=[]
    for i in range(N):
        for j in range(i,N):
            if lab[i,j]<0:
                k=len(first)
                for p in perms: lab[p[i],p[j]]=k; lab[p[j],p[i]]=k
                first.append((i,j))
    return lab,first
cols=[] # list of (tag, block idx, i, j, {class:(a,b)})
def polys(first,b,mult):
    out=[]
    for i,j in first:
        P=mul(conj(b[i]),b[j])
        if mult: # times (M-5)
            R={}
            for m,c in P.items():
                R[m]=R.get(m,0)-5*c
                for s in range(n):
                    for k,v in mul(m,((s,1,0),)).items(): R[k]=R.get(k,0)+c*v
            P=R
        r={}
        for m,c in P.items(): k=cid(m); r[k]=r.get(k,0)+c
        out.append({k:v for k,v in r.items() if v})
    return out
for tag,B in (('S',d['BS']),('L',d['BL'])):
    for c,b in sorted(B.items()):
        lab,first=pairorbits(b,c); PP=polys(first,b,tag=='L'); no=len(first)
        for bi,blk in enumerate(d[tag]):
            if blk['ch']!=c: continue
            N=len(b); W=blk['W']; m=len(W)
            X=np.zeros((m,N),np.int64);Y=X.copy()
            for t,w in enumerate(W):
                for i,(x,y) in w.items(): X[t,i]=x;Y[t,i]=y
            sup=[np.array(sorted(w)) for w in W]
            for j in range(m):
                for i in range(j+1):
                    L=lab[np.ix_(sup[i],sup[j])].ravel(); f=1 if i==j else 2
                    xi,yi,xj,yj=X[i][sup[i]],Y[i][sup[i]],X[j][sup[j]],Y[j][sup[j]]
                    a=(np.outer(xi,xj)+5*np.outer(yi,yj)).ravel()*f; e=(np.outer(xi,yj)+np.outer(yi,xj)).ravel()*f
                    u,iv=np.unique(L,return_inverse=True); sa=np.zeros(len(u),np.int64);sb=sa.copy(); np.add.at(sa,iv,a);np.add.at(sb,iv,e)
                    r={}
                    for o,va,vb in zip(u.tolist(),sa.tolist(),sb.tolist()):
                        if va or vb:
                            for k,v in PP[o].items(): x,y=r.get(k,(0,0)); r[k]=(x+v*va,y+v*vb)
                    cols.append((tag,bi,i,j,{k:v for k,v in r.items() if v!=(0,0)}))
        print(tag,c,'pair orbits',no,'classes',len(rep),'cols',len(cols),round(time.time()-t0,1),flush=True)
# target: 20*( H0+5r5-(M-2)-(4+r5)(M-2)^2/20 )   integers in Z[sqrt5]
f={}
def add(m,a,b): k=cid(m); x,y=f.get(k,(0,0)); f[k]=(x+a,y+b)
for a,b in edges:
    add(((a,1,0),(b,1,0)),20,0); add(((a,0,1),(b,0,-1)),10,0); add(((a,0,-1),(b,0,1)),10,0)
add((),40-16,100-4)            # 100r5 +40 -4(4+r5)
for i in range(n):
    add(((i,1,0),),-20+16,4)   # -20 M + 4(4+r5) M
    for j in range(n):
        for m,c in mul(((i,1,0),),((j,1,0),)).items(): add(m,-4*c,-c)
pickle.dump(dict(cols=cols,f=f,rep=rep),open('system.pkl','wb'))
print('classes',len(rep),'cols',len(cols),'nnz',sum(len(c[4]) for c in cols),'max',max(max(abs(a),abs(b)) for c in cols for a,b in c[4].values()))
