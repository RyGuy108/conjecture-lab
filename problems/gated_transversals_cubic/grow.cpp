// Every connected claw-free subcubic graph up to order N, any minimum degree, tested from the definition of a
// (1,1,3,3,4)-packing colouring. Uses nothing from PROOF.md. Not used by verify.py. Written by the agent that read
// PROOF.md, without the other programs of this folder.
//
//   g++ -O2 -o grow grow.cpp -lnauty     (nauty 2.8.8, header <nauty/nauty.h>)
//   ./grow N
//
// Method: all connected claw-free subcubic graphs by adding one vertex at a time (class is hereditary; a connected graph has a non-cut vertex),
// canonical forms by nauty, each tested for a (1,1,3,3,4)-packing colouring straight from the source's definition.
#define MAXN 64
#include <nauty/nauty.h>
#include <cstdio>
#include <vector>
#include <string>
#include <unordered_set>
#include <cstdlib>
#include <cstring>
using namespace std; typedef unsigned long long U;
static DEFAULTOPTIONS_GRAPH(options);
string canon(const vector<U>&a){int n=a.size();graph g[MAXN],h[MAXN];int lab[MAXN],ptn[MAXN],orb[MAXN];statsblk st;options.getcanon=TRUE;
 for(int i=0;i<n;i++){g[i]=0;for(int j=0;j<n;j++)if(a[i]>>j&1)g[i]|=bit[j];}
 densenauty(g,lab,ptn,orb,&options,&st,1,n,h);
 string s;s.reserve(3*n);for(int i=0;i<n;i++){int c=0;for(int j=0;j<n;j++)if(h[i]&bit[j]){s.push_back((char)j);c++;}while(c++<3)s.push_back((char)63);}return s;}
vector<U> dec(const string&s){int n=s.size()/3;vector<U>a(n,0);for(int i=0;i<n;i++)for(int k=0;k<3;k++)if(s[3*i+k]!=63)a[i]|=1ULL<<s[3*i+k];return a;}
bool clawat(const vector<U>&a,int v){if(__builtin_popcountll(a[v])<3)return false;U m=a[v];for(U t=m;t;t&=t-1){int x=__builtin_ctzll(t);if(a[x]&m)return false;}return true;}
long nodes;
bool colourable(const vector<U>&a){int n=a.size();vector<U>b3(n),b4(n);vector<int>ord;U seen=1;ord.push_back(0);
 for(size_t i=0;i<ord.size();i++)for(U t=a[ord[i]]&~seen;t;t&=t-1){int x=__builtin_ctzll(t);seen|=1ULL<<x;ord.push_back(x);}
 for(int v=0;v<n;v++){U r=1ULL<<v;for(int d=1;d<=4;d++){U q=r;for(U t=r;t;t&=t-1)q|=a[__builtin_ctzll(t)];r=q;if(d==3)b3[v]=r;if(d==4)b4[v]=r;}}
 U c[5]={0,0,0,0,0};nodes=0;
 struct R{static bool rec(int i,const vector<int>&o,const vector<U>&a,const vector<U>&b3,const vector<U>&b4,U*c){if(i==(int)o.size())return true;nodes++;int v=o[i];
  for(int k=0;k<5;k++){U f=k<2?a[v]:k<4?b3[v]:b4[v];if(c[k]&f)continue;if(k==1&&!c[0])continue;if(k==3&&!c[2])continue;c[k]|=1ULL<<v;if(rec(i+1,o,a,b3,b4,c))return true;c[k]&=~(1ULL<<v);}return false;}};
 return R::rec(0,ord,a,b3,b4,c);}
int main(int ac,char**av){int N=atoi(av[1]);vector<string>cur{canon({0})};
 for(int n=1;n<=N;n++){long bad=0,md2=0,mx=0;for(auto&s:cur){auto a=dec(s);bool m=true;for(U x:a)if(__builtin_popcountll(x)<2)m=false;md2+=m;
   if(!colourable(a)){bad++;printf("  uncolourable n=%d:",n);for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)if(a[i]>>j&1)printf(" %d-%d",i,j);puts("");}if(nodes>mx)mx=nodes;}
  printf("n=%d connected claw-free subcubic %zu (min degree >=2: %ld), uncolourable %ld, max nodes %ld\n",n,cur.size(),md2,bad,mx);fflush(stdout);
  if(n==N)break;unordered_set<string>nx;
  for(auto&s:cur){auto a=dec(s);vector<int>av2;for(int v=0;v<n;v++)if(__builtin_popcountll(a[v])<3)av2.push_back(v);int k=av2.size();a.push_back(0);
   auto tryN=[&](U m){for(U t=m;t;t&=t-1)a[__builtin_ctzll(t)]|=1ULL<<n;a[n]=m;bool ok=!clawat(a,n);for(U t=m;ok&&t;t&=t-1)if(clawat(a,__builtin_ctzll(t)))ok=false;if(ok)nx.insert(canon(a));for(U t=m;t;t&=t-1)a[__builtin_ctzll(t)]&=~(1ULL<<n);a[n]=0;};
   for(int i=0;i<k;i++){U x=1ULL<<av2[i];tryN(x);for(int j=i+1;j<k;j++){U y=x|1ULL<<av2[j];tryN(y);for(int l=j+1;l<k;l++)tryN(y|1ULL<<av2[l]);}}}
  cur.assign(nx.begin(),nx.end());}
}
