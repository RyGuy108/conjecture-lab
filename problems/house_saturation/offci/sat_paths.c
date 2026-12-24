/* Off-CI filter, the older of the two programs; sat_cover.c uses another method. Reads graph6 (n<=30) on stdin, prints saturated graphs.
   house = 5-cycle + one chord (subgraph, not induced). edge uv lies in a house of G+uv iff
   (a) there is a path u x y z v (4 edges, G) having a chord other than uv, or
   (b) u,v have a common neighbour w and a 3-edge path u p q v avoiding w (uv is the chord). */
#include <stdio.h>
#include <string.h>
typedef unsigned int B;
#define F(i,m) for(B _##i=(m);_##i&&((i=__builtin_ctz(_##i)),1);_##i&=_##i-1)
static int n; static B N[32];
static int inh(int u,int v){ /* ignores edge uv itself */
  int x,y,z; B Nu=N[u]&~(1u<<v),Nv=N[v]&~(1u<<u),uv=(1u<<u)|(1u<<v);
  F(x,Nu) { F(z,Nv&~(1u<<x)) {
     B ys=N[x]&N[z]&~uv&~(1u<<x)&~(1u<<z);
     if(ys && ((N[x]>>z&1)||(N[u]>>z&1)||(N[v]>>x&1))) return 1;
     if(ys & (N[u]|N[v])) return 1;           /* chord uy or yv */
     if((N[x]>>z&1) && (Nu&Nv&~(1u<<x)&~(1u<<z))) return 1; /* (b) p=x,q=z */
  }}
  return 0;}
int main(int c,char**a){char s[256];int all=c>1;long tot=0,k=0;
  while(fgets(s,256,stdin)){ if(s[0]=='>')continue; n=s[0]-63; memset(N,0,sizeof N);
    int p=1,b=5,m=0; for(int j=1;j<n;j++)for(int i=0;i<j;i++){ if((s[p]-63)>>b&1){N[i]|=1u<<j;N[j]|=1u<<i;m++;} if(--b<0){b=5;p++;}}
    tot++; int ok=1;
    for(int j=1;ok&&j<n;j++)for(int i=0;i<j;i++) if(N[i]>>j&1){ if(inh(i,j)){ok=0;break;} }
    if(!ok)continue;
    for(int j=1;ok&&j<n;j++)for(int i=0;i<j;i++) if(!(N[i]>>j&1)&&!inh(i,j)){ok=0;break;}
    if(ok){k++; s[strcspn(s,"\n")]=0; printf("%s %d",s,m); for(int d=0;d<n;d++){int q=0;for(int i=0;i<n;i++)q+=__builtin_popcount(N[i])==d; if(q)printf(" %d^%d",d,q);} puts("");}}
  fprintf(stderr,"n=%d read %ld sat %ld\n",n,tot,k);}
