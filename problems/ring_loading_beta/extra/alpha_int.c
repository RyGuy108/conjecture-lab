#include <stdint.h>
static int M; static const int *U,*V; static long long sA[64],sB[64],best,cnt;
static void dfs(int i,long long P,long long mx,long long mn){
  long long smax=P+sA[i],smin=P-sB[i],lb=mx-mn,t=2*mx-smax; if(t>lb)lb=t; t=smin-2*mn; if(t>lb)lb=t;
  if(lb>best)return;
  if(i==M){long long S=P,f=2*mx-S,g=S-2*mn; if(g>f)f=g; if(f<best){best=f;cnt=1;}else if(f==best)cnt++; return;}
  long long Q=P+V[i]; dfs(i+1,Q,(i==0||Q>mx)?Q:mx,(i==0||Q<mn)?Q:mn);
  Q=P-U[i]; dfs(i+1,Q,(i==0||Q>mx)?Q:mx,(i==0||Q<mn)?Q:mn);
}
long long alpha_int(int m,const int*u,const int*v,long long*c){M=m;U=u;V=v;sA[m]=sB[m]=0;
 for(int i=m-1;i>=0;i--){sA[i]=sA[i+1]+v[i];sB[i]=sB[i+1]+u[i];} best=1LL<<60;cnt=0;dfs(0,0,0,0);*c=cnt;return best;}
