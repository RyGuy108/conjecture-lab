// Second lower bound program, written separately from lower_a.cpp: states are memberships plus what is already forced
// (no guessed labels), starting windows are enumerated from 0/1 rows and tested by the definition.
// Usage: lower_b k s (claim: mean number of defects per column >= 2/s). Needs s >= 8 (window of at least 4 columns) and k <= 38.
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstddef>
#include <vector>
#include <map>
#include <unordered_map>
#include <algorithm>
using namespace std;
enum {Sf,Su,N0,Nf,Nu,N2}; // in S (left neighbour not private / private to it); outside S with 0, 1 (owner free / owner used), 2 known neighbours in S
typedef unsigned __int128 Key; typedef uint32_t u32; // six classes per row, base 6: 38 rows fit
int K,S,M;
inline int partner(int i,int x){int r=((i+x)%2!=0)?i+1:i-1; return (r<0||r>=K)?-1:r;}
// ---- starting windows: rows are bit masks of M columns, column number = X0 + bit
int X0;
struct Win{ // three consecutive rows r-1, r, r+1 (bits; missing rows are never asked for)
  int r; u32 up,me,dn;
  bool in(int i,int c)const{u32 w=i==r?me:i<r?up:dn; return w>>c&1;}
  // status of vertex (i,c) outside S as seen from its neighbour in S at column cc of row ii: 1 private, 0 not private, -1 not visible
  int status(int i,int c)const{ int n=0; bool full=c>0&&c<M-1; if(c>0)n+=in(i,c-1); if(c<M-1)n+=in(i,c+1); int p=partner(i,X0+c); if(p>=0)n+=in(p,c); if(n>=2)return 0; return full?1:-1;}
  bool good()const{ // row r shows no violation and no defect
    for(int c=0;c<M;c++){ int p=partner(r,X0+c); bool full=c>0&&c<M-1;
      if(!in(r,c)){ int n=(c>0&&in(r,c-1))+(c<M-1&&in(r,c+1))+(p>=0&&in(p,c)); if(n==3)return false; if(full&&n==0)return false; continue;}
      if(p<0)return false; if(in(p,c)||(c>0&&in(r,c-1))||(c<M-1&&in(r,c+1)))return false;
      int pr=0,unk=!full; int q=status(p,c); pr+=q==1;unk+=q<0; if(c>0){q=status(r,c-1);pr+=q==1;unk+=q<0;} if(c<M-1){q=status(r,c+1);pr+=q==1;unk+=q<0;}
      if(pr>1||(pr==0&&!unk))return false; }
    return true;}
  int endclass()const{ int c=M-1; int p=partner(r,X0+c);
    if(in(r,c)) return (!in(r,c-1)&&status(r,c-1)==1)?Su:Sf;
    int n=in(r,c-1)+(p>=0&&in(p,c)); if(n==0)return N0; if(n==2)return N2; if(!in(r,c-1))return Nf;
    bool used=!in(r,c-2)&&status(r,c-2)==1; int w=partner(r,X0+c-1); if(w>=0&&!in(w,c-1)&&status(w,c-1)==1)used=true; return used?Nu:Nf; }
};
Key P[40];
typedef map<pair<u32,u32>,vector<Key>> Part; // (row last tested, next row) -> classes of the tested rows
void uniq(vector<Key>&v){sort(v.begin(),v.end());v.erase(unique(v.begin(),v.end()),v.end());}
Part sweep(int from,int stop,int dir,const vector<u32>&rows){ // tests rows from, from+dir, ..., up to but not including stop; keeps row `stop`
  Part cur; for(u32 a:rows)cur[{0,a}]={0};  // key (previous row, current row)
  for(int r=from;r!=stop;r+=dir){ Part nx; bool last=(r+dir<0||r+dir>=K);
    for(auto&e:cur){ for(u32 b:rows){ if(last&&b)break; Win w; w.r=r;w.me=e.first.second; if(dir>0){w.up=e.first.first;w.dn=b;}else{w.dn=e.first.first;w.up=b;}
        if(!w.good())continue; Key add=w.endclass()*P[r]; auto&t=nx[{e.first.second,b}]; for(Key z:e.second)t.push_back(z+add);} }
    for(auto&e:nx)uniq(e.second); cur.swap(nx);} return cur;}
const Key NONE=~(Key)0;
struct Hash{ vector<Key>k;vector<int16_t>v;size_t cnt=0; Hash(){k.assign(1<<16,NONE);v.assign(1<<16,0);}
  size_t find(Key x)const{size_t m=k.size()-1,i=(size_t)((((uint64_t)x^((uint64_t)(x>>64)*0x9E3779B97F4A7C15ull))*11400714819323198485ull)>>20)&m;while(k[i]!=NONE&&k[i]!=x)i=(i+1)&m;return i;}
  bool relax(Key x,int val){ size_t i=find(x); if(k[i]==x){if(v[i]<=val)return false;v[i]=val;return true;}
    if(cnt*2>k.size()){ vector<Key>ok(k.size()*2,NONE);vector<int16_t>ov(k.size()*2,0);ok.swap(k);ov.swap(v);for(size_t j=0;j<ok.size();j++)if(ok[j]!=NONE){size_t q=find(ok[j]);k[q]=ok[j];v[q]=ov[j];} i=find(x);}
    k[i]=x;v[i]=val;cnt++;return true;} };
Hash H[2]; vector<Key> nxt; int lowv=0;
struct Step{ int st[40],b[40],x; Hash*to;
  // everything about row j when column x+1 is added; returns cost or -1, sets class
  int fin(int j,int&cls){ int c=0,px=partner(j,x),qx=partner(j,x+1),l=st[j]; bool pin=px>=0&&st[px]<=Su, qin=qx>=0&&b[qx];
    if(l>=N0){ if(l==N0&&!b[j])return -1; if(l==Nf||l==Nu){ if(pin){if(!b[j]&&st[px]==Su)return -1;} else if(!b[j]){if(l==Nu)return -1;} else if(l==Nf)c+=1; } if(l==N2&&b[j])c+=1; }
    else { bool used=l==Su||(px>=0&&(st[px]==Nf||st[px]==Nu)&&!b[px]); if(b[j])c+=2+!used; else if(qin){cls=N2;c+=!used;} else cls=used?Nu:Nf; }
    if(b[j]){cls=l==N0?Su:Sf; if(qx<0)c++; if(qin&&qx<j)c+=2;} else if(l>=N0)cls=qin?Nf:N0;
    return c;}
  void go(int i,int val,Key key){ // rows < i chosen, rows < i-1 finished
    if(i==K){ int cl=0,c=fin(K-1,cl); if(c<0)return; val+=S*c; if(val>=0)return; key+=cl*P[K-1]; if(to->relax(key,val)){nxt.push_back(key);if(val<lowv)lowv=val;} return;}
    for(int z=0;z<2;z++){ b[i]=z; if(i==0){go(1,val,key);continue;} int cl=0,c=fin(i-1,cl); if(c<0)continue; int nv=val+S*c; if(nv>=0)continue; go(i+1,nv,key+cl*P[i-1]); } }
};
int main(int argc,char**argv){ K=atoi(argv[1]);S=atoi(argv[2]);M=S/2; if(M<4||K>38||K<2){puts("out of range");return 2;}
  P[0]=1;for(int i=1;i<39;i++)P[i]=6*P[i-1];
  vector<u32> rows; for(u32 a=0;a<(1u<<M);a++)if(!(a&(a>>1)))rows.push_back(a);
  vector<Key> work[2]; lowv=-2*M;
  for(X0=0;X0<2;X0++){ int h=K/2; Part A=sweep(0,h,1,rows),B=sweep(K-1,h-1,-1,rows); int q=(X0+M)%2; size_t na=0,nb=0;
    for(auto&e:A)na+=e.second.size(); for(auto&e:B)nb+=e.second.size();
    for(auto&e:A){auto it=B.find({e.first.second,e.first.first}); if(it==B.end())continue; for(Key a:e.second)for(Key b:it->second)if(H[q].relax(a+b,-2*M))work[q].push_back(a+b);}
    printf("B k=%d s=%d start column parity %d: %zu + %zu half windows, %zu end states\n",K,S,X0,na,nb,work[q].size());fflush(stdout);}
  int rounds=0; while(!work[0].empty()||!work[1].empty()){ rounds++; vector<Key> nw[2];
    for(int p=0;p<2;p++){ nxt.clear(); Step z; z.x=p-1+2; z.to=&H[1-p]; // states in H[p] have next column of parity p
      for(Key a:work[p]){ int val=H[p].v[H[p].find(a)]-2; Key t=a; for(int i=0;i<K;i++){z.st[i]=t%6;t/=6;} z.go(0,val,0);} uniq(nxt); nw[1-p]=nxt; }
    work[0].swap(nw[0]);work[1].swap(nw[1]);
    if(lowv<-30*S){printf("B k=%d s=%d NOT CERTIFIED (value %d)\n",K,S,lowv);return 1;} }
  printf("B k=%d s=%d CERTIFIED states %zu %zu least value %d rounds %d\n",K,S,H[0].cnt,H[1].cnt,lowv,rounds); }
