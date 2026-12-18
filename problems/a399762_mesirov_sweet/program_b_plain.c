// Prototype for A399762 / A398229: histogram N(g) over monic g of degree n over GF(2),
// N(g) = number of sequences of polynomials of degree 1 or 2 with continuant g.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
static int n; static uint32_t *c; static uint32_t mask;
static void rec(uint32_t P, uint32_t Q, int d){
  int r=n-d;
  if(r==1){ uint32_t xp=P<<1; c[(xp^Q)&mask]++; c[(xp^P^Q)&mask]++; return; }
  if(r==2){ uint32_t x2=P<<2, x1=P<<1;
    c[(x2^Q)&mask]++; c[(x2^P^Q)&mask]++; c[(x2^x1^Q)&mask]++; c[(x2^x1^P^Q)&mask]++;
    // also two degree-1 steps
  }
  // degree-1 quotients x, x+1
  { uint32_t a=(P<<1)^Q; rec(a,P,d+1); rec(a^P,P,d+1); }
  if(r>2){ uint32_t x2=P<<2, x1=P<<1;
    rec(x2^Q,P,d+2); rec(x2^P^Q,P,d+2); rec(x2^x1^Q,P,d+2); rec(x2^x1^P^Q,P,d+2); }
}
int main(int argc,char**argv){
  n=atoi(argv[1]); mask=(1u<<n)-1; c=calloc((size_t)1<<n,4);
  rec(1,0,0);
  uint64_t tot=0; unsigned __int128 sq=0; uint32_t mn=0xffffffff; uint64_t nmin=0;
  for(uint64_t g=0; g<((uint64_t)1<<n); g++){ tot+=c[g]; sq+=(unsigned __int128)c[g]*c[g]; if(c[g]<mn){mn=c[g];nmin=0;} if(c[g]==mn) nmin++; }
  char b[64]; int L=0; unsigned __int128 t=sq; do{ b[L++]='0'+(int)(t%10); t/=10; }while(t);
  printf("n=%d total=%llu min=%u (attained by %llu g) sumsq=",n,(unsigned long long)tot,mn,(unsigned long long)nmin); while(L) putchar(b[--L]); putchar('\n');
  if(argc>2){ FILE*f=fopen(argv[2],"wb"); fwrite(c,4,(size_t)1<<n,f); fclose(f); }
  return 0;
}
