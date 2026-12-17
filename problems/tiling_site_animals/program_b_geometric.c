/* Independent counter of fixed site animals (up to translation) on the node graphs of the
   rhombille ("dice") and kisrhombille tilings.  Nodes are built from Euclidean geometry,
   points (a,b) = (a/12, b*sqrt(3)/12) for the unit triangular lattice; edges join nodes of
   given kinds at given squared distance.  Each animal is attributed to its LARGEST node in
   the order (b, a); summing over the node representatives of one period cell counts
   animals up to translation.  Redelmeier growth (untried set + marks). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>
typedef struct {int a,b,k;} P; /* k: 0 vertex, 1 edge midpoint, 2 triangle centre */
static int MODE,N,R; static P *pt; static int np;
static int *gid; static int OA,OB;
static int lookup(int a,int b){ if(a< -OA||a>OA||b< -OB||b>OB) return -1; return gid[(b+OB)*(2*OA+1)+(a+OA)]; }
static int addp(int a,int b,int k){ int g=(b+OB)*(2*OA+1)+(a+OA); if(gid[g]>=0) return gid[g]; gid[g]=np; pt[np].a=a; pt[np].b=b; pt[np].k=k; return np++; }
static int adjok(P p,P q){
  int da=p.a-q.a, db=p.b-q.b, d2=da*da+3*db*db; /* = 144 * Euclidean^2 */
  int k1=p.k<q.k?p.k:q.k, k2=p.k<q.k?q.k:p.k;
  if(MODE==0) return k1==0&&k2==2&&d2==48;
  if(k1==0&&k2==1) return d2==36;
  if(k1==0&&k2==2) return d2==48;
  if(k1==1&&k2==2) return d2==12;
  return 0;
}
#define MAXD 16
static int *nb,*deg; static unsigned char *mark; static uint64_t cnt[48]; static int stk[48][2048];
static void rec(int sz,int *un,int nu){
  int *nx=stk[sz+1];
  while(nu>0){
    int c=un[--nu]; int s=sz+1; cnt[s]++;
    if(s==N) continue;
    int nn=0,newc[MAXD];
    for(int i=0;i<deg[c];i++){int q=nb[c*MAXD+i]; if(!mark[q]){mark[q]=1; newc[nn++]=q;}}
    if(s+1==N){ cnt[N]+=nu+nn; }
    else { memcpy(nx,un,sizeof(int)*nu); memcpy(nx+nu,newc,sizeof(int)*nn); rec(s,nx,nu+nn); }
    for(int i=0;i<nn;i++) mark[newc[i]]=0;
  }
}
int main(int argc,char**argv){
  MODE=!strcmp(argv[1],"kisr"); N=atoi(argv[2]); R=N+3;
  OA=12*(3*R)+24; OB=6*R+12;
  gid=malloc(sizeof(int)*(size_t)(2*OA+1)*(2*OB+1)); memset(gid,-1,sizeof(int)*(size_t)(2*OA+1)*(2*OB+1));
  pt=malloc(sizeof(P)*4000000); np=0;
  int reps[6], nrep=0;
  for(int j=-R;j<=1;j++) for(int i=-3*R;i<=3*R;i++){
    int a=12*i+6*j, b=6*j; if(a< -12*R || a> 12*R) continue;
    int v[6], m=0;
    v[m++]=addp(a,b,0); v[m++]=addp(a+6,b+2,2); v[m++]=addp(a+12,b+4,2);
    if(MODE==1){ v[m++]=addp(a+6,b,1); v[m++]=addp(a+3,b+3,1); v[m++]=addp(a+9,b+3,1); }
    if(i==0&&j==0){ for(int t=0;t<m;t++) reps[nrep++]=v[t]; }
  }
  nb=malloc(sizeof(int)*(size_t)np*MAXD); deg=calloc(np,sizeof(int)); mark=calloc(np,1);
  for(int c=0;c<np;c++) for(int db=-6;db<=6;db++) for(int da=-12;da<=12;da++){
    int q=lookup(pt[c].a+da,pt[c].b+db); if(q<0||q==c) continue;
    if(adjok(pt[c],pt[q])) nb[c*MAXD+deg[c]++]=q;
  }
  int rank=argc>3?atoi(argv[3]):0, P_=argc>4?atoi(argv[4]):1;
  fprintf(stderr,"%s N=%d nodes=%d reps=%d\n",argv[1],N,np,nrep);
  clock_t t0=clock();
  for(int r=0;r<nrep;r++){
    if(r%P_!=rank) continue;
    int root=reps[r];
    if(deg[root]!=(MODE==0?(pt[root].k==0?6:3):(pt[root].k==0?12:(pt[root].k==1?4:6)))){fprintf(stderr,"bad degree\n");return 2;}
    memset(mark,0,np);
    for(int c=0;c<np;c++){ /* forbid nodes larger than root, and nodes on the patch rim */
      int big = pt[c].b>pt[root].b || (pt[c].b==pt[root].b && pt[c].a>pt[root].a);
      int rim = pt[c].b <= -6*(R-1) || pt[c].a <= -12*(R-2) || pt[c].a >= 12*(R-2);
      if(big||rim) mark[c]=1; }
    mark[root]=1; int *un=stk[0]; un[0]=root; rec(0,un,1);
  }
  printf("# %s N=%d rank=%d/%d cpu=%.1fs\n",argv[1],N,rank,P_,(double)(clock()-t0)/CLOCKS_PER_SEC);
  for(int n=1;n<=N;n++) printf("%d %llu\n",n,(unsigned long long)cnt[n]);
  return 0;
}
