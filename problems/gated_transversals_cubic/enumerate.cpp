// usage: enumr mgfile maxorder ; strong pass then p-insertion for non-strong ones
#include <bits/stdc++.h>
using namespace std;
struct G{int n=0;vector<array<int,2>>E;};
static int unit(G&g,char c,int&i,int&o){int n=g.n;
 if(c=='p'){i=o=n;g.n+=1;}
 else if(c=='t'){i=n;o=n+1;g.E.push_back({n,n+1});g.E.push_back({n,n+2});g.E.push_back({n+1,n+2});g.n+=3;}
 else {i=n;o=n+3;for(auto e:{array<int,2>{0,1},{0,2},{1,2},{1,3},{2,3}})g.E.push_back({n+e[0],n+e[1]});g.n+=4;}
 return 0;}
static void link(G&g,int a,int b,const string&w){int last=a;for(char c:w){int i,o;unit(g,c,i,o);g.E.push_back({last,i});last=o;}g.E.push_back({last,b});}
struct Sol{int n;vector<vector<int>>A,D;vector<int>ord,col;bool strong;const int T[3]={3,3,4};
 vector<int>p,par,sz;long nodes;long lim;
 int find(int x,int&q){q=0;while(p[x]!=x){q^=par[x];x=p[x];}return x;}
 bool rec(int i,int used){ if(++nodes>lim)return false; if(i==n)return true;int v=ord[i];
  for(int k:{3,0,1,2}){
   if(k==1&&!(used&3))continue; // A,B symmetric
   if(k<3){bool ok=true;for(int j=0;j<i;j++)if(col[ord[j]]==k&&D[v][ord[j]]<=T[k]){ok=false;break;}if(!ok)continue;
     col[v]=k;if(rec(i+1,used|(k==0?1:0)|(k==1?2:0)))return true;col[v]=-1;}
   else{ // union
     vector<int>und;bool ok=true;for(int y:A[v])if(col[y]==3){int a,b;int rv=find(v,a),ry=find(y,b);
        if(rv==ry){if(strong||a==b){ok=false;break;}}
        else{if(sz[rv]>sz[ry])swap(rv,ry);p[rv]=ry;par[rv]=a^b^1;sz[ry]+=sz[rv];und.push_back(rv);}}
     if(ok){col[v]=3;if(rec(i+1,used))return true;col[v]=-1;}
     while(und.size()){int r=und.back();und.pop_back();sz[p[r]]-=sz[r];p[r]=r;par[r]=0;}
   }}
  return false;}
 int solve(const G&g,bool s,long limit=2000000000L){n=g.n;strong=s;lim=limit;nodes=0;A.assign(n,{});for(auto e:g.E){A[e[0]].push_back(e[1]);A[e[1]].push_back(e[0]);}
  D.assign(n,vector<int>(n,99));for(int s0=0;s0<n;s0++){auto&d=D[s0];d[s0]=0;vector<int>q{s0};for(size_t h=0;h<q.size();h++)for(int y:A[q[h]])if(d[y]==99){d[y]=d[q[h]]+1;q.push_back(y);}if(s0==0)ord=q;}
  assert((int)ord.size()==n);
  col.assign(n,-1);p.resize(n);iota(p.begin(),p.end(),0);par.assign(n,0);sz.assign(n,1);
  bool r=rec(0,0);if(!r&&nodes>lim)return -1;return r;}
};
static string g6(const G&g){string s;s+=char(63+g.n);vector<vector<char>>M(g.n,vector<char>(g.n));for(auto e:g.E){assert(!M[e[0]][e[1]]&&e[0]!=e[1]);M[e[0]][e[1]]=M[e[1]][e[0]]=1;}
 int b=0,c=0;for(int j=1;j<g.n;j++)for(int i=0;i<j;i++){b=b*2+M[i][j];if(++c==6){s+=char(63+b);b=c=0;}}if(c)s+=char(63+(b<<(6-c)));return s;}
int main(int ac,char**av){ifstream f(av[1]);int maxo=atoi(av[2]);string line;Sol S;long tot=0,weak=0,ptot=0,maxn=0;map<int,long>byord;int idx=0;
 const vector<string>W={"","t","D","tt","DD","ttt"};
 while(getline(f,line)){istringstream is(line);int n,m;is>>n>>m;vector<array<int,2>>ed;vector<int>loops;vector<int>deg(n);
  vector<array<int,2>>nl;for(int i=0;i<m;i++){int a,b,c;is>>a>>b>>c;while(c--){if(a==b){loops.push_back(a);deg[a]+=2;}else{nl.push_back({a,b});deg[a]++;deg[b]++;}}}
  for(int d:deg)assert(d==3);
  int base=3*n+6*loops.size();idx++;if(base>maxo)continue;
  vector<int>c(nl.size(),0);
  auto build=[&](const vector<string>&w){G g;vector<array<int,3>>pt(n);vector<int>u(n,0);for(int v=0;v<n;v++){int i,o;int s=g.n;unit(g,'t',i,o);pt[v]={s,s+1,s+2};}
    for(int v:loops){link(g,pt[v][0],pt[v][1],"tt");u[v]=2;}
    for(size_t i=0;i<nl.size();i++){int a=nl[i][0],b=nl[i][1];int x=pt[a][u[a]++],y=pt[b][u[b]++];link(g,x,y,w[i]);}return g;};
  vector<string>w(nl.size());
  auto wt=[](const string&s){int r=0;for(char ch:s)r+=ch=='p'?1:ch=='t'?3:4;return r;};
  function<void(size_t,int)>pr=[&](size_t i,int left){ // p insertion
    if(i==nl.size()){G g=build(w);ptot++;byord[g.n];int r=S.solve(g,false);if(r!=1){byord[g.n]++;cout<<"BAD "<<g.n<<" H"<<n<<"#"<<idx<<" ";for(auto&x:w)cout<<(x.empty()?"-":x)<<",";cout<<" loops"<<loops.size()<<" "<<g6(g)<<" r="<<r<<endl;}return;}
    string o=w[i];vector<string>v={o};if(o=="")v={"","p"};if(o=="D")v={"D","Dp","pD"};if(o=="DD")v={"DD","DDp","pDD","DpD"};
    for(auto&x:v){int e=wt(x)-wt(o);if(e<=left){w[i]=x;pr(i+1,left-e);}}w[i]=o;};
  function<void(size_t,int)>go=[&](size_t i,int left){
    if(i==nl.size()){G g=build(w);tot++;int r=S.solve(g,true);maxn=max(maxn,S.nodes);if(r!=1){weak++;cout<<"weak "<<g.n<<" H"<<n<<"#"<<idx<<" ";for(auto&x:w)cout<<(x.empty()?"-":x)<<",";cout<<" loops"<<loops.size()<<" r="<<r<<endl;auto w2=w;pr(0,left);w=w2;}return;}
    for(auto&x:W){int e=wt(x);if(e<=left){w[i]=x;go(i+1,left-e);}}w[i]="";};
  go(0,maxo-base);
 }
 cout<<"total strong instances "<<tot<<" weak "<<weak<<" p-insertions tested "<<ptot<<" maxnodes "<<maxn<<endl;}
