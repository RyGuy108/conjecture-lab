// Program B: a second, separately written finite-lattice transfer matrix for
// self-avoiding polygons on the half-Manhattan lattice (OEIS A336742).
//
// Differences from program A: the lattice rule is applied in its absolute, directed
// form (row y is one-way, eastward iff y is even; columns are two-way), each open
// end stores its arc label and whether the polygon's traversal crosses it outward or
// inward (no parenthesis matching, no parity counting), the exact strip height is
// obtained by inclusion-exclusion over strip heights instead of top/bottom flags,
// the split into wide and tall polygons is different, pruning is weaker, and counts
// are 128-bit.
//
// usage: program_b N mode s M [rule]        (build: g++ -O2 -std=c++17)
//   M = N/2 (rounded down). Shapes of exact strip size s come from
//   c(s) = G(s) - 2 G(s-1) + G(s-2) per perimeter; a(n) = sum of c over mode 0,
//   s = 1..M (height <= M) and mode 1, s = 1..N-M-1 (height > M, width <= N-M-1).
//   mode 0: strip of rows 0..s, polygons of any width, all vertical placements:
//           prints G0(s) = sum over shapes of height k <= s of (s-k+1)
//   mode 1: transposed lattice (columns one-way, northward iff x even), strip
//           of s+1 columns, counts only polygons whose height (sweep length) > M:
//           prints G1(s)
//   rule 0: plain square lattice (every edge two-way; orientation ignored)
// Output: lines "2n G(s)" for 2n <= 2N.
// Storage: each state keeps only the window of lengths that can still finish within
// 2N (bound: gaps between consecutive open ends 1-2, 3-4, ..., plus in mode 1 two
// edges per column still needed to pass column M), built in two passes per vertex.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <vector>
#include <unordered_map>
#include <algorithm>
typedef unsigned __int128 u128;
typedef uint64_t u64;
struct H128 { size_t operator()(const u128& k) const { u64 a=(u64)k, b=(u64)(k>>64); return a*0x9E3779B97F4A7C15ULL ^ (b+0x632BE59BD9B4E019ULL)*0xC2B2AE3D27D4EB4FULL; } };
static int N, MODE, S, M, RULE=1, LEN;
static const int BITS=5;                  // per slot: 4-bit label (0 = empty), 1 type bit
struct Slot { int lab, out; };
static int NS;                             // slots: 0..S cut, S+1 kink
static void decode(u128 k, Slot* s){ for(int i=0;i<NS;i++){ int v=(int)((k>>(BITS*i))&31); s[i].lab=v>>1; s[i].out=v&1; } }
static u128 encode(Slot* s){
  // canonical relabel: labels in order of first appearance over slots 0..NS-1
  int map[32]; memset(map,0,sizeof map); int nl=0; u128 k=0;
  for(int i=0;i<NS;i++) if(s[i].lab){ if(!map[s[i].lab]) map[s[i].lab]=++nl; int v=(map[s[i].lab]<<1)|s[i].out; k|=(u128)v<<(BITS*i); }
  if(nl>15){ fprintf(stderr,"too many labels\n"); exit(1); }
  return k;
}
struct Tr { u128 key; uint16_t lo, hi; uint32_t src; uint8_t dl; };
struct St { std::vector<u128> key; std::vector<uint64_t> off; std::vector<uint16_t> lo, len; std::vector<u128> c; };
// completion bound: ends at rows r1<=r2<=...; the remaining paths pair them by a
// non-crossing matching, so gaps (r1,r2),(r3,r4),... are each crossed; in mode 1 the
// sweep must still reach column M+1 (two horizontal edges per further column).
static int lbound(const Slot* s,int ynext,int x){
  int r[40],n=0; const int K=S+1;
  for(int i=0;i<=S;i++){ if(i==ynext && s[K].lab) r[n++]=i; if(s[i].lab) r[n++]=i; }
  if(ynext>S && s[K].lab) r[n++]=S;
  int b=0; for(int i=0;i+1<n;i+=2) b+=r[i+1]-r[i];
  if(MODE==1) b+=2*std::max(0,(M+1)-(x+1));
  return b;
}
static u128 tot[512];
static void pr(u128 v){ char b[64]; int n=0; if(!v){ putchar('0'); return; } while(v){ b[n++]='0'+(int)(v%10); v/=10; } while(n) putchar(b[--n]); }
int main(int argc,char**argv){
  N=atoi(argv[1]); MODE=atoi(argv[2]); S=atoi(argv[3]); M=atoi(argv[4]); if(argc>5) RULE=atoi(argv[5]);
  LEN=2*N; NS=S+2; if(NS*BITS>128){ fprintf(stderr,"strip too big\n"); return 1; }
  const int K=S+1;   // kink slot
  St A; A.key={0}; A.off={0}; A.lo={0}; A.len={1}; A.c={1};
  for(int x=0;x<=N-1;x++){
    for(int y=0;y<=S;y++){
      std::vector<Tr> T; T.reserve(A.key.size()*2);
      for(size_t si=0;si<A.key.size();si++){
        Slot s[40]; decode(A.key[si],s); int slo=A.lo[si], shi=slo+A.len[si]-1;
        Slot L=s[y], D=s[K];
        int fR=-1, fU=-1;
        if(RULE){ if(MODE==0) fR=(y%2==0); else fU=(x%2==0); }
        auto emit=[&](Slot* t,int dl){
          int lb=lbound(t,y+1,x); int hi=std::min(shi+dl,LEN-lb), lo=slo+dl; if(lo>hi) return;
          T.push_back({encode(t),(uint16_t)lo,(uint16_t)hi,(uint32_t)si,(uint8_t)dl}); };
        if(!L.lab && !D.lab){
          Slot t[40]; memcpy(t,s,sizeof(Slot)*NS); t[y]={0,0}; t[K]={0,0}; emit(t,0);
          if(y<S){
            int lab=31;
            for(int tr=0;tr<2;tr++){
              if(!RULE && tr==1) break;
              int tu = RULE ? 1-tr : 0;
              if(fR>=0 && tr!=fR) continue;
              if(fU>=0 && tu!=fU) continue;
              t[y]={lab,RULE?tr:0}; t[K]={lab,tu}; emit(t,2);
            }
          }
        } else if(!L.lab || !D.lab){
          Slot E = L.lab? L : D;
          Slot t[40]; memcpy(t,s,sizeof(Slot)*NS);
          if(fR<0 || E.out==fR){ t[y]=E; t[K]={0,0}; emit(t,1); }
          if(y<S && (fU<0 || E.out==fU)){ t[y]={0,0}; t[K]=E; emit(t,1); }
        } else {
          if(RULE && L.out==D.out) continue;
          if(L.lab==D.lab){
            bool other=false; for(int i=0;i<NS;i++) if(i!=y && i!=K && s[i].lab) other=true;
            if(other) continue;
            if(MODE==0 || x>=M+1){ const u128* P=&A.c[A.off[si]]; for(int l=slo;l<=shi;l++) tot[l]+=P[l-slo]; }
            continue;
          }
          Slot t[40]; memcpy(t,s,sizeof(Slot)*NS);
          int a=L.lab, b=D.lab;
          for(int i=0;i<NS;i++) if(t[i].lab==a) t[i].lab=b;
          t[y]={0,0}; t[K]={0,0};
          emit(t,0);
        }
      }
      if(y==S){ size_t w=0; for(auto&t:T) if(t.key!=0) T[w++]=t; T.resize(w); }
      std::vector<uint32_t> ord(T.size()); for(uint32_t i=0;i<ord.size();i++) ord[i]=i;
      std::sort(ord.begin(),ord.end(),[&](uint32_t a,uint32_t b){ return T[a].key<T[b].key; });
      St Z; uint64_t ps=0; std::vector<uint32_t> tg(T.size());
      for(size_t i=0;i<ord.size();){
        size_t j=i; int lo=T[ord[i]].lo, hi=T[ord[i]].hi;
        while(j<ord.size() && T[ord[j]].key==T[ord[i]].key){ lo=std::min<int>(lo,T[ord[j]].lo); hi=std::max<int>(hi,T[ord[j]].hi); tg[ord[j]]=Z.key.size(); j++; }
        Z.key.push_back(T[ord[i]].key); Z.lo.push_back(lo); Z.len.push_back(hi-lo+1); Z.off.push_back(ps); ps+=hi-lo+1; i=j;
      }
      std::vector<uint32_t>().swap(ord);
      Z.c.assign(ps,0);
      for(size_t i=0;i<T.size();i++){ const Tr& t=T[i]; const u128* P=&A.c[A.off[t.src]]; u128* Q=&Z.c[Z.off[tg[i]]];
        for(int l=t.lo;l<=t.hi;l++) Q[l-Z.lo[tg[i]]]+=P[l-t.dl-A.lo[t.src]]; }
      A=std::move(Z);
    }
    if(A.key.empty()) break;
  }
  for(int l=4;l<=LEN;l+=2){ printf("%d ",l); pr(tot[l]); putchar('\n'); }
}
