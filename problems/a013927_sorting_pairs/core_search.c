// Fixed-target core search for OEIS A013927 (perfect-move rules, Corollary 5 of arXiv:2612.11309).
// Solution form: P1 + core + rev(P2), where rev is Lemma 9 time reversal (type s: same boundaries,
// target sigma(S2)) or time reversal + mirror (type r: boundary j -> n-j, target rho(S2)); S2 = P2(start).
// Pruning: for distinct values u<v, Sc(u,v) = sum over the 4 copy pairs of sgn(pos u - pos v) never
// increases under standard moves with x>y, so Sc(u,v) >= St(u,v) is necessary.
// usage: ./core n type(s|r) P1file P2file seed nodelimit(M) order(0 adj,1 rand,2 adj+rand,3 wave-long,4 wave-rand) [corelen check only=1]
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>
#define MAXN 48
int n,T,L,type; int lo[MAXN],hi[MAXN],st[MAXN]; int tlo[MAXN],thi[MAXN],tst[MAXN];
int D[MAXN+1][MAXN+1]; // D[u][v] (u<v): Scur - Starget >= 0
uint64_t Z[MAXN][MAXN+1][MAXN+1][3],H,HT;
#ifndef TB
#define TB (1u<<27)
#endif
uint64_t*tab; static uint64_t rng=88172645463325252ULL; static uint64_t xr(){rng^=rng<<13;rng^=rng>>7;rng^=rng<<17;return rng;}
int path[4000],depth=0; long long nodes=0,limit; int order=0; int p1[2000],np1=0,p2[2000],np2=0;
static int dead(uint64_t h){uint32_t k=(uint32_t)(h>>37)&(TB-1);for(int t=0;t<8;t++){uint64_t v=tab[(k+t)&(TB-1)];if(v==h)return 1;if(!v)return 0;}return 0;}
static void mark(uint64_t h){uint32_t k=(uint32_t)(h>>37)&(TB-1);for(int t=0;t<8;t++){uint64_t*v=&tab[(k+t)&(TB-1)];if(*v==h||!*v){*v=h;return;}}tab[k]=h;}
static inline uint64_t zp(int i){return Z[i][lo[i]][hi[i]][st[i]];}
static int legal(int i,int*nl,int*nh,int*ns,int*ml,int*mh,int*ms){
  int l=lo[i],h=hi[i],Lw=lo[i+1],Hh=hi[i+1];
  if(st[i]==2||st[i+1]==2) return 0; int x=h,y=Lw,z=l,w=Hh; if(x<=y) return 0;
  if(z<y||z>x||w<y||w>x) return 0; int sl=st[i],sr=st[i+1];
  if(z==x){ if(sl!=0) return 0; sl=1; } else if(sl==0) return 0;
  if(z==y){ if(y!=i+1) return 0; sl=2; }
  if(w==y){ if(sr!=0) return 0; sr=1; } else if(sr==0) return 0;
  if(w==x){ if(x!=i+2) return 0; sr=2; }
  *nl=y;*nh=z;*ns=sl;*ml=w;*mh=x;*ms=sr; return 1;}
// value-pair score change of a move: x moves right past y; pairs (x,y)-2,(z,y)-1,(x,w)-1,(z,x)-1,(y,w)-1 (distinct values only)
static inline void dch(int a,int b,int d){ if(a==b) return; if(a<b) D[a][b]+=d; else D[b][a]+=d; }
static inline int dget(int a,int b){ return a<b?D[a][b]:D[b][a]; }
static int moveok(int i){ // check pruning before applying (pair D must stay >=0), st must stay <= target
  int x=hi[i],y=lo[i+1],z=lo[i],w=hi[i+1];
  // collect decrements per value pair
  int need[5][3]={{x,y,2},{z,y,1},{x,w,1},{z,x,1},{y,w,1}};
  for(int a=0;a<5;a++){int u=need[a][0],v=need[a][1]; if(u==v) continue; int tot=0;
    for(int b=0;b<5;b++){int u2=need[b][0],v2=need[b][1]; if((u2==u&&v2==v)||(u2==v&&v2==u)) tot+=need[b][2];}
    if(dget(u,v)<tot) return 0;}
  return 1;}
static void doapply(int i,int a,int b,int c,int d,int e,int f,int sign){
  int x=hi[i],y=lo[i+1],z=lo[i],w=hi[i+1];
  if(sign>0){dch(x,y,-2);dch(z,y,-1);dch(x,w,-1);dch(z,x,-1);dch(y,w,-1);}
  H^=zp(i)^zp(i+1); lo[i]=a;hi[i]=b;st[i]=c;lo[i+1]=d;hi[i+1]=e;st[i+1]=f; H^=zp(i)^zp(i+1);}
static void undo(int i,int*o,uint64_t oh){ // restore and add back D
  lo[i]=o[0];hi[i]=o[1];st[i]=o[2];lo[i+1]=o[3];hi[i+1]=o[4];st[i+1]=o[5];H=oh;
  int x=hi[i],y=lo[i+1],z=lo[i],w=hi[i+1]; dch(x,y,2);dch(z,y,1);dch(x,w,1);dch(z,x,1);dch(y,w,1);}
int stok(int c,int i){ return c<=tst[i]; }
int search(){
  if(depth==L) return H==HT;
  if(++nodes>limit) return -1;
  if(dead(H)) return 0;
  int mv[MAXN],k=0;
  for(int i=0;i<n-1;i++){int a,b,c,d,e,f; if(legal(i,&a,&b,&c,&d,&e,&f)&&stok(c,i)&&stok(f,i+1)&&moveok(i)) mv[k++]=i;}
  int key[MAXN];
  if(depth>0&&order!=1){int last=path[depth-1]; for(int j=0;j<k;j++){int i=mv[j];int d1=abs(i-(last-1)),d2=abs(i-(last+1));int d=d1<d2?d1:d2; key[j]=d*64+(order==2?(int)(xr()%64):0);}
    for(int a=1;a<k;a++){int kv=key[a],mm=mv[a],b=a-1;while(b>=0&&key[b]>kv){key[b+1]=key[b];mv[b+1]=mv[b];b--;}key[b+1]=kv;mv[b+1]=mm;}}
  else {for(int j=k-1;j>0;j--){int r=xr()%(j+1);int t=mv[j];mv[j]=mv[r];mv[r]=t;}}
  for(int j=0;j<k;j++){int i=mv[j];int a,b,c,d,e,f;legal(i,&a,&b,&c,&d,&e,&f);
    int o[6]={lo[i],hi[i],st[i],lo[i+1],hi[i+1],st[i+1]};uint64_t oh=H;
    doapply(i,a,b,c,d,e,f,1); path[depth++]=i;
    int r=search(); depth--; undo(i,o,oh); if(r) return r;}
  mark(H); return 0;}

static int stp(int i,int*o,uint64_t*oh){int a,b,c,d,e,f; if(i<0||i>=n-1) return 0; if(!(legal(i,&a,&b,&c,&d,&e,&f)&&stok(c,i)&&stok(f,i+1)&&moveok(i))) return 0;
  o[0]=lo[i];o[1]=hi[i];o[2]=st[i];o[3]=lo[i+1];o[4]=hi[i+1];o[5]=st[i+1];*oh=H; doapply(i,a,b,c,d,e,f,1); path[depth++]=i; return 1;}
static void unstp(int i,int*o,uint64_t oh){ depth--; undo(i,o,oh); }
int wsearch(){
  if(depth==L) return H==HT;
  if(++nodes>limit) return -1;
  if(dead(H)) return 0;
  int cd[4*MAXN*MAXN][3],k=0; int ob[MAXN][6]; uint64_t ohb[MAXN];
  for(int b=0;b<n-1;b++){ int m=0; for(int i=b;i>=0&&depth<L;i--){ if(!stp(i,ob[m],&ohb[m])) break; m++; cd[k][0]=0;cd[k][1]=i;cd[k][2]=b;k++; }
    while(m>0){ m--; unstp(b-m,ob[m],ohb[m]); } }
  for(int a=0;a<n-1;a++){ int m=0; for(int i=a;i<n-1&&depth<L;i++){ if(!stp(i,ob[m],&ohb[m])) break; m++; if(i>a){cd[k][0]=1;cd[k][1]=a;cd[k][2]=i;k++;} }
    while(m>0){ m--; unstp(a+m,ob[m],ohb[m]); } }
  int key[4*MAXN*MAXN],idx[4*MAXN*MAXN];
  for(int j=0;j<k;j++){int len=cd[j][2]-cd[j][1]+1; idx[j]=j; key[j]= order==3? -len*1000+(int)(xr()%1000) : order==5 ? len*1000+(int)(xr()%1000) : (int)(xr()%100000);}
  for(int a=1;a<k;a++){int v=idx[a],b=a-1;while(b>=0&&key[idx[b]]>key[v]){idx[b+1]=idx[b];b--;}idx[b+1]=v;}
  for(int jj=0;jj<k;jj++){int j=idx[jj]; int m=0,ok=1; int len=cd[j][2]-cd[j][1]+1;
    for(int t=0;t<len;t++){ int i= cd[j][0]==0? cd[j][2]-t : cd[j][1]+t; if(!stp(i,ob[m],&ohb[m])){ok=0;break;} m++; }
    int r= ok? wsearch() : 0;
    while(m>0){ m--; int i= cd[j][0]==0? cd[j][2]-m : cd[j][1]+m; unstp(i,ob[m],ohb[m]); }
    if(r) return r; }
  mark(H); return 0; }
static int readmv(const char*fn,int*arr){FILE*fp=fopen(fn,"r");int c=0,b;if(!fp)return 0;while(fscanf(fp,"%d",&b)==1)arr[c++]=b-1;fclose(fp);return c;}
static int run(int*mvs,int cnt){for(int k=0;k<cnt;k++){int i=mvs[k],a,b,c,d,e,f;if(!legal(i,&a,&b,&c,&d,&e,&f)){fprintf(stderr,"prefix illegal at %d\n",k);return 0;}doapply(i,a,b,c,d,e,f,0);}return 1;}
static void reset(){H=0;for(int i=0;i<n;i++){lo[i]=hi[i]=n-i;st[i]=0;H^=zp(i);}}
static int S(int*plo,int*phi,int u,int v){ // sum sgn(pos u - pos v) over copies
  int pu[2],pv[2],cu=0,cv=0; for(int i=0;i<n;i++){ if(plo[i]==u)pu[cu++]=i; if(phi[i]==u)pu[cu++]=i; if(plo[i]==v)pv[cv++]=i; if(phi[i]==v)pv[cv++]=i;}
  int s=0; for(int a=0;a<2;a++)for(int b=0;b<2;b++){int d=pu[a]-pv[b]; s+=(d>0)-(d<0);} return s;}

typedef struct{unsigned char lo[MAXN],hi[MAXN],st[MAXN];} St;
static void ld(St*q){for(int i=0;i<n;i++){lo[i]=q->lo[i];hi[i]=q->hi[i];st[i]=q->st[i];}}
static void sv(St*q){for(int i=0;i<n;i++){q->lo[i]=lo[i];q->hi[i]=hi[i];q->st[i]=st[i];}}
static int Sv(int u,int v){return S(lo,hi,u,v);}
static void setD(){for(int u=1;u<=n;u++)for(int v=u+1;v<=n;v++) D[u][v]=Sv(u,v)-S(tlo,thi,u,v);}
static uint64_t hcur(){uint64_t h=0;for(int i=0;i<n;i++)h^=zp(i);return h;}
static uint64_t hsig(){uint64_t h=0;for(int i=0;i<n;i++){h^=Z[i][n+1-hi[i]][n+1-lo[i]][2-st[i]];}return h;}
int bfsmode(long cap,int maxl){
  St*cur=malloc(sizeof(St)*cap),*nx=malloc(sizeof(St)*cap); long nc=1,nn; sv(&cur[0]);
  long HS=1L<<26; uint64_t*ht=malloc(8*HS);
  for(int l=1;l<=maxl;l++){ memset(ht,0,8*HS); nn=0; long gen=0;
    for(long k=0;k<nc;k++){ ld(&cur[k]); setD();
      for(int i=0;i<n-1;i++){int a,b,c,d,e,f; if(!(legal(i,&a,&b,&c,&d,&e,&f)&&stok(c,i)&&stok(f,i+1)&&moveok(i))) continue;
        int o[6]={lo[i],hi[i],st[i],lo[i+1],hi[i+1],st[i+1]}; uint64_t oh=H;
        doapply(i,a,b,c,d,e,f,1); uint64_t h=hcur(); gen++;
        long p=h&(HS-1); while(ht[p]&&ht[p]!=h) p=(p+1)&(HS-1);
        if(!ht[p]){ ht[p]=h; if(nn<cap) sv(&nx[nn++]); else { long r=xr()%gen; if(r<cap) sv(&nx[r]); } }
        undo(i,o,oh); } }
    St*t=cur;cur=nx;nx=t;nc=nn; fprintf(stderr,"layer %d size %ld gen %ld\n",l,nc,gen); if(!nc) return 0; }
  return 0; }
int main(int argc,char**argv){
  n=atoi(argv[1]); type=argv[2][0]=='r'; np1=readmv(argv[3],p1); np2=readmv(argv[4],p2);
  rng^=(uint64_t)atoll(argv[5])*0x9E3779B97F4A7C15ULL; limit=(long long)(atof(argv[6])*1e6); order=atoi(argv[7]);
  T=(n*(2*n-1)+2)/3; if(n%3==1){fprintf(stderr,"n=1 mod 3: bound needs extra defect, unsupported\n");return 2;}
  for(int a=0;a<MAXN;a++)for(int b=0;b<=MAXN;b++)for(int c=0;c<=MAXN;c++)for(int d=0;d<3;d++)Z[a][b][c][d]=xr()|1;
  L=T-np1-np2; if(L<0){fprintf(stderr,"prefixes too long\n");return 2;}
  reset(); if(!run(p2,np2)) return 3;
  for(int i=0;i<n;i++){ int k=type? n-1-i : i; // target pile i
    if(type){ tlo[i]=lo[k]; thi[i]=hi[k]; } else { tlo[i]=n+1-hi[k]; thi[i]=n+1-lo[k]; } tst[i]=2-st[k]; }
  reset(); if(!run(p1,np1)) return 3;
  int bad=0; for(int i=0;i<n;i++) if(st[i]>tst[i]) bad=1;
  for(int u=1;u<=n;u++)for(int v=u+1;v<=n;v++){ D[u][v]=S(lo,hi,u,v)-S(tlo,thi,u,v); if(D[u][v]<0) bad++; }
  long sumD=0; for(int u=1;u<=n;u++)for(int v=u+1;v<=n;v++) sumD+=D[u][v];
  HT=0; for(int i=0;i<n;i++) HT^=Z[i][tlo[i]][thi[i]][tst[i]];
  // events left: each st step costs 1/2 defect; sum D must equal 6L - (events)...: perfect move -6, event move -5 or -4
  int ev=0; for(int i=0;i<n;i++) ev+=tst[i]-st[i];
  fprintf(stderr,"n=%d T=%d |P1|=%d |P2|=%d core=%d rootviol=%d sumD=%d (6L-ev=%d)\n",n,T,np1,np2,L,bad,(int)sumD,6*L-ev);
  if(bad|| sumD!=6*L-ev){ fprintf(stderr,"root infeasible\n"); return 1; }
  if(argc>8){ if(atoi(argv[8])==2) bfsmode(atol(argv[9]),atoi(argv[10])); return 0; }
  tab=calloc(TB,8); clock_t t0=clock(); int r= order>=3? wsearch() : search();
  fprintf(stderr,"result=%d nodes=%lld time=%.1fs\n",r,nodes,(double)(clock()-t0)/CLOCKS_PER_SEC);
  if(r==1){ printf("%d %d\n",n,T); for(int k=0;k<np1;k++)printf("%d ",p1[k]+1); for(int k=0;k<L;k++)printf("%d ",path[k]+1);
    for(int k=np2-1;k>=0;k--) printf("%d ", type? n-1-p2[k] : p2[k]+1); printf("\n"); }
  return r==1?0:1; }
