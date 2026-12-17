/* search_dfs.c: can [1,n] be split into k B_h sets (2 <= h <= 7)? DFS, most-constrained number first,
   forward checking of every class each number may still join, empty-class symmetry breaking.
   Build: cc -O3 -o search_dfs search_dfs.c.  Run: ./search_dfs h n k [nodelimit].
   Prints "SAT ..." and one class per line, "UNSAT ...", or "LIMIT ...", with the node count. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#define W 8  /* 512 bits of sums */
typedef struct {uint64_t w[W];} bs;
static inline void bset(bs*b,int i){b->w[i>>6]|=1ULL<<(i&63);}
static inline int bget(const bs*b,int i){return (b->w[i>>6]>>(i&63))&1;}
static void shl(const bs*a,int s,bs*r){memset(r,0,sizeof(bs));int q=s>>6,m=s&63;for(int i=W-1;i>=q;i--){uint64_t v=a->w[i-q]<<m;if(m&&i-q-1>=0)v|=a->w[i-q-1]>>(64-m);r->w[i]=v;}}
static int inter(const bs*a,const bs*b){for(int i=0;i<W;i++)if(a->w[i]&b->w[i])return 1;return 0;}
int h,n,k; long long nodes=0,limit=0;
int col[256]; int sz[16]; bs T[16][8]; /* T[c][m] = set of m-fold multiset sums of colour c, T[c][0]={0} */
int used=0;
static int can(int c,int y){ bs t;
  for(int m=2;m<=h;m++) for(int j=1;j<=m;j++){ shl(&T[c][m-j],j*y,&t); if(inter(&t,&T[c][m]))return 0; }
  return 1; }
static void add(int c,int y){ bs t;
  for(int m=h;m>=1;m--) for(int j=1;j<=m;j++){ shl(&T[c][m-j],j*y,&t); for(int i=0;i<W;i++)T[c][m].w[i]|=t.w[i]; }
  sz[c]++; }
unsigned allow[256];
static int dfs(int left){
  nodes++; if(limit&&nodes>limit)return -1;
  if(!left)return 1;
  /* MRV: pick uncoloured y with fewest allowed colours (counting one empty colour) */
  int best=-1,bc=99;
  for(int y=1;y<=n;y++) if(col[y]<0){ int cnt=__builtin_popcount(allow[y]&((1u<<used)-1)) + (used<k); if(cnt<bc){bc=cnt;best=y; if(cnt<=1)break;} }
  if(bc==0)return 0;
  int y=best; unsigned cand=allow[y]&((1u<<used)-1); if(used<k)cand|=1u<<used;
  for(int c=0;c<k;c++) if(cand>>c&1){
    /* save state */
    bs sv[8]; memcpy(sv,T[c],sizeof(sv)); int ssz=sz[c]; int su=used; unsigned sav[256]; memcpy(sav,allow,sizeof(unsigned)*(n+1));
    add(c,y); col[y]=c; if(c==used)used++;
    int ok=1;
    for(int z=1;z<=n;z++) if(col[z]<0 && (allow[z]>>c&1)) { if(!can(c,z)) allow[z]&=~(1u<<c); }
    /* dead-end check: some z with no used colour allowed and no empty colour left */
    if(used==k) for(int z=1;z<=n;z++) if(col[z]<0 && !(allow[z]&((1u<<used)-1))){ok=0;break;}
    int r=0; if(ok) r=dfs(left-1);
    if(r!=0) return r;
    memcpy(T[c],sv,sizeof(sv));sz[c]=ssz;used=su;col[y]=-1;memcpy(allow,sav,sizeof(unsigned)*(n+1));
  }
  return 0;
}
int main(int argc,char**argv){if(argc<4){fprintf(stderr,"usage: search_dfs h n k [nodelimit]\n");return 2;}h=atoi(argv[1]);n=atoi(argv[2]);k=atoi(argv[3]);if(argc>4)limit=atoll(argv[4]);
  if(h<2||h>7||k<1||k>16||n<1||n>255||h*n>=64*W){fprintf(stderr,"out of range\n");return 2;}
  for(int i=0;i<=n;i++){col[i]=-1;allow[i]=(1u<<k)-1;} for(int c=0;c<k;c++)bset(&T[c][0],0);
  int r=dfs(n);
  if(r==1){printf("SAT n=%d k=%d nodes=%lld\n",n,k,nodes);for(int c=0;c<k;c++){printf("[");for(int y=1;y<=n;y++)if(col[y]==c)printf("%d,",y);printf("]\n");}}
  else if(r==0)printf("UNSAT n=%d k=%d nodes=%lld\n",n,k,nodes); else printf("LIMIT n=%d k=%d nodes=%lld\n",n,k,nodes);
}
