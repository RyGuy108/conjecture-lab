/* Screen blow-ups of quotient graphs Q (k<=7 parts; each part a red clique or a red independent set).
   For each (Q,types) compute the antichain of minimal Petersen load vectors in red and blue,
   then the max total size sum s_i (1<=s_i<=9) avoiding all of them. Input lines: k then k row bitmasks. */
#include "pet.h"
#include <stdint.h>
#define MAXL 200000
static int K; static unsigned Qa[8]; static unsigned Tm; /* Tm bit i: part i is a clique in this colour */
static int active[11][10], nact[11];
/* hash set of states */
#define HS (1<<22)
static u64 *hs; static int *hstamp; static int stamp=0;
static int hs_insert(u64 key){ u64 h=key*0x9E3779B97F4A7C15ULL; unsigned i=(unsigned)(h>>42)&(HS-1);
  while(hstamp[i]==stamp){ if(hs[i]==key) return 0; i=(i+1)&(HS-1);} hstamp[i]=stamp; hs[i]=key; return 1; }
static int ld[8]; static int fimg[10];
static u64 loads[MAXL]; static int nloads; static int overflow;
static u64 packld(void){u64 x=0; for(int i=0;i<K;i++) x|=(u64)ld[i]<<(4*i); return x;}
static void rec(int p){
  if(p==10){ /* record load (dedup by hash in a separate stamp space: include p=10) */
    u64 key=packld()|(10ULL<<60); if(hs_insert(key)){ if(nloads<MAXL) loads[nloads++]=packld(); else overflow=1;} return; }
  /* memo on state */
  u64 key=packld(); int sh=28; for(int a=0;a<nact[p];a++){ key|=(u64)fimg[active[p][a]]<<sh; sh+=3; } key|=(u64)p<<60;
  if(!hs_insert(key)) return;
  for(int q=0;q<K;q++){
    if(ld[q]>=9) continue;
    int ok=1;
    for(int t=0;t<NNB[p]&&ok;t++){ int r=fimg[NB[p][t]];
      if(r==q){ if(!((Tm>>q)&1)) ok=0; } else if(!((Qa[r]>>q)&1)) ok=0; }
    if(!ok) continue;
    fimg[p]=q; ld[q]++; rec(p+1); ld[q]--;
  }
}
/* minimal antichain */
static u64 mins[2][MAXL]; static int nmins[2];
static int dominates(u64 a,u64 b){ /* a>=b componentwise */ for(int i=0;i<K;i++) if(((a>>(4*i))&15)<((b>>(4*i))&15)) return 0; return 1; }
static void minimal(int c){ nmins[c]=0;
  for(int i=0;i<nloads;i++){ int m=1; for(int j=0;j<nloads&&m;j++) if(j!=i && loads[j]!=loads[i] && dominates(loads[i],loads[j])) m=0;
    if(m) mins[c][nmins[c]++]=loads[i]; } }
static void compute(int c){ stamp++; nloads=0; overflow=0; memset(ld,0,sizeof ld); rec(0); if(overflow){fprintf(stderr,"overflow\n");exit(1);} minimal(c); }
/* size optimisation */
static int best, bests[8], s[8]; static u64 *all; static int nall;
static void opt(int i,int sum,int *alive,int nalive){
  if(sum+9*(K-i)<=best) return;
  if(i==K){ if(nalive==0){best=sum; memcpy(bests,s,sizeof s);} return; }
  int *na=malloc(sizeof(int)*(nalive+1));
  for(int v=9;v>=1;v--){ s[i]=v; int m=0;
    for(int a=0;a<nalive;a++){ u64 L=all[alive[a]]; if(v>=(int)((L>>(4*i))&15)) na[m++]=alive[a]; }
    /* prune: a load vector L alive with all remaining coords zero is unavoidable */
    int dead=0; for(int a=0;a<m&&!dead;a++){ u64 L=all[na[a]]; if((L>>(4*(i+1)))==0) dead=1; }
    if(!dead) opt(i+1,sum+v,na,m);
  }
  free(na);
}
int main(int argc,char**argv){
  pet_init(); hs=malloc(sizeof(u64)*HS); hstamp=calloc(HS,sizeof(int));
  int thr = argc>1?atoi(argv[1]):21;
  for(int p=0;p<=10;p++){ nact[p]=0; for(int j=0;j<p;j++){ int need=0; for(int q=p;q<10;q++) for(int t=0;t<NNB[q];t++) if(NB[q][t]==j) need=1; if(need) active[p][nact[p]++]=j; } }
  int k; long long cnt=0; all=malloc(sizeof(u64)*2*MAXL);
  int withT = argc>2;
  while(scanf("%d",&k)==1){ K=k; unsigned A[8]; for(int i=0;i<k;i++) if(scanf("%u",&A[i])!=1) return 2;
    unsigned TL[256]; int nt=0; if(withT){ if(scanf("%d",&nt)!=1) return 2; for(int i=0;i<nt;i++) if(scanf("%u",&TL[i])!=1) return 2; } else { nt=1<<k; for(int i=0;i<nt;i++) TL[i]=i; }
    for(int ti=0;ti<nt;ti++){ unsigned t=TL[ti];
      for(int i=0;i<k;i++) Qa[i]=A[i]; Tm=t; compute(0);
      for(int i=0;i<k;i++) Qa[i]=(((1u<<k)-1)&~A[i])&~(1u<<i); Tm=((1u<<k)-1)&~t; compute(1);
      nall=0; for(int c=0;c<2;c++) for(int i=0;i<nmins[c];i++) all[nall++]=mins[c][i];
      int *alive=malloc(sizeof(int)*(nall+1)); for(int i=0;i<nall;i++) alive[i]=i;
      best=thr-1; opt(0,0,alive,nall); free(alive); cnt++;
      if(best>=thr){ printf("k=%d Q=",k); for(int i=0;i<k;i++) printf("%u%c",A[i],i+1<k?',':' '); printf("t=%u nminR=%d nminB=%d best=%d sizes=",t,nmins[0],nmins[1],best); for(int i=0;i<k;i++) printf("%d%c",bests[i],i+1<k?',':'\n'); fflush(stdout);} }
  }
  fprintf(stderr,"pairs %lld\n",cnt); return 0; }
