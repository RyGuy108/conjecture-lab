// Independent count: labelled 3-uniform multigraphs on k points, every 4-set spans <=3, >=L edges.
// Burnside: for each cycle type of S_k count the systems fixed by a permutation of that type.
#include <bits/stdc++.h>
using namespace std; typedef long long ll; typedef unsigned long long u64;
int k,L; vector<array<int,3>> T; vector<vector<int>> Q; 
vector<vector<int>> orb; // orbits of triples
vector<int> room; vector<int> osz; vector<vector<pair<int,int>>> oq; // orbit -> (quad, number of its triples in orbit)
vector<int> lastOrb; ll cnt; vector<ll> bye;
vector<vector<int>> closing; int per; 
void rec(int i,int tot,int open){ // open = total room of quads with an open triple; each open triple uses k-3 of it
  if(tot+open/per<L) return;
  if(i==(int)orb.size()){cnt++;bye[tot]++;return;}
  int most=3; for(auto&p:oq[i]) most=min(most,room[p.first]/p.second);
  for(int z=0;z<=most;z++){
    int o=open; for(auto&p:oq[i]){room[p.first]-=z*p.second;o-=z*p.second;}
    int o2=o; for(int q:closing[i]) o2-=room[q];
    rec(i+1,tot+z*osz[i],o2);
    for(auto&p:oq[i]) room[p.first]+=z*p.second;
  }
}
ll fixedCount(vector<int> perm){
  map<array<int,3>,int> id; for(int i=0;i<(int)T.size();i++) id[T[i]]=i;
  vector<int> o(T.size(),-1); orb.clear();
  for(int i=0;i<(int)T.size();i++) if(o[i]<0){ int j=i; vector<int> v; while(o[j]<0){o[j]=orb.size();v.push_back(j);
      array<int,3>a={perm[T[j][0]],perm[T[j][1]],perm[T[j][2]]}; sort(a.begin(),a.end()); j=id[a];} orb.push_back(v);}
  int m=orb.size(); osz.assign(m,0); oq.assign(m,{}); closing.assign(m,{}); room.assign(Q.size(),3);
  for(int i=0;i<m;i++){osz[i]=orb[i].size();}
  for(int q=0;q<(int)Q.size();q++){ map<int,int> c; for(int t:Q[q]) c[o[t]]++; for(auto&p:c) oq[p.first].push_back({q,p.second}); closing[c.rbegin()->first].push_back(q);}
  cnt=0; rec(0,0,3*Q.size()); return cnt;
}
int main(int c,char**v){ k=atoi(v[1]);L=atoi(v[2]); per=k-3; bye.assign(200,0);
  // colex order of triples
  for(int d=2;d<k;d++)for(int b=1;b<d;b++)for(int a=0;a<b;a++)T.push_back({a,b,d});
  for(int s=0;s<(1<<k);s++) if(__builtin_popcount(s)==4){vector<int> q; for(int i=0;i<(int)T.size();i++) if((s>>T[i][0]&1)&&(s>>T[i][1]&1)&&(s>>T[i][2]&1)) q.push_back(i); Q.push_back(q);}
  ll f=1; for(int i=2;i<=k;i++) f*=i; __int128 sum=0; 
  function<void(int,int,vector<int>)> part=[&](int left,int mx,vector<int> p){
    if(!left){ vector<int> perm(k); int s=0; ll z=1; map<int,int> mu; for(int l:p){for(int j=0;j<l;j++)perm[s+j]=s+(j+1)%l; s+=l; z*=l; mu[l]++;} for(auto&x:mu) for(int j=2;j<=x.second;j++) z*=j;
      fill(bye.begin(),bye.end(),0); ll fx=fixedCount(perm); sum+=(__int128)fx*(f/z); printf("type"); for(int l:p)printf(" %d",l); printf(": class size %lld, fixed %lld",f/z,fx);
      if((int)p.size()==k){printf(" | labelled by edges:"); for(int e=0;e<200;e++) if(bye[e]) printf(" %d:%lld",e,bye[e]);} puts(""); fflush(stdout); return;}
    for(int l=min(left,mx);l>=1;l--){auto q=p;q.push_back(l);part(left-l,l,q);} };
  part(k,k,{}); printf("k=%d L=%d classes = %lld remainder %lld\n",k,L,(ll)(sum/f),(ll)(sum%f)); }
