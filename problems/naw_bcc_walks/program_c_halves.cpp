// Neighbour-avoiding walks (induced paths) counted by meet in the middle.
// A NAW of length p+q, seen from its vertex number p, is an ordered pair (A,B) of NAWs of
// lengths p and q from 0 with  N[A'] n B' = empty  (A' = A minus 0, N[] = closed neighbourhood).
// B-walks are grouped in blocks (common prefix P of length r), one bit per walk of the block.
// A-walks run over representatives of the orbits of the lattice point group (order 48).
// Usage: mitm lattice p q r swap(0/1) part nparts ckptfile
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <vector>
#include <map>
#include <array>
#include <algorithm>
#include <string>
#include <ctime>
#include <immintrin.h>
typedef unsigned __int128 u128; typedef uint64_t u64;
struct V{int x,y,z;}; 

static const int R=20,S=2*R+1; // coordinate box
static int key(V a){return ((a.x+R)*S+(a.y+R))*S+(a.z+R);}
static std::vector<V> nb; static std::vector<int> nbk; // neighbours and key offsets
static std::vector<std::array<int,64>> Gperm; // action of the point group on neighbour indices
static int Z;
static std::string str(u128 v){if(!v)return "0";std::string s;while(v){s+=char('0'+(int)(v%10));v/=10;}std::reverse(s.begin(),s.end());return s;}
static void setup(const std::string&l){
  for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)for(int z=-1;z<=1;z++){int n=abs(x)+abs(y)+abs(z);
    if((l=="sc"&&n==1)||(l=="fcc"&&n==2)||(l=="bcc"&&n==3))nb.push_back({x,y,z});}
  Z=nb.size(); if(Z!=6&&Z!=12&&Z!=8){puts("bad lattice");exit(1);}
  for(auto v:nb)nbk.push_back((v.x*S+v.y)*S+v.z);
  int pm[3]={0,1,2};
  do for(int s=0;s<8;s++){std::array<int,64> g{};
      for(int i=0;i<Z;i++){int c[3]={nb[i].x,nb[i].y,nb[i].z},d[3];for(int k=0;k<3;k++)d[k]=c[pm[k]]*((s>>k&1)?-1:1);
        g[i]=-1;for(int j=0;j<Z;j++)if(nb[j].x==d[0]&&nb[j].y==d[1]&&nb[j].z==d[2])g[i]=j; if(g[i]<0)abort();}
      Gperm.push_back(g);} while(std::next_permutation(pm,pm+3));
  if(Gperm.size()!=48)abort();
}
// ---- incremental NAW generation: occ[] = number of walk vertices v with site in N[v]
static std::vector<uint8_t> occ;
static void mark(int k,int s){occ[k]+=s;for(int d:nbk)occ[k+d]+=s;}
// step from vertex e to t=e+d is legal iff the only walk vertex in N[t] is e, i.e. occ[t]==1
struct Node{uint16_t site;uint8_t depth,weight;uint32_t next;};
static std::vector<Node> tree; static std::vector<int> cid; static int nsites=0; // compact site ids
static int p,q,r,rc; // rc: depth of the class used by the mirror symmetry
static std::vector<uint32_t> classEnd; // tree index just after class k
static std::map<std::vector<int>,int> classOf; static std::vector<int> cw;
static void genA(int e,int d,const std::vector<int>&stab){ // stab: group elements fixing the walk; the walk is lex-min
  if(d==p)return;
  for(int i=0;i<Z;i++){int t=e+nbk[i]; if(occ[t]!=1)continue;
    bool ok=true;std::vector<int> st2;
    for(int g:stab){int j=Gperm[g][i];if(j<i){ok=false;break;}if(j==i)st2.push_back(g);}
    if(!ok)continue;
    if(cid[t]<0)cid[t]=nsites++;
    uint32_t me=tree.size();tree.push_back({(uint16_t)cid[t],(uint8_t)(d+1),(uint8_t)(48/st2.size()),0});
    cw.push_back(i);
    if(d+1==rc)classOf.emplace(cw,(int)classEnd.size());
    mark(t,1);genA(t,d+1,st2);mark(t,-1);
    cw.pop_back();
    tree[me].next=tree.size();
    if(d+1==rc)classEnd.push_back(tree.size());
  }
}
static std::vector<int> canon(const std::vector<int>&w){std::vector<int> b=w,c(w.size());
  for(auto&g:Gperm){for(size_t i=0;i<w.size();i++)c[i]=g[w[i]];if(c<b)b=c;}return b;}
static std::vector<std::vector<int>> prefixes;
static void genP(int e,int d,std::vector<int>&w){if(d==r){prefixes.push_back(w);return;}
  for(int i=0;i<Z;i++){int t=e+nbk[i];if(occ[t]!=1)continue;w.push_back(i);mark(t,1);genP(t,d+1,w);mark(t,-1);w.pop_back();}}
// ---- block
static std::vector<std::array<int,16>> leaves; static int ext[16];
static void genB(int e,int d){if(d==q){std::array<int,16> a{};for(int i=0;i<q-r;i++)a[i]=ext[i];leaves.push_back(a);return;}
  for(int i=0;i<Z;i++){int t=e+nbk[i];if(occ[t]!=1)continue;ext[d-r]=t;mark(t,1);genB(t,d+1);mark(t,-1);}}
// reach[c]: least number of steps from site c (inside the set of A-sites) to a site whose state is not -1.
// A subtree of A-walks with fewer remaining steps than that has no further interaction with the block.
static std::vector<uint8_t> reach; static std::vector<int> sitesK; // compact id -> key
static std::vector<int> nbc; // compact neighbour table
static std::vector<u64> desc; // number of p-step walks (weighted by orbit size) in the subtree of a tree node
static std::vector<int16_t> state; // -2 forbidden by P, -1 no effect, >=0 index of allowed-mask
static std::vector<uint32_t> nzStart,nzList; // per mask: list of 512-bit words that are not all ones
#ifdef STAT
static u64 S1,S2,S3,S4;
#endif
static __m512i*masks; static size_t maskcap=0; static __m512i*spdata=nullptr; static size_t spcap=0; /* sparse copy of the forbidden sets */ static int W;
static u64 sumd[32][2]; // [depth][weight class: eq / lt], already multiplied by orbit size
static bool skip;
static void scan(uint32_t from,uint32_t to,int cls,const u64*D){
  static __m512i buf[32][2048] __attribute__((aligned(64)));
  const __m512i* ptr[32]; u64 cnt[32]; ptr[0]=buf[0]; cnt[0]=0;
  {size_t n=leaves.size();for(int w=0;w<W;w++){u64 a[8];for(int k=0;k<8;k++){long b=(long)n-(w*8+k)*64;a[k]=b>=64?~0ull:b<=0?0:((1ull<<b)-1);}buf[0][w]=_mm512_loadu_si512(a);}cnt[0]=n;}
  const Node*T=tree.data();const int16_t*st=state.data(); const int w=W;
  uint32_t i=from;
  // when from>0 is never used with a partial path: from is always 0
  while(i<to){const Node&nd=T[i];int s=st[nd.site];
    if(s==-2){i=nd.next;continue;}
    int d=nd.depth;u64 c;
    if(s==-1){c=cnt[d-1];if(skip&&p-d<reach[nd.site]&&nd.next<=to){sumd[p][cls]+=c*D[i];i=nd.next;continue;}ptr[d]=ptr[d-1];cnt[d]=c;}
    else{const __m512i*a=ptr[d-1];__m512i acc=_mm512_setzero_si512();
      const uint32_t l0=nzStart[s],l1=nzStart[s+1];const uint32_t*ix=nzList.data();const __m512i*fb=spdata;
      if(d==p){ // count what the last site forbids, only in words where it forbids something
        for(uint32_t l=l0;l<l1;l++)acc=_mm512_add_epi64(acc,_mm512_popcnt_epi64(_mm512_and_si512(fb[l],a[ix[l]])));
        c=cnt[d-1]-_mm512_reduce_add_epi64(acc);}
      else{__m512i*o=buf[d];memcpy((void*)o,a,(size_t)w*64);
        for(uint32_t l=l0;l<l1;l++){__m512i v=_mm512_and_si512(fb[l],a[ix[l]]);o[ix[l]]=_mm512_xor_si512(a[ix[l]],v);acc=_mm512_add_epi64(acc,_mm512_popcnt_epi64(v));}
        c=cnt[d-1]-_mm512_reduce_add_epi64(acc);ptr[d]=o;cnt[d]=c;if(!c){i=nd.next;continue;}}}
    sumd[d][cls]+=c*nd.weight;i++;}
}
int main(int argc,char**argv){
  if(argc<9){puts("mitm lattice p q r swap part nparts ckpt");return 1;}
  std::string lat=argv[1];p=atoi(argv[2]);q=atoi(argv[3]);r=atoi(argv[4]);int swap=atoi(argv[5]),part=atoi(argv[6]),np=atoi(argv[7]);const char*ck=argv[8];
  if(r<1||r>q||r>p||q-r>16||p+3>R||q+3>R||(swap&&p!=q&&q!=p+1)){puts("bad args");return 1;}
  rc= (swap&&q==p+1)?r-1:r; if(rc<1){puts("bad args");return 1;}
  setup(lat);occ.assign(S*S*S,0);cid.assign(S*S*S,-1);int O=key({0,0,0});
  mark(O,1);{std::vector<int> all;for(int g=0;g<48;g++)all.push_back(g);genA(O,0,all);}
  tree.shrink_to_fit();
  {std::vector<int> w;genP(O,0,w);}
  if(tree.size()>4000000000u||nsites>65000)abort();
  u64 chk=0;for(auto&n:tree)if(n.depth==p)chk+=n.weight;
  fprintf(stderr,"%s p=%d q=%d r=%d nodes=%zu sites=%d prefixes=%zu classes=%zu a(p)=%lu\n",lat.c_str(),p,q,r,tree.size(),nsites,prefixes.size(),classEnd.size(),chk);
  skip=swap;
  if(skip){desc.assign(tree.size(),0);u64 acc=0;std::vector<u64> suf(tree.size()+1,0);
    for(size_t i=0;i<tree.size();i++){acc+=tree[i].depth==p?tree[i].weight:0;suf[i+1]=acc;}
    for(size_t i=0;i<tree.size();i++)desc[i]=suf[tree[i].next]-suf[i];}
  sitesK.assign(nsites,0);for(int k=0;k<S*S*S;k++)if(cid[k]>=0)sitesK[cid[k]]=k;
  nbc.assign((size_t)nsites*Z,-1);for(int c=0;c<nsites;c++)for(int i=0;i<Z;i++)nbc[c*Z+i]=cid[sitesK[c]+nbk[i]];
  state.assign(nsites,-1);
  std::vector<u128> tot(p+1,0);size_t start=0;
  // checkpoint: header line, next prefix index, totals
  char hdr[200];snprintf(hdr,200,"%s p=%d q=%d r=%d swap=%d part=%d/%d",lat.c_str(),p,q,r,swap,part,np);
  if(FILE*f=fopen(ck,"r")){char l[300];if(fgets(l,300,f)){l[strcspn(l,"\n")]=0;if(strcmp(l,hdr)){puts("checkpoint of another run");return 1;}
      if(fscanf(f,"%zu",&start)!=1)return 1;for(int d=1;d<=p;d++){char b[100];if(fscanf(f,"%99s",b)!=1)return 1;u128 v=0;for(char*c=b;*c;c++)v=v*10+(*c-'0');tot[d]=v;}}fclose(f);}
  auto save=[&](size_t nx){std::string t=std::string(ck)+".tmp";FILE*f=fopen(t.c_str(),"w");fprintf(f,"%s\n%zu\n",hdr,nx);for(int d=1;d<=p;d++)fprintf(f,"%s\n",str(tot[d]).c_str());fclose(f);rename(t.c_str(),ck);};
  // interleave prefixes over parts with a fixed pseudo-random order for balance
  size_t NP=prefixes.size();std::vector<size_t> ord(NP);for(size_t i=0;i<NP;i++)ord[i]=i;
  {u64 x=88172645463325252ull;for(size_t i=NP;i>1;i--){x^=x<<13;x^=x>>7;x^=x<<17;std::swap(ord[i-1],ord[x%i]);}}
  time_t t0=time(0),last=t0;
  for(size_t ii=start;ii<NP;ii++){ if((int)(ii%np)!=part)continue;
    const std::vector<int>&P=prefixes[ord[ii]];
    std::vector<int> touched; 
    int e=O;std::vector<int> ps;for(int i:P){e+=nbk[i];ps.push_back(e);mark(e,1);}
    leaves.clear();genB(e,r);
    for(int s:ps)mark(s,-1);
    if(leaves.empty())continue;
    { // order the bits so that walks touching the same site sit in few words (any order is correct)
      static int om=getenv("ORDER")?atoi(getenv("ORDER")):0; int m=q-r;
      if(om&&m>=3){std::vector<std::array<int,16>> tmp;tmp.reserve(leaves.size());
        for(auto&x:leaves){std::array<int,16> k=x;k[0]=x[1];k[1]=x[m-2];k[2]=x[m-1];for(int i=3;i<m;i++)k[i]=x[i];
          if(om==2)k[0]=x[0],k[1]=x[m-1],k[2]=x[m-2]; if(om==3)k[0]=x[m-2],k[1]=x[m-1],k[2]=x[0]; k[15]=&x-leaves.data();tmp.push_back(k);}
        std::sort(tmp.begin(),tmp.end(),[](const std::array<int,16>&a,const std::array<int,16>&b){for(int i=0;i<3;i++)if(a[i]!=b[i])return a[i]<b[i];return a[15]<b[15];});
        for(auto&k:tmp)k=leaves[k[15]];leaves.swap(tmp);}}
    W=(leaves.size()+511)/512; if(W>2048){puts("block too large: raise r");return 1;}
    // forbidden sites by prefix
    std::fill(state.begin(),state.end(),(int16_t)-1);
    // allowed-masks for sites touched by extensions
    size_t need=(size_t)(nsites+1)*W; if(need>maskcap){free(masks);masks=(__m512i*)aligned_alloc(64,need*64);maskcap=need;}
    int nm=0;
    auto P2=[&](int s){int c=cid[s];if(c>=0)state[c]=-2;};
    for(int s:ps){P2(s);for(int d:nbk)P2(s+d);}
    for(size_t l=0;l<leaves.size();l++)for(int j=0;j<q-r;j++){int s=leaves[l][j];
      auto F=[&](int t){int c=cid[t];if(c<0||state[c]==-2)return;if(state[c]==-1){state[c]=nm;memset((void*)(masks+(size_t)nm*W),0xff,W*64);nm++;}
        u64*m=(u64*)(masks+(size_t)state[c]*W);m[l>>6]&=~(1ull<<(l&63));};
      F(s);for(int d:nbk)F(s+d);}
    if(skip){static std::vector<int> Q;Q.clear();reach.assign(nsites,255);
      for(int c=0;c<nsites;c++)if(state[c]!=-1){reach[c]=0;Q.push_back(c);}
      for(size_t h=0;h<Q.size();h++){int c=Q[h];for(int i=0;i<Z;i++){int t=nbc[c*Z+i];if(t>=0&&reach[t]==255){reach[t]=reach[c]+1;Q.push_back(t);}}}}
    nzStart.assign(1,0);nzList.clear();
    for(int m=0;m<nm;m++){for(int w=0;w<W;w++)if(_mm512_cmpneq_epi64_mask(masks[(size_t)m*W+w],_mm512_set1_epi64(-1)))nzList.push_back(w);nzStart.push_back(nzList.size());}
    if(nzList.size()>spcap){free(spdata);spcap=nzList.size()*5/4+16;spdata=(__m512i*)aligned_alloc(64,spcap*64);}
    for(int m=0;m<nm;m++)for(uint32_t l=nzStart[m];l<nzStart[m+1];l++)spdata[l]=_mm512_xor_si512(masks[(size_t)m*W+nzList[l]],_mm512_set1_epi64(-1));
    memset(sumd,0,sizeof sumd);
    if(!swap){scan(0,tree.size(),0,nullptr);for(int d=1;d<=p;d++)tot[d]+=sumd[d][0];}
    else{int k=classOf.at(canon(std::vector<int>(P.begin()+(r-rc),P.end())));
      // classes < k count twice (they stand also for the mirrored pairs), class k once.
      // The scan of [0,end_k) splits at end_{k-1}; the second part restarts from the root path of class k.
      uint32_t mid=k?classEnd[k-1]:0,end=classEnd[k];
      scan(0,mid,1,desc.data());
      // nodes in [mid,end) that are shallower than r can only be ancestors of class k; ancestors before mid are re-walked:
      static std::vector<Node> save; static std::vector<u64> dsave; 
      // full scan restricted to class k: walk ancestors of class-k node
      {std::vector<uint32_t> anc;uint32_t i=0;uint32_t target=end-1; // find class-k node: descend
        // descend from the root
        while(true){while(tree[i].next<=target)i=tree[i].next;anc.push_back(i);if(tree[i].depth==rc)break;i++;}
        // evaluate path + subtree by a scan on a small copy
        save.clear();dsave.clear();for(uint32_t a:anc){save.push_back(tree[a]);dsave.push_back(desc[anc.back()]);}
        uint32_t cls0=anc.back();u64 before[2]={0,0};(void)before;
        uint32_t shift=cls0-(anc.size()-1);uint32_t cnt=tree[cls0].next-cls0; if(cls0!=end-cnt)abort();
        save.insert(save.end(),tree.begin()+cls0+1,tree.begin()+tree[cls0].next);dsave.insert(dsave.end(),desc.begin()+cls0+1,desc.begin()+tree[cls0].next);
        for(size_t t=0;t<save.size();t++)save[t].next= t<anc.size()-1?(uint32_t)save.size():save[t].next-shift;
        tree.swap(save);scan(0,tree.size(),0,dsave.data());tree.swap(save);}
      tot[p]+=sumd[p][0]+2*(u128)sumd[p][1];}
    time_t now=time(0);if(now-last>=60){save(ii+1);last=now;fprintf(stderr,"%zu/%zu %lds\n",ii+1,NP,(long)(now-t0));}
  }
  save(NP);
  for(int d=1;d<=p;d++)if(!swap||d==p)printf("%s part %d/%d p=%d q=%d r=%d swap=%d a(%d) part-sum %s\n",lat.c_str(),part,np,d,q,r,swap,d+q,str(tot[d]).c_str());
#ifdef STAT
  fprintf(stderr,"leaf ops %lu avg nonzero words %.2f of %.2f\n",S1,(double)S2/S1,(double)S3/S1);
#endif
  fprintf(stderr,"done %lds\n",(long)(time(0)-t0));
}
