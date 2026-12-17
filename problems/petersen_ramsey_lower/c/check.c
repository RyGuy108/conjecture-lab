#include "pet.h"
/* reads: n then n rows of 0/1 strings (red adjacency); prints red/blue embedding counts */
int main(int argc,char**argv){
  pet_init(); int n; if(scanf("%d",&n)!=1) return 2; u64 adj[64]={0},c[64];
  char s[128]; for(int i=0;i<n;i++){ if(scanf("%127s",s)!=1) return 2; for(int j=0;j<n;j++) if(s[j]=='1') adj[i]|=1ULL<<j; }
  for(int i=0;i<n;i++) for(int j=0;j<n;j++) if(((adj[i]>>j)&1)!=((adj[j]>>i)&1)||(i==j&&((adj[i]>>i)&1))){fprintf(stderr,"not symmetric\n");return 2;}
  complement(adj,c,n);
  int full = argc>1;
  if(full) printf("red_embeddings %lld blue_embeddings %lld\n", pet_embeddings(adj,n), pet_embeddings(c,n));
  else printf("red_has %d blue_has %d\n", pet_has(adj,n), pet_has(c,n));
  return 0;
}
