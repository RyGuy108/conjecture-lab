// Third check, written for the note: every triangulation of the labelled n-gon (no isomorphism reduction, no tables),
// gamma and rho by running over vertex subsets of small size, from the definitions.
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <cstdint>
#include <map>
using namespace std; typedef uint32_t u;
int n; u N[32]; u full; long total; map<pair<int,int>,long> H; FILE*out;
static bool domk(int k,int from,u c){ if(k==0) return c==full; for(int v=from;v<n;v++) if(domk(k-1,v+1,c|N[v])) return true; return false;}
static bool packk(int k,int from,u c){ if(k==0) return true; for(int v=from;v<n;v++) if(!(c&N[v])&&packk(k-1,v+1,c|N[v])) return true; return false;}
static void leaf(){ total++; int r=1; while(packk(r+1,0,0)) r++; 
  int g=r; while(!domk(g,0,0)) g++; H[{r,g}]++;
  if(2*g>3*r){ for(int a=0;a<n;a++)for(int b=a+2;b<n;b++) if((N[a]>>b&1)&&!(a==0&&b==n-1)) fprintf(out,"%d,%d ",a,b); fprintf(out,"\n");}}
// stack of intervals [a,b] still to triangulate, ab already an edge
static void go(vector<pair<int,int>>&st){ if(st.empty()){leaf();return;} auto [a,b]=st.back(); st.pop_back();
  if(b==a+1) go(st); else for(int c=a+1;c<b;c++){ u sa=N[a],sb=N[b],sc=N[c]; N[a]|=1u<<c;N[c]|=1u<<a|1u<<b;N[b]|=1u<<c; size_t z=st.size(); st.push_back({a,c}); st.push_back({c,b}); go(st); st.resize(z); N[a]=sa;N[b]=sb;N[c]=sc;}
  st.push_back({a,b}); }
int main(int c,char**v){ n=atoi(v[1]); out=fopen(v[2],"w"); full=(1u<<n)-1; for(int i=0;i<n;i++)N[i]=1u<<i|1u<<((i+1)%n)|1u<<((i+n-1)%n); vector<pair<int,int>>st{{0,n-1}}; go(st); printf("n=%d total=%ld",n,total); for(auto&h:H)printf(" (%d,%d)=%ld",h.first.first,h.first.second,h.second); puts(""); }
