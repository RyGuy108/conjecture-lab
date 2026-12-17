/* Petersen subgraph search on graphs with n <= 64 vertices (bitmask adjacency). */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef uint64_t u64;
/* Petersen: outer 0..4 cycle, spokes i-(i+5), inner 5-7-9-6-8-5 */
/* embedding order and, for each position, the earlier positions it must be adjacent to */
static const int ORD[10] = {0,1,4,5,2,3,7,8,6,9};
static int NB[10][3]; static int NNB[10];
static void pet_init(void){
  static const int E[15][2]={{0,1},{1,2},{2,3},{3,4},{4,0},{0,5},{1,6},{2,7},{3,8},{4,9},{5,7},{7,9},{9,6},{6,8},{8,5}};
  int pos[10]; for(int i=0;i<10;i++) pos[ORD[i]]=i;
  for(int i=0;i<10;i++) NNB[i]=0;
  for(int e=0;e<15;e++){int a=pos[E[e][0]],b=pos[E[e][1]]; if(a<b){NB[b][NNB[b]++]=a;} else {NB[a][NNB[a]++]=b;}}
}
static int img[10];
static long long pet_count; static int pet_stop;
static void pet_rec(const u64*adj,int n,int k,u64 used){
  if(k==10){pet_count++; return;}
  u64 cand = (n==64)?~0ULL:((1ULL<<n)-1);
  cand &= ~used;
  for(int t=0;t<NNB[k];t++) cand &= adj[img[NB[k][t]]];
  while(cand){ int v=__builtin_ctzll(cand); cand&=cand-1; img[k]=v; pet_rec(adj,n,k+1,used|(1ULL<<v)); if(pet_stop&&pet_count) return; }
}
/* returns 1 if graph contains Petersen subgraph (stop at first); fills img */
static int pet_has(const u64*adj,int n){
  pet_count=0; pet_stop=1;
  for(int v=0;v<n;v++){ img[0]=v; pet_rec(adj,n,1,1ULL<<v); if(pet_count) return 1; }
  return 0;
}
static long long pet_embeddings(const u64*adj,int n){
  pet_count=0; pet_stop=0;
  for(int v=0;v<n;v++){ img[0]=v; pet_rec(adj,n,1,1ULL<<v);} return pet_count;
}
static void complement(const u64*adj,u64*cadj,int n){
  u64 all=(n==64)?~0ULL:((1ULL<<n)-1);
  for(int i=0;i<n;i++) cadj[i]=all & ~adj[i] & ~(1ULL<<i);
}
