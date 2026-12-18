// Sample n=31 sign vectors (e0=en=+1), run program B's decision check() on each, and print the
// decision with a category, for an exact re-decision in Python. Not part of the count.
#define main progb_main
#include "program_b_e0en.c"
#undef main
static uint64_t s=88172645463325252ULL;
static uint64_t xr(void){ s^=s<<13; s^=s>>7; s^=s<<17; return s; }
int main(int argc,char**argv){
  n=31; init_cyclo(); long long want=atoll(argv[1]); long long draws=atoll(argv[2]);
  for(int j=0;j<M;j++){ double t=M_PI*j/(M-1); for(int k=0;k<=n;k++){ cr[j][k]=cos(k*t); ci[j][k]=sin(k*t);} }
  long long got[7]={0};
  for(long long it=0; it<draws; it++){
    uint64_t r=xr(); e[0]=1; e[n]=1; for(int k=1;k<n;k++) e[k]=((r>>k)&1)?1:-1;
    resync();
    double mn=1e18; for(int j=0;j<M;j++){ double v=fr[j]*fr[j]+fi[j]*fi[j]; if(v<mn) mn=v; }
    long long g0=ngrid, c0=ncert, rc0=nrejcert, b0=nborder, t0=ntang;
    fflush(stdout); int res=check();
    int cat;
    if(ngrid==g0) cat=(mn>0.99)?1:0;        // 0 grid reject, 1 grid reject with min |f|^2 in (0.99, 1)
    else if(nborder>b0) cat=5;              // border (printed B line)
    else if(ncert>c0) cat=(ntang>t0)?4:3;   // 3 certified, 4 certified after a tangency exclusion
    else cat=(ntang>t0)?6:2;                 // rejected after the grid: 2 without, 6 with an exact zero at some pi p/q
    if(got[cat]>=want) continue; got[cat]++;
    printf("S %d %d",cat,res); for(int k=0;k<=n;k++) printf(" %d",e[k]); printf("\n");
  }
  fprintf(stderr,"samples per category:"); for(int c=0;c<7;c++) fprintf(stderr," %lld",got[c]); fprintf(stderr,"\n");
  return 0;
}
