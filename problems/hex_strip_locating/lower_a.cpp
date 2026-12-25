// Lower bound certificate for locating-dominating sets in the k-row hexagonal strip.
// Labels on horizontal/vertical edges as in PROOF.md, section 3. g++ -O2 -o lower_a lower_a.cpp; usage: lower_a k s  (claim: mean defects per column >= 2/s)
#include <bits/stdc++.h>
using namespace std; typedef unsigned long long u64; typedef vector<int> VI;
static const int FL[6]={0,1,4,5,2,3};
int vcost(const VI&e){ // -1: impossible
  int in=0,out=0; for(int x:e){ if(x==0||x==2||x==3)in++; if(x==1||x==4||x==5)out++; }
  int n=e.size(),c0=count(e.begin(),e.end(),0),c1=count(e.begin(),e.end(),1),c2=count(e.begin(),e.end(),2),c4=count(e.begin(),e.end(),4);
  if(in==n) return c2>1?-1:1-c2+3-n+c0;
  if(out==n){int c=n-c1; if(!c||((c4>0)!=(c==1)))return -1; return c==3;}
  return -1;}
struct Tab{ // open addressing: key+1 -> value
  vector<u64>K; vector<int16_t>V; size_t n=0,mask; Tab(size_t c=1<<16){K.assign(c,0);V.assign(c,0);mask=c-1;}
  static u64 h(u64 x){x*=0x9E3779B97F4A7C15ull;return x^(x>>29);}
  void grow(){Tab t(2*K.size());for(size_t i=0;i<K.size();i++)if(K[i])t.lower(K[i]-1,V[i]);swap(K,t.K);swap(V,t.V);mask=t.mask;mask=K.size()-1;}
  bool lower(u64 k,int v){ if(5*n>3*K.size())grow(); size_t i=h(k)&mask; while(K[i]&&K[i]!=k+1)i=(i+1)&mask;
    if(!K[i]){K[i]=k+1;V[i]=v;n++;return true;} if(v<V[i]){V[i]=v;return true;} return false;}
  int get(u64 k){size_t i=h(k)&mask; while(K[i]&&K[i]!=k+1)i=(i+1)&mask; return K[i]?V[i]:0;}
};
int k,s,m; u64 P6[25];
vector<int> z2[6],z3[6][6]; // zero-cost right labels
typedef map<u64,vector<u64>> Half; // vertical labels on the open cut -> right labels so far
// rows from..to processed in direction dir; vertical label seen from the vertex
Half half(int from,int to,int dir,int x0){ Half S; S[0]={0};
  for(int i=from;i!=to;i+=dir){ Half N;
    auto open=[&](int x,int side){ // is there an edge toward side (+1 below, -1 above)?
      bool down=((i+x)&1); if(side>0) return down&&i+1<k; return !down&&i>0; };
    for(auto&pr:S){ set<pair<u64,int>> cur; for(int a=0;a<6;a++)cur.insert({0,a}); int vi=0,vo=0;
      for(int x=x0;x<x0+m;x++){ set<pair<u64,int>> nx; bool bi=open(x,-dir),bo=open(x,dir);
        for(auto&c:cur){
          if(bi){int u=FL[(pr.first>>(3*vi))&7]; for(int b:z3[c.second][u])nx.insert({c.first,b});}
          else if(bo){for(int u=0;u<6;u++)for(int b:z3[c.second][u])nx.insert({c.first|((u64)u<<(3*vo)),b});}
          else for(int b:z2[c.second])nx.insert({c.first,b}); }
        if(bi)vi++; if(bo)vo++; cur.swap(nx); }
      for(auto&c:cur){auto&t=N[c.first]; for(u64 e:pr.second)t.push_back(e+c.second*P6[i]);} }
    for(auto&p:N){sort(p.second.begin(),p.second.end());p.second.erase(unique(p.second.begin(),p.second.end()),p.second.end());}
    S.swap(N); }
  return S;}
int main(int c,char**v){ k=atoi(v[1]);s=atoi(v[2]);m=s/2; if(k>23){puts("k too large");return 2;}
  P6[0]=1;for(int i=1;i<25;i++)P6[i]=P6[i-1]*6;
  struct T1{int c;int b;}; vector<T1> t2[6],t3[6][6];
  for(int a=0;a<6;a++)for(int b=0;b<6;b++){int q=vcost({FL[a],b}); if(q>=0){t2[a].push_back({q,b}); if(!q)z2[a].push_back(b);}
    for(int u=0;u<6;u++){q=vcost({FL[a],b,u}); if(q>=0){t3[a][u].push_back({q,b}); if(!q)z3[a][u].push_back(b);}}}
  vector<T1> sg[6],pr[36]; for(int a=0;a<6;a++){sg[a]=t2[a];sort(sg[a].begin(),sg[a].end(),[](T1 x,T1 y){return x.c<y.c;});}
  for(int a=0;a<6;a++)for(int d=0;d<6;d++){map<int,int>B; for(int u=0;u<6;u++)for(auto&x:t3[a][u])for(auto&y:t3[d][FL[u]]){int b=x.b+6*y.b,q=x.c+y.c; auto it=B.find(b); if(it==B.end()||q<it->second)B[b]=q;}
    for(auto&p:B)pr[a+6*d].push_back({p.second,p.first}); sort(pr[a+6*d].begin(),pr[a+6*d].end(),[](T1 x,T1 y){return x.c<y.c;});}
  static Tab phi[2]; vector<u64> todo[2];
  for(int x0=0;x0<2;x0++){ int h=k/2; Half A=half(0,h,1,x0),B=half(k-1,h-1,-1,x0); int q=(x0+m)&1;
    // cut between rows h-1 and h: A stores labels seen from row h-1, B from row h
    size_t na=0,nb=0; for(auto&p:A)na+=p.second.size(); for(auto&p:B)nb+=p.second.size();
    for(auto&p:A){u64 f=0;int nv=0; if(h>0){for(int x=x0;x<x0+m;x++)if((h-1+x)&1)nv++;} for(int j=0;j<nv;j++)f|=(u64)FL[(p.first>>(3*j))&7]<<(3*j);
      auto it=B.find(f); if(it==B.end())continue; for(u64 a:p.second)for(u64 b:it->second) if(phi[q].lower(a+b,-2*m))todo[q].push_back(a+b);}
    printf("k=%d s=%d start parity %d: window %d columns, halves %zu %zu, end states %zu\n",k,s,x0,m,na,nb,todo[q].size()); fflush(stdout);}
  int mn=-2*m,rounds=0; 
  while(todo[0].size()+todo[1].size()){ rounds++; vector<u64> nw[2];
    for(int p=0;p<2;p++)for(u64 a:todo[p]){ int v0=phi[p].get(a)-2; int d[24];u64 t=a;for(int i=0;i<k;i++){d[i]=t%6;t/=6;}
      function<void(int,u64,int)> rec; 
      struct R{ static void go(int i,u64 o,int v,const int*d,int p,vector<T1>*sg,vector<T1>*pr,Tab&Q,vector<u64>&nw,int&mn){
        if(i>=k){ if(Q.lower(o,v)){nw.push_back(o); if(v<mn)mn=v;} return;}
        if((i==0&&p==0)||i==k-1){ for(auto&x:sg[d[i]]){ if(v+s*x.c>=0)break; go(i+1,o+x.b*P6[i],v+s*x.c,d,p,sg,pr,Q,nw,mn);} }
        else for(auto&x:pr[d[i]+6*d[i+1]]){ if(v+s*x.c>=0)break; go(i+2,o+x.b*P6[i],v+s*x.c,d,p,sg,pr,Q,nw,mn);} } };
      R::go(0,0,v0,d,p,sg,pr,phi[1-p],nw[1-p],mn); }
    for(int p=0;p<2;p++){sort(nw[p].begin(),nw[p].end());nw[p].erase(unique(nw[p].begin(),nw[p].end()),nw[p].end());todo[p].swap(nw[p]);}
    if(mn<-30*s||phi[0].n+phi[1].n>400000000){printf("k=%d s=%d NOT CERTIFIED: value %d, states %zu\n",k,s,mn,phi[0].n+phi[1].n);return 1;} }
  printf("k=%d s=%d CERTIFIED: mean defects per column >= 2/%d; states %zu %zu, least value %d, rounds %d\n",k,s,s,phi[0].n,phi[1].n,mn,rounds); }
