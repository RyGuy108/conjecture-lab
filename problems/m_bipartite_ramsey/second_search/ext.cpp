// ext k N mode in out : extend every k-point configuration C (listed in `in`) by one new point,
// producing all (k+1)-point configurations D with |D|>=N in which C is a k-subset of maximum size.
// mode 0: write canonical, duplicate-free list. mode 1: just count / print solutions (no canon).
// A config: values x_T (3-sets, lex order) then y_P (4-sets, lex order), digits 0..2.
// Constraints: x_T+sum_{P>T}y_P<=2 ; y_P+sum_{T<P}x_T<=3.
#include <bits/stdc++.h>
using namespace std; typedef unsigned char u8; typedef long long ll;
struct Tab{int k;vector<array<int,3>>T;vector<array<int,4>>P;map<int,int>id; int n;
 Tab(int k):k(k){for(int a=0;a<k;a++)for(int b=a+1;b<k;b++)for(int c=b+1;c<k;c++){id[1<<a|1<<b|1<<c]=T.size();T.push_back({a,b,c});}
  for(int a=0;a<k;a++)for(int b=a+1;b<k;b++)for(int c=b+1;c<k;c++)for(int d=c+1;d<k;d++){id[1<<a|1<<b|1<<c|1<<d]=T.size()+P.size();P.push_back({a,b,c,d});}n=T.size()+P.size();}
 vector<int> masks()const{vector<int>m;for(auto&t:T)m.push_back(1<<t[0]|1<<t[1]|1<<t[2]);for(auto&p:P)m.push_back(1<<p[0]|1<<p[1]|1<<p[2]|1<<p[3]);return m;}};
struct Canon{int n;vector<vector<u8>>pm;
 Canon(const Tab&t){n=t.n;vector<int>p(t.k);iota(p.begin(),p.end(),0);auto ms=t.masks();do{vector<u8>v(n);for(int i=0;i<n;i++){int m=0;for(int j=0;j<t.k;j++)if(ms[i]>>j&1)m|=1<<p[j];v[i]=t.id.at(m);}pm.push_back(v);}while(next_permutation(p.begin(),p.end()));}
 string can(const string&s,ll*aut=0){string b=s;ll a=0;for(auto&v:pm){int c=0,i=0;for(;i<n;i++){char q=s[v[i]];if(q!=b[i]){c=q>b[i]?1:-1;break;}}
   if(c==0)a++; else if(c>0){for(;i<n;i++)b[i]=s[v[i]];a=1;}}if(aut)*aut=a;return b;}};
int k,N,mode;Tab *A,*B;Canon*cn;unordered_set<string>out;ll sols=0,nodes=0;ofstream fo;
// link variables
int nv;struct V{int type,a[3];};vector<V>vars; vector<int>vmask; int np,nt;
int pid[8][8];int cs[128];// constraint slack: pairs 0..np-1, tri np..np+nt-1, avoid-u np+nt..+k-1
vector<vector<int>>vc; vector<int>ub; int cntleft[128]; // number of undecided vars in constraint
int val[64]; string Cst; int need;
int sumP,sumT,sumU; // sums of slacks of constraints that still have undecided vars
int wa,wb,wd; vector<int> outpos;
void emit(){sols++;string s(B->n,'0');auto&im=B->id; static vector<int> om=A->masks();for(int i=0;i<A->n;i++)s[im[om[i]]]=Cst[i];for(int i=0;i<nv;i++)s[outpos[i]]='0'+val[i];
 if(mode==0){string c=cn->can(s);if(out.insert(c).second){}}else {if(sols<=20)fo<<s<<"\n"<<flush;}}
void dfs(int d,int got){nodes++;
 if(d==nv){if(got>=need)emit();return;}
 int r=need-got; if(r>0){ if(wa*sumP+wb*sumT<r*wd)return; if(sumU<r*(k-3))return;}
 int m=ub[d];for(int c:vc[d])m=min(m,cs[c]);
 int oP=sumP,oT=sumT,oU=sumU;
 for(int v=m;v>=0;v--){val[d]=v;
  for(int c:vc[d]){int&S=c<np?sumP:c<np+nt?sumT:sumU;cntleft[c]--;cs[c]-=v;S-=v;if(!cntleft[c])S-=cs[c];}
  dfs(d+1,got+v);
  for(int c:vc[d]){cntleft[c]++;cs[c]+=v;}
  sumP=oP;sumT=oT;sumU=oU;}
}
int main(int c,char**v){k=atoi(v[1]);N=atoi(v[2]);mode=atoi(v[3]);ifstream fi(v[4]);if(string(v[5])!="-")fo.open(v[5]);int lo=c>6?atoi(v[6]):0,hi=c>7?atoi(v[7]):1<<30;
 A=new Tab(k);B=new Tab(k+1);if(mode==0)cn=new Canon(*B);np=0;for(int j=0;j<k;j++)for(int i=0;i<j;i++)pid[i][j]=np++;nt=A->T.size();
 // dual: a*pair+b*tri with x: a+(k-2)b=1 ; y: 3a+b=1  => b=2/(3k-7), a=(k-3)/(3k-7)
 wd=3*k-7;wb=2;wa=k-3;
 for(int j=0;j<k;j++){for(int i=0;i<j;i++)vars.push_back({0,{i,j,-1}});for(int i=0;i<j;i++)for(int h=0;h<i;h++)vars.push_back({1,{h,i,j}});}
 nv=vars.size();vc.resize(nv);ub.assign(nv,2);
 vector<int>am=A->masks();
 for(int i=0;i<nv;i++){auto&w=vars[i];int m=0;if(w.type==0){m=1<<w.a[0]|1<<w.a[1];vc[i].push_back(pid[w.a[0]][w.a[1]]);for(int t=0;t<nt;t++)if((am[t]&m)==m)vc[i].push_back(np+t);}
  else{m=1<<w.a[0]|1<<w.a[1]|1<<w.a[2];vc[i]={pid[w.a[0]][w.a[1]],pid[w.a[0]][w.a[2]],pid[w.a[1]][w.a[2]],np+A->id[m]};}
  for(int u=0;u<k;u++)if(!(m>>u&1))vc[i].push_back(np+nt+u);vmask.push_back(m);outpos.push_back(B->id[m|1<<k]);}
 string s;int ln=0;while(fi>>s){int id=ln++;if(id<lo||id>=hi)continue;Cst=s;int M=0;for(char q:s)M+=q-'0';need=N-M;
  memset(cntleft,0,sizeof cntleft);for(int i=0;i<nv;i++)for(int q:vc[i])cntleft[q]++;
  for(int i=0;i<np;i++)cs[i]=2;for(int t=0;t<nt;t++)cs[np+t]=3-(s[t]-'0');
  for(int u=0;u<k;u++){int w=0;for(int i=0;i<A->n;i++)if(!(am[i]>>u&1))w+=s[i]-'0';cs[np+nt+u]=M-w;}
  for(int i=0;i<nv;i++)if(vars[i].type==1){int t=A->id[vmask[i]];int l=s[t]-'0';for(int p=nt;p<A->n;p++)if((am[p]&am[t])==am[t])l+=s[p]-'0';ub[i]=2-l;}
  sumP=sumT=sumU=0;for(int i=0;i<np;i++)sumP+=cs[i];for(int i=0;i<nt;i++)sumT+=cs[np+i];for(int i=0;i<k;i++)sumU+=cs[np+nt+i];
  ll n0=nodes,s0=sols;dfs(0,0);
  if(mode==1){fprintf(stderr,"cfg %d M=%d need=%d nodes=%lld sols=%lld\n",id,M,need,nodes-n0,sols-s0);}
 }
 map<int,ll>h;__int128 lab=0;map<int,ll>labh;ll f=1;for(int i=2;i<=k+1;i++)f*=i;
 for(auto&q:out){int M=0;for(char ch:q)M+=ch-'0';ll a;cn->can(q,&a);h[M]++;labh[M]+=f/a;fo<<q<<"\n";}
 printf("k=%d->%d N=%d parents=%d nodes=%lld labelled-sols=%lld unique=%zu\n",k,k+1,N,ln,nodes,sols,out.size());
 for(auto&q:h)printf(" size %d: %lld classes, %lld labelled\n",q.first,q.second,labh[q.first]);
}
