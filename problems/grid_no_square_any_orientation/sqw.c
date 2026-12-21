/* Swap tabu search for large square-free subsets of the n x n grid (OEIS A240443).
   usage: sqw n K seconds seed out.txt [init.txt]
   Keeps |S| = K and minimises the number of squares (any orientation) with all four
   corners in S. A step removes the corner of a random violated square with the most
   violated squares through it (not tabu), then adds the outside point that completes
   the fewest squares (not tabu). Each time no square is left it writes S to out.txt
   (first line "n K", then n rows of '.'/'X', row x, column y), adds one point and
   continues at K+1. Square weighting exists but is off by default (env WP > 0 turns it
   on, SMP sets the halving period); tabu tenures TA+rand%TB (removed) and TC+rand%TD
   (added), defaults 3,5,1,2, tuned on n = 13 (session 2026-12-21-tabu-11-24). The END
   line reports the fewest violated squares seen at the final K. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#define MAXP 1600
static int n,P,nsq,*sq,*incs,*inco,*ninc;
static int in[MAXP],*cnt; static long long *w,rem_[MAXP],add_[MAXP]; static long long tabu[MAXP];
static int *vl,*vpos,nv; static unsigned long long rs=88172645463325252ULL;
static inline unsigned long long rnd(void){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return rs;}
static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec+1e-9*t.tv_nsec;}
static void vadd(int s){vpos[s]=nv;vl[nv++]=s;}
static void vdel(int s){int i=vpos[s],t=vl[--nv];vl[i]=t;vpos[t]=i;vpos[s]=-1;}
static void flip(int p){
  int on=!in[p]; in[p]=on;
  for(int k=inco[p];k<inco[p]+ninc[p];k++){int s=incs[k]; int *q=sq+4*s; long long ws=w[s];
    if(on){ /* cnt goes c -> c+1 */
      int c=cnt[s];
      if(c==2){ for(int j=0;j<4;j++) if(!in[q[j]]) add_[q[j]]+=ws; }
      if(c==3){ add_[p]-=ws; for(int j=0;j<4;j++) if(q[j]!=p) rem_[q[j]]+=ws; rem_[p]+=ws; vadd(s);}
      cnt[s]=c+1;
    } else {
      int c=cnt[s];
      if(c==4){ for(int j=0;j<4;j++) if(q[j]!=p) rem_[q[j]]-=ws; rem_[p]-=ws; add_[p]+=ws; vdel(s);}
      if(c==3){ for(int j=0;j<4;j++) if(!in[q[j]] && q[j]!=p) add_[q[j]]-=ws; }
      cnt[s]=c-1;
    }
  }
}
static void save(const char*fn,int K){FILE*f=fopen(fn,"w");fprintf(f,"%d %d\n",n,K);
  for(int x=0;x<n;x++){for(int y=0;y<n;y++)fputc(in[x*n+y]?'X':'.',f);fputc('\n',f);}fclose(f);}
static double WP=0.0; static int TA=3,TB=5,TC=1,TD=2; static long long SMP=1000000000000LL;
int main(int argc,char**argv){
  if(getenv("TA")) TA=atoi(getenv("TA"));
  if(getenv("TB")) TB=atoi(getenv("TB"));
  if(getenv("TC")) TC=atoi(getenv("TC"));
  if(getenv("TD")) TD=atoi(getenv("TD"));
  if(getenv("WP")) WP=atof(getenv("WP"));
  if(getenv("SMP")) SMP=atoll(getenv("SMP"));
  if(argc<6){fprintf(stderr,"usage\n");return 2;}
  n=atoi(argv[1]); int K=atoi(argv[2]); double secs=atof(argv[3]); rs+=atoll(argv[4])*0x9E3779B97F4A7C15ULL; const char*out=argv[5];
  P=n*n; int cap=P*P; sq=malloc(sizeof(int)*4*cap); nsq=0;
  for(int x=0;x<n;x++)for(int y=0;y<n;y++)for(int a=1;a<n;a++)for(int b=0;b<n;b++){
    int px[4]={x,x+a,x+a-b,x-b},py[4]={y,y+b,y+b+a,y+a},ok=1;
    for(int k=0;k<4;k++) if(px[k]<0||px[k]>=n||py[k]<0||py[k]>=n) ok=0;
    if(ok){for(int k=0;k<4;k++)sq[4*nsq+k]=px[k]*n+py[k]; nsq++;}}
  ninc=calloc(P,sizeof(int)); inco=calloc(P,sizeof(int)); incs=malloc(sizeof(int)*4*nsq);
  for(int s=0;s<4*nsq;s++) ninc[sq[s]]++;
  for(int p=1;p<P;p++) inco[p]=inco[p-1]+ninc[p-1];
  {int *fill=calloc(P,sizeof(int)); for(int s=0;s<nsq;s++)for(int k=0;k<4;k++){int p=sq[4*s+k];incs[inco[p]+fill[p]++]=s;} free(fill);}
  cnt=calloc(nsq,sizeof(int)); w=malloc(sizeof(long long)*nsq); for(int s=0;s<nsq;s++)w[s]=1;
  vl=malloc(sizeof(int)*nsq); vpos=malloc(sizeof(int)*nsq); for(int s=0;s<nsq;s++)vpos[s]=-1; nv=0;
  for(int p=0;p<P;p++){add_[p]=0;rem_[p]=0;}
  int cur=0;
  if(argc>6){FILE*f=fopen(argv[6],"r");int nn,kk; if(fscanf(f,"%d %d",&nn,&kk)!=2||nn!=n){fprintf(stderr,"bad init\n");return 2;}
    char row[MAXP]; for(int x=0;x<n;x++){if(fscanf(f,"%s",row)!=1)return 2; for(int y=0;y<n;y++) if(row[y]=='X'){flip(x*n+y);cur++;}} fclose(f);}
  /* fill up to K greedily by min add cost (random ties) */
  while(cur<K){int b=-1;long long bc=1LL<<60;int ties=0; for(int p=0;p<P;p++) if(!in[p]){ if(add_[p]<bc){bc=add_[p];b=p;ties=1;} else if(add_[p]==bc && rnd()%(++ties)==0) b=p;} flip(b);cur++;}
  while(cur>K){int b=-1;long long bc=-1; for(int p=0;p<P;p++) if(in[p]&&rem_[p]>bc){bc=rem_[p];b=p;} flip(b);cur--;}
  double t0=now(); long long it=0; int bestK=0; long long smooth=0;
  int minnv=nv;
  while(1){
    if(nv==0){ save(out,K); bestK=K; printf("FOUND n=%d K=%d it=%lld t=%.2f\n",n,K,it,now()-t0); fflush(stdout);
      int b=-1;long long bc=1LL<<60;int ties=0; for(int p=0;p<P;p++) if(!in[p]){ if(add_[p]<bc){bc=add_[p];b=p;ties=1;} else if(add_[p]==bc && rnd()%(++ties)==0) b=p;}
      flip(b); K++; minnv=nv; continue; }
    if((it&1023)==0 && now()-t0>secs) break;
    it++;
    /* remove: a vertex of a random violated square, max rem, non-tabu */
    int s=vl[rnd()%nv]; int *q=sq+4*s; int u=-1; long long bu=-1; int ties=0;
    for(int j=0;j<4;j++){int p=q[j]; if(tabu[p]>it) continue; if(rem_[p]>bu){bu=rem_[p];u=p;ties=1;} else if(rem_[p]==bu && rnd()%(++ties)==0)u=p;}
    if(u<0) u=q[rnd()%4];
    flip(u); tabu[u]=it+TA+rnd()%TB;
    int v=-1; long long bv=1LL<<60; ties=0;
    for(int p=0;p<P;p++) if(!in[p] && p!=u && tabu[p]<=it){ long long c=add_[p]; if(c<bv){bv=c;v=p;ties=1;} else if(c==bv && rnd()%(++ties)==0) v=p;}
    if(v<0) v=u;
    flip(v); tabu[v]=it+TC+rnd()%TD;
    if(nv<minnv)minnv=nv;
    /* weights */
    if(WP>0 && (rnd()%1000000)<WP*1000000) for(int i=0;i<nv;i++){int t=vl[i]; w[t]++; int *r=sq+4*t; for(int j=0;j<4;j++) rem_[r[j]]++;}
    if(++smooth>=SMP){ smooth=0; /* halve weights: recompute scores */
      for(int t=0;t<nsq;t++) w[t]=(w[t]+1)/2;
      for(int p=0;p<P;p++){rem_[p]=0;add_[p]=0;}
      for(int t=0;t<nsq;t++){int *r=sq+4*t; if(cnt[t]==4) for(int j=0;j<4;j++) rem_[r[j]]+=w[t]; else if(cnt[t]==3) for(int j=0;j<4;j++) if(!in[r[j]]) add_[r[j]]+=w[t];}
    }
  }
  printf("END n=%d bestK=%d it=%lld nv=%d minnv_at_K%d=%d t=%.1f\n",n,bestK,it,nv,K,minnv,now()-t0); return 0;
}
