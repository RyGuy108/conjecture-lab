/* Independent count of neighbour-avoiding SAWs on the fcc lattice (OEIS A336907).
   fcc written in the primitive basis a1=(0,1,1), a2=(1,0,1), a3=(1,1,0): site (i,j,k) = i a1 + j a2 + k a3.
   The 12 nearest-neighbour vectors are +-a1, +-a2, +-a3, +-(a1-a2), +-(a1-a3), +-(a2-a3).
   A walk w_0..w_n is counted if its sites are distinct and w_a, w_b are not nearest
   neighbours whenever |a-b| > 1. All 12 first steps are equivalent under the cubic group,
   so count walks whose first step is a3 and multiply by 12. The 4 symmetries fixing a3
   (swap x,y; flip z) split the 7 allowed second steps into orbits of sizes 1, 4, 2 with
   representatives a3, a1 (Cartesian (0,1,1)), a2-a1 (Cartesian (1,-1,0)).
   A candidate site s for w_{m+1} is accepted iff s is empty and none of its 12 neighbours
   other than w_m is on the walk: checked by scanning the neighbours directly.
   Usage: naw_fcc_b N [rank P D]   (split: prefixes of length D taken round-robin by rank) */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <time.h>
#define R 22
#define S (2*R+1)
static unsigned char occ[S*S*S];
static int nb[12]; static int N, rank_=0, P=1, D=0; static long pidx=0;
static uint64_t cnt[40], tot[40];
static inline int idx(int i,int j,int k){ return ((i+R)*S+(j+R))*S+(k+R); }
static inline int ok(int s,int cur){
  if(occ[s]) return 0;
  for(int d=0;d<12;d++){ int t=s+nb[d]; if(t!=cur && occ[t]) return 0; }
  return 1;
}
static void go(int m,int cur){ /* walk has m steps, ends at cur */
  if(m==D && D>0){ long me=pidx++; if(me%P!=rank_) return; }
  int c[12], nc=0;
  for(int d=0;d<12;d++){ int s=cur+nb[d]; if(ok(s,cur)) c[nc++]=s; }
  if(m+1>D || D==0) cnt[m+1]+=nc;
  if(m+1==N) return;
  for(int a=0;a<nc;a++){ occ[c[a]]=1; go(m+1,c[a]); occ[c[a]]=0; }
}
int main(int argc,char**argv){
  N=atoi(argv[1]); if(argc>=5){ rank_=atoi(argv[2]); P=atoi(argv[3]); D=atoi(argv[4]); }
  if(N>R-2){ fprintf(stderr,"N too large\n"); return 1; }
  int v[12][3]={{1,0,0},{-1,0,0},{0,1,0},{0,-1,0},{0,0,1},{0,0,-1},
                {1,-1,0},{-1,1,0},{1,0,-1},{-1,0,1},{0,1,-1},{0,-1,1}};
  for(int d=0;d<12;d++) nb[d]=idx(v[d][0],v[d][1],v[d][2])-idx(0,0,0);
  clock_t t0=clock();
  int o=idx(0,0,0), s1=idx(0,0,1);
  occ[o]=1; occ[s1]=1;
  int rep[3][3]={{0,0,2},{1,0,1},{-1,1,1}}; int wt[3]={1,4,2}; /* a3+a3, a3+a1, a3+(a2-a1) */
  for(int r=0;r<3;r++){
    for(int n=0;n<40;n++) cnt[n]=0;
    int s2=idx(rep[r][0],rep[r][1],rep[r][2]); occ[s2]=1;
    if(N>=3) go(2,s2);
    occ[s2]=0;
    for(int n=3;n<=N;n++) tot[n]+=wt[r]*cnt[n];
  }
  tot[1]=1; tot[2]=7;
  double secs=(double)(clock()-t0)/CLOCKS_PER_SEC;
  printf("# naw_fcc_b N=%d rank=%d P=%d D=%d cpu=%.1fs (counts are first-step-a3 counts x 12; n<=D only valid for P=1)\n",N,rank_,P,D,secs);
  if(rank_==0||P==1) printf("0 1\n");
  for(int n=1;n<=N;n++) printf("%d %llu\n",n,(unsigned long long)(12*tot[n]));
  return 0;
}
