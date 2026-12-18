// A399762 / A398229: histogram N(g) over monic g of degree n over GF(2).
// N(g) = # sequences of polys of degree 1 or 2 (all 6 of them) with continuant g.
// Head recursion to remaining degree <= R, then tail tables: g = P*u ^ Q*v,
// (u,v) = (K(tail), K(tail minus first)). Radix-buffered increments for locality.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <immintrin.h>
static int n, R; static uint32_t *c; static uint32_t mask;
typedef struct { uint32_t u, v; } pr;
static pr *T[16]; static size_t Tn[16];
static inline uint64_t clmul(uint64_t a, uint64_t b){
  __m128i x=_mm_cvtsi64_si128(a), y=_mm_cvtsi64_si128(b);
  return (uint64_t)_mm_cvtsi128_si64(_mm_clmulepi64_si128(x,y,0)); }
// radix buffers
#define BB 8
#define NBK (1<<BB)
#define CAP 1024
static uint32_t buf[NBK][CAP]; static int bn[NBK]; static int sh;
static uint32_t *cur;
static inline void flush(int b){ uint32_t *q=buf[b]; int m=bn[b]; for(int i=0;i<m;i++) cur[q[i]]++; bn[b]=0; }
static inline void put(uint32_t g){ int b=g>>sh; buf[b][bn[b]++]=g; if(bn[b]==CAP) flush(b); }
static int direct=0;
static void tails(uint32_t P, uint32_t Q, int r){
  pr *t=T[r]; size_t m=Tn[r];
  if(direct){ for(size_t i=0;i<m;i++){ uint32_t g=(uint32_t)(clmul(P,t[i].u)^clmul(Q,t[i].v))&mask; cur[g]++; } }
  else for(size_t i=0;i<m;i++){ uint32_t g=(uint32_t)(clmul(P,t[i].u)^clmul(Q,t[i].v))&mask; put(g); }
}
static void rec(uint32_t P, uint32_t Q, int r){
  if(r<=R){ tails(P,Q,r); return; }
  for(uint32_t a=2;a<8;a++){ int k=(a>=4)?2:1; if(k>r) continue;
    rec((uint32_t)clmul(a,P)^Q, P, r-k); }
}
// build tail tables: all sequences with total degree r: pairs (K(seq), K(seq minus first))
static void buildT(int r){
  // enumerate sequences, compute K via product from the right
  size_t cap=1; for(int i=0;i<r;i++) cap*=4; T[r]=malloc(sizeof(pr)*(cap+1)); Tn[r]=0;
  // recursive: list of (A,B) where A=K(seq), B=K(seq minus first); prepend element a: (a*A+B, A)
  if(r==0){ T[0][0].u=1; T[0][0].v=0; Tn[0]=1; return; }
  for(uint32_t a=2;a<8;a++){ int k=(a>=4)?2:1; if(k>r) continue;
    for(size_t i=0;i<Tn[r-k];i++){ uint32_t A=T[r-k][i].u, B=T[r-k][i].v;
      // prepend a to sequence s: K(a,s)=a*K(s)+K(s minus first); and (a,s) minus first = s
      T[r][Tn[r]].u=(uint32_t)clmul(a,A)^B; T[r][Tn[r]].v=A; Tn[r]++; } }
}
int main(int argc,char**argv){
  n=atoi(argv[1]); R=atoi(argv[2]); direct=argc>3?atoi(argv[3]):0;
  mask=(n==32)?0xffffffffu:((1u<<n)-1); c=calloc((size_t)1<<n,4);
  sh=n-BB; if(sh<0) sh=0;
  for(int r=0;r<=R;r++) buildT(r);
  // r==0 tail: g = P*1 ^ Q*0 = P. Head recursion starts from (1,0) with r=n.
  if(n<=R+2){ cur=c; rec(1,0,n); for(int b=0;b<NBK;b++) flush(b); }
  else {
    // symmetry sigma: x->x+1. First quotient classes: {x,x^2} -> X (images under sigma: {x+1,x^2+1}); {x^2+x, x^2+x+1} -> Y (sigma-fixed).
    uint32_t *X=calloc((size_t)1<<n,4);
    cur=X; rec((uint32_t)clmul(2,1),1,n-1); rec((uint32_t)clmul(4,1),1,n-2); for(int b=0;b<NBK;b++) flush(b);
    cur=c; rec((uint32_t)clmul(6,1),1,n-2); rec((uint32_t)clmul(7,1),1,n-2); for(int b=0;b<NBK;b++) flush(b);
    // sigma on monic degree-n polys: g = x^n + low; sigma(g) = (x+1)^n + sigma(low), reduce to low bits
    uint64_t pw[64]; pw[0]=1; for(int i=1;i<=n;i++) pw[i]=clmul(pw[i-1],3);
    uint32_t tb[4][256];
    for(int j=0;j<4;j++) for(int b=0;b<256;b++){ uint64_t s=0; for(int i=0;i<8;i++) if((b>>i)&1 && 8*j+i<n) s^=pw[8*j+i]; tb[j][b]=(uint32_t)s; }
    uint32_t top=(uint32_t)pw[n]&mask;
    for(uint64_t g=0; g<((uint64_t)1<<n); g++){ uint32_t s=top^tb[0][g&255]^tb[1][(g>>8)&255]^tb[2][(g>>16)&255]^tb[3][(g>>24)&255]; s&=mask;
      c[g]+=X[g]+X[s]; }
    free(X);
  }
  uint64_t tot=0; unsigned __int128 sq=0; uint32_t mn=0xffffffff; uint64_t nmin=0; uint32_t mx=0; uint64_t argmin=0;
  for(uint64_t g=0; g<((uint64_t)1<<n); g++){ uint32_t x=c[g]; tot+=x; sq+=(unsigned __int128)x*x; if(x>mx)mx=x; if(x<mn){mn=x;nmin=0;argmin=g;} if(x==mn) nmin++; }
  char s[64]; int L=0; unsigned __int128 t=sq; do{ s[L++]='0'+(int)(t%10); t/=10; }while(t); 
  printf("n=%d total=%llu min=%u (attained by %llu g, first g=x^%d+0x%llx) max=%u sumsq=",n,(unsigned long long)tot,mn,(unsigned long long)nmin,n,(unsigned long long)argmin,mx);
  while(L) putchar(s[--L]); putchar('\n');
  if(argc>4){ FILE*f=fopen(argv[4],"wb"); fwrite(c,4,(size_t)1<<n,f); fclose(f); }
  return 0;
}
