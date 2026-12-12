/* Fast Fractran simulator on exponent vectors.
   stdin: d k ; then k lines: den[0..d-1] num[0..d-1] ; then maxsteps report_every
   stdout: status (HALT/RUN/OVF) steps, final vector, rule counts.
   With report_every>0 prints "T steps rule-hist-since-last v..." snapshots. */
#include <stdio.h>
#include <stdint.h>
int main(void){
  int d,k; if(scanf("%d %d",&d,&k)!=2) return 1;
  long long den[16][16], del[16][16];
  for(int i=0;i<k;i++){ long long nm; for(int j=0;j<d;j++) scanf("%lld",&den[i][j]);
    for(int j=0;j<d;j++){ scanf("%lld",&nm); del[i][j]=nm-den[i][j]; } }
  long long maxsteps, rep; scanf("%lld %lld",&maxsteps,&rep);
  long long v[16]={0}; v[0]=1; long long cnt[16]={0};
  long long s=0; int st=1;
  for(;s<maxsteps;s++){
    int r=-1;
    for(int i=0;i<k;i++){ int ok=1; for(int j=0;j<d;j++) if(v[j]<den[i][j]){ok=0;break;} if(ok){r=i;break;} }
    if(r<0){ st=0; break; }
    for(int j=0;j<d;j++) v[j]+=del[r][j];
    cnt[r]++;
    if(rep<0 && r==(int)(-rep-1)){ printf("R %lld",s+1); for(int j=0;j<d;j++) printf(" %lld",v[j]); printf("\n"); }
    for(int j=0;j<d;j++) if(v[j]>(1LL<<60)){ st=2; }
    if(st==2) break;
    if(rep>0 && (s+1)%rep==0){ printf("T %lld",s+1); for(int j=0;j<d;j++) printf(" %lld",v[j]); printf("\n"); }
  }
  printf("%s %lld", st==0?"HALT":(st==1?"RUN":"OVF"), s);
  for(int j=0;j<d;j++) printf(" %lld",v[j]); printf(" |");
  for(int i=0;i<k;i++) printf(" %lld",cnt[i]); printf("\n");
  return 0;
}
