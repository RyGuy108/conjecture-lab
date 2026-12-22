// Tabu search for C6-free graphs at a fixed edge count, with edge-swap moves.
// usage: c6_tabu n E seed timeLimitSec [startfile] [tenure] [ncand]
//   Keeps exactly E edges and minimizes the number of 6-cycles. A move deletes an edge
//   that lies in a 6-cycle and adds a non-edge. For each candidate deletion e1 the
//   exact number of 6-cycles a non-edge e2 would close in G - e1 is the number of simple
//   paths of length 5 between its ends, computed for all pairs at once by enumerating
//   simple paths of length 4 from every vertex. When the count reaches 0 the graph is
//   printed ("FOUND n E: u-v ...") and E is raised by one by adding the non-edge that
//   closes the fewest 6-cycles.
//   startfile: optional text file "n m" then m lines "u v"; extra edges are added
//   greedily (fewest new 6-cycles) up to E, surplus edges are dropped at random.
//   Otherwise the start is a random graph with E edges.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>

typedef uint64_t u64;
static int n;
static u64 adj[64];
static u64 rs;
static inline u64 rnd(void){ rs ^= rs<<13; rs ^= rs>>7; rs ^= rs<<17; return rs; }
static long P[64][64]; // P[u][v] = number of simple u-v paths of length 5 (ordered from u)

static void allpaths5(void){
  memset(P,0,sizeof P);
  for(int u=0;u<n;u++){
    u64 bu=1ULL<<u;
    u64 A=adj[u];
    while(A){int a=__builtin_ctzll(A);A&=A-1; u64 ba=bu|(1ULL<<a);
      u64 B=adj[a]&~ba;
      while(B){int b=__builtin_ctzll(B);B&=B-1; u64 bb=ba|(1ULL<<b);
        u64 C=adj[b]&~bb;
        while(C){int c=__builtin_ctzll(C);C&=C-1; u64 bc=bb|(1ULL<<c);
          u64 D=adj[c]&~bc;
          while(D){int d=__builtin_ctzll(D);D&=D-1;
            u64 V=adj[d]&~bc&~(1ULL<<d);
            while(V){int v=__builtin_ctzll(V);V&=V-1; P[u][v]++;}
          }}}}
  }
}
static long paths5(int u,int v){
  long cnt=0; u64 base=(1ULL<<u)|(1ULL<<v);
  u64 A=adj[u]&~base;
  while(A){int a=__builtin_ctzll(A);A&=A-1;
    u64 B=adj[a]&~base;
    while(B){int b=__builtin_ctzll(B);B&=B-1;
      u64 C=adj[b]&~base&~(1ULL<<a);
      while(C){int c=__builtin_ctzll(C);C&=C-1;
        cnt+=__builtin_popcountll(adj[c]&adj[v]&~base&~(1ULL<<a)&~(1ULL<<b));
      }}}
  return cnt;
}
static inline int ise(int u,int v){return (adj[u]>>v)&1;}
static inline void sete(int u,int v,int on){ if(on){adj[u]|=1ULL<<v;adj[v]|=1ULL<<u;} else {adj[u]&=~(1ULL<<v);adj[v]&=~(1ULL<<u);} }
static long total6(void){ long s=0; for(int u=0;u<n;u++){u64 A=adj[u]&~((2ULL<<u)-1); while(A){int v=__builtin_ctzll(A);A&=A-1; s+=paths5(u,v);}} return s/6; }
static int ecount(void){int s=0;for(int u=0;u<n;u++)s+=__builtin_popcountll(adj[u]);return s/2;}
static void printg(const char*tag){ printf("%s %d %d:",tag,n,ecount()); for(int u=0;u<n;u++)for(int v=u+1;v<n;v++) if(ise(u,v)) printf(" %d-%d",u,v); printf("\n"); fflush(stdout); }
static long tabuAdd[64][64], tabuDel[64][64];

// add the non-edge closing the fewest 6-cycles (random tie-break)
static void add_best(void){
  allpaths5(); long best=1L<<60; int bu=-1,bv=-1,cnt=0;
  for(int u=0;u<n;u++)for(int v=u+1;v<n;v++) if(!ise(u,v)){
    long c=P[u][v]; if(c<best){best=c;bu=u;bv=v;cnt=1;} else if(c==best && rnd()%(++cnt)==0){bu=u;bv=v;}
  }
  sete(bu,bv,1);
}

int main(int argc,char**argv){
  n=atoi(argv[1]); int E=atoi(argv[2]); rs=strtoull(argv[3],0,10)*2654435761ULL+88172645463325252ULL;
  double tlim=atof(argv[4]); const char*sf=argc>5?argv[5]:"-";
  int ten=argc>6?atoi(argv[6]):10; int ncand=argc>7?atoi(argv[7]):1000;
  memset(adj,0,sizeof adj);
  if(strcmp(sf,"-")){
    FILE*f=fopen(sf,"r"); int n0,m0; if(fscanf(f,"%d %d",&n0,&m0)!=2) return 1;
    for(int i=0;i<m0;i++){int a,b; if(fscanf(f,"%d %d",&a,&b)!=2) return 1; if(a<n&&b<n&&a!=b) sete(a,b,1);} fclose(f);
  }
  while(ecount()>E){ int u=rnd()%n,v=rnd()%n; if(u!=v&&ise(u,v)) sete(u,v,0); }
  if(!strcmp(sf,"-")) while(ecount()<E){ int u=rnd()%n,v=rnd()%n; if(u!=v&&!ise(u,v)) sete(u,v,1);}
  while(ecount()<E) add_best();
  long f=total6(); long bestf=f; time_t t0=time(0); long it=0, lastImp=0;
  fprintf(stderr,"start E=%d f=%ld\n",ecount(),f);
  static int eu[2100],ev[2100]; static long pe[2100];
  while(1){
    if(f==0){ printg("FOUND"); fprintf(stderr,"FOUND E=%d it=%ld t=%.0f\n",ecount(),it,difftime(time(0),t0)); add_best(); f=total6(); bestf=f; lastImp=it; continue; }
    if((it&15)==0 && difftime(time(0),t0)>tlim) break;
    it++;
    // per-edge 6-cycle counts
    allpaths5(); int ne=0;
    for(int u=0;u<n;u++){u64 A=adj[u]&~((2ULL<<u)-1); while(A){int v=__builtin_ctzll(A);A&=A-1; if(P[u][v]>0){eu[ne]=u;ev[ne]=v;pe[ne]=P[u][v];ne++;}}}
    // candidate deletions: shuffle, take up to ncand
    for(int i=ne-1;i>0;i--){int j=rnd()%(i+1); int t; t=eu[i];eu[i]=eu[j];eu[j]=t; t=ev[i];ev[i]=ev[j];ev[j]=t; long tt=pe[i];pe[i]=pe[j];pe[j]=tt;}
    int nc=ne<ncand?ne:ncand;
    long bd=1L<<60; int b1u=-1,b1v=-1,b2u=-1,b2v=-1,cntb=0;
    for(int k=0;k<nc;k++){
      int u=eu[k],v=ev[k]; long rem=pe[k];
      int tabuD = tabuDel[u][v]>it;
      sete(u,v,0); allpaths5();
      for(int x=0;x<n;x++)for(int y=x+1;y<n;y++) if(!ise(x,y) && !(x==u&&y==v)){
        long d=P[x][y]-rem;
        int tb = tabuD || tabuAdd[x][y]>it;
        if(tb && f+d>=bestf) continue;
        if(d<bd){bd=d;b1u=u;b1v=v;b2u=x;b2v=y;cntb=1;} else if(d==bd && rnd()%(++cntb)==0){b1u=u;b1v=v;b2u=x;b2v=y;}
      }
      sete(u,v,1);
    }
    if(b1u<0){ // all tabu: random kick
      int u,v; do{u=rnd()%n;v=rnd()%n;}while(u==v||!ise(u,v)); sete(u,v,0);
      do{u=rnd()%n;v=rnd()%n;}while(u==v||ise(u,v)); sete(u,v,1); f=total6(); continue; }
    sete(b1u,b1v,0); sete(b2u,b2v,1); f+=bd;
    tabuAdd[b1u][b1v]=it+ten+rnd()%(ten+1);
    tabuDel[b2u][b2v]=it+ten/2+rnd()%(ten/2+1);
    if(f<bestf){bestf=f; lastImp=it;}
    if(it-lastImp>20000){ // perturb: 5 random swaps
      for(int r=0;r<5;r++){int u,v; do{u=rnd()%n;v=rnd()%n;}while(u==v||!ise(u,v)); sete(u,v,0);
        do{u=rnd()%n;v=rnd()%n;}while(u==v||ise(u,v)); sete(u,v,1);} f=total6(); bestf=f; lastImp=it; }
    if((it%2000)==0){ fprintf(stderr,"it=%ld f=%ld best=%ld E=%d t=%.0f\n",it,f,bestf,ecount(),difftime(time(0),t0)); }
  }
  fprintf(stderr,"end it=%ld f=%ld bestf=%ld\n",it,f,bestf);
  return 0;
}
