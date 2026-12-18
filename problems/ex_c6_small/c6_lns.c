// Iterated local search for C6-free graphs: vertex re-insertion by exact max independent set
// in the "path-4 conflict graph", plus random edge kicks.
// usage: c6_lns n seed seconds kickprob maxdrop [startfile]
//   Moves: remove all edges at a random vertex x and re-add the largest neighbourhood allowed
//   (a maximum independent set in the graph joining s,t when G - x has a simple s-t path of
//   length 4; branch and bound capped at 200000 nodes), or with probability kickprob delete a
//   random edge. Returns to the best graph when it falls more than maxdrop edges below it.
//   startfile: optional edge list "u-v u-v ..." to start from. Prints "BEST e: edges".
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>
typedef uint64_t u64;
static int n; static u64 adj[64]; static u64 rs;
static inline u64 rnd(void){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return rs; }
static inline double rndu(void){ return (rnd()>>11)*(1.0/9007199254740992.0); }
static void setedge(int u,int v,int on){ if(on){adj[u]|=1ULL<<v; adj[v]|=1ULL<<u;} else {adj[u]&=~(1ULL<<v); adj[v]&=~(1ULL<<u);} }
static int nedges(void){ int e=0; for(int i=0;i<n;i++) e+=__builtin_popcountll(adj[i]); return e/2; }
// does a simple path of length 5 from u to v exist?
static int path5(int u,int v){
  u64 base=(1ULL<<u)|(1ULL<<v); u64 A=adj[u]&~base;
  while(A){int a=__builtin_ctzll(A);A&=A-1; u64 B=adj[a]&~base;
    while(B){int b=__builtin_ctzll(B);B&=B-1; u64 C=adj[b]&~base&~(1ULL<<a);
      while(C){int c=__builtin_ctzll(C);C&=C-1; if(adj[c]&adj[v]&~base&~(1ULL<<a)&~(1ULL<<b)) return 1;}}}
  return 0;
}
// p4[s]: vertices t reachable from s by a simple path of length 4 avoiding vertex x
static u64 cf[64];
static void conflicts(int x){
  u64 X=1ULL<<x;
  for(int s=0;s<n;s++){ cf[s]=0; if(s==x) continue;
    u64 A=adj[s]&~X;
    while(A){int a=__builtin_ctzll(A);A&=A-1; u64 B=adj[a]&~(1ULL<<s)&~X;
      while(B){int b=__builtin_ctzll(B);B&=B-1; u64 C=adj[b]&~(1ULL<<s)&~(1ULL<<a)&~X;
        while(C){int c=__builtin_ctzll(C);C&=C-1; cf[s]|=adj[c]&~(1ULL<<s)&~(1ULL<<a)&~(1ULL<<b)&~X;}}}
  }
}
static int bestA; static u64 bestSet; static long nodes;
static void misrec(u64 P,u64 R,int r){
  if(++nodes>200000) return;
  if(!P){ if(r>bestA||(r==bestA&&(rnd()&1))){bestA=r;bestSet=R;} return; }
  if(r+__builtin_popcountll(P)<bestA) return;
  int bv=-1,bd=-1; u64 Q=P; int cnt=0;
  while(Q){int v=__builtin_ctzll(Q);Q&=Q-1;int d=__builtin_popcountll(cf[v]&P);
    if(d>bd){bd=d;bv=v;cnt=1;} else if(d==bd){cnt++; if(rnd()%cnt==0) bv=v;}}
  if(bd==0){ int r2=r+__builtin_popcountll(P); if(r2>bestA||(r2==bestA&&(rnd()&1))){bestA=r2;bestSet=R|P;} return; }
  if(rnd()&1){ misrec(P&~(1ULL<<bv)&~cf[bv],R|(1ULL<<bv),r+1); misrec(P&~(1ULL<<bv),R,r); }
  else { misrec(P&~(1ULL<<bv),R,r); misrec(P&~(1ULL<<bv)&~cf[bv],R|(1ULL<<bv),r+1); }
}
static void reinsert(int x){
  u64 old=adj[x];
  for(int i=0;i<n;i++) if((old>>i)&1) setedge(x,i,0);
  conflicts(x);
  u64 all=((n==64)?~0ULL:((1ULL<<n)-1))&~(1ULL<<x);
  bestA=__builtin_popcountll(old); bestSet=old; nodes=0;
  misrec(all,0,0);
  for(int i=0;i<n;i++) if((bestSet>>i)&1) setedge(x,i,1);
}
static void dump(const char*tag,int E){
  printf("%s %d:",tag,E); for(int u=0;u<n;u++) for(int v=u+1;v<n;v++) if((adj[u]>>v)&1) printf(" %d-%d",u,v); printf("\n"); fflush(stdout);
}
int main(int argc,char**argv){
  n=atoi(argv[1]); rs=strtoull(argv[2],0,10)*2654435761ULL+99; double secs=atof(argv[3]);
  double kick=atof(argv[4]); int maxdrop=atoi(argv[5]);
  memset(adj,0,sizeof adj);
  if(argc>6){ FILE*f=fopen(argv[6],"r"); int u,v; char buf[16];
    while(fscanf(f,"%15s",buf)==1){ if(sscanf(buf,"%d-%d",&u,&v)==2 && u<n && v<n) setedge(u,v,1);} fclose(f); }
  u64 best[64]; memcpy(best,adj,sizeof adj); int bestE=nedges();
  time_t t0=time(0); long it=0;
  while(1){
    if((++it&1023)==0 && difftime(time(0),t0)>secs) break;
    if(rndu()<kick){ // remove a random edge
      int u=rnd()%n; if(adj[u]){ int k=__builtin_popcountll(adj[u]); int j=rnd()%k; u64 A=adj[u]; while(j--) A&=A-1; setedge(u,__builtin_ctzll(A),0);} }
    else reinsert(rnd()%n);
    int E=nedges();
    if(E>bestE){ bestE=E; memcpy(best,adj,sizeof adj); dump("BEST",E); }
    else if(E<bestE-maxdrop){ memcpy(adj,best,sizeof adj); }
  }
  return 0;
}
