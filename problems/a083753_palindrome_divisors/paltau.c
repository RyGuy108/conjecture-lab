/* Exhaustive search for OEIS A083753 (from the screen, src/paltau.c): factor every palindrome
   of a given digit length (trial division by primes < 10^4, Miller-Rabin bases 2..37, Pollard
   rho) and record the least palindrome of each length for each divisor count. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
typedef unsigned __int128 u128; typedef uint64_t u64;
static u64 mulmod(u64 a,u64 b,u64 m){return (u128)a*b%m;}
static u64 powmod(u64 a,u64 e,u64 m){u64 r=1;a%=m;while(e){if(e&1)r=mulmod(r,a,m);a=mulmod(a,a,m);e>>=1;}return r;}
static int isprime(u64 n){if(n<2)return 0;static const u64 sp[]={2,3,5,7,11,13,17,19,23,29,31,37};
 for(int i=0;i<12;i++){if(n%sp[i]==0)return n==sp[i];}
 u64 d=n-1;int s=0;while(!(d&1)){d>>=1;s++;}
 for(int i=0;i<12;i++){u64 x=powmod(sp[i],d,n);if(x==1||x==n-1)continue;int ok=0;for(int r=1;r<s;r++){x=mulmod(x,x,n);if(x==n-1){ok=1;break;}}if(!ok)return 0;}return 1;}
static u64 gcd(u64 a,u64 b){while(b){u64 t=a%b;a=b;b=t;}return a;}
static u64 rho(u64 n){for(u64 c=1;;c++){u64 x=2,y=2,d=1,q=1,ys=0;u64 r=1;int m=64;
 do{x=y;for(u64 i=0;i<r;i++)y=(mulmod(y,y,n)+c)%n;u64 k=0;do{ys=y;for(u64 i=0;i<(u64)m&&i<r-k;i++){y=(mulmod(y,y,n)+c)%n;q=mulmod(q,x>y?x-y:y-x,n);}d=gcd(q,n);k+=m;}while(k<r&&d==1);r*=2;}while(d==1);
 if(d==n){do{ys=(mulmod(ys,ys,n)+c)%n;d=gcd(x>ys?x-ys:ys-x,n);}while(d==1);}
 if(d!=n)return d;}}
static u64 fs[64];static int nf;
static void fac(u64 n){if(n==1)return;if(isprime(n)){fs[nf++]=n;return;}
 for(u64 p=2;p<50;p++)if(n%p==0){fs[nf++]=p;fac(n/p);return;}
 u64 d=rho(n);fac(d);fac(n/d);}
static int primes[1229];static int npr;
static u64 tau(u64 n){u64 t=1;for(int i=0;i<npr;i++){u64 p=primes[i];if(p*p>n)break;if(n%p==0){int e=0;while(n%p==0){n/=p;e++;}t*=e+1;}}
 if(n==1)return t; nf=0;fac(n); // count multiplicities
 for(int i=0;i<nf;i++){if(fs[i]==0)continue;int e=1;for(int j=i+1;j<nf;j++)if(fs[j]==fs[i]){e++;fs[j]=0;}t*=e+1;}return t;}
int main(int argc,char**argv){
 /* usage: paltau LMIN LMAX  -- every palindrome with LMIN..LMAX digits; prints "L t P" for the
    least palindrome of each length L with tau = t (t <= 1000), then "count L N" per length. */
 int lmin=atoi(argv[1]),lmax=atoi(argv[2]);
 for(int p=2;p<10000;p++){int ok=1;for(int q=2;q*q<=p;q++)if(p%q==0){ok=0;break;}if(ok)primes[npr++]=p;}
 for(int L=lmin;L<=lmax;L++){static u64 best[1001];for(int t=0;t<=1000;t++)best[t]=0;u64 cnt=0;
  int h=(L+1)/2;u64 lo=1;for(int i=1;i<h;i++)lo*=10;u64 hi=lo*10;
  for(u64 f=lo;f<hi;f++){u64 n=f,r=(L%2)?f/10:f;while(r){n=n*10+r%10;r/=10;}cnt++;
   u64 t=tau(n);if(t<=1000&&!best[t])best[t]=n;}
  for(int t=1;t<=1000;t++)if(best[t])printf("%d %d %llu\n",L,t,(unsigned long long)best[t]);
  printf("count %d %llu\n",L,(unsigned long long)cnt);fflush(stdout);fprintf(stderr,"done L=%d\n",L);}
 return 0;}
