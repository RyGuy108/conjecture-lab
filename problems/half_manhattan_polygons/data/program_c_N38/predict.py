# Predict a(N+1..N+4) from a(2..N) by differential approximants (order 2,3): used only as a check of the exact counts.
# python3 -I predict.py file N
import sys, itertools, statistics as st
from mpmath import mp, mpf, matrix, lu_solve
mp.dps=80
A={int(l.split()[0]):int(l.split()[1]) for l in open(sys.argv[1]) if l.strip() and l[0]!='#'}
N=int(sys.argv[2]); f=[mpf(A[n]) for n in range(2,N+1)]; M=len(f); X=4
out=[[] for _ in range(X)]
for K in (2,3):
  for L in range(-1,8):
    tot=M-L; base=tot//(K+1); rem=tot-base*(K+1)
    for d in itertools.product((0,1),repeat=K+1):
        if sum(d)!=rem: continue
        deg=[base-1+t for t in d]
        unk=[(k,i) for k in range(K+1) for i in range(deg[k]+1) if not(k==K and i==0)]; n=len(unk)+L+1
        B=matrix(n,n); r=matrix(n,1)
        for m in range(n):
            for c,(k,i) in enumerate(unk):
                if m>=i: B[m,c]=f[m-i]*mpf(m-i)**k
            if m<=L: B[m,len(unk)+m]=-1
            r[m]=-f[m]*mpf(m)**K
        s=lu_solve(B,r); g=f[:]
        for m in range(M,M+X):     # sum_{k,i} q_{k,i} (m-i)^k f_{m-i} = 0
            num=mpf(0); den=mpf(m)**K
            for c,(k,i) in enumerate(unk):
                if i==0: den+=s[c]*mpf(m)**k
                elif m>=i: num+=s[c]*g[m-i]*mpf(m-i)**k
            g.append(-num/den); out[m-M].append(g[-1])
for t in range(X):
    v=sorted(out[t]); n=len(v); v=v[n//10:n-n//10]; mu=sum(v)/len(v); sd=mp.sqrt(sum((x-mu)**2 for x in v)/len(v))
    e=A.get(N+1+t); print("a(%d) ~ %s +- %s (%d DAs, 10%% trimmed each side)"%(N+1+t,mp.nstr(mu,16),mp.nstr(sd,2),len(v)), ("exact %d, difference %s"%(e,mp.nstr(mu-e,3))) if e else "")
