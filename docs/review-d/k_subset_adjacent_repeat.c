/* Finds the block behind docs/review-d/k_subset_12_4_len507.txt (written in the audit of 2026-12-22 by claude-fable-5-2).

       cc -O2 -o adjacent docs/review-d/k_subset_adjacent_repeat.c
       ./adjacent 12 4 11 2000000 1000 1 4  0 11 1 2 3       # n k r nodes restarts seed copies  first k+1 symbols

   g = (0 1 ... r-1) fixes the other symbols. The search looks for a block one symbol longer than the number of g-orbits of
   k-subsets, in which windows 0 and 1 lie in the same orbit and all other windows in distinct other orbits. Then
   the cyclic sequence B g(B) g^2(B) ... of length T gives a cover of length T+k-3. "copies" is how often each fixed symbol
   occurs in the block. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define MAXM 128
int n,k,r,m,L; int orb[1<<13]; char used[4096]; int B[MAXM]; int nfix_needed, fixcnt_max;
long long nodes, limit;
static unsigned long long s=88172645463325252ULL;
static inline unsigned rnd(){ s^=s<<13; s^=s>>7; s^=s<<17; return (unsigned)(s>>11);}
int g(int x){ return x<r ? (x+1)%r : x; }
int gm(int mask){ int o=0; for(int x=0;x<n;x++) if(mask>>x&1) o|=1<<g(x); return o; }
int sym(int p){ // symbol at position p of B g(B) ...
  int q=p/L, i=p%L; int x=B[i]; if(x<r) x=(x+q)%r; return x; }
int wmask(int p){ int mk=0; for(int i=0;i<k;i++){ int x=sym(p+i); if(mk>>x&1) return -1; mk|=1<<x;} return mk; }
int cnt[16];
int dfs(int i){
  if(++nodes>limit) return 0;
  if(i==L){
    int w[8]; int ok=1,j;
    for(j=0;j<k-1;j++){ int mk=wmask(L-k+1+j); if(mk<0||used[orb[mk]]) {ok=0;break;} w[j]=orb[mk]; used[w[j]]=1; }
    for(int q=0;q<j;q++) used[w[q]]=0;
    return ok;
  }
  int perm[16]; for(int x=0;x<n;x++) perm[x]=x;
  for(int x=n-1;x>0;x--){ int y=rnd()%(x+1); int t=perm[x];perm[x]=perm[y];perm[y]=t; }
  for(int a=0;a<n;a++){ int x=perm[a];
    int bad=0; for(int j=1;j<k&&j<=i;j++) if(B[i-j]==x) {bad=1;break;}
    if(bad) continue;
    if(x>=r){ if(cnt[x]>=fixcnt_max) continue; }
    else { // remaining positions must still fit the fixed symbols
    }
    B[i]=x;
    // remaining slots vs needed fixed symbols
    int need=0; for(int y=r;y<n;y++) need+= fixcnt_max-cnt[y]-(y==x);
    if(need > (L-1-i)) continue;
    int mk=0; for(int j=0;j<k;j++) mk|=1<<B[i-j];
    int o=orb[mk]; if(used[o]) continue;
    used[o]=1; cnt[x]++;
    if(dfs(i+1)) return 1;
    used[o]=0; cnt[x]--;
    if(nodes>limit) return 0;
  }
  return 0;
}
int main(int argc,char**argv){
  n=atoi(argv[1]);k=atoi(argv[2]);r=atoi(argv[3]); limit=atoll(argv[4]); int restarts=atoi(argv[5]); s^=atoll(argv[6])*0x9E3779B97F4A7C15ULL; fixcnt_max=atoi(argv[7]);
  // start symbols given as argv[8..] (k+1 symbols)
  int norb=0; memset(orb,-1,sizeof orb);
  for(int mk=0;mk<(1<<n);mk++){ if(__builtin_popcount(mk)!=k||orb[mk]>=0) continue; int c=mk; do{ orb[c]=norb; c=gm(c);}while(c!=mk); norb++; }
  L=norb+1; fprintf(stderr,"orbits %d block %d\n",norb,L);
  for(int t=0;t<restarts;t++){
    memset(used,0,sizeof used); memset(cnt,0,sizeof cnt);
    for(int i=0;i<=k;i++){ B[i]=atoi(argv[8+i]); cnt[B[i]]++; }
    int m0=0,m1=0; for(int j=0;j<k;j++){ m0|=1<<B[j]; m1|=1<<B[j+1]; }
    if(orb[m0]!=orb[m1]||__builtin_popcount(m0)!=k||__builtin_popcount(m1)!=k){ fprintf(stderr,"bad start\n"); return 2; }
    used[orb[m0]]=1; nodes=0;
    if(dfs(k+1)){ printf("FOUND restart %d: ",t); for(int i=0;i<L;i++) printf("%x",B[i]); printf("\n"); return 0; }
  }
  printf("none\n"); return 1;
}
