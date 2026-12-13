/* double-precision DFS: alpha and near-minimal sign masks. bit i set => z_i = -u_i */
#include <stdint.h>
#include <string.h>
static int M; static const double *U,*V;
static double sufA[64], sufB[64], best, thr;
static uint64_t *out; static int nout, maxout; static int collect;
static void dfs(int i, double P, double mx, double mn, uint64_t mask){
    double smax=P+sufA[i], smin=P-sufB[i];
    double lb=mx-mn, t=2*mx-smax; if(t>lb)lb=t; t=smin-2*mn; if(t>lb)lb=t;
    double lim = collect? thr : best;
    if(lb>lim+1e-12) return;
    if(i==M){ double S=P,f=2*mx-S,g=S-2*mn; if(g>f)f=g;
        if(!collect){ if(f<best)best=f; }
        else if(f<=thr+1e-12){ if(nout<maxout) out[nout]=mask; nout++; }
        return; }
    double Q=P+V[i];
    dfs(i+1,Q,(i==0||Q>mx)?Q:mx,(i==0||Q<mn)?Q:mn,mask);
    Q=P-U[i];
    dfs(i+1,Q,(i==0||Q>mx)?Q:mx,(i==0||Q<mn)?Q:mn,mask|(1ULL<<i));
}
double alpha_near(int m,const double*u,const double*v,double delta,uint64_t*o,int mo,int*cnt){
    M=m;U=u;V=v; sufA[m]=sufB[m]=0;
    for(int i=m-1;i>=0;i--){sufA[i]=sufA[i+1]+v[i];sufB[i]=sufB[i+1]+u[i];}
    best=1e18; collect=0; dfs(0,0,0,0,0);
    if(mo>0){ collect=1; thr=best+delta; out=o; nout=0; maxout=mo; dfs(0,0,0,0,0); *cnt=nout; }
    return best;
}
