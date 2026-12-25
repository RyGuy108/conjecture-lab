// Row-to-row transfer matrix for polygons on the half-Manhattan lattice (OEIS A336742).
// Cuts vertical edges; sweeps rows top to bottom; no bounding box; states up to horizontal
// translation (and mirror image at row ends); see notes.md for definitions and proofs.
// Row-end states are split into K parts by the pattern at their right end; parts are scanned one after the
// other and exchanged through files, one file per (row, part), which are also the checkpoints. After each row the
// records of equal states are merged ("compact" files). Inside a part the source states are sorted by their right
// end and scanned in chunks; a chunk whose in-row tables get too large is abandoned and split.
// Usage: rowtm N modulus(0 = 2^64) rule(1 half-Manhattan, 0 square lattice) prune(1/0) K workdir [maxGB per worker [chunk target in millions of states [workers]]]
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <vector>
#include <string>
#include <chrono>
#include <algorithm>
#include <sys/mman.h>
#include <sys/wait.h>
#include <sys/prctl.h>
#include <signal.h>
#include <functional>
#include <unistd.h>
#include <sys/stat.h>
typedef uint64_t u64; typedef uint32_t u32; typedef uint8_t u8;
#define DIE(...) do{fprintf(stderr,__VA_ARGS__);fprintf(stderr,"\n");fflush(stderr);exit(3);}while(0)
static const int MB=42, PB=22; static const u64 MM=(1ull<<MB)-1;
static int N2; static u64 MOD=0; static bool RULE=true, PRUNE=true;
static inline u64 addm(u64 a,u64 b){ if(!MOD) return a+b; u64 c=a+b; return c>=MOD?c-MOD:c; }
static inline u64 mk(u64 mask,u64 par){ return mask|(par<<MB); }
static inline u64 hsh(u64 k){ k^=k>>32; k*=0xd6e8feb86659fd93ull; k^=k>>32; k*=0xd6e8feb86659fd93ull; k^=k>>32; return k; }

struct Arena{ // blocks of coefficients, with free lists by length
  static const int CB=20; std::vector<u64*> ch; size_t cur=0; u32 used=0; std::vector<u32> fr[64];
  u64* at(u32 o){ return ch[o>>CB]+(o&((1u<<CB)-1)); }
  u32 get(int len){ if(!fr[len].empty()){u32 o=fr[len].back();fr[len].pop_back();return o;}
    if(ch.empty()||used+len>(1u<<CB)){ if(!ch.empty()) cur++; used=0; if(cur>=ch.size()){ if(ch.size()>=4095) DIE("arena full"); u64*p=(u64*)malloc(8ull<<CB); if(!p) DIE("oom"); ch.push_back(p);} }
    u32 o=(u32)((cur<<CB)|used); used+=len; return o; }
  void clear(){ cur=0; used=0; for(auto&f:fr) f.clear(); if(ch.empty()) used=0; }
  size_t bytes()const{ return ch.size()*(8ull<<CB); }
};
struct Ent{ u64 key; u32 off; u8 len, top; uint16_t pad; }; // coeff i <-> exponent top-2i
struct Table{ // each table has its own salt: records written in slot order of one table must not be inserted into a
              // smaller table with the same hash function (linear probing would build very long clusters)
  Ent*s=nullptr; size_t cap=0,n=0; Arena A; u64 salt=0;
  u64 hs(u64 k)const{ return hsh(k^salt); }
  void reserve(size_t k){ size_t c=cap; while(k*10>=c*7) c*=2; if(c>cap){ if(n) DIE("reserve"); free(s); alloc(c); } }
  void alloc(size_t c){ s=(Ent*)calloc(c,sizeof(Ent)); if(!s) DIE("oom table"); cap=c; }
  void clear(){ if(!s) alloc(1<<12); else if(cap>(1u<<16)&&n*16<cap){ free(s); alloc(1<<12);} else memset(s,0,cap*sizeof(Ent)); n=0; A.clear(); }
  void release(){ free(s); s=nullptr; cap=n=0; for(auto p:A.ch) free(p); A.ch.clear(); A.clear(); }
  void grow(){ Ent*o=s; size_t oc=cap; alloc(cap*2); for(size_t i=0;i<oc;i++) if(o[i].len){ size_t h=hs(o[i].key)&(cap-1); while(s[h].len) h=(h+1)&(cap-1); s[h]=o[i]; } free(o); }
  // add source coefficients (exponents stop-2i, i<slen) shifted by +a; keep exponents <= lim
  void add(u64 key,int lim,const u64*c,int slen,int stop,int a){ add(key,hs(key),lim,c,slen,stop,a); }
  void add(u64 key,u64 hk,int lim,const u64*c,int slen,int stop,int a){
    int hi=stop+a, i0=0; if(hi>lim){ i0=(hi-lim+1)/2; } // drop exponents above lim
    if(i0>=slen) return;
    int top=lim-((lim-hi)&1);            // parity of exponents is a function of the state
    int lo=stop+a-2*(slen-1); int need=(top-lo)/2+1; int sh=(top-hi)/2; // dest index = i+sh
    if(n*10>=cap*7) grow();
    size_t h=hk&(cap-1); while(s[h].len&&s[h].key!=key) h=(h+1)&(cap-1);
    Ent&e=s[h];
    if(!e.len){ n++; e.key=key; e.top=top; e.len=need; e.off=A.get(need); memset(A.at(e.off),0,8*need); }
    else { if(e.top!=top) DIE("parity/top mismatch");
      if(e.len<need){ u32 o=A.get(need); u64*p=A.at(o),*q=A.at(e.off); memcpy(p,q,8*e.len); memset(p+e.len,0,8*(need-e.len)); A.fr[e.len].push_back(e.off); e.off=o; e.len=need; } }
    u64*p=A.at(e.off); for(int i=i0;i<slen;i++) p[i+sh]=addm(p[i+sh],c[i]);
  }
  size_t bytes()const{ return cap*sizeof(Ent)+A.bytes(); }
};

// Delayed insertion, so that the memory of the slot and of its coefficients can be fetched ahead of use.
struct Pend{ Table*T; u64 key,h; const u64*c; int lim,len,top,a; };
static const int RQ=32; static Pend rq[RQ]; static unsigned rh=0,rt=0;
static inline void pop1(){ Pend&p=rq[rh++%RQ]; p.T->add(p.key,p.h,p.lim,p.c,p.len,p.top,p.a); }
static inline void qadd(Table&T,u64 key,int lim,const u64*c,int len,int top,int a){
  if(rt-rh==RQ) pop1();
  if(rt-rh>=RQ/2){ Pend&p=rq[(rh+RQ/2-4)%RQ]; Ent&e=p.T->s[p.h&(p.T->cap-1)]; if(e.len&&e.key==p.key) __builtin_prefetch(p.T->A.at(e.off),1); }
  Pend&p=rq[rt++%RQ]; p={&T,key,T.hs(key),c,lim,len,top,a}; __builtin_prefetch(&T.s[p.h&(T.cap-1)],1); }
static inline void qflush(){ while(rh!=rt) pop1(); }

// ---- pruning bound (notes.md, Lemmas 1-4) ----
// j>=0: state inside a row, cursor at vertex j, layout lower bits 0..j-1, kink bit j, upper bits j+1..
// j=-1: state at the end of a row. odd: parity of the current row (in-row) / of the NEXT row (row end).
static inline int bound(u64 mask,u64 par,int j,bool odd){
  if(!PRUNE) return 0;
  int mx[PB+3]; mx[0]=0; // mx[d]: largest exterior gap so far of the enclosed region at (even) depth d
  int H=0,c=0,P=0,cf=0,Pf=0,sp=0,i=0, prev=__builtin_ctzll(mask); int L= j>=0? __builtin_popcountll(mask&((1ull<<j)-1)) : 0; int jj= j>=0?j:63; if(prev>jj) prev--;
  for(u64 m=mask;m;m&=m-1,i++,par>>=1){ // loop body without branches
    int bb=__builtin_ctzll(m), x=bb-(bb>jj), g=x-prev, even=~sp&1, cl=par&1, eg=(i&1)?0:g; prev=x;
    H+=g+eg; mx[sp]= eg>mx[sp]?eg:mx[sp];
    int fin=cl&(i<L); H-=2*(mx[sp]&-(cl&even));      // closing an arc at even depth ends an enclosed exterior pocket
    Pf+=fin&even; cf+=fin&(even^1); c+=(cl^1)&even; P+=(cl^1)&(even^1);
    sp+=1-2*cl; mx[sp]&=-cl; }
  int V=0;
  if(j<0){ if(RULE){ if(odd) V= c>=2? 2*c+2:0; else V=2*P+2; } return H+V; }
  bool pend = (mask>>j)==0;
  if(pend){ // nothing left to the right: a new component must be started at column >= j
    H+=2*(j-prev)+4; if(RULE) V=2*(c+1)+2; return H+V; }
  if(RULE){
    if(odd){ if(c>=2||L>0){ int k=2*(c+Pf); V=(k>L?k-L:0)+2*Pf+2; } }
    else { int c1=cf+(cf<c?1:0), k=2*(c1+P); V=(k>L?k-L:0)+(c1>=2?2*c1+2:0); } }
  return H+V;
}
static inline u64 canon(u64 mask,u64 par){ // min of the state and its mirror image; mask bit 0 is set
  int n=__builtin_popcountll(mask), hi=63-__builtin_clzll(mask); u64 r=0,q=0; int i=0;
  for(u64 m=mask;m;m&=m-1,i++){ r|=1ull<<(hi-__builtin_ctzll(m)); if(!((par>>i)&1)) q|=1ull<<(n-1-i); }
  u64 a=mk(mask,par),b=mk(r,q); return a<b?a:b;
}
static u64 res[64]; 
static inline void put(Table&T,u64 mask,u64 par,int j,bool odd,const u64*c,int len,int top,int a){
  if(mask>MM) { if(PRUNE) DIE("mask overflow"); else return; }
  int lim=N2-bound(mask,par,j,odd); if(lim<top-2*(len-1)+a) return; qadd(T,mk(mask,par),lim,c,len,top,a);
}
static size_t transitions=0;
static void step(const Ent&e,const u64*c,int j,bool odd,Table&B,Table&E,std::vector<u64>&closed){
  u64 mask=e.key&MM, par=e.key>>MB; int len=e.len, top=e.top;
  u64 lowm=mask&((1ull<<j)-1), up=mask&~((4ull<<j)-1); // uppers strictly right of j
  int h=(mask>>j)&1,u=(mask>>(j+1))&1, i=__builtin_popcountll(lowm);
  bool Dl=i&1, Ur=Dl^h^u; // exterior/interior of cell above-right
  bool rok = !RULE || (Ur==odd);   // even row: horizontal edge needs exterior above; odd row: interior above
  bool pend=!h&&!u&&!up;
  auto out=[&](u64 m2,u64 p2,int a){
    transitions++;
    if(!(m2>>(j+1))){ // row complete
      if(m2){ int s=__builtin_ctzll(m2); u64 M=m2>>s; bool nodd=!odd; int lim=N2-bound(M,p2,-1,nodd);
        if(lim>=top-2*(len-1)+a) qadd(E,canon(M,p2),lim,c,len,top,a);
        if(odd&&RULE) return; // no new component in an odd row
        put(B,m2,p2,j+1,odd,c,len,top,a); }
      return; }
    put(B,m2,p2,j+1,odd,c,len,top,a); };
  if(!h&&!u){
    if(pend) put(B,mask,par,j+1,odd,c,len,top,0); else out(lowm|up,par,0);
    if(rok){ if(__builtin_popcountll(mask)+2>PB) { if(PRUNE) DIE("too many points"); return; }
      u64 p2=(par&((1ull<<i)-1))|(1ull<<(i+1))|((par>>i)<<(i+2)); // "()" inserted at index i
      out(lowm|up|(3ull<<j),p2,2); }
  } else if(h&&u){
    int a=(par>>i)&1,b=(par>>(i+1))&1; u64 p=par;
    if(a==0&&b==1){ if(lowm||up) return; // closes the polygon: legal only if nothing else is left
      for(int k=0;k<len;k++){ int m=top-2*k; if(m<=N2){ closed[m/2]=addm(closed[m/2],c[k]); if(m&1) DIE("odd"); } } return; }
    if(a==0&&b==0){ int d=1,k=i+2; while(d){ d+=((p>>k)&1)?-1:1; k++; } p&=~(1ull<<(k-1)); }
    else if(a==1&&b==1){ int d=1,k=i-1; while(d){ d+=((p>>k)&1)?1:-1; k--; } p|=1ull<<(k+1); }
    u64 p2=(p&((1ull<<i)-1))|((p>>(i+2))<<i);
    out(lowm|up,p2,0);
  } else {
    out(lowm|up|(1ull<<j),par,1);
    if(rok) out(lowm|up|(2ull<<j),par,1);
  }
}
static double now(){ static auto t0=std::chrono::steady_clock::now(); return std::chrono::duration<double>(std::chrono::steady_clock::now()-t0).count(); }

static int K=1; static std::string dir;
#ifndef TP
#define TP 3
#endif
static inline int part(u64 key){ // depends only on the positions of the last TP points relative to the right end
  if(K==1) return 0;
  u64 m=key&MM; int hi=63-__builtin_clzll(m); u64 t=1; for(int q=1;q<TP;q++){ m&=~(1ull<<(63-__builtin_clzll(m))); if(!m) break; t=(t<<6)|(u64)(hi-(63-__builtin_clzll(m))); }
  return (int)(hsh(t*0x9E3779B97F4A7C15ull+1)%(u64)K); }
static std::string fn(int row,int p){ char b[64]; snprintf(b,64,"/r%02d_p%03d.bin",row,p); return dir+b; }
struct Hdr{ u64 magic,n2,mod,flags,k,row,p; u64 closed[64]; };
struct Sec{ u64 pos,bytes,cnt,sum; };
static void wr(FILE*f,const void*p,size_t n){ if(n&&fwrite(p,1,n,f)!=n) DIE("write failed"); }
static u64 csum(const u8*p,size_t n){ u64 h=n+0x1234567; size_t i=0; for(;i+8<=n;i+=8){ u64 x; memcpy(&x,p+i,8); h=(h^x)*0x9E3779B97F4A7C15ull; h^=h>>29; } for(;i<n;i++) h=(h^p[i])*0x100000001b3ull; return h; }
static Hdr mkhdr(int row,int p){ Hdr h; memset(&h,0,sizeof h); h.magic=0x484d524f57544d31ull; h.n2=N2; h.mod=MOD; h.flags=RULE*2+PRUNE; h.k=K; h.row=row; h.p=p; return h; }
static bool readhdr(int row,int p,Hdr&h,std::vector<Sec>&sec,FILE**keep=nullptr){
  FILE*f=fopen(fn(row,p).c_str(),"rb"); if(!f) return false; Hdr w=mkhdr(row,p); sec.resize(K);
  if(fread(&h,sizeof h,1,f)!=1||memcmp(&h,&w,7*8)||fread(sec.data(),sizeof(Sec),K,f)!=(size_t)K) DIE("bad checkpoint file %s",fn(row,p).c_str());
  if(keep) *keep=f; else fclose(f); return true; }
static size_t writepart(int row,int p,Table&E,const std::vector<u64>&closed){
  std::vector<std::vector<u8>> buf(K); std::vector<Sec> sec(K); for(auto&x:sec) memset(&x,0,sizeof x);
  for(size_t i=0;i<E.cap;i++) if(E.s[i].len){ Ent&e=E.s[i]; int g=part(e.key); auto&b=buf[g]; size_t o=b.size(); b.resize(o+10+8*e.len);
    memcpy(&b[o],&e.key,8); b[o+8]=e.len; b[o+9]=e.top; memcpy(&b[o+10],E.A.at(e.off),8*e.len); sec[g].cnt++; }
  u64 pos=sizeof(Hdr)+K*sizeof(Sec); for(int g=0;g<K;g++){ sec[g].pos=pos; sec[g].bytes=buf[g].size(); sec[g].sum=csum(buf[g].data(),buf[g].size()); pos+=buf[g].size(); }
  Hdr h=mkhdr(row,p); for(int i=0;i<64;i++) h.closed[i]=closed[i];
  std::string t=fn(row,p)+".tmp"; FILE*f=fopen(t.c_str(),"wb"); if(!f) DIE("open %s",t.c_str());
  wr(f,&h,sizeof h); wr(f,sec.data(),K*sizeof(Sec)); for(auto&b:buf) wr(f,b.data(),b.size());
  if(fflush(f)||fclose(f)) DIE("write %s",t.c_str()); if(rename(t.c_str(),fn(row,p).c_str())) DIE("rename"); return pos; }
static std::string cn(int row,int g){ char b[64]; snprintf(b,64,"/c%02d_g%03d.bin",row,g); return dir+b; }
static void addrecs(const std::vector<u8>&b,u64 cnt,Table&S){ size_t o=0; u64 n=0,c[64]; while(o<b.size()){ u64 key; memcpy(&key,&b[o],8); int len=b[o+8],top=b[o+9]; if(!len||len>40) DIE("bad record"); memcpy(c,&b[o+10],8*len); o+=10+8*len; n++; S.add(key,top,c,len,top,0); }
  if(n!=cnt||o!=b.size()) DIE("record count"); }
static void loadpart(int row,int g,Table&S){
  S.clear(); std::vector<u8> b;
  for(int p=0;p<K;p++){ Hdr h; std::vector<Sec> sec; FILE*f; if(!readhdr(row,p,h,sec,&f)) DIE("missing %s",fn(row,p).c_str());
    b.resize(sec[g].bytes); if(fseek(f,sec[g].pos,SEEK_SET)) DIE("seek"); if(!b.empty()&&fread(b.data(),1,b.size(),f)!=b.size()) DIE("short read"); fclose(f);
    if(csum(b.data(),b.size())!=sec[g].sum) DIE("checksum %s",fn(row,p).c_str()); addrecs(b,sec[g].cnt,S); } }
static void loadcompact(int row,int g,Table&S){ S.clear(); FILE*f=fopen(cn(row,g).c_str(),"rb"); if(!f) DIE("missing %s",cn(row,g).c_str());
  Hdr h,w=mkhdr(row,g); Sec x; if(fread(&h,sizeof h,1,f)!=1||memcmp(&h,&w,56)||fread(&x,sizeof x,1,f)!=1) DIE("bad compact header");
  std::vector<u8> b(x.bytes); if(!b.empty()&&fread(b.data(),1,b.size(),f)!=b.size()) DIE("short compact"); fclose(f); if(csum(b.data(),b.size())!=x.sum) DIE("compact checksum"); S.reserve(x.cnt); addrecs(b,x.cnt,S); }
static size_t compact(int row,int g,Table&S){ loadpart(row,g,S); std::vector<u8> b; 
  for(size_t i=0;i<S.cap;i++) if(S.s[i].len){ Ent&e=S.s[i]; size_t o=b.size(); if(b.capacity()<o+500) b.reserve(o+o/2+1000); b.resize(o+10+8*e.len); memcpy(&b[o],&e.key,8); b[o+8]=e.len; b[o+9]=e.top; memcpy(&b[o+10],S.A.at(e.off),8*e.len); }
  Hdr h=mkhdr(row,g); Sec x{0,b.size(),S.n,csum(b.data(),b.size())}; std::string t=cn(row,g)+".tmp"; FILE*f=fopen(t.c_str(),"wb"); if(!f) DIE("open"); wr(f,&h,sizeof h); wr(f,&x,sizeof x); wr(f,b.data(),b.size()); if(fflush(f)||fclose(f)) DIE("write"); if(rename(t.c_str(),cn(row,g).c_str())) DIE("rename"); return S.n; }
static bool exists(const std::string&s){ return access(s.c_str(),F_OK)==0; }
struct Shm{ size_t next,peakB,mxs,srcs,ends,disk,chunks,aborts,dist,trans; int jm; }; static Shm*sh; static int NW=1;
static void smax(size_t*p,size_t v){ size_t o=__atomic_load_n(p,__ATOMIC_RELAXED); while(o<v&&!__atomic_compare_exchange_n(p,&o,v,false,__ATOMIC_RELAXED,__ATOMIC_RELAXED)); }
static void sadd(size_t*p,size_t v){ __atomic_fetch_add(p,v,__ATOMIC_RELAXED); }
static void workers(const std::function<void(int)>&job){ // run job(p) for p=0..K-1 in NW child processes; results go to files
  sh->next=0; fflush(stdout); fflush(stderr); std::vector<pid_t> pid;
  for(int w=0;w<NW;w++){ pid_t q=fork(); if(q<0) DIE("fork"); if(!q){ setsid(); prctl(PR_SET_PDEATHSIG,SIGKILL); for(;;){ size_t p=__atomic_fetch_add(&sh->next,1,__ATOMIC_RELAXED); if(p>=(size_t)K) break; job((int)p); } _exit(0); } pid.push_back(q); }
  bool bad=false; for(pid_t q:pid){ int st; if(waitpid(q,&st,0)!=q||!WIFEXITED(st)||WEXITSTATUS(st)) bad=true; } if(bad) DIE("a worker failed"); }
int main(int ac,char**av){
  if(ac<7) DIE("usage");
  N2=2*atoi(av[1]); MOD=strtoull(av[2],0,10); RULE=atoi(av[3]); PRUNE=atoi(av[4]); K=atoi(av[5]); dir=av[6]; double maxGB=ac>7?atof(av[7]):4; size_t target=(size_t)(1e6*(ac>8?atof(av[8]):12)); NW=ac>9?atoi(av[9]):1; sh=(Shm*)mmap(0,sizeof(Shm),PROT_READ|PROT_WRITE,MAP_SHARED|MAP_ANONYMOUS,-1,0); if(sh==MAP_FAILED) DIE("mmap");
  if(MOD>>63||N2>78||K<1||K>999) DIE("bad parameter");
  mkdir(dir.c_str(),0755); now(); Table T[2],S,E,Et; T[0].salt=0x243f6a8885a308d3ull; T[1].salt=0x13198a2e03707344ull; S.salt=0xa4093822299f31d0ull; E.salt=0x082efa98ec4e6c89ull; Et.salt=0x452821e638d01377ull; u64 one=1; size_t peakB=0,peakN=0;
  std::vector<std::vector<u64>> byh;
  { std::string t=dir+"/done.txt"; FILE*f=fopen(t.c_str(),"r"); // completed rows: row, closed counts
    if(f){ unsigned long long a,b,r; int ru,pru; if(fscanf(f,"N2 %llu mod %llu K %llu rule %d prune %d",&a,&b,&r,&ru,&pru)!=5||a!=(u64)N2||b!=MOD||r!=(u64)K||ru!=(int)RULE||pru!=(int)PRUNE) DIE("workdir is for other parameters");
      while(fscanf(f," row %llu",&r)==1){ if(r!=byh.size()) DIE("done.txt"); std::vector<u64> v(64); for(auto&x:v){ if(fscanf(f,"%llu",&a)!=1) DIE("done.txt"); x=a; } byh.push_back(v);} fclose(f); }
    else { f=fopen(t.c_str(),"w"); fprintf(f,"N2 %d mod %llu K %d rule %d prune %d\n",N2,(unsigned long long)MOD,K,(int)RULE,(int)PRUNE); fclose(f); } }
  for(int row=byh.size();;row++){
    bool odd=row&1; std::vector<u64> tot(64,0); memset(sh,0,sizeof(Shm));
    if(row>0){ // merge records of the previous row (restartable: a part file is needed until all compact files exist)
      bool all=true; for(int g=0;g<K;g++) all&=exists(cn(row-1,g))||exists(fn(row,g));
      if(!all){ workers([&](int g){ if(!exists(cn(row-1,g))) sadd(&sh->dist,compact(row-1,g,S)); }); fprintf(stderr,"  row %d: %zu distinct end states, t=%.0f\n",row-1,sh->dist,now()); }
      for(int p=0;p<K;p++) unlink(fn(row-1,p).c_str()); }
    workers([&](int p){ size_t tr0=transitions,mxs=0,ends=0,chunks=0,aborts=0;
      Hdr hh; std::vector<Sec> sec; std::vector<u64> closed(64,0);
      if(!readhdr(row,p,hh,sec)){
        E.clear(); S.clear();
        // sort sources by the pattern read from the right end
        std::vector<std::pair<u64,u32>> ord;
        if(row>0){ loadcompact(row-1,p,S); sadd(&sh->srcs,S.n); ord.reserve(S.n); for(size_t q=0;q<S.cap;q++) if(S.s[q].len){ u64 m=S.s[q].key&MM; ord.push_back({m<<__builtin_clzll(m),(u32)q}); } std::sort(ord.begin(),ord.end()); }
        size_t lo=0,cnt=ord.size(); if(cnt>target) cnt=target; bool first=true; size_t sb=S.bytes()+ord.size()*16;
        while((row==0&&p==0&&first)||lo<ord.size()){
          first=false; size_t hi1=std::min(ord.size(),lo+cnt); std::vector<u64> cl(64,0); Et.clear(); T[0].clear(); T[1].clear(); size_t mc=0; bool abort=false,mem=false;
          if(row==0) { put(T[1],3,2,1,odd,&one,1,0,2); qflush(); }
          for(size_t z=lo;z<hi1&&!abort;z++){ Ent&e=S.s[ord[z].second]; const u64*c=S.A.at(e.off); u64 m=e.key&MM,pr=e.key>>MB; int mlo=e.top-2*(e.len-1);
            put(T[0],m<<1,pr,0,odd,c,e.len,e.top,0);
            if(RULE&&odd) continue;                       // a new component can start left of the state only in an even row
            if(__builtin_popcountll(m)+2>PB){ if(PRUNE&&bound(m<<1,pr,0,odd)+6+mlo<=N2) DIE("too many points (seed)"); continue; }
            int hi=63-__builtin_clzll(m);
            for(int d=1;;d++){ if(hi+1+d>=MB){ if(PRUNE) DIE("width (seed)"); break; }
              u64 m2=3|(m<<(1+d)),p2=2|(pr<<2); if(bound(m2,p2,1,odd)+2+mlo>N2) break; put(T[1],m2,p2,1,odd,c,e.len,e.top,2); }
            if(T[1].n>2*target&&hi1-lo>1) abort=true; }
          qflush();
          for(int j=0;!abort;j++){ Table&A=T[j&1],&B=T[(j+1)&1]; if(j>0) B.clear();
            if(!A.n&&!B.n) break;
            for(size_t q=0;q<A.cap;q++) if(A.s[q].len) { if(q+8<A.cap&&A.s[q+8].len) __builtin_prefetch(A.A.at(A.s[q+8].off)); step(A.s[q],A.A.at(A.s[q].off),j,odd,B,Et,cl); }
            qflush();
            if(j+3>=MB&&B.n){ if(PRUNE) DIE("width overflow"); break; }
            size_t b=A.bytes()+B.bytes()+sb+E.bytes()+Et.bytes(); if(b>peakB){ peakB=b; smax(&sh->peakB,b); } if(A.n>mxs) mxs=A.n; if(A.n>mc) mc=A.n; if(j>sh->jm) sh->jm=j; if(b>maxGB*1e9){ if(hi1-lo>1) abort=mem=true; else DIE("memory limit %zu",b); }
            if(B.n>2*target&&hi1-lo>1) abort=true; }
          if(abort){ aborts++; if(mem){ T[0].release(); T[1].release(); Et.release(); } cnt=std::max<size_t>(1,(hi1-lo)/3); continue; } // nothing of this chunk has been recorded
          chunks++; for(size_t i=0;i<Et.cap;i++) if(Et.s[i].len){ Ent&e=Et.s[i]; E.add(e.key,e.top,Et.A.at(e.off),e.len,e.top,0); }
          for(int i=0;i<64;i++) closed[i]=addm(closed[i],cl[i]);
          double f=(double)target/(mc+1); if(f>3) f=3; cnt=std::max<size_t>(1,(size_t)((hi1-lo)*f)); lo=hi1; }
        ends=E.n; sadd(&sh->disk,writepart(row,p,E,closed));
      } else for(auto&x:sec) ends+=x.cnt;
      if(row>0) unlink(cn(row-1,p).c_str());
      sadd(&sh->ends,ends); sadd(&sh->chunks,chunks); sadd(&sh->aborts,aborts); sadd(&sh->trans,transitions-tr0); smax(&sh->mxs,mxs);
      if(now()>120&&ends>300000) fprintf(stderr,"  row %d part %d/%d: records %zu, chunks %zu, aborted %zu, t=%.0f mem %.2f GB\n",row,p+1,K,ends,chunks,aborts,now(),peakB/1e9);
    });
    for(int p=0;p<K;p++){ Hdr hh; std::vector<Sec> sec; if(!readhdr(row,p,hh,sec)) DIE("part file missing"); for(int i=0;i<64;i++) tot[i]=addm(tot[i],hh.closed[i]); }
    size_t ends=sh->ends; if(sh->peakB>peakB) peakB=sh->peakB;
    byh.push_back(tot);
    { FILE*f=fopen((dir+"/done.txt").c_str(),"a"); fprintf(f," row %d",row); for(auto x:tot) fprintf(f," %llu",(unsigned long long)x); fprintf(f,"\n"); if(fclose(f)) DIE("done.txt"); }
    if(sh->mxs>peakN) peakN=sh->mxs;
    fprintf(stderr,"row %d: start states %zu, end records %zu (%.2f GB), chunks %zu (+%zu aborted), max in-row %zu, steps %d, transitions %zu, mem %.2f GB, t=%.1f\n",row,sh->srcs,ends,sh->disk/1e9,sh->chunks,sh->aborts,sh->mxs,sh->jm,sh->trans,peakB/1e9,now());
    if(!ends){ for(int p=0;p<K;p++) unlink(fn(row,p).c_str()); break; }
  }
  for(int m=0;m<64;m++){ res[m]=0; for(auto&v:byh) res[m]=addm(res[m],v[m]); }
  printf("# N=%d mod=%llu rule=%d prune=%d K=%d time=%.1fs peakmem=%.3fGB peakstates=%zu\n",N2/2,(unsigned long long)MOD,RULE,PRUNE,K,now(),peakB/1e9,peakN);
  for(int m=2;m<=N2/2;m++) printf("%d %llu\n",m,(unsigned long long)res[m]);
  printf("# by last row index (row r: count for n=2..N)\n");
  for(size_t r=0;r<byh.size();r++){ bool nz=false; for(auto v:byh[r]) nz|=v!=0; if(!nz) continue; printf("# r=%zu:",r); for(int m=2;m<=N2/2;m++) printf(" %llu",(unsigned long long)byh[r][m]); printf("\n"); }
}
