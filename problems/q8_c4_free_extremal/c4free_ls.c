/* Weighted local search (NuMVC-style square weights) for a small set R of edges of Q_n that
   meets every square (2-face). Q_n - R is then C4-free with n 2^(n-1) - |R| edges.
   usage: c4free_ls n target_R seed max_steps outfile [time_limit_s]
   Writes the complement of the best cover found (the C4-free edge set, one "u v" per line)
   to outfile each time the best improves; stops when |R| <= target_R, after max_steps
   uncovered-phase steps, or after time_limit_s seconds. Deterministic for a given seed
   except for where the time limit stops it. Part of problems/q8_c4_free_extremal. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
static unsigned long long rs;
static inline unsigned long long rnd(void){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return rs;}
int n,NV,NE,NS;
int *eu,*ev,(*sq)[4],(*esq)[64],*nesq;int *eid;
int *inR,*cov,*w,*score,*age,*tabu; int *unc,*uncpos,nunc;
int *Rlist,*Rpos,nR;
void addunc(int s){uncpos[s]=nunc;unc[nunc++]=s;}
void delunc(int s){int p=uncpos[s];int t=unc[--nunc];unc[p]=t;uncpos[t]=p;}
void addR(int e){inR[e]=1;Rpos[e]=nR;Rlist[nR++]=e;score[e]=-score[e];
 for(int k=0;k<nesq[e];k++){int s=esq[e][k];cov[s]++;
  if(cov[s]==1){delunc(s);for(int j=0;j<4;j++){int f=sq[s][j];if(f!=e)score[f]-=w[s];}}
  else if(cov[s]==2){for(int j=0;j<4;j++){int f=sq[s][j];if(f!=e&&inR[f]){score[f]+=w[s];}}}}}
void delR(int e){inR[e]=0;int p=Rpos[e];int t=Rlist[--nR];Rlist[p]=t;Rpos[t]=p;score[e]=-score[e];
 for(int k=0;k<nesq[e];k++){int s=esq[e][k];cov[s]--;
  if(cov[s]==0){addunc(s);for(int j=0;j<4;j++){int f=sq[s][j];if(f!=e)score[f]+=w[s];}}
  else if(cov[s]==1){for(int j=0;j<4;j++){int f=sq[s][j];if(f!=e&&inR[f]){score[f]-=w[s];}}}}}
/* score[e] for e in R: -(sum w of squares covered only by e)  (loss, <=0)
   score[e] for e not in R: sum w of uncovered squares containing e (gain, >=0) */
int main(int argc,char**argv){
 n=atoi(argv[1]);int target=atoi(argv[2]);rs=strtoull(argv[3],0,10)*2654435761ULL+12345;
 long long maxsteps=atoll(argv[4]);const char*out=argv[5];
 NV=1<<n;NE=n<<(n-1);NS=n*(n-1)/2*(1<<(n-2));
 eu=malloc(NE*4);ev=malloc(NE*4);eid=malloc(NV*n*4);sq=malloc(NS*16);esq=malloc(NE*sizeof(*esq));nesq=calloc(NE,4);
 int c=0;for(int x=0;x<NV;x++)for(int i=0;i<n;i++)if(!(x>>i&1)){eu[c]=x;ev[c]=x|1<<i;eid[x*n+i]=c;eid[(x|1<<i)*n+i]=c;c++;}
 c=0;for(int x=0;x<NV;x++)for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)if(!(x>>i&1)&&!(x>>j&1)){
  int a=eid[x*n+i],b=eid[x*n+j],d=eid[(x|1<<i)*n+j],e=eid[(x|1<<j)*n+i];
  sq[c][0]=a;sq[c][1]=b;sq[c][2]=d;sq[c][3]=e;for(int k=0;k<4;k++){int f=sq[c][k];esq[f][nesq[f]++]=c;}c++;}
 inR=calloc(NE,4);cov=calloc(NS,4);w=malloc(NS*4);score=calloc(NE,4);age=calloc(NE,4);tabu=calloc(NE,4);
 unc=malloc(NS*4);uncpos=malloc(NS*4);Rlist=malloc(NE*4);Rpos=malloc(NE*4);nR=0;nunc=0;
 for(int s=0;s<NS;s++){w[s]=1;addunc(s);} for(int e=0;e<NE;e++)score[e]=nesq[e];
 /* greedy initial cover */
 while(nunc){int best=-1,bs=-1;for(int e=0;e<NE;e++)if(!inR[e]&&(score[e]>bs||(score[e]==bs&&(rnd()&1)))){bs=score[e];best=e;}addR(best);}
 int bestR=nR; int *bestset=malloc(NE*4);memcpy(bestset,inR,NE*4);
 { FILE*f=fopen(out,"w");for(int e=0;e<NE;e++)if(!inR[e])fprintf(f,"%d %d\n",eu[e],ev[e]);fclose(f); }
 long long step=0;time_t t0=time(0);int minunc=1<<30;int tlim=argc>6?atoi(argv[6]):1<<30;
 while(step<maxsteps){
  if(nunc==0){ if(nR<bestR||1){ if(nR<bestR){bestR=nR;memcpy(bestset,inR,NE*4);minunc=1<<30;
      fprintf(stderr,"step %lld R=%d edges=%d t=%lds\n",step,nR,NE-nR,(long)(time(0)-t0));
      FILE*f=fopen(out,"w");for(int e=0;e<NE;e++)if(!inR[e])fprintf(f,"%d %d\n",eu[e],ev[e]);fclose(f);}
      if(nR<=target)break;
      /* remove best-score vertex */
      int b=-1;for(int k=0;k<nR;k++){int e=Rlist[k];if(b<0||score[e]>score[b]||(score[e]==score[b]&&age[e]<age[b]))b=e;}
      delR(b);age[b]=step; continue;}}
  /* remove: pick from sample of R the best (max score = least loss), not tabu */
  int b=-1;for(int t=0;t<50;t++){int e=Rlist[rnd()%nR];if(tabu[e]==step)continue;if(b<0||score[e]>score[b]||(score[e]==score[b]&&age[e]<age[b]))b=e;}
  if(b<0)b=Rlist[rnd()%nR];
  delR(b);age[b]=step;
  /* add: random uncovered square, best edge not just removed */
  int s=unc[rnd()%nunc];int a=-1;
  for(int j=0;j<4;j++){int f=sq[s][j];if(f==b)continue;if(a<0||score[f]>score[a]||(score[f]==score[a]&&age[f]<age[a]))a=f;}
  addR(a);age[a]=step;tabu[a]=step+1;
  /* weights */
  for(int k=0;k<nunc;k++){int u=unc[k];w[u]++;for(int j=0;j<4;j++)score[sq[u][j]]++;}
  step++;
  if(nR==bestR-1&&nunc<minunc){minunc=nunc;fprintf(stderr,"step %lld minunc=%d at R=%d t=%lds\n",step,minunc,nR,(long)(time(0)-t0));}
  if((step&0xffff)==0&&time(0)-t0>tlim)break;
  if((step&0xfffff)==0){ /* forgetting: if avg weight large, scale */ 
    long long sw=0;for(int q=0;q<NS;q++)sw+=w[q]; if(sw>(long long)NS*50){
     for(int q=0;q<NS;q++)w[q]=w[q]*3/10+1; /* recompute scores */
     for(int e=0;e<NE;e++)score[e]=0;
     for(int q=0;q<NS;q++){ if(cov[q]==0)for(int j=0;j<4;j++)score[sq[q][j]]+=w[q];
       else if(cov[q]==1)for(int j=0;j<4;j++)if(inR[sq[q][j]])score[sq[q][j]]-=w[q];}}}
  if((step%50000000)==0)fprintf(stderr,"step %lld nR=%d unc=%d best=%d t=%lds\n",step,nR,nunc,bestR,(long)(time(0)-t0));
 }
 printf("best R=%d edges=%d steps=%lld minunc_at_bestR-1=%d\n",bestR,NE-bestR,step,minunc);
 return 0;}
