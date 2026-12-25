import numpy as np, pickle, scipy.linalg as sl, time
d=np.load('num.npz'); As,fs=d['As'],d['fs']; rk=int(d['rk']); s=pickle.load(open('system.pkl','rb')); F=pickle.load(open('forms.pkl','rb'))
U,S,Vt=np.linalg.svd(As,full_matrices=False); V=Vt[:rk]; g=(U[:,:rk].T@fs)/S[:rk]   # V z = g orthonormal rows
sizes=[('S',i,len(b['W'])) for i,b in enumerate(F['S'])]+[('L',i,len(b['W'])) for i,b in enumerate(F['L'])]
# variable z_t = matrix entry (i<=j).
pos=[];t=0
for _,_,m in sizes:
    I=[(i,j) for j in range(m) for i in range(j+1)]; pos.append((t,np.array([i for i,j in I]),np.array([j for i,j in I]),m)); t+=len(I)
assert t==As.shape[1]
def mats(z):
    out=[]
    for t,I,J,m in pos: Z=np.zeros((m,m)); Z[I,J]=z[t:t+len(I)]; Z[J,I]=z[t:t+len(I)]; out.append(Z)
    return out
def grad_hinv(Zs):
    # objective -logdet ; hessian on (i<=j) variables; H^-1 applied: dZ = Z R Z form.  gradient variable: g_ij = -(2-dij) Zinv_ij ; H^{-1} g~ : with G sym matrix G_ij = g_ij/(2-dij): Z G Z
    pass
lam=1.; z=np.concatenate([np.eye(m)[I,J]*lam for t,I,J,m in pos])
w=np.concatenate([np.where(I==J,1.,.5) for t,I,J,m in pos])
def Hinv_blockdense(Zs):
    # columns: for each block matrix K (vars x vars): variable e_(kl) of dual -> Z E Z entries
    out=[]
    for (t,I,J,m),Z in zip(pos,Zs):
        # G = sum y_kl * w_kl*(E_kl+E_lk)(offdiag) or E_kk
        M=.5*(Z[np.ix_(I,I)]*Z[np.ix_(J,J)]+Z[np.ix_(I,J)]*Z[np.ix_(J,I)]); out.append(M)
    return out
t0=time.time()
for it in range(200):
    Zs=mats(z); g0=np.concatenate([-(np.linalg.inv(Z)[I,J])/w[t:t+len(I)] for (t,I,J,m),Z in zip(pos,Zs)])
    Hs=Hinv_blockdense(Zs)
    HV=np.concatenate([V[:,t:t+len(I)]@M for (t,I,J,m),M in zip(pos,Hs)],1); B=HV@V.T
    r=g-V@z; Hg=np.concatenate([M@g0[t:t+len(I)] for (t,I,J,m),M in zip(pos,Hs)])
    y=sl.solve(B,r+V@Hg,assume_a='pos'); dz=-Hg+HV.T@y
    dZ=mats(dz); st=1e9
    for Z,D in zip(Zs,dZ):
        L=np.linalg.cholesky(Z); W=sl.solve_triangular(L,D,lower=True); W=sl.solve_triangular(L,W.T,lower=True); e=np.linalg.eigvalsh((W+W.T)/2)
        st=min(st,1e9 if e[0]>=0 else -1/e[0])
    dec=sum(np.sum(np.linalg.solve(Z,D)*np.linalg.solve(Z,D).T) for Z,D in zip(Zs,dZ))**.5
    a=min(1,.8*st) if dec>.5 else 1; z=z+a*dz
    if it%5==0 or dec<1e-6: print(it,'res %.2e dec %.2e step %.3f mineig %.2e'%(np.linalg.norm(r),dec,a,min(np.linalg.eigvalsh(Z)[0] for Z in mats(z))),round(time.time()-t0,1),flush=True)
    if dec<1e-7: break
np.save('z.npy',z)
for (tg,i,m),Z in zip(sizes,mats(z)):
    e=np.linalg.eigvalsh(Z); b=F[tg][i]; print(tg,b['ch'],b['ir'],b['par'],b['cp'],m,'%.2e %.2e'%(e[0],e[-1]))
