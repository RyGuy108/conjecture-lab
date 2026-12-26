// Census of the maximal outerplanar graphs by domination number gamma and packing number rho, from the definitions (off CI;
// test_problem.py runs it to order 15).
//
//     g++ -O2 -o ratio_census ratio_census.cpp && ./ratio_census 18        (order 18: about 15 s)
//
// A MOP on n vertices is a triangulated n-gon, and its degrees read round the polygon determine it (cut off a vertex of degree 2, repeat).
// So each graph is stored as the least of the 2n readings of its degrees, and order n + 1 comes from adding an ear on every side.
// gamma is found by branching on the vertices that can dominate the first undominated vertex, rho by trying all packings.
// Prints per order: the number of graphs, then for each pair (rho, gamma) the number of graphs and, after "=", the number of
// triangulations of a polygon with labelled corners; then the graphs with 2 gamma > 3 rho as degree readings.
#include <cstdio>
#include <cstdlib>
#include <set>
#include <vector>
#include <string>
#include <map>
#include <cstdint>
using namespace std; typedef uint32_t u; 
static string canon(const string&s){int n=s.size();string b=s,r(s.rbegin(),s.rend());string d=s+s,e=r+r;for(int i=0;i<n;i++){string x=d.substr(i,n),y=e.substr(i,n);if(x<b)b=x;if(y<b)b=y;}return b;}
static long orbit(const string&s){int n=s.size(),k=0;string r(s.rbegin(),s.rend()),d=s+s,e=r+r;for(int i=0;i<n;i++)k+=(d.compare(i,n,s)==0)+(e.compare(i,n,s)==0);return 2L*n/k;}
static void graph(const string&s,vector<u>&N){int n=s.size();N.assign(n,0);vector<int>id(n),d(n);for(int i=0;i<n;i++){N[i]=1u<<i;id[i]=i;d[i]=s[i];}
 while(id.size()>3){int m=id.size(),i=0;while(d[i]!=2)i++;int p=(i+m-1)%m,q=(i+1)%m;N[id[i]]|=1u<<id[p]|1u<<id[q];N[id[p]]|=1u<<id[i];N[id[q]]|=1u<<id[i];d[p]--;d[q]--;id.erase(id.begin()+i);d.erase(d.begin()+i);}
 for(int a:id)for(int b:id)N[a]|=1u<<b;}
static u full;static int n;
static bool dom(const vector<u>&N,u c,int k){if(c==full)return true;if(!k)return false;int v=__builtin_ctz(~c);for(u t=N[v];t;t&=t-1)if(dom(N,c|N[__builtin_ctz(t)],k-1))return true;return false;}
static int pack(const vector<u>&N,u used,int from){int b=0;for(int v=from;v<n;v++)if(!(N[v]&used)){int x=1+pack(N,used|N[v],v+1);if(x>b)b=x;}return b;}
int main(int c,char**a){int last=atoi(a[1]);set<string>L{string(3,2)};for(n=3;n<=last;n++){if(n>3){set<string>M;for(auto&s:L)for(int i=0;i<n-1;i++){string t=s;t[i]++;t[(i+1)%(n-1)]++;t.insert(t.begin()+i+1,(char)2);M.insert(canon(t));}L.swap(M);}
 full=n==32?~0u:(1u<<n)-1;map<pair<int,int>,pair<long,long>>H;vector<string>hit;vector<u>N;for(auto&s:L){graph(s,N);int r=pack(N,0,0);int g=1;while(!dom(N,0,g))g++;auto&h=H[{r,g}];h.first++;h.second+=orbit(s);if(2*g>3*r)hit.push_back(s);}
 printf("n=%d count=%zu |",n,L.size());for(auto&h:H)printf(" (%d,%d):%ld=%ld",h.first.first,h.first.second,h.second.first,h.second.second);printf(" | 2g>3r: %zu\n",hit.size());if(n<=17)for(auto&s:hit){printf("degrees ");for(char x:s)printf("%d ",x);puts("");}fflush(stdout);}}
