// local search: find family of b r-subsets of [n] such that every k-subset contains one. T(n,k,r)<=b ?
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>
static uint64_t s=88172645463325252ULL; static inline uint64_t xr(){s^=s<<13;s^=s>>7;s^=s<<17;return s;}
int n,k,r,b; int NK,NR; int *kset,*rset; int *idxK; // map mask->index for k-sets
int **cov; int ncov; // cov[j] = list of k-set indices containing r-set j
int *cnt; int *inF; int *F; int unc; int *ulist,*upos; int nu;
void uadd(int e){upos[e]=nu;ulist[nu++]=e;} void udel(int e){int p=upos[e];int l=ulist[--nu];ulist[p]=l;upos[l]=p;}
void addb(int j){inF[j]=1;for(int t=0;t<ncov;t++){int e=cov[j][t];if(cnt[e]++==0)udel(e);}}
void delb(int j){inF[j]=0;for(int t=0;t<ncov;t++){int e=cov[j][t];if(--cnt[e]==0)uadd(e);}}
int *w; // element weights
int main(int argc,char**argv){
 n=atoi(argv[1]);k=atoi(argv[2]);r=atoi(argv[3]);b=atoi(argv[4]);long iters=atol(argv[5]);s^=(uint64_t)(argc>6?atoll(argv[6]):0)*0x9E3779B97F4A7C15ULL; xr();xr();
 int full=1<<n; idxK=malloc(sizeof(int)*full); kset=malloc(sizeof(int)*full); rset=malloc(sizeof(int)*full); NK=NR=0;
 for(int m=0;m<full;m++){int p=__builtin_popcount(m); if(p==k){idxK[m]=NK;kset[NK++]=m;} if(p==r)rset[NR++]=m;}
 cov=malloc(sizeof(int*)*NR); 
 for(int j=0;j<NR;j++){cov[j]=malloc(sizeof(int)*NK);int c=0;for(int i=0;i<NK;i++) if((kset[i]&rset[j])==rset[j]) cov[j][c++]=i; ncov=c;}
 cnt=calloc(NK,sizeof(int)); inF=calloc(NR,sizeof(int)); ulist=malloc(sizeof(int)*NK);upos=malloc(sizeof(int)*NK);nu=0; w=malloc(sizeof(int)*NK);
 for(int i=0;i<NK;i++){uadd(i);w[i]=1;}
 int *Fl=malloc(sizeof(int)*b); // random init
 for(int t=0;t<b;t++){int j; do j=xr()%NR; while(inF[j]); addb(j); Fl[t]=j;}
 int best=nu; int *tabu=calloc(NR,sizeof(int));
 // containment list: for k-set e, r-sets inside
 int nin=0; int **ins=malloc(sizeof(int*)*NK);
 for(int i=0;i<NK;i++){ins[i]=malloc(sizeof(int)*NR); int c=0; for(int j=0;j<NR;j++) if((kset[i]&rset[j])==rset[j]) ins[i][c++]=j; nin=c;}
 for(long it=0;it<iters && nu>0;it++){
   // pick uncovered element e, choose r-set inside e to add maximizing gain - loss (weighted), remove best block
   int e=ulist[xr()%nu];
   int bestj=-1; long bg=-1e18;
   for(int t=0;t<nin;t++){int j=ins[e][t]; if(inF[j]||tabu[j]>it) continue; long g=0; for(int q=0;q<ncov;q++){int f=cov[j][q]; if(cnt[f]==0) g+=w[f];} g=g*1000+ (xr()%1000); if(g>bg){bg=g;bestj=j;}}
   if(bestj<0) continue;
   addb(bestj);
   // remove block with min loss
   int bi=-1; long bl=1e18;
   for(int t=0;t<b+1;t++){int j=(t<b)?Fl[t]:bestj; if(j==bestj) continue; long l=0; for(int q=0;q<ncov;q++){int f=cov[j][q]; if(cnt[f]==1) l+=w[f];} l=l*1000+(xr()%1000); if(l<bl){bl=l;bi=t;}}
   int out=Fl[bi]; delb(out); Fl[bi]=bestj; tabu[out]=it+10+ (xr()%10);
   for(int q=0;q<nu;q++) w[ulist[q]]++;
   if(nu<best){best=nu; fprintf(stderr,"it %ld uncovered %d\n",it,nu);}
 }
 printf("n=%d k=%d r=%d b=%d uncovered=%d\n",n,k,r,b,nu);
 if(nu==0){for(int t=0;t<b;t++){for(int i=0;i<n;i++) if(rset[Fl[t]]>>i&1) printf("%d ",i); printf("\n");}}
}
