import numpy as np, pickle, scipy.linalg as sl
s=pickle.load(open('system.pkl','rb')); d=pickle.load(open('forms.pkl','rb')); r5=5**.5
cols=s['cols']; K=len(s['rep']); N=len(cols)
A=np.zeros((K,N)); 
for t,c in enumerate(cols):
    for k,(a,b) in c[4].items(): A[k,t]=a+b*r5
f=np.zeros(K)
for k,(a,b) in s['f'].items(): f[k]=a+b*r5
# scale forms to unit norm
blks=[('S',i,b) for i,b in enumerate(d['S'])]+[('L',i,b) for i,b in enumerate(d['L'])]
nrm=[];bid={}
for t,(tag,i,b) in enumerate(blks):
    bid[tag,i]=t; nrm.append(np.array([sum((x+y*r5)**2 for x,y in w.values())**.5 for w in b['W']]))
sc=np.array([1/(nrm[bid[t,i]][p]*nrm[bid[t,i]][q]) for t,i,p,q,_ in cols]); 
As=A*sc; rs=np.linalg.norm(As,axis=1); print('zero rows',(rs==0).sum()); rs[rs==0]=1; As/=rs[:,None]; fs=f/rs
sv=np.linalg.svd(As,compute_uv=False); print('sv tail',sv[:3],[ '%.1e'%x for x in sv[::50]]); rk=int((sv>1e-9*sv[0]).sum()); print('rank',rk,sv[rk-1],sv[rk] if rk<len(sv) else None)
z=np.linalg.lstsq(As,fs,rcond=1e-10)[0]; print('resid',abs(As@z-fs).max(), abs(z).max())
np.savez('num.npz',As=As,fs=fs,sc=sc,rs=rs,rk=rk)
