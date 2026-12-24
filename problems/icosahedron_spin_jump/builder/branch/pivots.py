import numpy as np, pickle, math, sys
s=pickle.load(open('system.pkl','rb')); cols=[c[4] for c in s['cols']]; K=len(s['rep']); N=len(cols)
p=next(p for p in range(2**31-1,0,-2) if p%4==3 and p%5 in (1,4) and all(p%d for d in range(3,47000,2)))
r=pow(5,(p+1)//4,p)
assert r*r%p==5
A=np.zeros((K,N),np.int64); Ar=np.zeros((K,N)); Ac=np.zeros((K,N))
for t,c in enumerate(cols):
    for k,(a,b) in c.items(): A[k,t]=(a+b*r)%p; Ar[k,t]=a+b*5**.5; Ac[k,t]=a-b*5**.5
def greedy(M,order):
    """independent columns of M (rows x cols) greedily in given order; mod p"""
    M=M[:,order].copy(); R=M.shape[0]; row=0; out=[]
    for j in range(M.shape[1]):
        nz=np.nonzero(M[row:,j])[0]
        if len(nz)==0: continue
        i=row+nz[0]
        if i!=row: M[[row,i]]=M[[i,row]]
        iv=pow(int(M[row,j]),p-2,p); M[row,j:]=M[row,j:]*iv%p
        idx=row+1+np.nonzero(M[row+1:,j])[0]
        if len(idx): M[idx,j:]=(M[idx,j:]-M[idx,j][:,None]*M[row,j:]%p)%p
        out.append(order[j]); row+=1
        if row==R: break
    return out
def size(cs,rs):
    a=np.linalg.slogdet(Ar[np.ix_(rs,cs)])[1]/math.log(2); b=np.linalg.slogdet(Ac[np.ix_(rs,cs)])[1]/math.log(2); return a,b
g=np.array([math.gcd(*[x for v in c.values() for x in v]) for c in cols]).astype(float)
cn=np.log2(np.linalg.norm(Ar,axis=0)/g)+np.log2(np.linalg.norm(Ac,axis=0)/g)
rn=np.log2(np.linalg.norm(Ar,axis=1))+np.log2(np.linalg.norm(Ac,axis=1))
# drop dependent rows: greedy rows by small norm
rows=greedy(A.T,list(np.argsort(rn))); print('rank',len(rows))
cs=greedy(A[rows],list(np.argsort(cn))); print(len(cs)); a,b=size(cs,rows); lg=np.log2(g[cs]).sum(); print('log2 N(det)',a+b-2*lg, 'each',a-lg,b-lg)
rows=sorted(rows)
np.savez('piv.npz',rows=rows,cs=cs)
sv=np.linalg.svd(Ar[np.ix_(rows,cs)]/np.linalg.norm(Ar[np.ix_(rows,cs)],axis=0),compute_uv=False); print('cond',sv[0]/sv[-1])
