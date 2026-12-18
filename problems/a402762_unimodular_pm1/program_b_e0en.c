// A402762: count degree-n {-1,1} polynomials f with |f(z)|>=1 on |z|=1.
// Fix e0=en=+1, Gray code over e1..e(n-1). For ODD n only: the orbit of {f->-f, f(z)->f(-z)} has
// size exactly 4 and f(-z) flips e_n but not e_0. (Header comment corrected when copied here;
// the code is unchanged from the helper's lw9.c.)
// Grid filter (resynced exactly every 4096 steps) rejects only on a clear negative margin.
// Survivors: g(t)=|f(e^it)|^2-1=(c0-1)+2 sum c_k cos(kt), integer c_k. Certify g>=0 on [0,pi]
// by interval subdivision with 2nd-order Taylor bounds; at t=0 / t=pi where g may vanish
// (f(+-1)=+-1) use g(t0)=g'(t0)=0 and g''(t0)>0 with a 4th-derivative remainder bound.
// Anything neither rejected nor certified is printed as "B ..." for an exact check.
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <stdint.h>
#define M 211
#define MAXN 64
static int n, e[MAXN+1];
static double cr[M][MAXN+1], ci[M][MAXN+1], fr[M], fi[M];
static long long nborder=0, ncert=0, ngrid=0, nrejcert=0;
static long long c[MAXN+1];
// trig sums by angle-addition recurrence (one sincos per call)
static void g3(double t, double *G, double *D, double *A){
  double c1=cos(t), s1=sin(t), ck=1, sk=0, g=c[0]-1, d=0, a=0;
  for(int k=1;k<=n;k++){ double cn=ck*c1-sk*s1, sn=sk*c1+ck*s1; ck=cn; sk=sn;
    double w=2.0*c[k]; g+=w*ck; d-=w*k*sk; a-=w*(double)k*k*ck; }
  *G=g; *D=d; *A=a; }
static double gval(double t){ double G,D,A; g3(t,&G,&D,&A); return G; }
static double gder(double t){ double G,D,A; g3(t,&G,&D,&A); return D; }
static long budget; static double L2, L3;
static double gdd(double t){ double G,D,A; g3(t,&G,&D,&A); return A; }
static int cert_interval(double a, double b, int depth){
  if(--budget<0) return -1;
  double m=(a+b)/2, h=(b-a)/2;
  double g,d,A; g3(m,&g,&d,&A);
  if(g < -1e-9) return 0;          // genuinely negative (float error is ~1e-12 here)
  double tol=1e-9*(1+fabs(g)+fabs(d)*h);
  double lb = g - fabs(d)*h - L2*h*h/2 - tol;
  if(lb > 0) return 1;
  // quadratic model g + d*u + A u^2/2 on |u|<=h, remainder L3 h^3/6
  double qm=fmin(g-d*h+A*h*h/2, g+d*h+A*h*h/2);
  if(A>0 && fabs(d/A)<=h) qm=fmin(qm, g-d*d/(2*A));
  if(qm - L3*h*h*h/6 - tol - 1e-9*fabs(A)*h*h > 0) return 1;
  if(depth>34) return -1;
  int r1=cert_interval(a,m,depth+1); if(r1==0) return 0;
  int r2=cert_interval(m,b,depth+1); if(r2==0) return 0;
  return (r1==1 && r2==1)?1:-1;
}
// endpoint t0 in {0,pi}: s=+1 at 0, s=(-1)^k at pi. returns radius r>0 such that g>0 on (t0-r,t0+r)\{t0}
// (and g(t0)>=0 known), or r=0 if g(t0)<0, or -1 if degenerate.
static double endpoint(int atpi){
  // exact even derivatives at t0: D[j] = g^(2j)(t0) = (-1)^j 2 sum s_k k^(2j) c_k (+ c0-1 for j=0); odd ones vanish.
  // L[j] = 2 sum k^(2j) |c_k| bounds |g^(2j)| everywhere. Integers, exact in long double for n<=40.
  long double D[7], L[8]; for(int j=0;j<7;j++) D[j]=0; for(int j=0;j<8;j++) L[j]=0;
  D[0]=c[0]-1;
  for(int k=1;k<=n;k++){ long double s=(atpi && (k&1))?-1:1, kk=(long double)k*k, p=1;
    for(int j=0;j<8;j++){ if(j<7) D[j]+=((j&1)?-2.0L:2.0L)*s*p*c[k]; L[j]+=2.0L*p*llabs(c[k]); p*=kk; } }
  int j=0; while(j<6 && D[j]==0) j++;
  if(D[j]<0) return 0;          // g<0 arbitrarily close to t0 (lower even derivatives vanish)
  if(D[j]==0) return -1;
  // g(t0+u) >= D[j] u^(2j)/(2j)! - L[j+1] u^(2j+2)/(2j+2)!  > 0  for 0<|u|<r
  long double f=(2.0L*j+1)*(2.0L*j+2);
  long double r=sqrtl(f*D[j]/L[j+1])*0.999L;
  if(r>M_PI) r=M_PI;
  return (double)r;
}
// ---- exact tangency handling at t0 = pi*p/q (zeta = e^{i t0} a primitive 2q/gcd root of unity) ----
#define QMAX 12
static long long phi[2*QMAX+1][2*QMAX+2]; static int phideg[2*QMAX+1];
static void init_cyclo(void){
  // Phi_m for m<=2*QMAX via x^m-1 = prod_{d|m} Phi_d
  for(int m=1;m<=2*QMAX;m++){ long long p[64]={0}; int dp=m; p[0]=-1; p[m]=1;
    for(int d=1;d<m;d++) if(m%d==0){ // divide p by phi[d]
      long long q[64]={0}; int dd=phideg[d];
      for(int i=dp;i>=dd;i--){ long long co=p[i]; q[i-dd]=co; for(int j=0;j<=dd;j++) p[i-dd+j]-=co*phi[d][j]; }
      dp-=dd; for(int i=0;i<=dp;i++) p[i]=q[i]; for(int i=dp+1;i<64;i++) p[i]=0; }
    phideg[m]=dp; for(int i=0;i<=dp;i++) phi[m][i]=p[i]; }
}
// is sum_k w_k (zeta^k + sgn*zeta^{-k}) + w0 == 0 exactly, zeta primitive m-th root of unity
static int cyc_zero(int m, const long double *w, long double w0, int sgn){
  __int128 v[64]; for(int i=0;i<m;i++) v[i]=0; v[0]+=(__int128)w0;
  for(int k=1;k<=n;k++){ __int128 x=(__int128)w[k]; v[k%m]+=x; v[(m-(k%m))%m]+=sgn*x; }
  int d=phideg[m];
  for(int i=m-1;i>=d;i--){ __int128 co=v[i]; if(!co) continue; for(int j=0;j<=d;j++) v[i-d+j]-=co*phi[m][j]; }
  for(int i=0;i<d;i++) if(v[i]) return 0;
  return 1;
}
static int gcdi(int a,int b){ while(b){int t=a%b;a=b;b=t;} return a; }
static long long ntang=0;
static int check(void){
  double mn=1e18;
  for(int j=0;j<M;j++){ double v=fr[j]*fr[j]+fi[j]*fi[j]; if(v<mn) mn=v; }
  if(mn < 1-1e-7) return 0;
  ngrid++;
  for(int k=0;k<=n;k++){ long long s=0; for(int i=0;i+k<=n;i++) s+=e[i]*e[i+k]; c[k]=s; }
  L2=0; L3=0; for(int k=1;k<=n;k++){ L2+=2.0*k*k*llabs(c[k]); L3+=2.0*k*k*k*llabs(c[k]); }
  // collect excluded neighbourhoods around exact zeros of g at t0=pi*p/q
  double ex_lo[64], ex_hi[64]; int nex=0;
  for(int q=1;q<=QMAX;q++) for(int p=0;p<=q;p++){ if(gcdi(p,q)!=1) continue; if(q==1 && p>1) continue;
    double t0=M_PI*p/q; double gv=gval(t0); if(fabs(gv)>1e-3) continue;   // cheap float screen; exact test below
    int m=2*q/gcdi(2*p? 2*p:2*q, 2*q); // order of zeta=e^{i pi p/q}
    m=(2*q)/gcdi(p,2*q); if(p==0) m=1;
    long double w[MAXN+1];
    for(int k=1;k<=n;k++) w[k]=c[k];
    if(!cyc_zero(m,w,(long double)(c[0]-1),+1)){ if(gv< -1e-9) return 0; continue; } // nonzero: handled by interval cert
    ntang++;
    // first nonzero derivative: even j: (-1)^{j/2} sum k^j c_k (z^k+z^-k); odd j: i^j sum k^j c_k (z^k - z^-k)
    int J=0; double DJ=0;
    for(int j=1;j<=12;j++){ for(int k=1;k<=n;k++){ long double p2=1; for(int r=0;r<j;r++) p2*=k; w[k]=p2*c[k]; }
      if(cyc_zero(m,w,0,(j&1)?-1:+1)) continue;
      J=j; double s=0; for(int k=1;k<=n;k++){ double p2=1; for(int r=0;r<j;r++) p2*=k; s+=p2*c[k]*2.0*((j&1)? -sin(k*t0):cos(k*t0)); }
      // derivative of 2 c_k cos(k t): j-th = 2 c_k k^j cos(k t + j pi/2)
      s=0; for(int k=1;k<=n;k++){ double p2=1; for(int r=0;r<j;r++) p2*=k; s+=2.0*p2*c[k]*cos(k*t0+j*M_PI/2); }
      DJ=s; break; }
    if(J==0){ nborder++; goto border; }
    if(J&1) return 0;                       // odd first nonzero derivative: sign change, g<0 nearby
    if(DJ< -1e-6) return 0;                 // even, negative: g<0 nearby
    if(DJ<=1e-6){ nborder++; goto border; }
    double LJ1=0; for(int k=1;k<=n;k++){ double p2=1; for(int r=0;r<=J;r++) p2*=k; LJ1+=2.0*p2*llabs(c[k]); }
    double r=(J+1)*DJ/LJ1*0.999;            // g(t0+u) >= DJ u^J/J! - LJ1 |u|^{J+1}/(J+1)! > 0 for 0<|u|<r
    ex_lo[nex]=t0-r; ex_hi[nex]=t0+r; nex++;
  }
  { // sort exclusions, certify the complement in [0,pi]
    for(int i=0;i<nex;i++) for(int j=i+1;j<nex;j++) if(ex_lo[j]<ex_lo[i]){ double t=ex_lo[i]; ex_lo[i]=ex_lo[j]; ex_lo[j]=t; t=ex_hi[i]; ex_hi[i]=ex_hi[j]; ex_hi[j]=t; }
    double start=0; int res=1;
    for(int i=0;i<=nex;i++){ double end=(i<nex)?ex_lo[i]:M_PI; 
      if(end>start){ budget=20000; int r=cert_interval(start,end,0); if(r==0){ nrejcert++; return 0; } if(r<0) res=-1; }
      if(i<nex && ex_hi[i]>start) start=ex_hi[i]; }
    if(res==1){ ncert++; return 1; }
  }
  nborder++;
 border:
  printf("B"); for(int k=0;k<=n;k++) printf(" %d",e[k]); printf("\n"); return 1;
}
static void resync(void){ for(int j=0;j<M;j++){ double a=0,b=0; for(int k=0;k<=n;k++){ a+=e[k]*cr[j][k]; b+=e[k]*ci[j][k]; } fr[j]=a; fi[j]=b; } }
int main(int argc,char**argv){
  n=atoi(argv[1]); init_cyclo();
  for(int j=0;j<M;j++){ double t=M_PI*j/(M-1); for(int k=0;k<=n;k++){ cr[j][k]=cos(k*t); ci[j][k]=sin(k*t);} }
  for(int k=0;k<=n;k++) e[k]=1;
  resync();
  long long count=0;
  uint64_t total = 1ULL<<(n-1);
  for(uint64_t g=0; g<total; g++){
    if(g){ int b=__builtin_ctzll(g); int k=b+1; double s=-2.0*e[k]; e[k]=-e[k];
      if((g&4095)==0) resync(); else for(int j=0;j<M;j++){ fr[j]+=s*cr[j][k]; fi[j]+=s*ci[j][k]; } }
    count+=check();
  }
  fprintf(stderr,"n=%d a(n)=%lld (passgrid=%lld cert=%lld rejcert=%lld border=%lld tang=%lld)\n",n,4*count,ngrid,ncert,nrejcert,nborder,ntang);
  return 0;
}
