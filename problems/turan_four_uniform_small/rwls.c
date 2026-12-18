// Weighted local search for Turán (n,k,r)-systems that scales past n = 16 (used for n = 16..23).
// Score bookkeeping is incremental (gain of each r-subset outside the family, loss of each block
// inside), so a step costs O(C(n-r,k-r) * C(k,r)) instead of a pass over the family.
// Each step: pick a random uncovered k-subset, add its non-tabu r-subset of largest weighted gain,
// drop the block (other than the one just added) of smallest weighted loss, make it tabu for
// TENURE..2*TENURE steps, and add 1 to the weight of every uncovered k-subset. Whenever every
// k-subset is covered, the family is written to OUTPREFIX_n<N>_b<B>.txt (one block per line,
// vertices 1..n) and the block of smallest loss is dropped, so the run descends in B.
// Optional INIT is a file of blocks to start from (for example extend.py's output); otherwise a
// greedy cover is the start. Floats appear only in timing; covers are checked by verify.py.
//
// gcc -O2 -o rwls rwls.c
// ./rwls N K R B0 SECONDS SEED OUTPREFIX [TENURE] [INIT]
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>
static uint64_t s=88172645463325252ULL; static inline uint64_t xr(){s^=s<<13;s^=s>>7;s^=s<<17;return s;}
static long binom[40][40];
int n,k,r,NK,NR;
int *rmask,*kmask; int *Kin; // Kin[e*nin+t] r-set indices inside k-set e
int *Rcov; int ncov,nin; // Rcov[j*ncov+q]
int *cnt,*inF,*F,*posF,nb; long *w,*score; int *conf; long *age;
int *ul,*up,nu;
static int rank_r(int m){ int rk=0,c=0; for(int i=0;i<n;i++) if(m>>i&1){ c++; rk+=binom[i][c]; } return rk; }
void uadd(int e){up[e]=nu;ul[nu++]=e;} void udel(int e){int p=up[e];int l=ul[--nu];ul[p]=l;up[l]=p;}
void addb(int j){ inF[j]=1; posF[j]=nb; F[nb++]=j; score[j]=0;
  for(int q=0;q<ncov;q++){int e=Rcov[j*ncov+q];
    if(cnt[e]==0){ udel(e); score[j]+=w[e]; for(int t=0;t<nin;t++){int i=Kin[e*nin+t]; if(i!=j) score[i]-=w[e]; } }
    else if(cnt[e]==1){ for(int t=0;t<nin;t++){int i=Kin[e*nin+t]; if(inF[i]&&i!=j){score[i]+=w[e];break;} } }
    cnt[e]++; }
  score[j]=-score[j]; // in F: score = -loss
  for(int q=0;q<ncov;q++){int e=Rcov[j*ncov+q]; for(int t=0;t<nin;t++) conf[Kin[e*nin+t]]=1;}
}
void delb(int j){ inF[j]=0; int p=posF[j]; int l=F[--nb]; F[p]=l; posF[l]=p; score[j]=0;
  for(int q=0;q<ncov;q++){int e=Rcov[j*ncov+q]; cnt[e]--;
    if(cnt[e]==0){ uadd(e); score[j]+=w[e]; for(int t=0;t<nin;t++){int i=Kin[e*nin+t]; if(i!=j) score[i]+=w[e]; } }
    else if(cnt[e]==1){ for(int t=0;t<nin;t++){int i=Kin[e*nin+t]; if(inF[i]){score[i]-=w[e];break;} } } }
  conf[j]=0;
  for(int q=0;q<ncov;q++){int e=Rcov[j*ncov+q]; for(int t=0;t<nin;t++){int i=Kin[e*nin+t]; if(i!=j) conf[i]=1;}}
}
void dump(const char*pre,int b){ char fn[256]; sprintf(fn,"%s_n%d_b%d.txt",pre,n,b); FILE*f=fopen(fn,"w");
  for(int t=0;t<nb;t++){ int m=rmask[F[t]]; int first=1; for(int i=0;i<n;i++) if(m>>i&1){ fprintf(f,first?"%d":" %d",i+1); first=0;} fprintf(f,"\n"); } fclose(f); }
int main(int argc,char**argv){
  n=atoi(argv[1]);k=atoi(argv[2]);r=atoi(argv[3]);int b=atoi(argv[4]);double secs=atof(argv[5]);s^=(uint64_t)atoll(argv[6])*0x9E3779B97F4A7C15ULL; for(int i=0;i<20;i++)xr(); const char*pre=argv[7];
  for(int i=0;i<40;i++){binom[i][0]=1;for(int j=1;j<=i;j++)binom[i][j]=binom[i-1][j-1]+(j<=i-1?binom[i-1][j]:0);}
  NR=binom[n][r]; NK=binom[n][k]; nin=binom[k][r]; ncov=binom[n-r][k-r];
  rmask=malloc(sizeof(int)*NR); kmask=malloc(sizeof(int)*NK);
  { int a=0; for(int m=0;m<(1<<n);m++) if(__builtin_popcount(m)==r){ rmask[a]=m; if(rank_r(m)!=a){fprintf(stderr,"rank bug\n");return 1;} a++; } }
  Kin=malloc(sizeof(int)*(long)NK*nin); Rcov=malloc(sizeof(int)*(long)NR*ncov); int *rc=calloc(NR,sizeof(int));
  { int e=0; for(int m=0;m<(1<<n);m++) if(__builtin_popcount(m)==k){ kmask[e]=m; int pos[32],c=0; for(int i=0;i<n;i++) if(m>>i&1) pos[c++]=i;
      int t=0; // enumerate r-subsets of k positions
      int idx[8]; for(int i=0;i<r;i++) idx[i]=i;
      while(1){ int sm=0; for(int i=0;i<r;i++) sm|=1<<pos[idx[i]]; int j=rank_r(sm); Kin[(long)e*nin+t++]=j; Rcov[(long)j*ncov+rc[j]++]=e;
        int i=r-1; while(i>=0 && idx[i]==k-r+i) i--; if(i<0) break; idx[i]++; for(int q=i+1;q<r;q++) idx[q]=idx[q-1]+1; }
      e++; } }
  cnt=calloc(NK,sizeof(int)); inF=calloc(NR,sizeof(int)); F=malloc(sizeof(int)*NR); posF=malloc(sizeof(int)*NR); nb=0;
  w=malloc(sizeof(long)*NK); score=calloc(NR,sizeof(long)); conf=malloc(sizeof(int)*NR); age=calloc(NR,sizeof(long));
  ul=malloc(sizeof(int)*NK); up=malloc(sizeof(int)*NK); nu=0;
  for(int e=0;e<NK;e++){w[e]=1;uadd(e);} for(int j=0;j<NR;j++){score[j]=ncov;conf[j]=1;}
  if(argc>9){ FILE*fi=fopen(argv[9],"r"); int x[4]; while(fscanf(fi,"%d %d %d %d",&x[0],&x[1],&x[2],&x[3])==4){int m=0;for(int i=0;i<4;i++)m|=1<<(x[i]-1); int j=rank_r(m); if(!inF[j]) addb(j);} fclose(fi); fprintf(stderr,"init %d blocks, uncovered %d\n",nb,nu); }
  // greedy start up to b blocks or full cover
  while(nu>0 && nb<b){ long bs=-1;int bj=-1; for(int j=0;j<NR;j++) if(!inF[j] && score[j]>bs){bs=score[j];bj=j;} addb(bj);} 
  while(nu>0){ long bs=-1;int bj=-1; for(int j=0;j<NR;j++) if(!inF[j] && score[j]>bs){bs=score[j];bj=j;} addb(bj);} 
  fprintf(stderr,"greedy cover %d\n",nb);
  // trim to b
  int TEN=argc>8?atoi(argv[8]):10; for(int j=0;j<NR;j++) age[j]=-1; int best=nb; clock_t t0=clock(); long it=0; int lastadd=-1; int bnu=1<<30;
  while(1){
    if(nu==0){ best=nb; bnu=1<<30; dump(pre,nb); fprintf(stderr,"[%.1fs] cover with %d blocks (it %ld)\n",(double)(clock()-t0)/CLOCKS_PER_SEC,nb,it); fflush(stderr);
      // remove block with max score (min loss)
      long bs=-(1L<<60); int bj=-1; for(int t=0;t<nb;t++){int j=F[t]; if(score[j]>bs){bs=score[j];bj=j;}} delb(bj); age[bj]=it; continue; }
    if(nb>=best){ long bs=-(1L<<60); int bj=-1; for(int t=0;t<nb;t++){int j=F[t]; if(score[j]>bs){bs=score[j];bj=j;}} delb(bj); age[bj]=it; continue; }
    if((it&1023)==0 && (double)(clock()-t0)/CLOCKS_PER_SEC>secs) break;
    // add first: random uncovered e, best gain among non-tabu subsets (random tie-break)
    { int e=ul[xr()%nu]; long bs=-(1L<<60); int bj=-1; for(int t=0;t<nin;t++){int j=Kin[(long)e*nin+t]; if(age[j]>it) continue; long sc=score[j]*64+(long)(xr()&63); if(sc>bs){bs=sc;bj=j;}}
      if(bj<0) bj=Kin[(long)e*nin+xr()%nin];
      addb(bj); lastadd=bj; }
    { long bs=-(1L<<60); int bj=-1; for(int t=0;t<nb;t++){int j=F[t]; if(j==lastadd) continue; long sc=score[j]*64+(long)(xr()&63); if(sc>bs){bs=sc;bj=j;}}
      delb(bj); age[bj]=it+TEN+(long)(xr()%TEN); }
    if(nu<bnu){bnu=nu; if(bnu<40){fprintf(stderr,"  [%.1fs] b=%d min uncovered %d\n",(double)(clock()-t0)/CLOCKS_PER_SEC,nb,bnu);fflush(stderr);}}
    for(int q=0;q<nu;q++){int e=ul[q]; w[e]++; for(int t=0;t<nin;t++) score[Kin[(long)e*nin+t]]++;}
    it++;
  }
  printf("n=%d best=%d it=%ld\n",n,best,it);
}
