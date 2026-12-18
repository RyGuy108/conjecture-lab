// Gadget search for planar non-4-choosability constructions.
// Instance: a disk B = polygon dissection Q on boundary vertices 0..m-1 (all on the outer face),
// inner faces given as vertex cycles; faces of size >= 4 hold one hub vertex adjacent to all corners.
// Palette {0,1,2,3}. Boundary vertex v forbids colour f(v). Hubs have the full palette.
// B is a gadget for f if no proper 4-colouring of Q, extendable to all hubs (each hub face uses
// at most 3 colours), avoids f everywhere. We look for such an f.
// Input (stdin), repeated: "m F" then F lines "k v1 .. vk" ; output one line per instance.
// Optional extra input per instance: none.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define MAXM 20
#define MAXF 40
static int m, F;
static int fk[MAXF], fv[MAXF][MAXM];
static int adj[MAXM][MAXM];
static int col[MAXM];
static uint32_t *R; static long nR, capR;
// faces containing vertex v whose max vertex is v (check when last vertex coloured)
static int facesAt[MAXM][MAXF], nfacesAt[MAXM];

static void addR(void){
  uint32_t c=0; for(int i=m-1;i>=0;i--) c=c*4+col[i];
  if(nR==capR){capR=capR?capR*2:1024; R=realloc(R,capR*sizeof(uint32_t));}
  R[nR++]=c;
}
static void enumR(int v){
  if(v==m){addR();return;}
  for(int c=0;c<4;c++){
    int ok=1;
    for(int u=0;u<v;u++) if(adj[v][u]&&col[u]==c){ok=0;break;}
    if(!ok) continue;
    col[v]=c;
    for(int t=0;t<nfacesAt[v]&&ok;t++){
      int f=facesAt[v][t]; if(fk[f]<4) continue;
      int mask=0; for(int i=0;i<fk[f];i++) mask|=1<<col[fv[f][i]];
      if(mask==15) ok=0;
    }
    if(ok) enumR(v+1);
  }
}
static inline int digit(uint32_t c,int v){return (c>>(2*v))&3;}

static int order[MAXM], fval[MAXM];
static long nodes;
static int found;
// unhit lists per depth
static uint32_t *buf[MAXM+1]; static long blen[MAXM+1];

static int dfs(int d,int maxused){
  nodes++;
  long n=blen[d]; uint32_t *U=buf[d];
  if(n==0){found=1; for(int i=d;i<m;i++) fval[order[i]]=0; return 1;}
  if(d==m) return 0;
  // bound: sum over remaining vertices of max count
  long sum=0;
  for(int i=d;i<m;i++){
    int v=order[i]; long cnt[4]={0,0,0,0};
    for(long j=0;j<n;j++) cnt[digit(U[j],v)]++;
    long mx=cnt[0]; for(int c=1;c<4;c++) if(cnt[c]>mx) mx=cnt[c];
    sum+=mx;
  }
  if(sum<n) return 0;
  int v=order[d];
  long cnt[4]={0,0,0,0};
  for(long j=0;j<n;j++) cnt[digit(U[j],v)]++;
  int lim = maxused+1<3? maxused+1:3;
  // try colours in order of most hits
  int cs[4]={0,1,2,3};
  for(int a=0;a<=lim;a++) for(int b=a+1;b<=lim;b++) if(cnt[cs[b]]>cnt[cs[a]]){int t=cs[a];cs[a]=cs[b];cs[b]=t;}
  for(int a=0;a<=lim;a++){
    int c=cs[a];
    long k=0; uint32_t *N=buf[d+1];
    for(long j=0;j<n;j++) if(digit(U[j],v)!=c) N[k++]=U[j];
    blen[d+1]=k; fval[v]=c;
    if(dfs(d+1, c>maxused?c:maxused)) return 1;
  }
  return 0;
}

int main(int argc,char**argv){
  long nodecap = argc>1? atol(argv[1]) : 0;
  (void)nodecap;
  while(scanf("%d %d",&m,&F)==2){
    memset(adj,0,sizeof adj); memset(nfacesAt,0,sizeof nfacesAt);
    for(int f=0;f<F;f++){
      scanf("%d",&fk[f]); int mx=-1;
      for(int i=0;i<fk[f];i++){scanf("%d",&fv[f][i]); if(fv[f][i]>mx) mx=fv[f][i];}
      for(int i=0;i<fk[f];i++){int a=fv[f][i],b=fv[f][(i+1)%fk[f]]; adj[a][b]=adj[b][a]=1;}
      if(fk[f]==3){ /* triangle: proper colouring of its edges suffices */ }
      facesAt[mx][nfacesAt[mx]++]=f;
    }
    nR=0; enumR(0);
    // order: boundary vertices by degree desc
    int deg[MAXM]; for(int v=0;v<m;v++){deg[v]=0; for(int u=0;u<m;u++) deg[v]+=adj[v][u];}
    for(int v=0;v<m;v++) order[v]=v;
    for(int a=0;a<m;a++) for(int b=a+1;b<m;b++) if(deg[order[b]]>deg[order[a]]){int t=order[a];order[a]=order[b];order[b]=t;}
    for(int i=0;i<=m;i++){ buf[i]=realloc(buf[i], (nR+1)*sizeof(uint32_t)); }
    memcpy(buf[0],R,nR*sizeof(uint32_t)); blen[0]=nR;
    found=0; nodes=0;
    dfs(0,-1);
    printf("%s m=%d F=%d R=%ld nodes=%ld", found?"GADGET":"none", m, F, nR, nodes);
    if(found){printf(" f="); for(int v=0;v<m;v++) printf("%d",fval[v]);}
    printf("\n"); fflush(stdout);
  }
  return 0;
}
