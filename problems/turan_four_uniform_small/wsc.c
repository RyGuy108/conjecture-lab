// Weighted set-cover local search used by orbit_cover.py (search aid; covers are checked by verify.py).
// Input file: "NC NR", then one line per column: "weight count row row ...".
// Each step: pick a random uncovered row, add the non-tabu column covering it with the largest
// weighted gain per unit weight, drop columns of smallest loss per unit weight until the total
// weight is at most W, and add 1 to the weight of every uncovered row. Whenever every row is
// covered, the cover is printed as "COVER cost=C: j j ..." and W becomes C-1, so the run descends.
// Exits 0 as soon as a cover of weight <= STOP is printed (default: never), else 1 after SECONDS
// of CPU time. Floats appear only in move scores and timing.
//
// gcc -O2 -o wsc wsc.c
// ./wsc INSTANCE W SECONDS SEED [STOP]
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
static unsigned long long s=88172645463325252ULL; static inline unsigned long long xr(){s^=s<<13;s^=s>>7;s^=s<<17;return s;}
int NC,NR,*cw,*cl,**cr,**rc,*rl,*cnt,*in,*ul,*up,nu; long *w,*sc,*age;
void uadd(int e){up[e]=nu;ul[nu++]=e;} void udel(int e){int p=up[e];int l=ul[--nu];ul[p]=l;up[l]=p;}
// sc[j]: for j not in: gain = sum w of uncovered rows j covers; for j in: loss = sum w of rows only j covers
void add(int j){in[j]=1; for(int q=0;q<cl[j];q++){int e=cr[j][q];
  if(cnt[e]==0){udel(e); for(int t=0;t<rl[e];t++){int i=rc[e][t]; if(i!=j) sc[i]-=w[e];} sc[j]+=w[e]; /* becomes loss */}
  else if(cnt[e]==1){for(int t=0;t<rl[e];t++){int i=rc[e][t]; if(in[i]&&i!=j){sc[i]-=w[e];break;}}}
  cnt[e]++;} 
  // recompute sc[j] as loss
  long L=0; for(int q=0;q<cl[j];q++){int e=cr[j][q]; if(cnt[e]==1) L+=w[e];} sc[j]=L; }
void del(int j){in[j]=0; for(int q=0;q<cl[j];q++){int e=cr[j][q]; cnt[e]--;
  if(cnt[e]==0){uadd(e); for(int t=0;t<rl[e];t++){int i=rc[e][t]; if(i!=j) sc[i]+=w[e];}}
  else if(cnt[e]==1){for(int t=0;t<rl[e];t++){int i=rc[e][t]; if(in[i]){sc[i]+=w[e];break;}}}}
  long G=0; for(int q=0;q<cl[j];q++){int e=cr[j][q]; if(cnt[e]==0) G+=w[e];} sc[j]=G; }
int main(int argc,char**argv){ FILE*f=fopen(argv[1],"r"); int W=atoi(argv[2]); double secs=atof(argv[3]); int STOP=argc>5?atoi(argv[5]):-1; s^=atoll(argv[4])*0x9E3779B97F4A7C15ULL; for(int i=0;i<20;i++)xr();
  if(!f||fscanf(f,"%d %d",&NC,&NR)!=2){fprintf(stderr,"bad instance\n");return 2;} cw=malloc(4*NC); cl=malloc(4*NC); cr=malloc(sizeof(int*)*NC); rl=calloc(NR,4);
  for(int j=0;j<NC;j++){fscanf(f,"%d %d",&cw[j],&cl[j]); cr[j]=malloc(4*cl[j]); for(int q=0;q<cl[j];q++){fscanf(f,"%d",&cr[j][q]); rl[cr[j][q]]++;}}
  rc=malloc(sizeof(int*)*NR); int*fill=calloc(NR,4); for(int e=0;e<NR;e++) rc[e]=malloc(4*rl[e]);
  for(int j=0;j<NC;j++) for(int q=0;q<cl[j];q++){int e=cr[j][q]; rc[e][fill[e]++]=j;}
  cnt=calloc(NR,4); in=calloc(NC,4); ul=malloc(4*NR); up=malloc(4*NR); nu=0; w=malloc(8*NR); sc=calloc(NC,8); age=calloc(NC,8);
  for(int e=0;e<NR;e++){w[e]=1; uadd(e);} for(int j=0;j<NC;j++) sc[j]=cl[j];
  int cost=0; clock_t t0=clock(); long it=0; int best=1<<30;
  while(1){
    if(nu==0){ printf("COVER cost=%d:",cost); for(int j=0;j<NC;j++) if(in[j]) printf(" %d",j); printf("\n"); fflush(stdout); if(cost<=STOP) return 0; W=cost-1; best=1<<30; while(cost>W){ double bs2=1e300; int bk=-1; for(int j=0;j<NC;j++) if(in[j]){ double v=(double)sc[j]/cw[j]+(xr()&1023)*1e-9; if(v<bs2){bs2=v;bk=j;}} del(bk); cost-=cw[bk]; age[bk]=it+3; } }
    if((it&255)==0 && (double)(clock()-t0)/CLOCKS_PER_SEC>secs) break;
    // add: random uncovered row, best non-tabu column by gain/weight
    if(nu>0){ int e=ul[xr()%nu]; double bs=-1; int bj=-1; for(int t=0;t<rl[e];t++){int j=rc[e][t]; if(age[j]>it) continue; double v=(double)sc[j]/cw[j]+(xr()&1023)*1e-9; if(v>bs){bs=v;bj=j;}}
      if(bj<0) bj=rc[e][xr()%rl[e]]; add(bj); cost+=cw[bj];
      while(cost>W){ double bs2=1e300; int bk=-1; for(int j=0;j<NC;j++) if(in[j]&&j!=bj){ double v=(double)sc[j]/cw[j]+(xr()&1023)*1e-9; if(v<bs2){bs2=v;bk=j;}}
        del(bk); cost-=cw[bk]; age[bk]=it+3+xr()%5; } }
    if(nu<best){best=nu;}
    for(int q=0;q<nu;q++){int e=ul[q]; w[e]++; for(int t=0;t<rl[e];t++){int j=rc[e][t]; if(!in[j]) sc[j]++;}}
    it++; }
  printf("END W+1=%d best_uncovered_at_W=%d it=%ld\n",W+1,best,it); return 1; }
