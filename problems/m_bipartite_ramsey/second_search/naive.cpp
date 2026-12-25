// Naive last step. For a 7-point system x7 (35 digits, multiplicity<=2 else skipped): every l(ab) in 0..2 with the 35
// inequalities only. A leaf is tested if n>=A and 4(n-A)+A<=112. No degree, parity, room or counting pruning.
// Existence of n-A 4-sets: own solver, fixed order of the 4-sets, a triple is settled when its last 4-set has passed.
// usage: naive n file [part parts] [print]   prints every x (56 digits, combinations order) that extends, with flag least-degree
#include <bits/stdc++.h>
using namespace std; typedef long long ll;
int n; int T8[56][3],id8[8][8][8],P[70][4],Pm[70][4]; vector<int> closeAt[70]; int lastP[56];
int id7[7][7][7]; vector<array<int,2>> pr; ll leaves,tested,ext,extLeast,snodes; bool pr_;
int room[56],lim[70];
bool solve(int i,int more,int waste){ snodes++;
  if(more==0) return true;            // enough 4-sets chosen, all constraints respected
  if(i==70) return false;
  int m=min(lim[i],more); for(int j=0;j<4;j++) m=min(m,room[P[i][j]]);
  for(int z=m;z>=0;z--){ for(int j=0;j<4;j++) room[P[i][j]]-=z;
    int w=waste; for(int t:closeAt[i]) w-=room[t];
    bool r= w>=0 && solve(i+1,more-z,w);
    for(int j=0;j<4;j++) room[P[i][j]]+=z; if(r) return true; }
  return false; }
int x[56]; int l[7][7]; int m7[7][7][7],E;
int mapT[35]; 
void leaf(){ leaves++; int A=0; for(int i=0;i<56;i++) A+=x[i];
  if(A>n||A+4*(n-A)>112) return; tested++;
  for(int t=0;t<56;t++) room[t]=2-x[t];
  for(int p=0;p<70;p++){lim[p]=3; for(int j=0;j<4;j++) lim[p]-=x[P[p][j]]; if(lim[p]<0) abort();}
  if(!solve(0,n-A,112-A-4*(n-A))) return;
  int d[8]={0}; for(int t=0;t<56;t++) for(int j=0;j<3;j++) d[T8[t][j]]+=x[t];
  bool least=true; for(int v=0;v<7;v++) if(d[v]<d[7]) least=false;
  ext++; extLeast+=least; if(pr_&&least){ for(int t=0;t<56;t++) putchar('0'+x[t]); puts("");} }
void rec(int i){ if(i==21){leaf();return;}
  int a=pr[i][0],b=pr[i][1];
  for(int z=0;z<=2;z++){ bool ok=true; for(int c=0;c<a;c++) if(m7[c][a][b]+l[c][a]+l[c][b]+z>3) ok=false; if(!ok) break;
    l[a][b]=z; x[id8[a][b][7]]=z; rec(i+1);} l[a][b]=0; x[id8[a][b][7]]=0; }
int main(int c,char**v){ n=atoi(v[1]); int part=c>4?atoi(v[3]):0,parts=c>4?atoi(v[4]):1; pr_=c>5;
  int k=0; for(int a=0;a<8;a++)for(int b=a+1;b<8;b++)for(int d=b+1;d<8;d++){T8[k][0]=a;T8[k][1]=b;T8[k][2]=d;id8[a][b][d]=k++;}
  k=0; for(int a=0;a<8;a++)for(int b=a+1;b<8;b++)for(int d=b+1;d<8;d++)for(int e=d+1;e<8;e++){int q[4]={id8[a][b][d],id8[a][b][e],id8[a][d][e],id8[b][d][e]};for(int j=0;j<4;j++){P[k][j]=q[j];lastP[q[j]]=k;}k++;}
  for(int t=0;t<56;t++) closeAt[lastP[t]].push_back(t);
  for(int b=1;b<7;b++)for(int a=0;a<b;a++) pr.push_back({a,b});
  ifstream f(v[2]); string s; int ln=0,done=0; time_t t0=time(0);
  while(f>>s){ if(ln++%parts!=part) continue; if(s.find('3')!=string::npos) continue; memset(x,0,sizeof x); memset(l,0,sizeof l); memset(m7,0,sizeof m7);
    int i=0; for(int a=0;a<7;a++)for(int b=a+1;b<7;b++)for(int d=b+1;d<7;d++){m7[a][b][d]=s[i]-'0'; x[id8[a][b][d]]=s[i++]-'0';}
    rec(0); if(++done%200==0) fprintf(stderr,"%d classes, leaves %lld tested %lld ext %lld least %lld snodes %lld, %lds\n",done,leaves,tested,ext,extLeast,snodes,(long)(time(0)-t0)); }
  fprintf(stderr,"END n=%d classes %d leaves %lld tested %lld extend %lld (least-degree %lld) snodes %lld %lds\n",n,done,leaves,tested,ext,extLeast,snodes,(long)(time(0)-t0)); }
