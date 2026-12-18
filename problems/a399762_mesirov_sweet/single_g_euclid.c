// Independent check of N(g) for one monic g over GF(2): count p with deg p < n, gcd(p,g)=1,
// all partial quotients of g/p of degree <= 2 (direct Euclid on every p). Usage: ng n hexlow
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
static int deg(uint64_t a){ return 63-__builtin_clzll(a); }
int main(int argc,char**argv){
  int n=atoi(argv[1]); uint64_t g=strtoull(argv[2],0,16)|(1ULL<<n); long long cnt=0;
  for(uint64_t p=1;p<(1ULL<<n);p++){
    uint64_t a=g,b=p; int ok=1;
    while(b){ int d=deg(a)-deg(b); if(d>2){ok=0;break;} // quotient degree d (>=1 except possibly never since deg b<deg a)
      uint64_t r=a; while(r && deg(r)>=deg(b)) r^=b<<(deg(r)-deg(b));
      a=b; b=r; }
    if(ok && a==1) cnt++;
  }
  printf("n=%d g=x^%d+0x%llx N(g)=%lld\n",n,n,(unsigned long long)(g^(1ULL<<n)),cnt);
  return 0; }
