// Program A: finite-lattice transfer matrix for self-avoiding polygons on the
// half-Manhattan lattice (OEIS A336742), vertex-by-vertex column sweep.
//
// usage: program_a N mode h [rule]      (build: g++ -O2 -std=c++17 [-DWIDE])
//   counts polygon shapes of perimeter <= 2N whose sweep strip has height exactly h
//   mode 0: strip = rows 0..h; the polygon touches rows 0 and h (two flags in the
//           state) and has width w >= h (columns 0..w; leftmost column fixed at 0)
//   mode 1: transposed lattice; h is the original width, and only polygons with
//           original height > h are counted
//   rule 0 switches the half-Manhattan rule off (plain square lattice, OEIS A002931).
//   Sum the outputs over mode 0, h = 1..N/2 and mode 1, h = 1..(N-1)/2.
// Output: lines "2n count". -DWIDE gives 128-bit counts (needed from about 2n = 76).
//
// State: the cut (one 2-bit symbol per row: 0 empty, 1 lower end, 2 upper end of an
// arc, matched like parentheses), one kink symbol for the vertical edge entering the
// next vertex from below, and the two touch flags.
//
// Rule (original lattice, rows counted from the polygon's bottom row): on every
// vertical line x+1/2 the occupied horizontal edges, listed upward, lie on rows of
// parity 0,1,0,1,...  In mode 0: a new right edge at row y needs
// (#occupied right edges below it in this column) == y mod 2. In mode 1 (transposed)
// a new up edge out of vertex (x,y) needs (#occupied right edges at rows 0..y in this
// column, counting one made at this vertex) + x == 1 mod 2.
//
// Pruning: every new state gets a lower bound on the edges still needed (the
// remaining paths pair the open ends by a non-crossing matching, so the gaps between
// consecutive ends 1-2, 3-4, ... are crossed; 2*(distance) more to reach an untouched
// top or bottom row; two horizontal edges per column still needed for the width
// condition), and only lengths that can still finish within 2N are kept. Each state
// stores just that window of lengths; states are built in two passes (transitions
// collected and sorted by key, then counts added).
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <vector>
#include <algorithm>
typedef uint64_t u64;
#ifdef WIDE
typedef unsigned __int128 C;
#else
typedef uint64_t C;
#endif
static int N, MODE, H, RULE=1, L2, KS;
static inline int cutv(u64 k,int p){ return (k>>(2*p))&3; }
static inline u64 setcut(u64 k,int p,int v){ return (k&~(3ULL<<(2*p)))|((u64)v<<(2*p)); }
static C result[512];
static int partner(const int* seq,int n,int i){
  if(seq[i]==1){ int d=0; for(int j=i;j<n;j++){ if(seq[j]==1)d++; else if(seq[j]==2){ d--; if(d==0) return j; } } }
  else { int d=0; for(int j=i;j>=0;j--){ if(seq[j]==2)d++; else if(seq[j]==1){ d--; if(d==0) return j; } } }
  fprintf(stderr,"partner fail\n"); exit(1);
}
struct States { std::vector<u64> key; std::vector<uint64_t> off; std::vector<uint16_t> lo, len; std::vector<C> pool; };
// lower bound on edges still to add; y = row of the next vertex to process
// (kink end sits at row y), xcol = current column, endOfColumn: kink absent
static int bound(u64 k,int y,int xcol){
  int flags=(k>>(KS+2))&3, kink=(k>>KS)&3;
  int rows[64], n=0;
  for(int p=0;p<=H;p++){ if(p==y && kink) rows[n++]=y; if(cutv(k,p)) rows[n++]=p; }
  if(y>H && kink) rows[n++]=H;
  if(n==0) return 0;
  // rows[] is sorted (kink row y placed before cut row y)
  int v=0; for(int i=0;i+1<n;i+=2) v+=rows[i+1]-rows[i];
  if(!(flags&2)) v+=2*(H-rows[n-1]);
  if(!(flags&1)) v+=2*rows[0];
  int need = MODE==0 ? H : H+1;
  return v+2*std::max(0,need-(xcol+1));
}
struct Tr { u64 key; uint16_t lo, hi; uint32_t src; uint8_t dl; };
int main(int argc,char**argv){
  N=atoi(argv[1]); MODE=atoi(argv[2]); H=atoi(argv[3]); if(argc>4) RULE=atoi(argv[4]);
  L2=2*N; KS=2*(H+1);
  if(2*(H+2)+2>64){ fprintf(stderr,"H too big\n"); return 1; }
  States cur; cur.key={0}; cur.off={0}; cur.lo={0}; cur.len={1}; cur.pool={1};
  int maxcol=N-H; size_t peak=0;
  for(int x=0;x<=maxcol;x++){
    for(int y=0;y<=H;y++){
      std::vector<Tr> T; T.reserve(cur.key.size()*2);
      // pass 1: enumerate transitions
      for(size_t s=0;s<cur.key.size();s++){
        u64 k=cur.key[s]; int slo=cur.lo[s], shi=slo+cur.len[s]-1;
        int flags=(k>>(KS+2))&3, B=(k>>KS)&3, Lv=cutv(k,y);
        int seq[64],n=0; for(int p=0;p<y;p++) seq[n++]=cutv(k,p);
        int kinki=n; seq[n++]=B; for(int p=y;p<=H;p++) seq[n++]=cutv(k,p);
        int Li=kinki+1;
        int nbelow=0; for(int p=0;p<y;p++) if(cutv(k,p)) nbelow++;
        u64 base=k & ~(3ULL<<KS) & ~(3ULL<<(KS+2));
        int ny=y+1; // next vertex row (y+1 > H means end of column)
        auto add=[&](u64 nk,int dl,int nf){
          nk|=(u64)nf<<(KS+2);
          int lb = ny>H ? bound(nk, H+1, x) : bound(nk, ny, x);
          int hi=std::min(shi+dl, L2-lb), lo=slo+dl;
          if(lo>hi) return;
          T.push_back({nk,(uint16_t)lo,(uint16_t)hi,(uint32_t)s,(uint8_t)dl});
        };
        auto touch=[&](int f){ if(y==0) f|=1; if(y==H) f|=2; return f; };
        bool okR = !RULE||MODE!=0 || (nbelow&1)==(y&1);
        auto okU=[&](int rOcc){ if(!RULE||MODE!=1) return true; return ((nbelow+rOcc+x)&1)==1; };
        if(B==0 && Lv==0){
          add(setcut(base,y,0),0,flags);
          if(y<H && okR && okU(1)) add(setcut(base,y,1)|(2ULL<<KS),2,touch(flags));
        } else if(B==0 || Lv==0){
          int sv=B?B:Lv;
          if(okR) add(setcut(base,y,sv),1,touch(flags));
          if(y<H && okU(0)) add(setcut(base,y,0)|((u64)sv<<KS),1,touch(flags));
        } else {
          int f=touch(flags);
          if(B==1 && Lv==2){
            bool other=false; for(int i=0;i<n;i++) if(i!=kinki&&i!=Li&&seq[i]) other=true;
            if(other || f!=3) continue;
            bool okw = MODE==0 ? (x>=H) : (x>H);
            if(!okw) continue;
            const C* P=&cur.pool[cur.off[s]];
            for(int l=slo;l<=shi;l++) result[l]+=P[l-slo];
            continue;
          }
          int s2[64]; memcpy(s2,seq,sizeof(int)*n);
          if(B==1 && Lv==1){ int pL=partner(seq,n,Li); s2[pL]=1; }
          else if(B==2 && Lv==2){ int pB=partner(seq,n,kinki); s2[pB]=2; }
          u64 nk=0; for(int p=0;p<y;p++) nk|=(u64)s2[p]<<(2*p);
          for(int p=y+1;p<=H;p++) nk|=(u64)s2[kinki+1+(p-y)]<<(2*p);
          add(nk,0,f);
        }
      }
      // end of column: drop the empty state
      if(y==H){ size_t w=0; for(auto&t:T) if(t.key&((1ULL<<KS)-1)) T[w++]=t; T.resize(w); }
      // pass 2: group by key
      std::vector<uint32_t> ord(T.size()); for(uint32_t i=0;i<ord.size();i++) ord[i]=i;
      std::sort(ord.begin(),ord.end(),[&](uint32_t a,uint32_t b){ return T[a].key<T[b].key; });
      States nx; size_t poolsz=0;
      std::vector<uint32_t> tgt(T.size());
      for(size_t i=0;i<ord.size();){
        size_t j=i; int lo=T[ord[i]].lo, hi=T[ord[i]].hi;
        while(j<ord.size() && T[ord[j]].key==T[ord[i]].key){ lo=std::min<int>(lo,T[ord[j]].lo); hi=std::max<int>(hi,T[ord[j]].hi); tgt[ord[j]]=nx.key.size(); j++; }
        nx.key.push_back(T[ord[i]].key); nx.lo.push_back(lo); nx.len.push_back(hi-lo+1); nx.off.push_back(poolsz); poolsz+=hi-lo+1;
        i=j;
      }
      std::vector<uint32_t>().swap(ord);
      nx.pool.assign(poolsz,0);
      for(size_t i=0;i<T.size();i++){
        const Tr& t=T[i]; uint32_t d=tgt[i];
        const C* P=&cur.pool[cur.off[t.src]]; int slo=cur.lo[t.src];
        C* Q=&nx.pool[nx.off[d]]; int dlo=nx.lo[d];
        for(int l=t.lo;l<=t.hi;l++) Q[l-dlo]+=P[l-t.dl-slo];
      }
      peak=std::max(peak,nx.key.size());
      cur=std::move(nx);
    }
    if(cur.key.empty()) break;
  }
  fprintf(stderr,"mode %d H %d peak states %zu\n",MODE,H,peak);
  for(int l=4;l<=L2;l+=2){ C v=result[l]; char b[64]; int n=0; do{ b[n++]='0'+(int)(v%10); v/=10; }while(v); printf("%d ",l); while(n) putchar(b[--n]); putchar('\n'); }
}
