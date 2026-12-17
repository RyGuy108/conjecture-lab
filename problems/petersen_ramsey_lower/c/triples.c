#include "pet.h"
/* prints triples {img of nbrs of Petersen vertex 9} over all embeddings of P-9, for red (R) and blue (B) */
static char seen[64*64*64];
static void rec9(const u64*adj,int n,int k,u64 used,char tag){
  if(k==9){ int a=img[NB[9][0]],b=img[NB[9][1]],c=img[NB[9][2]]; int t;
    if(a>b){t=a;a=b;b=t;} if(b>c){t=b;b=c;c=t;} if(a>b){t=a;a=b;b=t;}
    int key=(a*64+b)*64+c; if(!seen[key]){seen[key]=1; printf("%c %d %d %d\n",tag,a,b,c);} return; }
  u64 cand=((1ULL<<n)-1)&~used; for(int t=0;t<NNB[k];t++) cand&=adj[img[NB[k][t]]];
  while(cand){int v=__builtin_ctzll(cand);cand&=cand-1;img[k]=v;rec9(adj,n,k+1,used|(1ULL<<v),tag);}
}
int main(){ pet_init(); int n; if(scanf("%d",&n)!=1) return 2; u64 adj[64]={0},c[64]; char s[128];
  for(int i=0;i<n;i++){ if(scanf("%127s",s)!=1) return 2; for(int j=0;j<n;j++) if(s[j]=='1') adj[i]|=1ULL<<j; }
  complement(adj,c,n);
  for(int v=0;v<n;v++){img[0]=v; rec9(adj,n,1,1ULL<<v,'R');}
  memset(seen,0,sizeof seen);
  for(int v=0;v<n;v++){img[0]=v; rec9(c,n,1,1ULL<<v,'B');}
  return 0; }
