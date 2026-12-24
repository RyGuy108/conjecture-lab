/* sg s secs seed Thi Tlo iters dmp a tau pi outdir [stop]
   Annealing for split-block colourings (n = 85+s) invariant under the block map b -> a*b (mod 17).
   a a non-zero residue class; m = order of a. a a non-residue also swaps colours 2,3. tau=1: colours 0,1 are swapped by the map.
   pi: five digits, permutation of the positions of block 0. a=1: no symmetry.
   State: split blocks (orbits), their colour c, their independent triple of full blocks, one variable per (split x, thin block y, vertex p of y):
   which of u_x,w_x and which colour 0/1. Cost: number of 4-cycles in colours 0 and 1 (K4 are impossible by the lemma). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>
#include <time.h>
typedef uint64_t u64; typedef uint8_t u8;
static u64 rs; static inline u64 rnd(void){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return rs*2685821657736338717ULL;}
static inline int ri(int n){return (int)(((rnd()>>32)*(u64)n)>>32);} static inline double ur(void){return (rnd()>>11)*(1.0/9007199254740992.0);}
#define NV 102
typedef struct{ u8 P[2][NV][104]; u8 L[2][NV][24]; u8 dg[2][NV]; u8 EC[NV][104],RC[NV][104]; int cost;
  int sp[17]; int c[17]; int tr[17]; int in[17]; signed char v[17][17][6]; } St;
static St S,Best,Sv; static int BP[40000],bpos[2][NV*104],nb; /* pairs with >=2 common neighbours */
static inline void bin(int k,int u,int v){if(u<v){int i=u*104+v;bpos[k][i]=nb;BP[nb++]=k*NV*104+i;}}
static inline void bout(int k,int u,int v){if(u<v){int i=u*104+v,q=bpos[k][i],l=BP[--nb];BP[q]=l;bpos[l/(NV*104)][l%(NV*104)]=q;}}
static void brebuild(void){nb=0;for(int k=0;k<2;k++)for(int u=0;u<NV;u++)for(int v=u+1;v<NV;v++)if(S.P[k][u][v]>1)bin(k,u,v);}
static int over; /* degree overflow or colour conflict */
static int Q[17]; static inline int pal(int a,int b){return Q[(a-b+17)%17]?2:3;}
static int m,a,tau,pi[6],swp; static u8 img[16][NV]; static int flip[16],bimg[16][17]; static int rep[17],nrep; /* orbit reps */
static int trip[17][2][64][3],ntrip[17][2]; static unsigned tm[17][2][64];
static int I6[2000],m6,I5[2000],m5,I0[2000],m0; static int P6[15][2];
static inline int paths(int k,int u,int v){int t=0;const u8*L=S.L[k][v];for(int i=0;i<S.dg[k][v];i++)t+=S.P[k][u][L[i]];return t;}
static inline void eadd(int k,int u,int v){ if(S.dg[k][u]>=24||S.dg[k][v]>=24){over=1;return;} S.cost+=paths(k,u,v);
  for(int i=0;i<S.dg[k][u];i++){int x=S.L[k][u][i];if(++S.P[k][x][v]==2)bin(k,x<v?x:v,x<v?v:x);S.P[k][v][x]++;} for(int i=0;i<S.dg[k][v];i++){int x=S.L[k][v][i];if(++S.P[k][x][u]==2)bin(k,x<u?x:u,x<u?u:x);S.P[k][u][x]++;}
  S.L[k][u][S.dg[k][u]++]=v;S.L[k][v][S.dg[k][v]++]=u;}
static inline void rm1(int k,int u,int v){u8*L=S.L[k][u];int d=S.dg[k][u];for(int i=0;i<d;i++)if(L[i]==v){L[i]=L[d-1];break;}S.dg[k][u]=d-1;}
static inline void edel(int k,int u,int v){rm1(k,u,v);rm1(k,v,u);
  for(int i=0;i<S.dg[k][u];i++){int x=S.L[k][u][i];if(--S.P[k][x][v]==1)bout(k,x<v?x:v,x<v?v:x);S.P[k][v][x]--;} for(int i=0;i<S.dg[k][v];i++){int x=S.L[k][v][i];if(--S.P[k][x][u]==1)bout(k,x<u?x:u,x<u?u:x);S.P[k][u][x]--;}
  S.cost-=paths(k,u,v);}
/* variable (x,y,p) value z: bit0 colour, bit1 hub (0:pos0,1:pos5). returns 0 on colour conflict (then nothing changed) */
static int vadd(int x,int y,int p,int z){int u=6*y+p,h=6*x+(z&2?5:0),k=z&1; int e[16][3];
  for(int j=0;j<m;j++){int U=img[j][u],H=img[j][h],K=k^flip[j]; if(S.RC[U][H]&&S.EC[U][H]!=K){ /* undo */
      for(int i=j-1;i>=0;i--){int r=--S.RC[e[i][0]][e[i][1]];S.RC[e[i][1]][e[i][0]]=r;if(!r)edel(e[i][2],e[i][0],e[i][1]);} return 0;}
    if(!S.RC[U][H]){S.EC[U][H]=S.EC[H][U]=K;eadd(K,U,H);} S.RC[H][U]=++S.RC[U][H]; e[j][0]=U;e[j][1]=H;e[j][2]=K;}
  S.v[x][y][p]=z; return 1;}
static void vdel(int x,int y,int p){int z=S.v[x][y][p],u=6*y+p,h=6*x+(z&2?5:0),k=z&1;
  for(int j=0;j<m;j++){int U=img[j][u],H=img[j][h];int r=--S.RC[U][H];S.RC[H][U]=r;if(!r)edel(k^flip[j],U,H);} S.v[x][y][p]=-1;}
static void inset(int b,int mask,int sgn){ /* b orbit rep */ int six=S.sp[b],np=six?14:10; int mm=b?m:1;
  for(int e=0;e<np;e++){int p=6*b+P6[e][0],q=6*b+P6[e][1],k=mask>>e&1; for(int j=0;j<mm;j++){ if(sgn>0)eadd(k^flip[j],img[j][p],img[j][q]);else edel(k^flip[j],img[j][p],img[j][q]);} }
  if(sgn>0)S.in[b]=mask;}
static int rin(int b){return b==0&&m>1?I0[ri(m0)]:S.sp[b]?I6[ri(m6)]:I5[ri(m5)];}
static double T; static int hb(int x,int y,int p){ /* heat bath for one variable, currently unset */
  double w[4],t=0;int e0=S.cost;int mn=1<<30,c[4];for(int z=0;z<4;z++){if(vadd(x,y,p,z)){c[z]=S.cost-e0;vdel(x,y,p);if(c[z]<mn)mn=c[z];}else c[z]=-1;}
  if(mn==1<<30)return 0; for(int z=0;z<4;z++){w[z]=c[z]<0&&0?0:exp(-(c[z]-mn)/(m*T));if(c[z]==-1&&mn>-1)w[z]=0;t+=w[z];}
  double r=ur()*t;for(int z=0;z<4;z++){if((r-=w[z])<0||z==3){return vadd(x,y,p,z);}}return 0;}
static int isthin(int x,int y){return S.sp[x]&&(tm[x][S.c[x]-2][S.tr[x]]>>y&1);}
static int fillxy(int x,int y){int n=S.sp[y]?6:5;for(int p=0;p<n;p++)if(S.v[x][y][p]<0)if(!hb(x,y,p))return 0;return 1;}
static void dropxy(int x,int y){for(int p=0;p<6;p++)if(S.v[x][y][p]>=0)vdel(x,y,p);}
static int isrep[17],orb[17],oj[17]; /* b = a^oj * orb */
static int fullfor(int x,int y){ /* is y full for x (any split x, y in N_c(x)) */ int r=orb[x],j=oj[x]; int yy=bimg[(m-j)%m][y]; return !isthin(r,yy);}
static int col(int x){return S.c[orb[x]]^(swp&&(oj[x]&1)?1:0);}
static int split(int x){return S.sp[orb[x]];}
static int clash(void){for(int x=0;x<17;x++)if(split(x))for(int y=0;y<x;y++)if(split(y)&&col(x)==col(y)&&pal(x,y)==col(x)&&fullfor(x,y)&&fullfor(y,x))return 1;return 0;}
static void setsp(int x,int v){for(int j=0;j<m;j++)S.sp[bimg[j][x]]=v;}
static int spreps[17],nsp; static void lst(void){nsp=0;for(int i=0;i<nrep;i++)if(S.sp[rep[i]])spreps[nsp++]=rep[i];}
static int c4f(int k,int mask,int val,int six){int A[6]={0};int np=six?14:10;(void)k;for(int e=0;e<np;e++)if((mask>>e&1)==val){A[P6[e][0]]|=1<<P6[e][1];A[P6[e][1]]|=1<<P6[e][0];}for(int i=0;i<6;i++)for(int j=0;j<i;j++)if(__builtin_popcount(A[i]&A[j])>1)return 0;return 1;}
static void dump(const char*fn){static char g[NV][NV+1];int id[NV],n=0;for(int b=0;b<17;b++)for(int q=0;q<6;q++)if(q<5||split(b))id[n++]=6*b+q;
  FILE*f=fopen(fn,"w");for(int i=0;i<n;i++){for(int j=0;j<n;j++){int u=id[i],v=id[j];char c;if(i==j)c='-';else{int k=-1;for(int z=0;z<2;z++)for(int t=0;t<S.dg[z][u];t++)if(S.L[z][u][t]==v)k=z;
      if(k<0)k=u/6==v/6?col(u/6):pal(u/6,v/6);c='0'+k;}g[i][j]=c;}g[i][n]=0;fprintf(f,"%s\n",g[i]);}fclose(f);}
static double cpu(void){return (double)clock()/CLOCKS_PER_SEC;}
static double mc(long N,long skip){double se=0;long ne=0;static double ex[4096];for(int i=0;i<4096;i++)ex[i]=exp(-i/(m*T));
  static short vx[600],vy[600],vp[600];int nv=0;for(int i=0;i<nsp;i++)for(int y=0;y<17;y++)for(int p=0;p<6;p++)if(S.v[spreps[i]][y][p]>=0){vx[nv]=spreps[i];vy[nv]=y;vp[nv++]=p;}
  for(long t=0;t<N&&S.cost;t++){int e0=S.cost; if((rnd()>>40)%24==0){int bb=rep[ri(nrep)],o=S.in[bb],nn=rin(bb);if(nn!=o){inset(bb,o,-1);inset(bb,nn,1);int d=S.cost-e0;if(d>0&&ur()>=ex[d<4096?d:4095]){inset(bb,nn,-1);inset(bb,o,1);}}}
    else{int i=ri(nv),x=vx[i],y=vy[i],p=vp[i];int o=S.v[x][y][p],z=(o+1+ri(3))&3;vdel(x,y,p);if(!vadd(x,y,p,z))vadd(x,y,p,o);else{int d=S.cost-e0;if(d>0&&ur()>=ex[d<4096?d:4095]){vdel(x,y,p);vadd(x,y,p,o);}}}
    if(t>=skip){se+=S.cost;ne++;}} return S.cost?se/(ne?ne:1):0;}
static int fbest;static char*ndir;static int ncap;static long ncount;static void dump(const char*);static double fsum;static long fn; static St FB;
/* focused Metropolis: change one edge of a random present 4-cycle, accept with eta^dE (only for m=1) */
static long fms(double Tf,long N){static double ex[256];for(int i=0;i<256;i++)ex[i]=exp(-i/Tf);brebuild();fbest=S.cost;
  fsum=0;fn=0;for(long t=0;t<N&&S.cost;t++){int e0=S.cost;if(!(t&15)){fsum+=e0;fn++;}int c=BP[ri(nb)],k=c/(NV*104),i=c%(NV*104),u=i/104,v=i%104;
    int cn[24],n=0;for(int q=0;q<S.dg[k][u];q++){int z=S.L[k][u][q];for(int r=0;r<S.dg[k][v];r++)if(S.L[k][v][r]==z){cn[n++]=z;break;}}
    int w=cn[ri(n)],e=rnd()>>63?u:v; int be=e/6,bw=w/6;
    if(be==bw){int o=S.in[be],nn=rin(be);if(nn==o)continue;inset(be,o,-1);inset(be,nn,1);int d=S.cost-e0;if(d>0&&ur()>=ex[d<256?d:255]){inset(be,nn,-1);inset(be,o,1);}}
    else {int own[2][3],no=0;for(int r=0;r<2;r++){int h=r?e:w,p=r?w:e;int x=h/6,y=p/6,q=p%6,hq=h%6;if((hq==0||hq==5)&&S.sp[x]){int z=S.v[x][y][q];if(z>=0&&(z&2?5:0)==hq){own[no][0]=x;own[no][1]=y;own[no++][2]=q;}}}
      int r=ri(no),x=own[r][0],y=own[r][1],p=own[r][2];int o=S.v[x][y][p],z=(o+1+ri(3))&3;vdel(x,y,p);
      if(!vadd(x,y,p,z)){vadd(x,y,p,o);continue;} int d=S.cost-e0;if(d>0&&ur()>=ex[d<256?d:255]){vdel(x,y,p);vadd(x,y,p,o);}}
    if(S.cost<fbest){fbest=S.cost;if(ndir&&fbest<=ncap&&fbest){char fn[300];snprintf(fn,300,"%s/c%d_%llu_%ld.txt",ndir,fbest,(unsigned long long)rs%1000000,ncount++);dump(fn);}} }
  return 0;}
#define FMEAN(n) (fms(Tf,n),fn?fsum/fn:0)
static double anneal(double Th,double Tl,double it){int n=60;int b=S.cost;for(int i=0;i<n&&S.cost;i++){T=Th*pow(Tl/Th,(double)i/(n-1));mc(it/n,0);if(S.cost<b)b=S.cost;}return S.cost?b:0;}
/* one random design change + greedy fill; returns 0 if impossible (caller restores) */
static int dmove(void){int ok=1;double q=ur();int x=spreps[ri(nsp)];
        if(q<0.6){int c=S.c[x]-2,o=S.tr[x],nn=ri(ntrip[x][c]);if(nn==o)return 0;unsigned A=tm[x][c][o],Bm=tm[x][c][nn];S.tr[x]=nn;if(clash())return 0;
          for(int y=0;y<17;y++)if((A&~Bm)>>y&1)dropxy(x,y);for(int y=0;y<17&&ok;y++)if((Bm&~A)>>y&1)ok=fillxy(x,y);}
        else{ int nx=x;if(q>0.75){if(nrep-(m>1)==nsp)return 0;do nx=rep[(m>1)+ri(nrep-(m>1))];while(S.sp[nx]);}
          for(int y=0;y<17;y++)dropxy(x,y);
          if(nx!=x){ for(int i=0;i<nsp;i++){int z=spreps[i];for(int j=0;j<m;j++){int y=bimg[j][x];if(z!=x&&S.v[z][y][5]>=0)vdel(z,y,5);}} inset(x,S.in[x],-1);setsp(x,0);inset(x,rin(x),1); inset(nx,S.in[nx],-1);setsp(nx,1);inset(nx,rin(nx),1);lst();
            S.c[nx]=2+ri(2);} else S.c[x]^=1;
          S.tr[nx]=ri(ntrip[nx][S.c[nx]-2]); int tr=0;while(clash()&&tr++<8)S.tr[nx]=ri(ntrip[nx][S.c[nx]-2]); if(clash())ok=0; else {for(int y=0;y<17&&ok;y++)if(isthin(nx,y))ok=fillxy(nx,y); for(int i=0;i<nsp&&ok;i++)for(int y=0;y<17&&ok;y++)if(isthin(spreps[i],y))ok=fillxy(spreps[i],y);} }
        return ok&&!over;}
static void pdes(FILE*f,double e){fprintf(f,"%.3f 1",e);for(int i=0;i<nsp;i++)fprintf(f," %d %d %u",spreps[i],S.c[spreps[i]],tm[spreps[i]][S.c[spreps[i]]-2][S.tr[spreps[i]]]);fputc('\n',f);fflush(f);}
int main(int ac,char**av){ ndir=getenv("NDIR");ncap=getenv("NCAP")?atoi(getenv("NCAP")):1; if(ac<12)return 2; int s=atoi(av[1]);double secs=atof(av[2]);u64 seed=atoll(av[3]);rs=seed*0x9E3779B97F4A7C15ULL^88172645463325252ULL;for(int i=0;i<20;i++)rnd();
  double Th=atof(av[4]),Tl=atof(av[5]);double iters=atof(av[6]);double dmp=atof(av[7]);a=atoi(av[8]);tau=atoi(av[9]);for(int i=0;i<5;i++)pi[i]=av[10][i]-'0';pi[5]=5;int stop=ac>12?atoi(av[12]):1;
  for(int i=1;i<17;i++)Q[i*i%17]=1; swp=a!=1&&!Q[a%17]; m=1;for(int x=a%17;x!=1;x=x*a%17)m++;
  int pw=1; int pp[6];for(int q=0;q<6;q++)pp[q]=q; for(int j=0;j<m;j++){for(int b=0;b<17;b++){bimg[j][b]=b*pw%17;for(int q=0;q<6;q++)img[j][6*b+q]=b?6*bimg[j][b]+q:pp[q];}flip[j]=tau&&(j&1);pw=pw*a%17;for(int q=0;q<6;q++)pp[q]=pi[pp[q]];}
  nrep=0;int seen=0;for(int b=0;b<17;b++)if(!(seen>>b&1)){rep[nrep++]=b;isrep[b]=1;for(int j=m-1;j>=0;j--){seen|=1<<bimg[j][b];orb[bimg[j][b]]=b;oj[bimg[j][b]]=j;}}
  int k=0;for(int j=1;j<6;j++)for(int i=0;i<j;i++)if(!(i==0&&j==5)){P6[k][0]=i;P6[k][1]=j;k++;}
  for(int x=0;x<1<<14;x++)if(c4f(6,x,0,1)&&c4f(6,x,1,1))I6[m6++]=x; for(int x=0;x<1<<10;x++)if(c4f(5,x,0,0)&&c4f(5,x,1,0)){I5[m5++]=x;
     int ok=1;for(int e=0;e<10;e++){int p=pi[P6[e][0]],q=pi[P6[e][1]];if(p>q){int t=p;p=q;q=t;}int f=0;while(P6[f][0]!=p||P6[f][1]!=q)f++;if((x>>f&1)!=((x>>e&1)^tau))ok=0;}if(ok)I0[m0++]=x;}
  if(m>1&&!m0){puts("no invariant block 0");return 1;}
  for(int x=0;x<17;x++)for(int c=2;c<4;c++){int L[8],l=0;unsigned all=0;for(int y=0;y<17;y++)if(y!=x&&pal(x,y)==c){L[l++]=y;all|=1u<<y;}for(int i=0;i<8;i++)for(int j=0;j<i;j++)for(int h=0;h<j;h++)if(pal(L[i],L[j])!=c&&pal(L[i],L[h])!=c&&pal(L[j],L[h])!=c){int z=ntrip[x][c-2]++;tm[x][c-2][z]=all&~(1u<<L[i]|1u<<L[j]|1u<<L[h]);}}
  if(seed==0){printf("m6 %d m5 %d m0 %d triples %d\n",m6,m5,m0,ntrip[0][0]);}
  int norb=s/m; if(norb*m!=s){puts("s not a multiple of m");return 1;}
  long run=0;int found=0,overall=999;int hist[64]={0};double totit=0;
  while(cpu()<secs){run++;memset(&S,0,sizeof S);memset(S.v,-1,sizeof S.v);over=0;T=Th;
    int tries=0;do{for(int b=0;b<17;b++)S.sp[b]=0;int q=0;while(q<norb){int r=rep[(m>1)+ri(nrep-(m>1))];if(S.sp[r])continue;setsp(r,1);S.c[r]=2+ri(2);S.tr[r]=ri(ntrip[r][S.c[r]-2]);q++;}}while(clash()&&++tries<100000);
    if(getenv("DES")){FILE*f=fopen(getenv("DES"),"r");int L=getenv("LINE")?atoi(getenv("LINE")):0;char*buf=malloc(100000);for(int i=0;i<=L;i++)if(!fgets(buf,100000,f))exit(4);fclose(f);
      double f0;int k0,o,pos=0;sscanf(buf,"%lf %d%n",&f0,&k0,&pos);for(int b=0;b<17;b++)S.sp[b]=0;for(int i=0;i<s;i++){int X,C;unsigned TT;if(sscanf(buf+pos," %d %d %u%n",&X,&C,&TT,&o)!=3)exit(5);pos+=o;S.sp[X]=1;S.c[X]=C;S.tr[X]=-1;for(int z=0;z<ntrip[X][C-2];z++)if(tm[X][C-2][z]==TT)S.tr[X]=z;if(S.tr[X]<0){puts("bad mask");exit(6);}}free(buf);if(clash()){puts("clash");exit(7);}}
    lst();for(int i=0;i<nrep;i++)inset(rep[i],rin(rep[i]),1); int bad=0;
    for(int i=0;i<nsp;i++)for(int y=0;y<17;y++)if(isthin(spreps[i],y)&&!fillxy(spreps[i],y))bad=1; if(bad||over)continue;
    if(getenv("TI")){ /* thermodynamic integration at a fixed random design */
      double K=atof(getenv("TI")); int nv=0;for(int i=0;i<nsp;i++)for(int y=0;y<17;y++)for(int p=0;p<6;p++)nv+=S.v[spreps[i]][y][p]>=0;
      double lnZ=nv*log(4)+s/m*log(m6)+(nrep-(m>1)-s/m)*log(m5)+(m>1?log(m0):log(m5)*0),b=0,pe=0,pb=0;int first=1; if(m==1)lnZ=nv*log(4)+s*log(m6)+(17-s)*log(m5); double ln0=lnZ;
      static double bs[]={0,.02,.04,.07,.1,.15,.2,.3,.4,.5,.6,.8,1,1.25,1.5,1.75,2,2.25,2.5,2.75,3,3.25,3.5,3.75,4,4.5,5}; double e=0;int emin=999;
      for(int q=0;q<27;q++){b=bs[q];double se=0;long ne=0;long N=(long)(K*(q<12?0.3:1));
        for(long t=0;t<N;t++){int e0=S.cost; if(ur()<0.06){int bb=rep[ri(nrep)],o=S.in[bb],nn=rin(bb);if(nn!=o){inset(bb,o,-1);inset(bb,nn,1);int d=S.cost-e0;if(d>0&&ur()>=exp(-d*b/m)){inset(bb,nn,-1);inset(bb,o,1);}}}
          else{int x=spreps[ri(nsp)],y,p;do{y=ri(17);p=ri(6);}while(S.v[x][y][p]<0);int o=S.v[x][y][p],z=(o+1+ri(3))&3;vdel(x,y,p);if(!vadd(x,y,p,z))vadd(x,y,p,o);else{int d=S.cost-e0;if(d>0&&ur()>=exp(-d*b/m)){vdel(x,y,p);vadd(x,y,p,o);}}}
          if(S.cost<emin)emin=S.cost; if(t>N/5){se+=S.cost;ne++;}}
        e=se/ne/m; if(!first)lnZ-=(e+pe)/2*(b-pb); first=0;pe=e;pb=b; if(run==1)printf("  beta %.2f E %.2f lnZ %.1f S %.1f\n",b,e,lnZ,lnZ+b*e);}
      printf("TI s=%d m=%d vars %d ln(all) %.1f lnZ(beta=5) %.1f S(5) %.1f E(5) %.2f Emin %d t=%.0f\n",s,m,nv,ln0,lnZ,lnZ+5*e,e,emin/m,cpu());fflush(stdout);continue;}
    if(getenv("FD")){ /* design search on the mean cost of the focused search. FD="Tf n Td moves" */
      double Tf,N,Td,mv;sscanf(getenv("FD"),"%lf %lf %lf %lf",&Tf,&N,&Td,&mv);T=Th;anneal(Th,Tl,iters);T=0.3; static St Cur;
      // (fms(Tf,n),fn?fsum/fn:0)
      double E=FMEAN(5*N);double Emin=E;int acc=0,gb=999;long last=0;double cE=E;int cn=5; /* running mean of current design */
      for(long t=0;t<mv&&cpu()<secs&&S.cost;t++){ double td=Td*(1-0.7*t/mv);Cur=S; if(!dmove()){S=Cur;over=0;lst();continue;}
        fms(Tf+0.08,N/3); if(!S.cost)break; fms(Tf+0.03,N/4); if(!S.cost)break; double e=FMEAN(N/2); if(fbest<gb)gb=fbest; if(!S.cost)break;
        if(e<cE+3*td){double e2=FMEAN(N);if(!S.cost)break;e=(e+2*e2)/3;if(fbest<gb)gb=fbest;
          if(e<cE+td){e2=FMEAN(2*N);if(!S.cost)break;e=(1.5*e+2*e2)/3.5;if(fbest<gb)gb=fbest;}}
        if(e<cE||ur()<exp(-(e-cE)/td)){acc++;cE=e;cn=3;if(cE<Emin){Emin=cE;last=t;}}
        else {S=Cur;lst();if(ur()<0.1){double e3=FMEAN(2*N);if(!S.cost)break;cE=(cE*cn+2*e3)/(cn+2);if(cn<30)cn+=2;if(fbest<gb)gb=fbest;}}
        {static double lp;if(cpu()-lp>15){lp=cpu();{printf("  t %ld E %.2f Emin %.2f best %d acc %d cpu %.0f\n",t,cE,Emin,gb,acc,cpu());fflush(stdout);}}} }
      {FILE*f=fopen(getenv("DOUT")?getenv("DOUT"):"fdes.txt","a");pdes(f,S.cost?cE:0);fclose(f);}
      for(int r=0;r<8&&S.cost&&cpu()<secs;r++){fms(Tf+0.05-0.005*r,3e6);if(fbest<gb)gb=fbest;}
      printf("FD run %ld E %.2f best %d t=%.0f\n",run,cE,gb,cpu());fflush(stdout);if(S.cost)return 0;
      if(!S.cost){found++;char fn[300];snprintf(fn,300,"%s/n%d_a%d_fd_%llu_%ld.txt",av[11],85+s,a,(unsigned long long)seed,run);dump(fn);printf("FOUND %s\n",fn);fflush(stdout);if(found>=stop)break;}continue;}
    if(getenv("QE")){double N=atof(getenv("QE")),Tf=.45;T=Th;anneal(Th,Tl,iters);fms(.42,N/2);fms(.36,N/2);Tf=.31;double e=FMEAN(N);printf("QE %.2f %d\n",e,fbest);if(!S.cost){char fn[300];snprintf(fn,300,"%s/n%d_q_%llu.txt",av[11],85+s,(unsigned long long)rs%1000000);dump(fn);printf("FOUND %s\n",fn);}return 0;}
    if(getenv("FE")){double N;sscanf(getenv("FE"),"%lf",&N);T=Th;anneal(Th,Tl,iters);St Z=S;double tf[4]={0.45,0.40,0.35,0.30};for(int i=0;i<4;i++){printf("Tf %.2f:",tf[i]);double c0=cpu();for(int j=0;j<8;j++){if(!S.cost)S=Z;double Tf=tf[i];double e=FMEAN(N);printf(" %.1f(%d)",e,fbest);}printf("  %.1fs\n",cpu()-c0);fflush(stdout);}return 0;}
    if(getenv("FM")){double Tf,N;int R;sscanf(getenv("FM"),"%lf %lf %d",&Tf,&N,&R);T=Th;double t0=cpu();anneal(Th,Tl,iters);int e0=S.cost;double t1=cpu();printf("start %d (%.1fs) fms",e0,t1-t0);
      for(int r=0;r<R&&S.cost;r++){fms(Tf,N);printf(" %d/%d",fbest,S.cost);}printf(" %.1fs\n",cpu()-t1);fflush(stdout);if(!S.cost){found++;char fn[300];snprintf(fn,300,"%s/n%d_f_%llu_%ld.txt",av[11],85+s,(unsigned long long)seed,run);dump(fn);printf("FOUND %s\n",fn);if(found>=stop)break;}continue;}
    if(getenv("DS")){ /* design search: E = mean cost at fixed temperature Tl; args via env DS="n1 n2 Td moves" */
      double n1,n2,Td,mv;sscanf(getenv("DS"),"%lf %lf %lf %lf",&n1,&n2,&Td,&mv);
      T=Th;mc(3e5,0);T=Tl;for(int i=0;i<10;i++){T=Th*pow(Tl/Th,i/9.0);mc(5e4,0);}T=Tl;double E=mc(n1+4*n2,n1);printf("start E %.2f\n",E);int acc=0;double Emin=E;
      static St Cur,Top;Top=S;
      for(long t=0;t<mv&&cpu()<secs;t++){double td=Td*(1-0.8*t/mv);Cur=S;T=Tl; if(!dmove()){S=Cur;over=0;lst();continue;}
        double e=mc(n1,n1/2); if(S.cost&&e<E+6){e=mc(n2,0);} if(!S.cost)goto hit;
        if(e<E||ur()<exp(-(e-E)/td)){acc++;E=e;if(e<Emin+0.7){e=mc(6*n2,0);if(!S.cost)goto hit;E=e;if(e<Emin){Emin=e;Top=S;}}} else {S=Cur;lst();if(ur()<0.05){E=mc(3*n2,0);if(!S.cost)goto hit;}}
        if(t%500==0){printf("  t %ld E %.2f Emin %.2f acc %d cpu %.0f\n",t,E,Emin,acc,cpu());fflush(stdout);} }
      S=Top;lst();{FILE*f=fopen(getenv("DOUT")?getenv("DOUT"):"designs.txt","a");pdes(f,Emin);fclose(f);} int bb=99;double sum=0;for(int i=0;i<5;i++){S=Top;lst();int b=anneal(0.45,0.13,5e6);sum+=b;if(b<bb)bb=b;if(!S.cost)goto hit;if(b<=2){char fn[300];snprintf(fn,300,"%s/near_c%d_n%d_%llu_%ld_%d.txt",av[11],b,85+s,(unsigned long long)seed,run,i);dump(fn);}}
      printf("DS run %ld Emin %.2f anneal mean %.1f best %d t=%.0f\n",run,Emin,sum/5,bb,cpu());fflush(stdout);if(bb<overall)overall=bb;continue;
      hit:{char fn[300];snprintf(fn,300,"%s/n%d_a%d_t%d_%llu_%ld.txt",av[11],85+s,a,tau,(unsigned long long)seed,run);dump(fn);printf("FOUND %s t=%.0f\n",fn,cpu());fflush(stdout);if(++found>=stop)break;continue;} }
    if(getenv("EV")){double n2=atof(getenv("EV"));T=Th;mc(3e5,0);printf("EV");double Ts[4]={0.6,0.45,0.35,0.28};for(int i=0;i<4;i++){T=Ts[i];mc(3e5,0);printf("  T%.2f:",T);for(int j=0;j<3;j++)printf(" %.2f",mc(n2,0));}puts("");if(run>=2)return 0;continue;}
    int best=S.cost;double it=0;long da=0,dt=0; u64 step=0;double al=pow(Tl/Th,1.0/(iters/4096)); 
    for(it=0;it<iters&&S.cost;it++,step++){ if(!(step&4095)){T*=al;if(cpu()>secs)break;}
      double r=ur(); int e0=S.cost;
      if(r<dmp){ /* design move */ Sv=S;dt++;int ok=1;double q=ur();int x=spreps[ri(nsp)];
        if(q<0.75){int c=S.c[x]-2,o=S.tr[x],nn=ri(ntrip[x][c]);if(nn==o)continue;unsigned A=tm[x][c][o],Bm=tm[x][c][nn];if(__builtin_popcount(A&~Bm)>1&&ur()<0.7)continue;S.tr[x]=nn;if(clash()){S.tr[x]=o;continue;}
          for(int y=0;y<17;y++)if((A&~Bm)>>y&1)dropxy(x,y);for(int y=0;y<17&&ok;y++)if((Bm&~A)>>y&1)ok=fillxy(x,y);}
        else{ int nx=x;if(q>0.85){if(nrep-(m>1)==nsp)continue;do nx=rep[(m>1)+ri(nrep-(m>1))];while(S.sp[nx]);}
          for(int y=0;y<17;y++)dropxy(x,y);
          if(nx!=x){ for(int i=0;i<nsp;i++){int z=spreps[i];for(int j=0;j<m;j++){int y=bimg[j][x];if(z!=x&&S.v[z][y][5]>=0)vdel(z,y,5);}} inset(x,S.in[x],-1);setsp(x,0);inset(x,rin(x),1); inset(nx,S.in[nx],-1);setsp(nx,1);inset(nx,rin(nx),1);lst();
            S.c[nx]=2+ri(2);} else S.c[x]^=1;
          S.tr[nx]=ri(ntrip[nx][S.c[nx]-2]); if(clash())ok=0; else {for(int y=0;y<17&&ok;y++)if(isthin(nx,y))ok=fillxy(nx,y); for(int i=0;i<nsp&&ok;i++)for(int y=0;y<17&&ok;y++)if(isthin(spreps[i],y))ok=fillxy(spreps[i],y);} }
        int d=S.cost-e0; if(!ok||over||(d>0&&ur()>=exp(-d/(m*T)))){S=Sv;over=0;lst();}else da++; }
      else if(r<dmp+0.04){int b=rep[ri(nrep)],o=S.in[b],nn=rin(b);if(nn==o)continue; int six=S.sp[b],np=six?14:10,mm=b?m:1;
        for(int e=0;e<np;e++)if((o^nn)>>e&1)for(int j=0;j<mm;j++)edel((o>>e&1)^flip[j],img[j][6*b+P6[e][0]],img[j][6*b+P6[e][1]]);
        for(int e=0;e<np;e++)if((o^nn)>>e&1)for(int j=0;j<mm;j++)eadd((nn>>e&1)^flip[j],img[j][6*b+P6[e][0]],img[j][6*b+P6[e][1]]);
        int d=S.cost-e0;if(over){puts("overflow");exit(3);} if(d>0&&ur()>=exp(-d/(m*T))){
          for(int e=0;e<np;e++)if((o^nn)>>e&1)for(int j=0;j<mm;j++)edel((nn>>e&1)^flip[j],img[j][6*b+P6[e][0]],img[j][6*b+P6[e][1]]);
          for(int e=0;e<np;e++)if((o^nn)>>e&1)for(int j=0;j<mm;j++)eadd((o>>e&1)^flip[j],img[j][6*b+P6[e][0]],img[j][6*b+P6[e][1]]);
        } else S.in[b]=nn; }
      else { int x=spreps[ri(nsp)],y,p;do{y=ri(17);p=ri(6);}while(S.v[x][y][p]<0);int o=S.v[x][y][p],z=(o+1+ri(3))&3; vdel(x,y,p); 
        if(!vadd(x,y,p,z)){vadd(x,y,p,o);continue;} if(over){puts("overflow");exit(3);} int d=S.cost-e0; if(d>0&&ur()>=exp(-d/(m*T))){vdel(x,y,p);vadd(x,y,p,o);} }
      if(S.cost<best)best=S.cost;
    }
    totit+=it; hist[best<63?best:63]++; if(best<overall)overall=best;
    if(!S.cost){found++;char fn[300];snprintf(fn,300,"%s/n%d_a%d_t%d_%llu_%ld.txt",av[11],85+s,a,tau,(unsigned long long)seed,run);dump(fn);printf("FOUND %s t=%.0f\n",fn,cpu());fflush(stdout);if(found>=stop)break;}
    printf("run %ld best %d end %d dacc %ld/%ld t=%.0f\n",run,best,S.cost,da,dt,cpu());fflush(stdout);
  }
  printf("SUM s=%d a=%d tau=%d pi=%s it=%s T %s-%s dmp %s runs %ld found %d overall %d Mit/s %.2f hist",s,a,tau,av[10],av[6],av[4],av[5],av[7],run,found,overall,totit/1e6/cpu());for(int i=0;i<64;i++)if(hist[i])printf(" %d:%d",i,hist[i]);puts("");}
