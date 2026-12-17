/* Program A: Redelmeier enumeration of fixed site animals on periodic planar graphs.
   Lattices are given as periodic incidence tables over the triangular lattice
   (basis a1, a2). Cell = (type t, x, y). Counted up to translation by the period
   lattice: each animal is rooted at its minimum cell in the order (y, x, t), which
   is placed at (0,0).
   Usage: redel LATTICE N [rank P SPLIT]
     LATTICE: dice (nodes of rhombille), kisr (nodes of kisrhombille), kagome (= faces of rhombille)
*/
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>

enum {V=0,E0=1,E1=2,E2=3,U=4,D=5};
typedef struct {int t,x,y;} C;
static int K; /* number of types used; we keep all 6 types but some may be unused */
static int used[6];
static int nadj[6]; static int adj_t[6][32], adj_dx[6][32], adj_dy[6][32];

static int SWAP=0;
static void add_edge(C a, C b){
  if(SWAP){ int t; t=a.x;a.x=a.y;a.y=t; t=b.x;b.x=b.y;b.y=t; a.t=5-a.t; b.t=5-b.t; }
  int dx=b.x-a.x, dy=b.y-a.y;
  for(int i=0;i<nadj[a.t];i++) if(adj_t[a.t][i]==b.t&&adj_dx[a.t][i]==dx&&adj_dy[a.t][i]==dy) goto rev;
  adj_t[a.t][nadj[a.t]]=b.t; adj_dx[a.t][nadj[a.t]]=dx; adj_dy[a.t][nadj[a.t]]=dy; nadj[a.t]++;
 rev:
  for(int i=0;i<nadj[b.t];i++) if(adj_t[b.t][i]==a.t&&adj_dx[b.t][i]==-dx&&adj_dy[b.t][i]==-dy) return;
  adj_t[b.t][nadj[b.t]]=a.t; adj_dx[b.t][nadj[b.t]]=-dx; adj_dy[b.t][nadj[b.t]]=-dy; nadj[b.t]++;
  used[a.t]=used[b.t]=1;
}

/* incidence of the triangular tiling, fundamental domain at (0,0) */
static const C triU_v[3]={{V,0,0},{V,1,0},{V,0,1}}, triU_e[3]={{E0,0,0},{E1,0,0},{E2,1,0}};
static const C triD_v[3]={{V,1,0},{V,0,1},{V,1,1}}, triD_e[3]={{E2,1,0},{E0,0,1},{E1,1,0}};
static const C edge_ends[3][2]={{{V,0,0},{V,1,0}},{{V,0,0},{V,0,1}},{{V,0,0},{V,-1,1}}};

static void build(const char *lat){
  C u={U,0,0}, d={D,0,0};
  if(!strcmp(lat,"dice")||!strcmp(lat,"kisr")){
    for(int i=0;i<3;i++){ add_edge(u,triU_v[i]); add_edge(d,triD_v[i]); }
  }
  if(!strcmp(lat,"kisr")){
    for(int i=0;i<3;i++){ add_edge(u,triU_e[i]); add_edge(d,triD_e[i]); }
    for(int e=0;e<3;e++){ C ec={E0+e,0,0}; add_edge(ec,edge_ends[e][0]); add_edge(ec,edge_ends[e][1]); }
  }
  if(!strcmp(lat,"kagome")){
    for(int i=0;i<3;i++) for(int j=i+1;j<3;j++){ add_edge(triU_e[i],triU_e[j]); add_edge(triD_e[i],triD_e[j]); }
  }
}

static int N, W, H, NX, NY;
static int *nbr; static int maxdeg;
static unsigned char *reached; /* 1 = reached or forbidden */
static uint64_t cnt[64];
static int rank_=0, P=1, SPLIT=0; static uint64_t splitctr=0;
static int stk[64][512];

static inline int idx(int t,int x,int y){ return ((y+1)*NX + (x+W+1))*6 + t; }

static void rec(int depth, int *un, int nu){
  /* depth = current animal size; un = untried list (copy owned by this level) */
  int *nxt = stk[depth+1];
  while(nu>0){
    int c = un[--nu];
    int sz = depth+1;
    cnt[sz]++;
    if(sz==SPLIT && P>1){ if((splitctr++ % P)!=(uint64_t)rank_) continue; }
    /* new neighbours */
    int nn=0; int *nb=&nbr[(size_t)c*maxdeg];
    int newc[32];
    for(int i=0;i<maxdeg && nb[i]>=0;i++){ int q=nb[i]; if(!reached[q]){ reached[q]=1; newc[nn++]=q; } }
    if(sz+1==N){ cnt[N]+= (uint64_t)(nu+nn); }
    else if(sz<N){
      memcpy(nxt,un,sizeof(int)*nu); memcpy(nxt+nu,newc,sizeof(int)*nn);
      rec(sz,nxt,nu+nn);
    }
    for(int i=0;i<nn;i++) reached[newc[i]]=0;
  }
}

int main(int argc,char**argv){
  if(argc<3){fprintf(stderr,"usage\n");return 1;}
  if(getenv("SWAP")) SWAP=1;
  build(argv[1]); N=atoi(argv[2]);
  if(argc>=6){ rank_=atoi(argv[3]); P=atoi(argv[4]); SPLIT=atoi(argv[5]); }
  W=N+1; H=N+1; NX=2*W+3; NY=H+3;
  maxdeg=0; for(int t=0;t<6;t++) if(nadj[t]+1>maxdeg) maxdeg=nadj[t]+1;
  size_t ncell=(size_t)NX*NY*6;
  nbr=malloc(sizeof(int)*ncell*maxdeg); reached=malloc(ncell);
  memset(nbr,-1,sizeof(int)*ncell*maxdeg);
  for(size_t i=0;i<ncell;i++) reached[i]=1;
  for(int y=0;y<=H;y++) for(int x=-W;x<=W;x++) for(int t=0;t<6;t++) if(used[t]){
    int c=idx(t,x,y); reached[c]=0; int k=0;
    for(int i=0;i<nadj[t];i++){ int xx=x+adj_dx[t][i], yy=y+adj_dy[t][i];
      if(yy<-1||yy>H+1||xx<-W-1||xx>W+1) continue; /* border cells stay forbidden */
      nbr[(size_t)c*maxdeg + k++]=idx(adj_t[t][i],xx,yy);} }
  fprintf(stderr,"lattice %s types:",argv[1]); for(int t=0;t<6;t++) if(used[t]) fprintf(stderr," %d(deg %d)",t,nadj[t]); fprintf(stderr,"\n");
  /* every cell with y<0, or y==0 && x<0 is already forbidden by patch? no: y==0,x<0 cells exist. forbid by root order */
  clock_t t0=clock();
  for(int t=0;t<6;t++) if(used[t]){
    int r=idx(t,0,0);
    /* forbid all cells with index < r (i.e. smaller in (y,x,t) order) */
    unsigned char *save=malloc(ncell); memcpy(save,reached,ncell);
    for(int i=0;i<r;i++) reached[i]=1;
    reached[r]=1;
    int *un=stk[0]; un[0]=r;
    rec(0,un,1);
    memcpy(reached,save,ncell); free(save);
  }
  double secs=(double)(clock()-t0)/CLOCKS_PER_SEC;
  printf("# SWAP=%d %s N=%d rank=%d P=%d SPLIT=%d cpu=%.1fs\n",SWAP,argv[1],N,rank_,P,SPLIT,secs);
  for(int n=1;n<=N;n++) printf("%d %llu\n",n,(unsigned long long)cnt[n]);
  return 0;
}
