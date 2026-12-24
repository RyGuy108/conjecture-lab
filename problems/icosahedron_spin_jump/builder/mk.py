# build an exact rational certificate:  H_h - g + c(M-m)^2 = sum_ch sum_ab Q^ch_ab conj(m_a) m_b,  Q^ch rational PD
import sys,json; from fractions import Fraction as Fr; from sos import *
def interior(s,f,Ms,slackfrac):
    """f = f_{H..}-g.  runs the IPM until its (strictly feasible) dual value exceeds slack; returns PD Gram with sum = f exactly up to rounding"""
    from ipm import tens,ipm
    T=[tens(M,B['U'].shape[1]) for M,B in zip(Ms,s.blk)]
    x,X,Y,p,d=ipm(f[1:],[t[1:] for t in T],[-t[0] for t in T],stop=-f[0]+slackfrac,verbose=False)
    print('slack of dual point over g:',d+f[0],flush=True); assert d+f[0]>0
    qs=[np.zeros(o['no']) for o in s.orb]
    for B,Z in zip(s.blk,Y):
        o=s.orb[B['orb']]; W=B['U']@Z@B['U'].T; W=(W+W.T)/2
        qs[B['orb']]+=np.bincount(o['lab'].ravel(),W.ravel(),minlength=o['no'])/o['cnt']
    o=s.orb[0]; i=o['b'].index(()); qs[0][o['lab'][i,i]]+=d+f[0]
    return qs
def build(filt,h,c,m,g,out,slack=0.,bits=int(__import__("os").environ.get("BITS","36")),deg=3):
    s=SOS(deg,FILT[filt]); Ms=s.matrices()
    PF={k:Fr(v).limit_denominator(1) if False else v for k,v in target_exact(h,c,m).items()}; PF[()]=PF.get((),0)-g
    f=s.poly_vec({k:float(v) for k,v in PF.items()})
    qs=interior(s,f,Ms,slack)
    ff=[Fr(0)]*s.nv
    for k,v in PF.items(): ff[s.cls[k]]+=v
    K=[sp.csr_matrix((o['V'],(o['I'],o['J'])),shape=(s.nv,o['no'])) for o in s.orb]; Kall=sp.hstack(K).tocsr(); q=np.concatenate(qs)
    wt=1/np.concatenate([o['cnt'] for o in s.orb]); KW=(Kall@sp.diags(wt)); S=(KW@Kall.T).toarray()
    for it in range(4):
        r=f-Kall@q; print('residual',abs(r).max()); q=q+wt*(Kall.T@np.linalg.solve(S,r))
    Q=[Fr(int(round(x*2**bits)),2**bits) for x in q]
    Kc=Kall.tocsc(); r=list(ff); pure={}
    for o in range(Kc.shape[1]):
        ks=Kc.indices[Kc.indptr[o]:Kc.indptr[o+1]]; vs=Kc.data[Kc.indptr[o]:Kc.indptr[o+1]]
        nz=[(int(k),int(v)) for k,v in zip(ks,vs) if v]
        for k,v in nz: r[k]-=v*Q[o]
        if len(nz)==1 and (nz[0][0] not in pure or abs(nz[0][1])>abs(pure[nz[0][0]][1])): pure[nz[0][0]]=(o,nz[0][1])
    print('classes without pure pivot',[s.rep[k] for k in range(s.nv) if k not in pure][:5]); mx=0
    for k in range(s.nv):
        if r[k]: o,v=pure[k]; Q[o]+=r[k]/v; mx=max(mx,abs(float(r[k]/v)))
    print('largest exact correction',mx)
    off=0; data=dict(h=str(h),c=str(c),m=str(m),g=str(g),edges=sorted(edges),blocks=[])
    for o in s.orb:
        qq=Q[off:off+o['no']]; off+=o['no']; Qm=np.array([float(x) for x in qq])[o['lab']]
        print('charge',o['ch'],'N',len(o['b']),'orbits',o['no'],'min eig',np.linalg.eigvalsh(Qm)[0])
        data['blocks'].append(dict(ch=o['ch'],basis=o['b'],values=[str(x) for x in qq],lab=o['lab'].tolist()))
    json.dump(data,open(out,'w')); return data
def target_exact(h,c,m):
    P={}
    for a,b in edges:
        P[((a,1,0),(b,1,0))]=Fr(1); P[((a,0,1),(b,0,-1))]=Fr(1,2); P[((a,0,-1),(b,0,1))]=Fr(1,2)
    for i in range(n):
        P[((i,1,0),)]=-h-2*c*m; P[((i,2,0),)]=c
        for j in range(i): k=((j,1,0),(i,1,0)); P[k]=P.get(k,Fr(0))+2*c
    P[()]=c*m*m; return P
if __name__=='__main__':
    a=sys.argv; build(a[1],Fr(a[2]),Fr(a[3]),Fr(a[4]),Fr(a[5]),a[6],float(a[7]))
