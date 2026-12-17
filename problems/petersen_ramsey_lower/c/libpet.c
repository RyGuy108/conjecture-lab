#include "pet.h"
static int inited=0;
/* For each start vertex v (rotating), find the first Petersen embedding with img[0]=v; return up to maxc embeddings (Petersen vertex order 0..9 by ORD position). */
int find_copies(const u64*adj,int n,int maxc,int*out){
  if(!inited){pet_init();inited=1;}
  int c=0;
  for(int v=0;v<n&&c<maxc;v++){ pet_count=0; pet_stop=1; img[0]=v; pet_rec(adj,n,1,1ULL<<v);
    if(pet_count){ for(int p=0;p<10;p++) out[c*10+ORD[p]]=img[p]; c++; } }
  return c;
}
