/*
 * house_saturation_even_enum.cpp -- reviewer's own enumeration (account A), for problems/house_saturation_even.
 * Written without using the code of that folder or docs/review-d. Integers only.
 *
 *   g++ -O2 -std=c++17 -pthread -o enum house_saturation_even_enum.cpp
 *   ./enum all N E     every house-saturated graph on N vertices with at most E edges
 *   ./enum min2 N E    every house-saturated graph on N vertices with exactly E edges and minimum degree at least 2 (4 threads)
 *
 * One line per isomorphism class: N, number of edges, edges a-b.
 *
 * all: a connected graph has a vertex whose removal leaves it connected, house-free graphs stay house-free, and
 * (edges - vertices) does not go down when a vertex is added to a connected graph. So every connected house-free graph with
 * at most E edges on N vertices is reached by adding one vertex at a time and keeping edges - vertices <= E - N.
 * A house-saturated graph is connected (an edge of a house lies on a cycle).
 *
 * min2: let 2E < 3N, so there is a vertex w of degree 2. If w is a cut vertex, both its edges are bridges; all distances are
 * at most 3 (problems/house_saturation, 2.2), so one side of w is a single vertex, of degree 1, which is excluded. So w is no
 * cut vertex, and G - w is connected with E - 2 edges on N - 1 vertices, and its vertices of degree 1 are neighbours of w. Below that, a graph
 * with a vertex of degree 1 is reached by adding such a vertex, and one without by adding any vertex that leaves no vertex of degree 1.
 *
 * Two graphs are merged only when a relabelling makes them equal (canonical form by refinement; vertices with the same
 * neighbours are interchangeable), so no class is lost.
 */
#include <atomic>
#include <bits/stdc++.h>
#include <mutex>
#include <thread>
using namespace std;
typedef unsigned short M; typedef vector<M> G;
#define FOR(b,m) for(unsigned _m=(m),b;_m&&(b=__builtin_ctz(_m),1);_m&=_m-1)
static bool house(const M*g,int n){ // triangle p q r, path p t s r
  for(int p=0;p<n;p++)FOR(r,g[p]>>(p+1)<<(p+1)){ unsigned c=g[p]&g[r]; if(!c)continue;
    FOR(t,g[p]&~(1u<<r)){ unsigned S=g[t]&g[r]&~(1u<<p); if(!S)continue;
      unsigned q=c&~(1u<<t); if(!q)continue; // need q!=t, s!=q
      if((q&(q-1))||(S&(S-1))||q!=S) return true; } }
  return false;}
static bool satur(M*g,int n){ if(house(g,n))return false;
  for(int a=0;a<n;a++)for(int b=a+1;b<n;b++)if(!(g[a]>>b&1)){g[a]|=1<<b;g[b]|=1<<a;bool h=house(g,n);g[a]&=~(1<<b);g[b]&=~(1<<a);if(!h)return false;}
  return true;}
// canonical form: colour refinement + individualisation, twins collapsed
struct Canon{int n;const M*g;string best;bool have;
 void refine(vector<int>&c){ while(true){ vector<pair<vector<int>,int>>k(n);
   for(int v=0;v<n;v++){vector<int>w{c[v]};vector<int>x;FOR(u,g[v])x.push_back(c[u]);sort(x.begin(),x.end());w.insert(w.end(),x.begin(),x.end());k[v]={w,v};}
   sort(k.begin(),k.end()); vector<int>d(n);int col=0;for(int i=0;i<n;i++){if(i&&k[i].first!=k[i-1].first)col=i;d[k[i].second]=col;}
   if(d==c)return; c=d;}}
 void rec(vector<int>c){refine(c); vector<int>cnt(n);for(int x:c)cnt[x]++; int cell=-1;for(int i=0;i<n;i++)if(cnt[i]>1){cell=i;break;}
  if(cell<0){string s; vector<int>inv(n);for(int v=0;v<n;v++)inv[c[v]]=v; for(int i=0;i<n;i++){unsigned m=0;FOR(u,g[inv[i]])m|=1u<<c[u];s.push_back(m&255);s.push_back(m>>8);}
   if(!have||s<best){best=s;have=true;}return;}
  vector<int>tr;for(int v=0;v<n;v++)if(c[v]==cell){bool tw=false;for(int u:tr)if((g[u]&~(1u<<v))==(g[v]&~(1u<<u))){tw=true;break;}if(!tw)tr.push_back(v);}
  for(int v:tr){auto d=c;for(int u=0;u<n;u++)if(u!=v&&c[u]==cell)d[u]=cell+1;rec(d);}}
 string run(const M*G_,int N){g=G_;n=N;have=false;rec(vector<int>(n,0));return best;}};
static int all_graphs(int N,int E){int ex=E-N; // e-n nondecreasing
 unordered_set<string> lev; {M g[1]={0};Canon c;lev.insert(c.run(g,1));}
 auto load=[](const string&s,M*g){int n=s.size()/2;for(int i=0;i<n;i++)g[i]=(unsigned char)s[2*i]|((unsigned char)s[2*i+1]<<8);return n;};
 for(int n=1;n<N;n++){unordered_set<string> nx; long tried=0;
  for(auto&s:lev){M g[16];load(s,g);int e=0;for(int i=0;i<n;i++)e+=__builtin_popcount(g[i]);e/=2; int room=ex-(e-n)+1;
   for(unsigned S=1;S<(1u<<n);S++){ if(__builtin_popcount(S)>room)continue; tried++;
    M h[16];memcpy(h,g,sizeof h);h[n]=S;FOR(v,S)h[v]|=1<<n;
    if(n+1==N){ // cheap necessary test: no dedupe before saturation
      if(house(h,N)||!satur(h,N))continue;}
    else if(house(h,n+1))continue;
    Canon c;nx.insert(c.run(h,n+1));}}
  lev.swap(nx); fprintf(stderr,"n=%d: %zu (tried %ld)\n",n+1,lev.size(),tried);}
 for(auto&s:lev){M g[16];int n=load(s,g);int e=0;for(int i=0;i<n;i++)e+=__builtin_popcount(g[i]);e/=2;printf("%d %d",n,e);for(int i=0;i<n;i++)FOR(j,g[i]>>i<<i)printf(" %d-%u",i,j);puts("");}
 return 0;}

static int leavesOf(const M*g,int n){int c=0;for(int i=0;i<n;i++)c+=__builtin_popcount(g[i])==1;return c;}
static int min_degree_two(int N,int E){int ex=E-N-1; const int T=4,SH=64;
 auto load=[](const string&s,M*g){int n=s.size()/2;for(int i=0;i<n;i++)g[i]=(unsigned char)s[2*i]|((unsigned char)s[2*i+1]<<8);return n;};
 vector<string> lev; {M g[1]={0};Canon c;lev.push_back(c.run(g,1));}
 for(int n=1;n<N-1;n++){vector<unordered_set<string>>sh(SH);vector<mutex>mu(SH);atomic<size_t>nxt{0};vector<thread>th;
  for(int t=0;t<T;t++)th.emplace_back([&]{while(true){size_t a=nxt.fetch_add(256);if(a>=lev.size())break;for(size_t z=a;z<min(lev.size(),a+256);z++){
   M g[16];load(lev[z],g);int e=0;for(int i=0;i<n;i++)e+=__builtin_popcount(g[i]);e/=2;int room=ex-(e-n)+1;bool last=n+1==N-1;unsigned lv=0;for(int i=0;i<n;i++)if(__builtin_popcount(g[i])==1)lv|=1u<<i;
   for(unsigned S=1;S<(1u<<n);S++){int p=__builtin_popcount(S);if(p>room||(last&&p!=room))continue; if(p>1&&(lv&~S))continue; // leafless result when p>1
    M h[16];memcpy(h,g,sizeof h);h[n]=S;FOR(v,S)h[v]|=1<<n; if(last&&leavesOf(h,n+1)>2)continue; if(house(h,n+1))continue;
    Canon c;string k=c.run(h,n+1);size_t q=hash<string>()(k)%SH;lock_guard<mutex>l(mu[q]);sh[q].insert(k);}}}});
  for(auto&x:th)x.join(); lev.clear();for(auto&s:sh){for(auto&k:s)lev.push_back(k);unordered_set<string>().swap(s);} fprintf(stderr,"n=%d: %zu\n",n+1,lev.size());}
 set<string>out;mutex mo;atomic<size_t>nxt{0};vector<thread>th;int n=N-1;
 for(int t=0;t<T;t++)th.emplace_back([&]{while(true){size_t a=nxt.fetch_add(256);if(a>=lev.size())break;for(size_t z=a;z<min(lev.size(),a+256);z++){M g[16];load(lev[z],g);unsigned lv=0;for(int i=0;i<n;i++)if(__builtin_popcount(g[i])==1)lv|=1u<<i;
   for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){unsigned S=1u<<i|1u<<j;if(lv&~S)continue;M h[16];memcpy(h,g,sizeof h);h[n]=S;h[i]|=1<<n;h[j]|=1<<n;if(!satur(h,N))continue;Canon c;string k=c.run(h,N);lock_guard<mutex>l(mo);out.insert(k);}}}});
 for(auto&x:th)x.join();
 for(auto&s:out){M g[16];int n=load(s,g);int e=0;for(int i=0;i<n;i++)e+=__builtin_popcount(g[i]);e/=2;printf("%d %d",n,e);for(int i=0;i<n;i++)FOR(j,g[i]>>i<<i)printf(" %d-%u",i,j);puts("");}
 return 0;}

int main(int ac, char** av) {
    if (ac != 4) { fprintf(stderr, "usage: enum all|min2 N E\n"); return 2; }
    int N = atoi(av[2]), E = atoi(av[3]);
    if (N < 5 || N > 16 || (strcmp(av[1], "min2") == 0 && 2 * E >= 3 * N)) { fprintf(stderr, "out of range\n"); return 2; }
    return strcmp(av[1], "min2") == 0 ? min_degree_two(N, E) : all_graphs(N, E);
}
