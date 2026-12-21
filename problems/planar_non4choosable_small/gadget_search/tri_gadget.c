// Exhaustive gadget test on near-triangulated forcing disks, fed by plantri.
//
// Input: plantri planar code (stdin), each graph G a triangulation of the sphere (use plantri -m4).
// For every vertex z of G (the apex) let Q = G - z. Q is a disk whose boundary cycle is the link of
// z (m = deg z boundary vertices) and whose inner faces are all triangles.
// Palette model (as in gadget.c / gadget2.c): palette {0,1,2,3}; boundary vertex v forbids one
// colour f(v); interior vertices get the whole palette. (Q, f) is a GADGET if every proper
// 4-colouring of Q gives some boundary vertex v its forbidden colour f(v).
// We enumerate all proper 4-colourings of Q (up to palette permutation, then expand by the 24
// permutations), collect the set R of boundary colour vectors, and search for f hitting every
// vector of R (same hitting-set search as gadget2.c, with palette symmetry breaking).
//
// Usage: plantri -m4 N [res/mod] | tri_gadget [mfilter [dfs]]
//   mfilter > 0: only test apexes z of degree mfilter (used for the 17-vertex positive control).
//   dfs: use the vertex-by-vertex search dfs() instead of the clause-driven dpll() (both exact;
//   the 2026-12-20 run used dfs for 58 of the 60 parts at N = 17 and dpll for parts 13 and 27).
// Output: one GADGET line per gadget found (graph index, z, Q's edges, f); a summary on stderr.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define MAXN 64
static int N;                       // vertices of G
static int nbr[MAXN][MAXN], deg[MAXN];

static int n, m;                    // Q: n vertices, boundary 0..m-1
static uint64_t qadj[MAXN];         // adjacency bitmasks of Q in local labels
static int ord[MAXN];               // colouring order
static int col[MAXN];
static uint32_t *R; static long nR, capR;

static void addR(void){
  uint32_t c=0; for(int i=m-1;i>=0;i--) c=c*4+(uint32_t)col[i];
  if(nR==capR){capR=capR?capR*2:4096; R=realloc(R,capR*sizeof(uint32_t));}
  R[nR++]=c;
}
// enumerate colourings with canonical palette use (colour k only after 0..k-1 used, along ord)
static long ncol; static uint32_t *canon; static long maxrounds;
static void enumcol(int i,int maxused){
  if(i==n){ ncol++; addR(); return; }
  int v=ord[i]; uint64_t a=qadj[v];
  int lim = maxused+1<3? maxused+1:3;
  for(int c=0;c<=lim;c++){
    int ok=1;
    for(int j=0;j<i;j++){int u=ord[j]; if(((a>>u)&1)&&col[u]==c){ok=0;break;}}
    if(!ok) continue;
    col[v]=c; enumcol(i+1, c>maxused?c:maxused);
  }
}
static int perms[24][4];
static void mkperms(void){
  int k=0; for(int a=0;a<4;a++)for(int b=0;b<4;b++)for(int c=0;c<4;c++)for(int d=0;d<4;d++){
    if(a==b||a==c||a==d||b==c||b==d||c==d) continue;
    perms[k][0]=a;perms[k][1]=b;perms[k][2]=c;perms[k][3]=d;k++;}
}
static int cmpu(const void*a,const void*b){uint32_t x=*(const uint32_t*)a,y=*(const uint32_t*)b;return x<y?-1:x>y;}
static inline int digit(uint32_t c,int v){return (c>>(2*v))&3;}

static int border[MAXN], fval[MAXN];
static long nodes; static int found;
static uint32_t *buf[MAXN+1];
static long blen[MAXN+1];

static int dfs(int d,int maxused){
  nodes++;
  long nn=blen[d]; uint32_t *U=buf[d];
  if(nn==0){found=1; for(int i=d;i<m;i++) fval[border[i]]=0; return 1;}
  if(d==m) return 0;
  long sum=0;
  for(int i=d;i<m;i++){
    int v=border[i]; long cnt[4]={0,0,0,0};
    for(long j=0;j<nn;j++) cnt[digit(U[j],v)]++;
    long mx=cnt[0]; for(int c=1;c<4;c++) if(cnt[c]>mx) mx=cnt[c];
    sum+=mx;
  }
  if(sum<nn) return 0;
  int v=border[d];
  long cnt[4]={0,0,0,0};
  for(long j=0;j<nn;j++) cnt[digit(U[j],v)]++;
  int lim = maxused+1<3? maxused+1:3;
  int cs[4]={0,1,2,3};
  for(int a=0;a<=lim;a++) for(int b=a+1;b<=lim;b++) if(cnt[cs[b]]>cnt[cs[a]]){int t=cs[a];cs[a]=cs[b];cs[b]=t;}
  for(int a=0;a<=lim;a++){
    int c=cs[a];
    long k=0; uint32_t *Nb=buf[d+1];
    for(long j=0;j<nn;j++) if(digit(U[j],v)!=c) Nb[k++]=U[j];
    blen[d+1]=k; fval[v]=c;
    if(dfs(d+1, c>maxused?c:maxused)) return 1;
  }
  return 0;
}


// DPLL-style alternative to dfs(): each colouring vector is a clause "f(v) = s(v) for some v".
// Pick the unsatisfied clause with the fewest open options; unit clauses force; branching over a
// clause's options is made disjoint by excluding each tried option before the next. Exact.
static int fv[MAXN]; static int excl[MAXN];
static int dpll(int d){
  nodes++;
  long nn=blen[d]; uint32_t *U=buf[d];
  // drop satisfied clauses
  long k=0; uint32_t *Nb=buf[d+1];
  long best=-1; int bestopt=99;
  for(long j=0;j<nn;j++){
    uint32_t c=U[j]; int sat=0, opt=0;
    for(int v=0;v<m;v++){ int x=digit(c,v);
      if(fv[v]>=0){ if(fv[v]==x){sat=1;break;} }
      else if(!((excl[v]>>x)&1)) opt++; }
    if(sat) continue;
    if(opt==0) return 0;
    if(opt<bestopt){bestopt=opt; best=k;}
    Nb[k++]=c;
  }
  if(k==0){ found=1; for(int v=0;v<m;v++) fval[v]= fv[v]>=0? fv[v] : (__builtin_ctz(~excl[v]&15)); return 1; }
  blen[d+1]=k;
  uint32_t c=Nb[best];
  int saved[MAXN]; for(int v=0;v<m;v++) saved[v]=excl[v];
  int ok=0;
  for(int v=0;v<m && !ok;v++){ int x=digit(c,v);
    if(fv[v]>=0 || ((excl[v]>>x)&1)) continue;
    fv[v]=x;
    if(dpll(d+1)) ok=1;
    fv[v]=-1;
    if(!ok) excl[v]|=1<<x;           // later branches: f(v) != x
    if(!ok && (excl[v]&15)==15){ break; }
    blen[d+1]=k;                     // buf[d+1] may have been reused deeper? no: deeper uses d+2..
  }
  for(int v=0;v<m;v++) excl[v]=saved[v];
  return ok;
}

static int readgraph(FILE*fp){
  int c=getc(fp); if(c==EOF) return 0;
  N=c; if(N==0){fprintf(stderr,"big format not supported\n"); exit(1);}
  for(int v=0;v<N;v++){
    deg[v]=0;
    while((c=getc(fp))!=0){ if(c==EOF){fprintf(stderr,"truncated\n");exit(1);} nbr[v][deg[v]++]=c-1; }
  }
  return 1;
}

int main(int argc,char**argv){
  int mfilter = argc>1? atoi(argv[1]):0;
  int usedfs = argc>2 && strcmp(argv[2],"dfs")==0;   // older search routine (same answers)
  mkperms();
  char hdr[16]; if(fread(hdr,1,15,stdin)!=15||memcmp(hdr,">>planar_code<<",15)){fprintf(stderr,"bad header\n");return 1;}
  long graphs=0, inst=0, gadgets=0, maxR=0; long bym[MAXN]={0};
  while(readgraph(stdin)){
    graphs++;
    for(int z=0;z<N;z++){
      m=deg[z]; if(mfilter && m!=mfilter) continue;
      n=N-1;
      // local labels: boundary in cyclic order around z, then interior
      int loc[MAXN]; for(int v=0;v<N;v++) loc[v]=-1;
      int glob[MAXN];
      for(int i=0;i<m;i++){loc[nbr[z][i]]=i; glob[i]=nbr[z][i];}
      int k=m; for(int v=0;v<N;v++) if(v!=z&&loc[v]<0){loc[v]=k; glob[k]=v; k++;}
      for(int i=0;i<n;i++){ qadj[i]=0; int g=glob[i]; for(int j=0;j<deg[g];j++){int u=nbr[g][j]; if(u!=z) qadj[i]|=1ULL<<loc[u];} }
      // colouring order: BFS from boundary vertex 0, preferring vertices with most coloured nbrs
      uint64_t done=0; for(int i=0;i<n;i++){
        int best=-1,bs=-1;
        for(int v=0;v<n;v++) if(!((done>>v)&1)){int s=__builtin_popcountll(qadj[v]&done); if(s>bs){bs=s;best=v;}}
        ord[i]=best; done|=1ULL<<best;
      }
      nR=0; ncol=0; enumcol(0,-1);
      canon=realloc(canon,(nR+1)*sizeof(uint32_t)); memcpy(canon,R,nR*sizeof(uint32_t));
      long base=nR;   // canonical colourings, one per palette orbit (R is not expanded)
      if(base*24>maxR) maxR=base*24;
      int bdeg[MAXN]; for(int v=0;v<m;v++){border[v]=v; bdeg[v]=__builtin_popcountll(qadj[v]);}
      for(int a=0;a<m;a++) for(int b=a+1;b<m;b++) if(bdeg[border[b]]>bdeg[border[a]]){int t=border[a];border[a]=border[b];border[b]=t;}
      { static long cap=0; if(base*24+128>cap){cap=base*24+128; for(int i=0;i<=MAXN;i++) buf[i]=realloc(buf[i],cap*sizeof(uint32_t));} }
      // Lazy (counterexample-guided) hitting-set search: solve on a subset S of R (closed under
      // palette permutations); if S has no hitting f, neither has R. If f hits S, test f on all of
      // R; if some vector is missed, add its 24 images to S and repeat. Exact.
      long sl=0; uint32_t *S=buf[0];
      #define ADDORBIT(c0) do{ uint32_t cc=(c0); for(int p=0;p<24;p++){ uint32_t d=0; for(int i=m-1;i>=0;i--) d=d*4+(uint32_t)perms[p][digit(cc,i)]; S[sl++]=d; } }while(0)
      // start from 4 canonical colourings spread through the list
      { long seeds = base<4? base:4; for(long t=0;t<seeds;t++) ADDORBIT(canon[t*base/seeds]); }
      found=0; nodes=0; int rounds=0;
      for(;;){
        rounds++;
        qsort(S,sl,sizeof(uint32_t),cmpu);
        long w=0; for(long j=0;j<sl;j++) if(j==0||S[j]!=S[j-1]) S[w++]=S[j]; sl=w;
        blen[0]=sl; found=0;
        for(int v=0;v<m;v++){fv[v]=-1; excl[v]=0;}
        // palette symmetry: WLOG f(b0) = 0 and f(b1) in {0,1}
        fv[border[0]]=0; if(m>1) excl[border[1]]=12;
        if(usedfs) dfs(0,-1); else dpll(0);
        if(!found) break;
        // f misses some palette image of canonical colouring phi iff some permutation p maps every
        // used colour class i of phi to a colour outside f(class i).
        long miss=-1; int missp=-1;
        for(long j=0;j<base && miss<0;j++){
          uint32_t c=canon[j]; int Fi[4]={0,0,0,0}, used=0;
          for(int v=0;v<m;v++){int i=digit(c,v); Fi[i]|=1<<fval[v]; used|=1<<i;}
          for(int p=0;p<24;p++){ int ok=1;
            for(int i=0;i<4;i++) if(((used>>i)&1) && ((Fi[i]>>perms[p][i])&1)){ok=0;break;}
            if(ok){miss=j;missp=p;break;} }
        }
        if(miss<0) break;           // f hits every vector of R: gadget
        if(0) { fprintf(stderr,"S overflow\n"); exit(1); }
        (void)missp; ADDORBIT(canon[miss]);
      }
      if(rounds>maxrounds) maxrounds=rounds;
      inst++; bym[m]++;
      if(found){
        gadgets++;
        printf("GADGET graph=%ld N=%d z=%d m=%d colourings=%ld f=",graphs,N,z,m,ncol);
        for(int v=0;v<m;v++) printf("%d",fval[v]);
        printf(" edges=");
        for(int i=0;i<n;i++) for(int j=i+1;j<n;j++) if((qadj[i]>>j)&1) printf("%d-%d,",i,j);
        printf("\n"); fflush(stdout);
      }
    }
  }
  fprintf(stderr,"SUMMARY graphs=%ld instances=%ld gadgets=%ld maxR24=%ld maxrounds=%ld by_m:",graphs,inst,gadgets,maxR,maxrounds);
  for(int i=0;i<MAXN;i++) if(bym[i]) fprintf(stderr," %d:%ld",i,bym[i]);
  fprintf(stderr,"\n");
  return 0;
}
