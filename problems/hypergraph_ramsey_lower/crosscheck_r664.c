/* Independent cross-check in C (a second check besides verify.py; build with
 *   gcc -O2 -o crosscheck crosscheck_r664.c
 * and feed it "q s t n z1 ... zn" from a record). q prime, colour-0 cross-ratio set Z
 * read from stdin as "q s t n z1 ... zn". Colour of a 4-set = [j-class of cross ratio in Z]
 * where membership is tested on the canonical form min over the 6-orbit (computed here
 * with extended-Euclid inverses), independently of verify.py. Counts monochromatic s-sets
 * (colour 0) and t-sets (colour 1) containing inf, 0, 1, by brute force over all
 * (s-3)/(t-3)-subsets of F_q \ {0,1} (no pruning). */
#include <stdio.h>
#include <stdlib.h>
static long q;
static long md(long a){ a%=q; return a<0?a+q:a; }
static long inv(long a){ long t=0,nt=1,r=q,nr=md(a); while(nr){ long k=r/nr, x; x=t-k*nt; t=nt; nt=x; x=r-k*nr; r=nr; nr=x; } return md(t); }
static char *inZ; /* indexed by canonical rep */
static long canon(long l){ long v[6]; v[0]=l; v[1]=inv(l); v[2]=md(1-l); v[3]=inv(md(1-l)); v[4]=md(l*inv(md(l-1))); v[5]=md(md(l-1)*inv(l)); long m=v[0]; for(int i=1;i<6;i++) if(v[i]<m) m=v[i]; return m; }
/* points: q stands for infinity. cross ratio (a,b;c,d) = (a-c)(b-d)/((a-d)(b-c)) */
static int colour(long a,long b,long c,long d){
  long num=1, den=1;
  long P[4][3]={{a,c,1},{b,d,1},{a,d,0},{b,c,0}};
  for(int i=0;i<4;i++){ long x=P[i][0], y=P[i][1]; if(x==q||y==q) continue; if(P[i][2]) num=md(num*md(x-y)); else den=md(den*md(x-y)); }
  long l=md(num*inv(den));
  return inZ[canon(l)]?0:1;
}
int main(){
  long s,t,n; if(scanf("%ld %ld %ld %ld",&q,&s,&t,&n)!=4) return 2;
  inZ=calloc(q,1); for(long i=0;i<n;i++){ long z; if(scanf("%ld",&z)!=1) return 2; inZ[canon(z)]=1; }
  /* sanity: membership closed under orbit already by canon; check given list equals union of orbits */
  long cnt[2]={0,0};
  long Inf=q;
  for(int pass=0;pass<2;pass++){
    int c=pass, m=(pass==0?s:t); long found=0;
    if(m!=6){ printf("only m=6 implemented\n"); return 2; }
    /* triples x<y<z in 2..q-1 */
    for(long x=2;x<q;x++){ if(colour(Inf,0,1,x)!=c) continue;
      for(long y=x+1;y<q;y++){ if(colour(Inf,0,1,y)!=c||colour(Inf,0,x,y)!=c||colour(Inf,1,x,y)!=c||colour(0,1,x,y)!=c) continue;
        for(long z=y+1;z<q;z++){
          if(colour(Inf,0,1,z)!=c) continue;
          if(colour(Inf,0,x,z)!=c||colour(Inf,1,x,z)!=c||colour(0,1,x,z)!=c) continue;
          if(colour(Inf,0,y,z)!=c||colour(Inf,1,y,z)!=c||colour(0,1,y,z)!=c) continue;
          if(colour(Inf,x,y,z)!=c||colour(0,x,y,z)!=c||colour(1,x,y,z)!=c) continue;
          found++;
        }}}
    cnt[c]=found;
  }
  printf("q=%ld monochromatic 6-sets through inf,0,1: colour0 %ld colour1 %ld\n",q,cnt[0],cnt[1]);
  return (cnt[0]||cnt[1])?1:0;
}
