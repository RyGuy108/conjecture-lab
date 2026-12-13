// Beam search over reflection-symmetric maximal layers for small n (<=12): minimise |output set| of 0-1 vectors.
// usage: symbeam n depth width  -> prints best counts per level and best layers as JSON at the end
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef uint64_t u64;
static int n, W, NW; // NW words of bitset (2^n bits)
typedef struct { int a[16][2]; int k; } Layer;
static Layer *lays; static int nl=0, cl=0;
static int orb[80][4], no=0; // orbit: pair p and r(p) (possibly equal)
static void addlay(int *sel,int ns){ if(nl==cl){cl=cl?cl*2:1024;lays=realloc(lays,cl*sizeof(Layer));} Layer L; L.k=0;
  for(int t=0;t<ns;t++){int o=sel[t]; L.a[L.k][0]=orb[o][0];L.a[L.k][1]=orb[o][1];L.k++; if(orb[o][2]>=0){L.a[L.k][0]=orb[o][2];L.a[L.k][1]=orb[o][3];L.k++;}} lays[nl++]=L; }
static int used; static int sel[16];
static int omask(int o){int m=(1<<orb[o][0])|(1<<orb[o][1]); if(orb[o][2]>=0) m|=(1<<orb[o][2])|(1<<orb[o][3]); return m;}
static void enumL(int start,int ns){ // maximal: no orbit addable at the end
  int any=0;
  for(int o=start;o<no;o++){int m=omask(o); if(m&used) continue; any=1; used|=m; sel[ns]=o; enumL(o+1,ns+1); used&=~m;}
  // maximality check: is there any orbit (any index) addable?
  for(int o=0;o<no;o++) if(!(omask(o)&used)) return;
  (void)any; addlay(sel,ns);
}
static u64 *Mask[16][16];
static void comp(u64 *s,int i,int j){ // i<j : vectors with bit i=1, bit j=0 move to v - 2^i + 2^j
  long sh=(1L<<j)-(1L<<i); u64 *M=Mask[i][j]; u64 tmp[256]; memset(tmp,0,sizeof(u64)*NW);
  for(int w=0;w<NW;w++){u64 x=s[w]&M[w]; s[w]&=~M[w]; if(!x) continue; // move bits up by sh
    long bit=(long)w*64; long tb=bit+sh; long tw=tb>>6; int off=tb&63;
    if(NW==1){ tmp[0]|=x<<sh; continue;}
    tmp[tw]|=x<<off; if(off&&tw+1<NW) tmp[tw+1]|=x>>(64-off);}
  for(int w=0;w<NW;w++) s[w]|=tmp[w];
}
static int pc(u64*s){int c=0;for(int w=0;w<NW;w++)c+=__builtin_popcountll(s[w]);return c;}
typedef struct { u64 *s; int cnt; int par; int lay; } St;
static int cmpst(const void*a,const void*b){const St*x=a,*y=b; if(x->cnt!=y->cnt) return x->cnt-y->cnt; return memcmp(x->s,y->s,NW*8);}
int main(int argc,char**argv){ n=atoi(argv[1]); int D=atoi(argv[2]); W=atoi(argv[3]); NW=(1<<n)/64; if(NW<1)NW=1;
  for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){Mask[i][j]=calloc(256,8); for(int v=0;v<(1<<n);v++) if(((v>>i)&1)&&!((v>>j)&1)) Mask[i][j][v>>6]|=1ULL<<(v&63);}
  for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){int ri=n-1-j,rj=n-1-i; if(ri<i||(ri==i&&rj<j)) continue; // canonical rep
    if(ri==i&&rj==j){orb[no][0]=i;orb[no][1]=j;orb[no][2]=-1;orb[no][3]=-1;no++;}
    else { if(ri==i||ri==j||rj==i||rj==j) continue; orb[no][0]=i;orb[no][1]=j;orb[no][2]=ri;orb[no][3]=rj;no++;}}
  used=0; enumL(0,0); fprintf(stderr,"orbits %d maximal symmetric layers %d\n",no,nl);
  // levels
  St **lev=malloc(sizeof(St*)*(D+1)); int *ln=malloc(sizeof(int)*(D+1));
  lev[0]=malloc(sizeof(St)); lev[0][0].s=calloc(NW,8); for(int v=0;v<(1<<n);v++) lev[0][0].s[v>>6]|=1ULL<<(v&63); if(n<6) lev[0][0].s[0]&=(1ULL<<(1<<n))-1;
  lev[0][0].cnt=1<<n; lev[0][0].par=-1; lev[0][0].lay=-1; ln[0]=1;
  u64 buf[256];
  for(int d=1; d<=D; d++){
    static int hist[16385]; memset(hist,0,sizeof hist);
    for(int a=0;a<ln[d-1];a++) for(int l=0;l<nl;l++){ memcpy(buf,lev[d-1][a].s,NW*8); for(int k=0;k<lays[l].k;k++) comp(buf,lays[l].a[k][0],lays[l].a[k][1]); hist[pc(buf)]++; }
    int T=0, acc=0; for(T=0;T<=16384;T++){acc+=hist[T]; if(acc>=W) break;} if(T>16384)T=16384;
    int cap = acc + 8; St *ch=malloc(sizeof(St)*(size_t)cap); int nc=0; int eqT=0;
    for(int a=0;a<ln[d-1];a++) for(int l=0;l<nl;l++){ memcpy(buf,lev[d-1][a].s,NW*8); for(int k=0;k<lays[l].k;k++) comp(buf,lays[l].a[k][0],lays[l].a[k][1]); int c=pc(buf);
      if(c>T) continue; if(nc>=cap) continue; ch[nc].s=malloc(NW*8); memcpy(ch[nc].s,buf,NW*8); ch[nc].cnt=c; ch[nc].par=a; ch[nc].lay=l; nc++; (void)eqT; }
    qsort(ch,nc,sizeof(St),cmpst); int m=0; for(int i=0;i<nc;i++){ if(m>0 && ch[m-1].cnt==ch[i].cnt && !memcmp(ch[m-1].s,ch[i].s,NW*8)) {free(ch[i].s); continue;} ch[m++]=ch[i]; }
    if(m>W){ for(int i=W;i<m;i++) free(ch[i].s); m=W; }
    lev[d]=ch; ln[d]=m; fprintf(stderr,"depth %d states %d best %d worst %d\n",d,m,ch[0].cnt,ch[m-1].cnt);
  }
  // print best few networks
  for(int b=0;b<ln[D]&&b<5;b++){ int idx[16]; int a=b; for(int d=D;d>=1;d--){idx[d]=a; a=lev[d][a].par;}
    printf("{\"outs\": %d, \"layers\": [",lev[D][b].cnt);
    for(int d=1;d<=D;d++){ Layer*L=&lays[lev[d][idx[d]].lay]; printf("%s[",d>1?", ":""); for(int k=0;k<L->k;k++) printf("%s[%d, %d]",k?", ":"",L->a[k][0],L->a[k][1]); printf("]"); }
    printf("]}\n"); }
  return 0; }
