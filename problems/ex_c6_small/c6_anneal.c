// Simulated annealing for C6-free graphs with many edges, optional cyclic symmetry,
// plus a one-vertex extension check.
// usage: c6_anneal n m seed iters T0 lambda timeLimitSec target extthr period
//   iters: total moves; T0: start temperature; lambda: penalty per 6-cycle;
//   target: stop once a C6-free graph with this many edges is found;
//   extthr: at C6-free states with >= extthr edges, compute the most edges a new vertex n can
//   get (a max independent set in the graph joining s,t when a simple s-t path of length 4
//   exists) and print "EXT" lines for graphs on n+1 vertices;
//   period: cooling restarts every `period` moves (cyclic annealing).
//   m = order of cyclic group: vertices 0..n-1, sigma(v) = (v/m)*m + (v%m+1)%m for v < m*(n/m); others fixed.
//   m = 1 means no symmetry.
// Objective: maximize E - lambda * C6count. Prints every new best C6-free graph as edge list.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <time.h>

typedef uint64_t u64;
static int n, m;
static u64 adj[64];
static u64 rng_s;
static inline u64 rnd(void){ rng_s ^= rng_s<<13; rng_s ^= rng_s>>7; rng_s ^= rng_s<<17; return rng_s; }
static inline double rndu(void){ return (rnd()>>11)*(1.0/9007199254740992.0); }

// number of simple paths u-a-b-c-d-v (length 5) in current graph (edge uv itself ignored)
static long paths5(int u, int v){
  long cnt=0; u64 base = (1ULL<<u)|(1ULL<<v);
  u64 A = adj[u] & ~base;
  while(A){ int a=__builtin_ctzll(A); A&=A-1;
    u64 B = adj[a] & ~base;
    while(B){ int b=__builtin_ctzll(B); B&=B-1;
      u64 C = adj[b] & ~base & ~(1ULL<<a);
      while(C){ int c=__builtin_ctzll(C); C&=C-1;
        u64 D = adj[c] & adj[v] & ~base & ~(1ULL<<a) & ~(1ULL<<b);
        cnt += __builtin_popcountll(D);
      }
    }
  }
  return cnt;
}


// max independent set in conflict graph cf (bitsets), returns size and set
static u64 cf[64]; static int bestA; static u64 bestSet;
static void misrec(u64 P, u64 R, int rs){
  if(!P){ if(rs>bestA){bestA=rs;bestSet=R;} return; }
  if(rs+__builtin_popcountll(P)<=bestA) return;
  // pick vertex of max conflict degree within P
  int bv=-1,bd=-1; u64 Q=P;
  while(Q){int v=__builtin_ctzll(Q);Q&=Q-1;int d=__builtin_popcountll(cf[v]&P); if(d>bd){bd=d;bv=v;}}
  if(bd==0){ int rs2=rs+__builtin_popcountll(P); if(rs2>bestA){bestA=rs2;bestSet=R|P;} return; }
  misrec(P&~(1ULL<<bv)&~cf[bv], R|(1ULL<<bv), rs+1);
  misrec(P&~(1ULL<<bv), R, rs);
}
static int extend_alpha(void){
  for(int s=0;s<n;s++){ cf[s]=0; }
  for(int s=0;s<n;s++){
    u64 A=adj[s];
    while(A){int a=__builtin_ctzll(A);A&=A-1;
      u64 B=adj[a]&~(1ULL<<s);
      while(B){int b=__builtin_ctzll(B);B&=B-1;
        u64 C=adj[b]&~(1ULL<<s)&~(1ULL<<a);
        while(C){int c=__builtin_ctzll(C);C&=C-1;
          cf[s] |= adj[c]&~(1ULL<<s)&~(1ULL<<a)&~(1ULL<<b);
        }}}
  }
  bestA=0;bestSet=0; u64 all=(n==64)?~0ULL:((1ULL<<n)-1);
  misrec(all,0,0); return bestA;
}

// edge orbits
static int norb; static int orbsz[2100]; static int orbu[2100][64], orbv[2100][64];
static int sig(int v){ int k=n/m; if(v < k*m) return (v/m)*m + (v%m+1)%m; return v; }
static int isedge(int u,int v){ return (adj[u]>>v)&1; }
static void setedge(int u,int v,int on){ if(on){adj[u]|=1ULL<<v; adj[v]|=1ULL<<u;} else {adj[u]&=~(1ULL<<v); adj[v]&=~(1ULL<<u);} }

int main(int argc, char**argv){
  n=atoi(argv[1]); m=atoi(argv[2]); rng_s=strtoull(argv[3],0,10)*2654435761ULL+12345;
  long iters=atol(argv[4]); double T0=atof(argv[5]); double lam=atof(argv[6]);
  double tlim = argc>7? atof(argv[7]) : 1e18;
  int target = argc>8? atoi(argv[8]) : 1000000;
  int extthr = argc>9? atoi(argv[9]) : 1000000; long bestExt=0, lastExtE=-1; long period = argc>10? atol(argv[10]) : iters;
  static char seen[64][64]; memset(seen,0,sizeof seen);
  for(int u=0;u<n;u++) for(int v=u+1;v<n;v++) if(!seen[u][v]){
    int s=0; int a=u,b=v;
    do { if(!seen[a<b?a:b][a<b?b:a]){ seen[a<b?a:b][a<b?b:a]=1; orbu[norb][s]=a; orbv[norb][s]=b; s++; }
         a=sig(a); b=sig(b);} while(!(a==u&&b==v) && !(a==v&&b==u));
    orbsz[norb++]=s;
  }
  memset(adj,0,sizeof adj);
  long E=0, C=0; int bestE=-1; time_t t0=time(0);
  double T=T0;
  for(long it=0; it<iters; it++){
    if((it&0xffff)==0){ T = T0*(1.0 - (double)(it%period)/period) + 0.02; if(difftime(time(0),t0)>tlim) break; }
    int o = rnd()%norb; int s=orbsz[o];
    int on = isedge(orbu[o][0],orbv[o][0]);
    long dC=0;
    if(on){ // remove sequentially
      for(int i=0;i<s;i++){ setedge(orbu[o][i],orbv[o][i],0); dC -= paths5(orbu[o][i],orbv[o][i]); }
      double df = -s + lam*(-dC);  // change in objective E - lam*C: (-s) - lam*dC
      df = -s - lam*dC;
      if(df>=0 || rndu() < exp(df/T)){ E-=s; C+=dC; }
      else for(int i=0;i<s;i++) setedge(orbu[o][i],orbv[o][i],1);
    } else {
      for(int i=0;i<s;i++){ dC += paths5(orbu[o][i],orbv[o][i]); setedge(orbu[o][i],orbv[o][i],1); }
      double df = s - lam*dC;
      if(df>=0 || rndu() < exp(df/T)){ E+=s; C+=dC; }
      else for(int i=0;i<s;i++) setedge(orbu[o][i],orbv[o][i],0);
    }
    if(C==0 && E>=extthr && lastExtE!=E+1000000*(long)(it>>16)){
      lastExtE=E+1000000*(long)(it>>16);
      int a=extend_alpha();
      if(E+a>bestExt){ bestExt=E+a;
        printf("EXT n+1=%d edges=%ld (base %ld + %d) it=%ld:", n+1, E+a, E, a, it);
        for(int u=0;u<n;u++) for(int v=u+1;v<n;v++) if(isedge(u,v)) printf(" %d-%d",u,v);
        for(int u=0;u<n;u++) if((bestSet>>u)&1) printf(" %d-%d",u,n);
        printf("\n"); fflush(stdout); }
    }
    if(C==0 && E>bestE){
      bestE=E;
      printf("BEST %ld it=%ld:", E, it);
      for(int u=0;u<n;u++) for(int v=u+1;v<n;v++) if(isedge(u,v)) printf(" %d-%d",u,v);
      printf("\n"); fflush(stdout);
      if(E>=target) break;
    }
  }
  return 0;
}
