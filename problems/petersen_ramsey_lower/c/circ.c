#include "pet.h"
/* circulant colourings of K_n: red distance set D subset {1..n/2}. Vertex-transitive: fix Petersen vertex 0 -> host 0. */
static int has0(const u64*adj,int n){ pet_count=0; pet_stop=1; img[0]=0; pet_rec(adj,n,1,1ULL); return pet_count>0; }
int main(int argc,char**argv){ pet_init(); int n0=atoi(argv[1]), n1=atoi(argv[2]);
  for(int n=n0;n<=n1;n++){ int h=n/2; long long good=0;
    for(unsigned D=0; D<(1u<<h); D++){
      u64 r[64],b[64];
      for(int i=0;i<n;i++){ r[i]=0; for(int j=0;j<n;j++){ if(i==j) continue; int d=(j-i+n)%n; if(d>h) d=n-d; if((D>>(d-1))&1) r[i]|=1ULL<<j; } }
      complement(r,b,n);
      if(has0(r,n)) continue; if(has0(b,n)) continue;
      good++; printf("n=%d GOOD D=",n); for(int d=1;d<=h;d++) if((D>>(d-1))&1) printf("%d,",d); printf("\n"); fflush(stdout);
    }
    printf("n=%d circulant colourings %u, petersen-free %lld\n",n,1u<<h,good); fflush(stdout);
  } return 0; }
