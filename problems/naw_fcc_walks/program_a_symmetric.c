/* Program C1: neighbour-avoiding self-avoiding walks on the f.c.c. lattice (A336907).
   Walk w0..wn on bcc (steps: permutations of (+-1,+-1,0)), distinct sites, and w_i, w_j not
   nearest neighbours whenever |i-j|>1.
   DFS with an occupancy grid and per-site counters of adjacent walk sites.
   Symmetry: prefixes of length K are enumerated; only those lexicographically minimal
   under the 48-element cubic group are expanded, weighted by orbit size.
   Prefixes are distributed round-robin over P processes.
   Usage: naw_fcc N [K rank P]
*/
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>

static int N, K=4, rank_=0, P=1;
static int L, L2; static int OFF;
static unsigned char *occ, *adjc;
#define ND 12
static int dirs[ND]; static int dv[ND][3];
static uint64_t cnt[64];
static int path[64]; static int steps[64];

static inline void place(int s,int d){ occ[s]+=d; for(int i=0;i<ND;i++) adjc[s+dirs[i]]+=d; }

static void dfs(int k,int cur){ /* cur = w_k; extend to w_{k+1} */
  int nn=0; int cand[ND];
  for(int i=0;i<ND;i++){ int s=cur+dirs[i]; if(!occ[s] && adjc[s]==1) cand[nn++]=s; }
  if(k+1==N){ cnt[N]+=nn; return; }
  cnt[k+1]+=nn;
  for(int i=0;i<nn;i++){ int s=cand[i]; place(s,1); dfs(k+1,s); place(s,-1); }
}

/* symmetry group: permutation p of axes and sign flips */
static int G[48][3][3]; static int ng=0;
static void mkgroup(void){
  int perms[6][3]={{0,1,2},{0,2,1},{1,0,2},{1,2,0},{2,0,1},{2,1,0}};
  for(int p=0;p<6;p++) for(int s=0;s<8;s++){ memset(G[ng],0,sizeof(G[ng]));
    for(int r=0;r<3;r++) G[ng][r][perms[p][r]] = (s>>r&1)?-1:1; ng++; }
}
static int dir_index(int a,int b,int c){ for(int i=0;i<ND;i++) if(dv[i][0]==a&&dv[i][1]==b&&dv[i][2]==c) return i; return -1; }
static int gimg[48][ND];

static uint64_t pref_counter=0; static uint64_t wsum[64];
static int pstep[64];
static void top(int k,int cur){
  if(k==K){
    /* canonical check over group */
    int stab=0;
    for(int g=0;g<ng;g++){ int cmp=0;
      for(int j=0;j<K;j++){ int a=gimg[g][pstep[j]], b=pstep[j]; if(a!=b){ cmp=(a<b)?-1:1; break; } }
      if(cmp<0) return; if(cmp==0) stab++; }
    int w=ng/stab;
    if((pref_counter++ % P)!=(uint64_t)rank_) return;
    uint64_t save[64]; memcpy(save,cnt,sizeof(cnt)); memset(cnt,0,sizeof(cnt));
    if(K<N) dfs(K,cur);
    for(int n=K+1;n<=N;n++) wsum[n]+= (uint64_t)w*cnt[n];
    memcpy(cnt,save,sizeof(cnt));
    return;
  }
  for(int i=0;i<ND;i++){ int s=cur+dirs[i]; if(!occ[s] && adjc[s]==1){ pstep[k]=i; place(s,1); top(k+1,s); place(s,-1);} }
}
/* small walks (n<=K) by plain enumeration */
static void small(int k,int cur,int maxn){
  if(k==maxn) return;
  for(int i=0;i<ND;i++){ int s=cur+dirs[i]; if(!occ[s] && adjc[s]==1){ cnt[k+1]++; place(s,1); small(k+1,s,maxn); place(s,-1);} }
}

int main(int argc,char**argv){
  N=atoi(argv[1]); if(argc>2) K=atoi(argv[2]); if(argc>4){rank_=atoi(argv[3]);P=atoi(argv[4]);}
  if(K>N) K=N;
  L=2*N+5; L2=L*L; OFF=N+2;
  occ=calloc((size_t)L*L2,1); adjc=calloc((size_t)L*L2,1);
  int t=0; for(int a=-1;a<=1;a++) for(int b=-1;b<=1;b++) for(int c=-1;c<=1;c++){ if(abs(a)+abs(b)+abs(c)!=2) continue; dv[t][0]=a;dv[t][1]=b;dv[t][2]=c; dirs[t]=a*L2+b*L+c; t++; }
  if(t!=ND){ fprintf(stderr,"bad ND\n"); return 1; }
  mkgroup();
  for(int g=0;g<ng;g++) for(int i=0;i<ND;i++){ int v[3]; for(int r=0;r<3;r++){ v[r]=0; for(int c=0;c<3;c++) v[r]+=G[g][r][c]*dv[i][c]; } gimg[g][i]=dir_index(v[0],v[1],v[2]); }
  int origin=OFF*L2+OFF*L+OFF;
  /* the starting site: adjc of neighbours become 1 */
  place(origin,1);
  clock_t t0=clock();
  memset(cnt,0,sizeof(cnt)); small(0,origin,K);
  uint64_t smallc[64]; memcpy(smallc,cnt,sizeof(cnt));
  memset(cnt,0,sizeof(cnt));
  top(0,origin);
  printf("# naw_fcc N=%d K=%d rank=%d P=%d prefixes_seen=%llu cpu=%.1fs\n",N,K,rank_,P,(unsigned long long)pref_counter,(double)(clock()-t0)/CLOCKS_PER_SEC);
  printf("0 1\n");
  for(int n=1;n<=N;n++) printf("%d %llu\n",n,(unsigned long long)(n<=K?smallc[n]:wsum[n]));
  return 0;
}
