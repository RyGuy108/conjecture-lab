// sn: 0-1 principle tools for sorting networks, n <= 32.
// usage: sn test   NETFILE            -> prints "SORTS" or "FAILS"
//        sn prefix NETFILE K OUTFILE  -> writes distinct unsorted outputs of first K comparators (u32 each)
//        sn redund NETFILE            -> lists comparators whose removal still sorts
// NETFILE: first line n, then pairs "a b" one per line in order (layer order).
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
static int n, m, A[4096], B[4096];
static void load(const char *f){FILE*fp=fopen(f,"r"); if(!fp){perror(f);exit(2);} if(fscanf(fp,"%d",&n)!=1)exit(2); m=0; while(fscanf(fp,"%d %d",&A[m],&B[m])==2){ if(A[m]>B[m]){int t=A[m];A[m]=B[m];B[m]=t;} m++;} fclose(fp);}
// bit-parallel: channel c holds 64 input vectors. inputs indexed x = hi*64 + lo; for lo bits use 6 low input channels pattern.
static int sorts_skip(int skip){
  uint64_t ch[32]; uint64_t total = 1ULL<<n; uint64_t blocks = total>=64? total/64 : 1;
  static const uint64_t pat[6]={0xAAAAAAAAAAAAAAAAULL,0xCCCCCCCCCCCCCCCCULL,0xF0F0F0F0F0F0F0F0ULL,0xFF00FF00FF00FF00ULL,0xFFFF0000FFFF0000ULL,0xFFFFFFFF00000000ULL};
  for(uint64_t b=0;b<blocks;b++){
    for(int c=0;c<n;c++){ if(c<6) ch[c]=pat[c]; else ch[c] = ((b>>(c-6))&1)? ~0ULL:0ULL; }
    for(int k=0;k<m;k++){ if(k==skip) continue; uint64_t a=ch[A[k]], c=ch[B[k]]; ch[A[k]]=a&c; ch[B[k]]=a|c; }
    for(int c=0;c+1<n;c++) if(ch[c] & ~ch[c+1]) return 0;
  }
  return 1;
}
int main(int argc,char**argv){
  if(argc<3){fprintf(stderr,"usage\n");return 2;}
  load(argv[2]);
  if(!strcmp(argv[1],"test")){ int ok=sorts_skip(-1); printf("%s n=%d size=%d\n", ok?"SORTS":"FAILS", n, m); return ok?0:1; }
  if(!strcmp(argv[1],"redund")){ if(!sorts_skip(-1)){printf("FAILS\n");return 1;} int cnt=0; for(int k=0;k<m;k++) if(sorts_skip(k)){printf("redundant %d (%d,%d)\n",k,A[k],B[k]);cnt++;} printf("%d redundant\n",cnt); return 0; }
  if(!strcmp(argv[1],"prefix")){
    int K=atoi(argv[3]); uint64_t total=1ULL<<n; uint8_t *seen=calloc(total/8+1,1); uint64_t cnt=0;
    FILE*fo=fopen(argv[4],"wb");
    for(uint64_t x=0;x<total;x++){
      uint32_t v=(uint32_t)x;
      for(int k=0;k<K;k++){ uint32_t a=(v>>A[k])&1, b=(v>>B[k])&1; if(a&&!b){ v ^= (1u<<A[k])|(1u<<B[k]); } }
      if(!(seen[v>>3]&(1<<(v&7)))){ seen[v>>3]|=1<<(v&7);
        // sorted means ones occupy top channels: v = mask of top bits
        uint32_t ones=__builtin_popcount(v); uint32_t s = ones? (uint32_t)(((1ULL<<ones)-1) << (n-ones)) : 0;
        if(v!=s){ fwrite(&v,4,1,fo); cnt++; } }
    }
    fclose(fo); printf("%llu unsorted distinct outputs after %d comparators\n",(unsigned long long)cnt,K); return 0;
  }
  return 2;
}
