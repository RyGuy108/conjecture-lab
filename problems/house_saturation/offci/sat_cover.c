/* Off-CI filter: reads graph6 (n <= 31) on stdin, prints the house-saturated graphs with their edge count.
   House: triangle r x y and 4-cycle x y z w (edges rx, ry, xy, yz, zw, wx).
   Method: walk over all placements of the house with one edge left out and mark the pair left out,
   by the role of the left-out edge (roof rx, chord xy, side yz, floor zw). G is house-saturated iff
   the marked pairs are exactly the non-edges: a marked edge is a house in G, an unmarked non-edge
   can be added without making a house. */
#include <stdio.h>
#include <string.h>
typedef unsigned int B;
#define EACH(v,S) for(B s_##v=(S);s_##v&&((v=__builtin_ctz(s_##v)),1);s_##v&=s_##v-1)
#define BIT(v) (1u<<(v))
static int n; static B N[32], M[32];
static void mark(int u,B S){int v; M[u]|=S; EACH(v,S) M[v]|=BIT(u);}
static int saturated(void){
  int x,y,z,w; memset(M,0,sizeof M);
  for(x=0;x<n;x++) EACH(y,N[x]) {
    /* xy is an edge: it is the chord of the house */
    B ex=BIT(x)|BIT(y), T=N[x]&N[y];
    EACH(w,N[x]&~BIT(y)) {
      B Z=N[y]&N[w]&~ex;                       /* 4-cycle x y z w */
      EACH(z,Z) mark(x,N[y]&~(ex|BIT(z)|BIT(w)));   /* roof rx missing, ry present */
      if(T&~BIT(w)) {
        B R=T&~BIT(w); int one=!(R&(R-1));
        B side=N[w]&~ex, flo=N[y]&~(BIT(x)|BIT(w));
        if(one){side&=~R;flo&=~R;}
        mark(y,side);                          /* side yz missing: zw, wx present */
        mark(w,flo);                           /* floor zw missing: yz, wx present */
      }
    }
    for(z=0;z<n;z++) if(M[z]&N[z]) return 0;
  }
  /* chord xy missing: common neighbour r, path x w z y avoiding r */
  for(w=0;w<n;w++) EACH(z,N[w]) EACH(x,N[w]&~BIT(z)) EACH(y,N[z]&~(BIT(w)|BIT(x)))
    if(N[x]&N[y]&~(BIT(w)|BIT(z))) mark(x,BIT(y));
  for(z=0;z<n;z++) if(M[z]!=((BIT(n)-1)&~N[z]&~BIT(z))) return 0;
  return 1;
}
int main(void){ char s[256]; long read=0,kept=0;
  while(fgets(s,sizeof s,stdin)){ if(s[0]=='>')continue; s[strcspn(s,"\n")]=0;
    n=s[0]-63; memset(N,0,sizeof N); int p=1,b=5,m=0;
    for(int j=1;j<n;j++)for(int i=0;i<j;i++){ if((s[p]-63)>>b&1){N[i]|=BIT(j);N[j]|=BIT(i);m++;} if(--b<0){b=5;p++;} }
    read++; if(saturated()){kept++; printf("%s %d\n",s,m);} }
  fprintf(stderr,"n=%d read=%ld saturated=%ld\n",n,read,kept); return 0; }
