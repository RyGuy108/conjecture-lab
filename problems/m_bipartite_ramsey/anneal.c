// SA for good colouring of K_{m,n}: n column masks (red rows); no s-set of rows red in >=s cols, no t-set blue in >=t cols
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <time.h>
typedef unsigned long long u64; static u64 x; static inline u64 rn(){x^=x<<13;x^=x>>7;x^=x<<17;return x;}
int m,n,s,t; int col[128]; int *subS[1<<17],nS[1<<17],*subT[1<<17],nT[1<<17]; int cnt[2][1<<17];
static void gen(int a,int k,int**o,int*n){if(*o)return;int c=0,cap=64;int*l=malloc(4*cap);for(int b=a;b;b=(b-1)&a)if(__builtin_popcount(b)==k){if(c==cap)l=realloc(l,4*(cap*=2));l[c++]=b;}*o=l;*n=c;}
#define PREP(a) gen(a,s,&subS[a],&nS[a]);gen(F^(a),t,&subT[F^(a)],&nT[F^(a)]);
int main(int c,char**v){m=atoi(v[1]);n=atoi(v[2]);s=atoi(v[3]);t=atoi(v[4]);double T0=atof(v[5]);int secs=atoi(v[6]);x=atoi(v[7])*0x9E3779B97F4A7C15ULL+1;int K0=atoi(v[8]);
 int F=(1<<m)-1;
 time_t st=time(0);int best=1e9;long it=0;
 while(time(0)-st<secs){memset(cnt,0,sizeof cnt);
  for(int i=0;i<n;i++){int k=K0+rn()%2;int a=0;while(__builtin_popcount(a)<k)a|=1<<(rn()%m);col[i]=a;PREP(a);for(int j=0;j<nS[a];j++)cnt[0][subS[a][j]]++;int b=F^a;for(int j=0;j<nT[b];j++)cnt[1][subT[b][j]]++;}
  int E=0;for(int a=0;a<=F;a++){if(cnt[0][a]>s-1)E+=cnt[0][a]-s+1;if(cnt[1][a]>t-1)E+=cnt[1][a]-t+1;}
  long N=c>9?atol(v[9]):20000000;for(long q=0;q<N;q++){double T=T0*(1-(double)q/N)+0.08;int i=rn()%n,a=col[i],b=a;int r=rn()%3;if(r==0)b^=1<<(rn()%m);else{int p,o;do p=rn()%m;while(0);do o=rn()%m;while(o==p);b^=1<<p;b^=1<<o;}
   if(__builtin_popcount(b)<1)continue;PREP(b);int d=0;for(int j=0;j<nS[a];j++)if(cnt[0][subS[a][j]]-->s-1)d--;for(int j=0;j<nT[F^a];j++)if(cnt[1][subT[F^a][j]]-->t-1)d--;
   for(int j=0;j<nS[b];j++)if(++cnt[0][subS[b][j]]>s-1)d++;for(int j=0;j<nT[F^b];j++)if(++cnt[1][subT[F^b][j]]>t-1)d++;
   if(d<=0||(rn()>>11)*0x1p-53<exp(-d/T)){E+=d;col[i]=b;if(E<best){best=E;fprintf(stderr,"n%d best %d\n",n,best);}if(!E)goto ok;}
   else{for(int j=0;j<nS[b];j++)cnt[0][subS[b][j]]--;for(int j=0;j<nT[F^b];j++)cnt[1][subT[F^b][j]]--;for(int j=0;j<nS[a];j++)cnt[0][subS[a][j]]++;for(int j=0;j<nT[F^a];j++)cnt[1][subT[F^a][j]]++;}
  }}
 printf("n=%d none best=%d\n",n,best);return 1;
 ok:printf("n=%d FOUND",n);for(int i=0;i<n;i++)printf(" %d",col[i]);puts("");return 0;}
