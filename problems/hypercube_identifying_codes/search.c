// Simulated annealing for r-identifying codes of size K in F_2^n (search only; verify.py re-checks).
// usage: search n r K millions_of_iterations seed [outfile]
// Deterministic for a given seed: the temperature falls linearly from 2.0 to 0.02 over the
// iteration budget, and the run stops early when the cost reaches 0.
// cost = #words with empty I_r(C;x) + #pairs with equal I_r(C;x), tracked through a 64-bit
// XOR signature per word (random key per codeword) and a hash multiset of signatures.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>
static int n,r,K,N; static uint64_t *key,*sig; static int *ball,bs; static char *inC;
// hash multiset of signatures
#define HB 20
static uint64_t hk[1<<HB]; static int hc[1<<HB];
static long cost;
static uint64_t rng=88172645463325252ULL; static inline uint64_t xr(){rng^=rng<<13;rng^=rng>>7;rng^=rng<<17;return rng;}
static int hfind(uint64_t s){uint32_t h=(uint32_t)((s*0x9E3779B97F4A7C15ULL)>>(64-HB));while(hc[h]&&hk[h]!=s)h=(h+1)&((1<<HB)-1);return h;}
static void hadd(uint64_t s,int d){ if(s==0){cost+=d; return;} // uncovered count handled: sig 0 counts as uncovered
  int h=hfind(s); if(d>0){cost+=hc[h]; if(!hc[h])hk[h]=s; hc[h]++;} else {hc[h]--; cost-=hc[h]; if(!hc[h]){ /* deletion in linear probing: rehash cluster */ int j=(h+1)&((1<<HB)-1); hk[h]=0; while(hc[j]){uint64_t k2=hk[j];int c2=hc[j];hc[j]=0;hk[j]=0;int h2=hfind(k2);hk[h2]=k2;hc[h2]=c2;j=(j+1)&((1<<HB)-1);} } } }
static void flip(int c){ for(int i=0;i<bs;i++){int v=c^ball[i]; hadd(sig[v],-1); sig[v]^=key[c]; hadd(sig[v],+1);} inC[c]^=1; }
int main(int argc,char**argv){ n=atoi(argv[1]);r=atoi(argv[2]);K=atoi(argv[3]);double mil=atof(argv[4]); long maxit=(long)(mil*1e6);rng^=atoll(argv[5])*2654435761ULL; for(int i=0;i<10;i++)xr();
 N=1<<n; key=malloc(8*N);sig=calloc(N,8);inC=calloc(N,1); ball=malloc(4*N); bs=0; for(int x=0;x<N;x++) if(__builtin_popcount(x)<=r) ball[bs++]=x;
 for(int i=0;i<N;i++) key[i]=xr()|1;
 cost=N; // all uncovered (sig 0 counted via hadd(0) path: start with N uncovered)
 int *code=malloc(4*K); int *pos=malloc(4*N); for(int i=0;i<N;i++)pos[i]=-1;
 // random initial code
 for(int i=0;i<K;i++){int c; do c=xr()%N; while(inC[c]); code[i]=c;pos[c]=i;flip(c);}
 double T=2.0; long it=0; long best=cost; 
 while(1){ it++; if((it&4095)==0){ if(it>maxit)break; T=2.0*(1-(double)it/maxit)+0.02; }
  int i=xr()%K; int a=code[i]; int b; 
  // pick b near a with prob 1/2 else random
  if(xr()&1){ b=a^ball[1+xr()%(bs-1)]; } else b=xr()%N; if(inC[b])continue;
  long old=cost; flip(a); flip(b); long d=cost-old;
  if(d<=0 || (double)(xr()%1000000)/1e6 < __builtin_exp(-d/T)){ code[i]=b; pos[a]=-1;pos[b]=i; if(cost<best){best=cost;} if(cost==0)break; }
  else { flip(b); flip(a); }
 }
 printf("n=%d r=%d K=%d cost=%ld best=%ld it=%ld\n",n,r,K,cost,best,it);
 if(cost==0){ FILE*f; char fn[256]; if(argc>6) snprintf(fn,sizeof fn,"%s",argv[6]); else sprintf(fn,"code_n%d_r%d_K%d.txt",n,r,K); f=fopen(fn,"w"); for(int i=0;i<K;i++)fprintf(f,"%d\n",code[i]); fclose(f);} 
 return cost==0?0:1; }
