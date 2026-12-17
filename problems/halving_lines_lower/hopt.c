/* Simulated annealing that maximizes the number of halving lines of n points in general
   position with integer coordinates. Exact orientation tests with __int128.
   e_k = # directed pairs (p,q) with exactly k = floor((n-2)/2) points strictly left of p->q.
   h = e_k/2 (n even) or e_k (n odd).
   usage: hopt infile outprefix seconds seed */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <time.h>
typedef long long ll; typedef __int128 L;
static int n,K; static ll X[256],Y[256];
static inline L cross(ll ax,ll ay,ll bx,ll by){ return (L)ax*by-(L)ay*bx; }
static int pc; static ll dxs[256],dys[256]; static int ord[256];
static int half(ll x,ll y){ return (y<0)||(y==0&&x<0); }
static int cmpang(const void*a,const void*b){ int i=*(int*)a,j=*(int*)b;
  int hi=half(dxs[i],dys[i]),hj=half(dxs[j],dys[j]); if(hi!=hj) return hi-hj;
  L c=cross(dxs[i],dys[i],dxs[j],dys[j]); return c>0?-1:(c<0?1:0); }
/* counts directed edges with exactly k left for k in K-1..K+1 into cnt[3]; returns -1 if collinear triple through p found */
static int around(int p, ll *cnt){
  int m=0; for(int i=0;i<n;i++) if(i!=p){ dxs[m]=X[i]-X[p]; dys[m]=Y[i]-Y[p]; ord[m]=m; m++; }
  qsort(ord,m,sizeof(int),cmpang);
  /* collinearity: consecutive equal directions, or opposite directions */
  for(int a=0;a<m;a++){ int i=ord[a], j=ord[(a+1)%m];
    if(cross(dxs[i],dys[i],dxs[j],dys[j])==0 && (L)dxs[i]*dxs[j]+(L)dys[i]*dys[j]>0 && m>1) return -1; }
  /* two pointer: for each a, count points strictly left: angles in (theta_a, theta_a+pi) */
  int b=0, cntl=0; /* window */
  for(int a=0;a<m;a++){
    int i=ord[a];
    if(b<a+1){ b=a+1; cntl=0; }
    while(b<a+m){ int j=ord[b%m]; L c=cross(dxs[i],dys[i],dxs[j],dys[j]); if(c>0){ b++; cntl++; } else { if(c==0) return -1; break; } }
    int l=cntl; int d=l-(K-1); if(d>=0&&d<3) cnt[d]++;
    /* slide: remove ord[a+1] from window for next a */
    if(b>a+1) cntl--; 
  }
  return 0;
}
static int evalall(ll *cnt){ cnt[0]=cnt[1]=cnt[2]=0; for(int p=0;p<n;p++) if(around(p,cnt)<0) return -1; return 0; }
static double score(ll *c){ return (double)c[1]*1000.0 + (double)(c[0]+c[2]); }
static unsigned long long rs; static double rnd(){ rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return (rs>>11)*(1.0/9007199254740992.0); }
static int hval(ll *c){ return n%2==0? (int)(c[1]/2) : (int)c[1]; }
int main(int argc,char**argv){
  FILE*f=fopen(argv[1],"r"); n=0; while(fscanf(f,"%lld %lld",&X[n],&Y[n])==2) n++; fclose(f);
  K=(n-2)/2; double T=atof(argv[3]); rs=strtoull(argv[4],0,10)*2654435761ULL+1;
  ll c[3]; if(evalall(c)<0){ fprintf(stderr,"input not in general position\n"); return 1; }
  int best=hval(c); double cur=score(c); fprintf(stderr,"n=%d start h=%d (e_k-1=%lld e_k+1=%lld)\n",n,best,c[0],c[2]);
  ll BX[256],BY[256]; memcpy(BX,X,sizeof X); memcpy(BY,Y,sizeof Y);
  double temp=2.0; time_t t0=time(0); long it=0, acc=0;
  while(difftime(time(0),t0)<T){
    it++;
    int p=rnd()*n; double dmin=1e300;
    for(int i=0;i<n;i++) if(i!=p){ double dx=(double)(X[i]-X[p]),dy=(double)(Y[i]-Y[p]); double d=dx*dx+dy*dy; if(d<dmin) dmin=d; }
    double rho=exp(log(1e-3)+rnd()*log(1e4))*sqrt(dmin); double ang=rnd()*2*M_PI;
    ll ox=X[p],oy=Y[p]; ll nx=ox+(ll)llround(rho*cos(ang)), ny=oy+(ll)llround(rho*sin(ang));
    if(nx==ox&&ny==oy) continue;
    if(llabs(nx)>(1LL<<40)||llabs(ny)>(1LL<<40)) continue;
    X[p]=nx;Y[p]=ny; ll c2[3];
    if(evalall(c2)<0){ X[p]=ox;Y[p]=oy; continue; }
    double s2=score(c2);
    if(s2>=cur || rnd()<exp((s2-cur)/temp)){ cur=s2; acc++;
      int h=hval(c2); if(h>best){ best=h; memcpy(BX,X,sizeof X); memcpy(BY,Y,sizeof Y);
        char fn[512]; sprintf(fn,"%s_n%d_h%d.txt",argv[2],n,best); FILE*o=fopen(fn,"w"); for(int i=0;i<n;i++) fprintf(o,"%lld %lld\n",X[i],Y[i]); fclose(o);
        fprintf(stderr,"[%ld s] n=%d new best h=%d\n",(long)difftime(time(0),t0),n,best); }
    } else { X[p]=ox;Y[p]=oy; }
    if(it%2000==0){ temp*=0.995; if(temp<0.3) temp=3.0; }
  }
  fprintf(stderr,"done n=%d best=%d iters=%ld acc=%ld\n",n,best,it,acc);
  printf("%d %d\n",n,best); return 0;
}
