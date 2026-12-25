import numpy as np, pickle, math, time, flint
s=pickle.load(open('system.pkl','rb')); cols=[c[4] for c in s['cols']]; K=len(s['rep']); N=len(cols)
P=np.load('piv.npz'); rows=P['rows'].tolist(); cs=P['cs'].tolist(); sc=np.load('num.npz')['sc']; z=np.load('z.npy')*sc
BITS=40
# free variables: rational, rounded relative to the scale of the variable
piv=set(cs); free=[t for t in range(N) if t not in piv]; T=max(0,max(int(math.ceil(-math.log2(sc[t]))) for t in free))+BITS
den=1<<T; val={}
for t in free:
    k=int(math.floor(math.log2(sc[t])))-BITS  # unit 2^k
    val[t]=round(math.ldexp(z[t],-k))*2**(k+T)
rhs={k:[0,0] for k in range(K)}
for k,(a,b) in s['f'].items(): rhs[k]=[a*den,b*den]
for t in free:
    v=val[t]
    for k,(a,b) in cols[t].items(): rhs[k][0]-=a*v; rhs[k][1]-=b*v
n=len(rows); ri={k:i for i,k in enumerate(rows)}
g=[math.gcd(*[x for v in cols[t].values() for x in v]) for t in cs]
M=[[0]*(2*n) for _ in range(2*n)]
for j,t in enumerate(cs):
    for k,(a,b) in cols[t].items():
        if k in ri:
            i=ri[k]; a//=g[j]; b//=g[j]
            M[2*i][2*j]=a; M[2*i][2*j+1]=5*b; M[2*i+1][2*j]=b; M[2*i+1][2*j+1]=a
B=[[rhs[k][c]] for k in rows for c in (0,1)]
t0=time.time(); X=flint.fmpz_mat(M).solve(flint.fmpz_mat(B)); print('solve',time.time()-t0,flush=True)
from fractions import Fraction as F
D=1; xs=[X[i,0] for i in range(2*n)]
for x in xs: D=math.lcm(D,int(x.q))
print('common denominator bits',D.bit_length(),'max num bits',max(int(x.p).bit_length() for x in xs), 'mean den bits',np.mean([int(x.q).bit_length() for x in xs]))
sol={}
for t in free: sol[t]=(F(val[t],den),F(0))
for j,t in enumerate(cs):
    a,b=xs[2*j],xs[2*j+1]; sol[t]=(F(int(a.p),int(a.q))/(den*g[j]),F(int(b.p),int(b.q))/(den*g[j]))
pickle.dump(sol,open('sol.pkl','wb'))
zz=np.array([float(sol[t][0]+sol[t][1]*F(math.isqrt(5<<400),1<<200)) for t in range(N)])
print('max rel change',max(abs(zz-z)/sc))
d=D; 
for q in (2,3,5,7,11,13,17,19,23,29,31):
    e=0
    while d%q==0: d//=q; e+=1
    print(q,e,end=' ')
print('rest bits',d.bit_length())
