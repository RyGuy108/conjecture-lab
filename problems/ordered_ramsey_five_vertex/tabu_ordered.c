// Tabu search on edge flips for 2-colourings of ordered K_n avoiding a monochromatic ordered
// pattern (search code, evidence only; 2026-12-21 session, RESULT.md Dead ends). Keeps, per
// pair, the number of monochromatic copies a flip would make and break.
// usage: tabu_ordered n "1-2,1-3,..." k seed maxflips [initfile|-] [outfile]
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
static int n,k,m,E,S;
static int pe[32][2];
static int *sub; // S*m edge ids
static int *cnt; // red count per subset
static int **lst; static int *lsz;
static unsigned char *col;
static int *mk,*br;
static long long *tabu;
static int eid[64][64];
static unsigned long long rs=88172645463325252ULL;
static unsigned long long rnd(){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return rs;}
static inline void contrib(int s,int sign){
  int c=cnt[s]; int *ed=sub+(long)s*m;
  if(c==0||c==m){for(int t=0;t<m;t++)br[ed[t]]+=sign;}
  else if(c==1){for(int t=0;t<m;t++)if(col[ed[t]]){mk[ed[t]]+=sign;break;}}
  else if(c==m-1){for(int t=0;t<m;t++)if(!col[ed[t]]){mk[ed[t]]+=sign;break;}}
}
static void flip(int e){
  for(int q=0;q<lsz[e];q++)contrib(lst[e][q],-1);
  col[e]^=1;
  for(int q=0;q<lsz[e];q++){int s=lst[e][q]; cnt[s]+=col[e]?1:-1;}
  for(int q=0;q<lsz[e];q++)contrib(lst[e][q],1);
}
int main(int argc,char**argv){
  n=atoi(argv[1]); char*ps=argv[2]; k=atoi(argv[3]); rs^=(unsigned long long)atoll(argv[4])*0x9E3779B97F4A7C15ULL; rnd();rnd();
  long long maxf=atoll(argv[5]);
  m=0; char*p=ps; while(*p){int a=strtol(p,&p,10); p++; int b=strtol(p,&p,10); pe[m][0]=a-1;pe[m][1]=b-1;m++; if(*p==',')p++;}
  E=0; for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)eid[i][j]=E++;
  // enumerate k-subsets
  int idx[8]; for(int i=0;i<k;i++)idx[i]=i;
  long cap=1; {long c=1; for(int i=0;i<k;i++){c=c*(n-i)/(i+1);} cap=c;}
  S=cap; sub=malloc(sizeof(int)*S*m); cnt=calloc(S,sizeof(int));
  lsz=calloc(E,sizeof(int));
  int s=0;
  while(1){
    for(int t=0;t<m;t++){int e=eid[idx[pe[t][0]]][idx[pe[t][1]]]; sub[(long)s*m+t]=e; lsz[e]++;}
    s++;
    int i=k-1; while(i>=0&&idx[i]==n-k+i)i--; if(i<0)break; idx[i]++; for(int j=i+1;j<k;j++)idx[j]=idx[j-1]+1;
  }
  lst=malloc(sizeof(int*)*E); for(int e=0;e<E;e++){lst[e]=malloc(sizeof(int)*lsz[e]); lsz[e]=0;}
  for(s=0;s<S;s++)for(int t=0;t<m;t++){int e=sub[(long)s*m+t]; lst[e][lsz[e]++]=s;}
  col=calloc(E,1); mk=calloc(E,sizeof(int)); br=calloc(E,sizeof(int)); tabu=calloc(E,sizeof(long long));
  for(int e=0;e<E;e++)col[e]=rnd()&1;
  if(argc>6&&strcmp(argv[6],"-")){FILE*f=fopen(argv[6],"r"); int nn; fscanf(f,"%d",&nn); if(nn!=n){fprintf(stderr,"init n mismatch\n");return 2;}
    for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){int v; fscanf(f,"%d",&v); col[eid[i][j]]=v;} fclose(f);}
  for(s=0;s<S;s++){int c=0; for(int t=0;t<m;t++)c+=col[sub[(long)s*m+t]]; cnt[s]=c;}
  for(s=0;s<S;s++)contrib(s,1);
  long cost=0; for(s=0;s<S;s++)if(cnt[s]==0||cnt[s]==m)cost++;
  long best=cost; unsigned char*bestc=malloc(E); memcpy(bestc,col,E);
  fprintf(stderr,"n=%d m=%d S=%d E=%d init cost %ld\n",n,m,S,E,cost);
  int *cand=malloc(sizeof(int)*E);
  clock_t t0=clock(); long long it;
  long long lastimp=0;
  for(it=1;it<=maxf&&best>0;it++){
    int bd=1<<30,nc=0;
    for(int e=0;e<E;e++){int d=mk[e]-br[e];
      if(tabu[e]>it && !(cost+d<best)) continue;
      if(d<bd){bd=d;nc=0;} if(d==bd)cand[nc++]=e;}
    if(nc==0)continue;
    int e=cand[rnd()%nc];
    flip(e); cost+=bd; tabu[e]=it+5+rnd()%(E/20+5);
    if(cost<best){best=cost;memcpy(bestc,col,E);lastimp=it; fprintf(stderr,"it %lld cost %ld (%.1fs)\n",it,best,(double)(clock()-t0)/CLOCKS_PER_SEC);}
    if(it-lastimp>200000){ // perturb from best
      memcpy(col,bestc,E); for(int r=0;r<E/15;r++){int x=rnd()%E; col[x]^=1;}
      memset(mk,0,sizeof(int)*E);memset(br,0,sizeof(int)*E);
      for(s=0;s<S;s++){int c=0; for(int t=0;t<m;t++)c+=col[sub[(long)s*m+t]]; cnt[s]=c;}
      for(s=0;s<S;s++)contrib(s,1);
      cost=0; for(s=0;s<S;s++)if(cnt[s]==0||cnt[s]==m)cost++;
      lastimp=it;
    }
  }
  fprintf(stderr,"done it=%lld best=%ld time %.1fs\n",it,best,(double)(clock()-t0)/CLOCKS_PER_SEC);
  FILE*o=stdout; if(argc>7)o=fopen(argv[7],"w");
  fprintf(o,"%d\n",n); for(int i=0;i<n;i++){for(int j=i+1;j<n;j++)fprintf(o,"%d ",bestc[eid[i][j]]); if(i<n-1)fprintf(o,"\n");} fprintf(o,"\nbest %ld\n",best);
  return best==0?0:1;
}
