/*
 * house_saturation_even_layers.cpp -- reviewer's own test of Lemma 5 (account A), for problems/house_saturation_even.
 *
 * Lemma 5 says that a house-saturated graph with x = 1, a vertex u of degree 1 and no pendant triangle has at most 8 vertices. PROOF.md
 * proves it by cases. This program uses only what comes before the cases: the layers {u}, {a}, V_2, V_3; V_2 is made of m2
 * components K_2 and m3 components K_3; l vertices of degree 1 in V_3, on different vertices of one K_3; and equation (1), which bounds the
 * sum of s(K) over the other components of G[V_3], with (2): m2 <= 2 Sigma. It builds EVERY such graph with at most Z two-vertex
 * components with s = 0 whose two upper neighbours differ, tests it from the definition and prints the house-saturated ones.
 * (Two equal upper neighbours give a pendant triangle.)
 *
 *   g++ -O2 -std=c++17 -o layers house_saturation_even_layers.cpp
 *   ./layers Z m3 m2 l
 */
#include <bits/stdc++.h>
using namespace std;
typedef unsigned U;
#define FOR(b,m) for(U _m=(m),b;_m&&(b=__builtin_ctz(_m),1);_m&=_m-1)
static bool house(const U*g,int n){for(int p=0;p<n;p++)FOR(r,g[p]>>(p+1)<<(p+1)){U c=g[p]&g[r];if(!c)continue;FOR(t,g[p]&~(1u<<r)){U S=g[t]&g[r]&~(1u<<p);if(!S)continue;U q=c&~(1u<<t);if(!q)continue;if((q&(q-1))||(S&(S-1))||q!=S)return true;}}return false;}
static bool satur(U*g,int n){for(int a=0;a<n;a++)for(int b=a+1;b<n;b++)if(!(g[a]>>b&1)){g[a]|=1u<<b;g[b]|=1u<<a;bool h=house(g,n);g[a]&=~(1u<<b);g[b]&=~(1u<<a);if(!h)return false;}return true;}
struct K{int sz;vector<pair<int,int>>e;vector<U>up;int s2;}; // up = mask in V2 (0-based), s2 = 2 s(K)
long cand=0,hf=0;map<string,long>found;int ZM;
bool pendant(const U*g,int n){for(int s=0;s<n;s++)if(__builtin_popcount(g[s])==2)FOR(t,g[s])if((int)t>s&&__builtin_popcount(g[t])==2&&(g[s]&g[t]))return true;return false;}
int attach(U*g,int n,const K&k){for(int i=0;i<k.sz;i++){g[n+i]=0;}for(int i=0;i<k.sz;i++)FOR(z,k.up[i]){g[n+i]|=1u<<(2+z);g[2+z]|=1u<<(n+i);}for(auto&p:k.e){g[n+p.first]|=1u<<(n+p.second);g[n+p.second]|=1u<<(n+p.first);}return n+k.sz;}
void go(const U*g0,int n,const vector<K>&ks,size_t from,int left,int z){ // choose proper comps in nondecreasing order
  if(left==0){U g[32];memcpy(g,g0,sizeof(U)*n);cand++;if(satur(g,n)){int e=0;for(int i=0;i<n;i++)e+=__builtin_popcount(g[i]);e/=2;
     char b[99];sprintf(b,"n=%d x=%d %s",n,2*e-3*(n-1),pendant(g,n)?"pendant":"PRIMITIVE");found[b]++;}}
  for(size_t i=from;i<ks.size();i++){if(ks[i].s2>left)continue;if(ks[i].s2==0&&z==ZM)continue;U g[32];memcpy(g,g0,sizeof(U)*n);int m=attach(g,n,ks[i]);if(house(g,m))continue;hf++;go(g,m,ks,i,left-ks[i].s2,z+(ks[i].s2==0));}}
int main(int ac,char**av){ZM=atoi(av[1]);int fm3=atoi(av[2]),fm2=atoi(av[3]),fl=atoi(av[4]);
 for(int m3=0;m3<=2;m3++)for(int m2=0;m2<=4;m2++)for(int l=0;l<=(m3?3:0);l++){int v=2*m2+3*m3;if(!v||m3!=fm3||m2!=fm2||l!=fl)continue;int sig2=2-3*m3+l;if(sig2<0||sig2<m2)continue; // (2): m2<=2 Sigma, checked separately below
  U g[32]={0};auto E=[&](int a,int b){g[a]|=1u<<b;g[b]|=1u<<a;};E(0,1);for(int i=0;i<v;i++)E(1,2+i);
  for(int i=0;i<m3;i++){int b=2+3*i;E(b,b+1);E(b,b+2);E(b+1,b+2);}for(int i=0;i<m2;i++)E(2+3*m3+2*i,3+3*m3+2*i);
  int n=2+v;for(int i=0;i<l;i++)E(2+i,n++);
  vector<K>ks;for(int sz=1;sz<=4;sz++){vector<pair<int,int>>pr;for(int i=0;i<sz;i++)for(int j=i+1;j<sz;j++)pr.push_back({i,j});
   for(U m=0;m<(1u<<pr.size());m++){vector<pair<int,int>>e;U ad[4]={0};for(size_t i=0;i<pr.size();i++)if(m>>i&1){e.push_back(pr[i]);ad[pr[i].first]|=1u<<pr[i].second;ad[pr[i].second]|=1u<<pr[i].first;}
    U c=1;for(int r=0;r<4;r++)FOR(x,c)c|=ad[x];if(c!=(1u<<sz)-1)continue;
    vector<U>up(sz,1);while(true){int s2=2*(int)e.size()-3*sz;for(U x:up)s2+=2*__builtin_popcount(x);
      if(sz==2&&s2==0&&up[0]==up[1]){}else if(s2>=0&&s2<=sig2&&is_sorted(up.begin(),up.end())){K k{sz,e,up,s2};U h[32];memcpy(h,g,sizeof g);int nn=attach(h,n,k);if(!house(h,nn))ks.push_back(k);}
      else if(s2>=0&&s2<=sig2){K k{sz,e,up,s2};if(sz>2){U h[32];memcpy(h,g,sizeof g);int nn=attach(h,n,k);if(!house(h,nn))ks.push_back(k);}}
      int i=0;while(i<sz&&++up[i]==(1u<<v)){up[i]=1;i++;}if(i==sz)break;}}}
  long c0=cand;go(g,n,ks,0,sig2,0);fprintf(stderr,"m3=%d m2=%d l=%d Sigma=%d/2: %zu comps, %ld candidates\n",m3,m2,l,sig2,ks.size(),cand-c0);}
 printf("%ld candidates\n",cand);for(auto&p:found)printf("%s: %ld labelled\n",p.first.c_str(),p.second);}
