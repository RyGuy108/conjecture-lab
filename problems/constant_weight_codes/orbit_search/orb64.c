// Orbit-based constant weight code search: orbits of w-subsets of [n] under a perm group,
// admissible orbits, conflict graph, MWIS by iterated local search.
// usage: orb n d w genfile seconds seed outfile
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>
typedef uint64_t u32; typedef uint64_t u64;
static int n, d, w; static u64 B[40][40];
static double now(){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec+1e-9*t.tv_nsec;}
static u64 rnk(u32 m){u64 r=0;int i=1;while(m){int b=__builtin_ctzll(m);r+=B[b][i];i++;m&=m-1;}return r;}
static u32 unrnk(u64 r){u32 m=0;for(int i=w;i>=1;i--){int b=i-1;while(B[b+1][i]<=r)b++;r-=B[b][i];m|=1ull<<b;}return m;}
static u64 rs=88172645463325252ULL; static u64 xr(){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return rs;}
static int ng; static int G[16][64];
static u32 app(int g,u32 m){u32 r=0;while(m){int b=__builtin_ctzll(m);r|=1ull<<G[g][b];m&=m-1;}return r;}
static int32_t *oid; static u64 *rep; static int *osz; static int norb;
// neighbor enumeration
static int *mark; static int stamp=1; static int *nb; static int nnb; static int selfhit; static int curorb;
static int inb[64],outb[64],ni,no;
static void visit(u32 m){int o=oid[rnk(m)]; if(o==curorb){selfhit=1;return;} if(mark[o]!=stamp){mark[o]=stamp;nb[nnb++]=o;}}
static void rec_out(u32 m,int k,int st,int left){ if(left==0){visit(m);return;} for(int j=st;j<no;j++) rec_out(m|(1ull<<outb[j]),k,j+1,left-1);}
static void rec_in(u32 m,int k,int st,int left){ if(left==0){rec_out(m,k,0,k);return;} for(int j=st;j<ni;j++) rec_in(m&~(1ull<<inb[j]),k,j+1,left-1);}
// graph
static int V; static int *vw; static int **adj; static int *deg; static int *v2o;
// MWIS state
static char *inS; static int *tight; static long long *nw; static long long cur;
static void ins(int v){inS[v]=1;cur+=vw[v];for(int i=0;i<deg[v];i++){int u=adj[v][i];tight[u]++;nw[u]+=vw[v];}}
static void del(int v){inS[v]=0;cur-=vw[v];for(int i=0;i<deg[v];i++){int u=adj[v][i];tight[u]--;nw[u]-=vw[v];}}
static int *Q; static char *inQ; static int qh,qt,QN;
static void push(int v){if(!inQ[v]){inQ[v]=1;Q[qt]=v;qt=(qt+1)%QN;}}
static int pop(){int v=Q[qh];qh=(qh+1)%QN;inQ[v]=0;return v;}
static void force(int v){for(int i=0;i<deg[v];i++){int u=adj[v][i];if(inS[u]){del(u);for(int j=0;j<deg[u];j++)push(adj[u][j]);}}ins(v);}
static int *L; static int *tmpm; static int tstamp=1;
static int try21(int u){ // remove u, insert independent set of 1-tight neighbors with larger weight
  int nl=0; for(int i=0;i<deg[u];i++){int v=adj[u][i]; if(!inS[v]&&tight[v]==1) L[nl++]=v;}
  if(nl<2) return 0;
  // random order then sort by weight desc (insertion sort on small lists ok)
  for(int i=nl-1;i>0;i--){int j=xr()%(i+1);int t=L[i];L[i]=L[j];L[j]=t;}
  for(int i=1;i<nl;i++){int x=L[i],j=i;while(j>0&&vw[L[j-1]]<vw[x]){L[j]=L[j-1];j--;}L[j]=x;}
  tstamp++; long long tot=0; int ns=0;
  for(int i=0;i<nl;i++){int v=L[i]; if(tmpm[v]==tstamp) continue; L[ns++]=v; tot+=vw[v]; for(int j=0;j<deg[v];j++) tmpm[adj[v][j]]=tstamp;}
  if(tot<=vw[u]) return 0;
  del(u); for(int i=0;i<ns;i++) ins(L[i]);
  for(int j=0;j<deg[u];j++) push(adj[u][j]);
  return 1;
}
static void localsearch(){
  while(qh!=qt){int v=pop();
    if(!inS[v]){ if(tight[v]==0){ins(v);} else if(vw[v]>nw[v]){force(v);} else if(tight[v]==1){ int u=-1; for(int i=0;i<deg[v];i++) if(inS[adj[v][i]]){u=adj[v][i];break;} if(u>=0) try21(u);} }
    else try21(v);
  }
}
int main(int argc,char**argv){
  if(argc<8){fprintf(stderr,"usage\n");return 1;}
  n=atoi(argv[1]);d=atoi(argv[2]);w=atoi(argv[3]); double tl=atof(argv[5]); rs^=(u64)atoll(argv[6])*0x9E3779B97F4A7C15ULL; for(int i=0;i<10;i++)xr();
  FILE*f=fopen(argv[4],"r"); int nn; if(fscanf(f,"%d %d",&nn,&ng)!=2||nn!=n){fprintf(stderr,"gen n mismatch\n");return 1;}
  for(int g=0;g<ng;g++)for(int i=0;i<n;i++) if(fscanf(f,"%d",&G[g][i])!=1) return 1; fclose(f);
  for(int i=0;i<40;i++){B[i][0]=1;for(int j=1;j<40;j++)B[i][j]=i?B[i-1][j-1]+B[i-1][j]:0;}
  double t0=now(); u64 N=B[n][w];
  oid=malloc(N*4); memset(oid,0xff,N*4);
  int cap=1024; rep=malloc(cap*8); osz=malloc(cap*4); norb=0;
  u64 *st=malloc(N*8);
  for(u64 r=0;r<N;r++){ if(oid[r]>=0) continue; if(norb==cap){cap*=2;rep=realloc(rep,cap*8);osz=realloc(osz,cap*4);}
    int o=norb++; rep[o]=r; oid[r]=o; int sp=0; st[sp++]=r; int sz=0;
    while(sp){u64 x=st[--sp]; sz++; u32 m=unrnk(x); for(int g=0;g<ng;g++){u64 y=rnk(app(g,m)); if(oid[y]<0){oid[y]=o;st[sp++]=y;}}}
    osz[o]=sz; }
  free(st);
  fprintf(stderr,"N=%llu orbits=%d (%.1fs)\n",(unsigned long long)N,norb,now()-t0);
  mark=calloc(norb,4); nb=malloc(norb*4);
  int *o2v=malloc(norb*4); int **oadj=malloc(norb*sizeof(int*)); int *odeg=malloc(norb*4);
  int K=d/2-1; V=0; long long E=0;
  for(int o=0;o<norb;o++){ u32 m=unrnk(rep[o]); ni=no=0; for(int b=0;b<n;b++){ if(m>>b&1) inb[ni++]=b; else outb[no++]=b;}
    stamp++; nnb=0; selfhit=0; curorb=o;
    for(int k=1;k<=K && !selfhit;k++) rec_in(m,k,0,k);
    if(selfhit){o2v[o]=-1; oadj[o]=0; odeg[o]=0; continue;}
    o2v[o]=V++; oadj[o]=malloc((nnb?nnb:1)*4); memcpy(oadj[o],nb,nnb*4); odeg[o]=nnb; E+=nnb; }
  V=0; for(int o=0;o<norb;o++) if(o2v[o]>=0) V++;
  vw=malloc(V*4); adj=malloc(V*sizeof(int*)); deg=malloc(V*4); v2o=malloc(V*4);
  long long totw=0;
  for(int o=0;o<norb;o++){int v=o2v[o]; if(v<0) continue; v2o[v]=o; vw[v]=osz[o]; totw+=osz[o]; int c=0; for(int i=0;i<odeg[o];i++){int u=o2v[oadj[o][i]]; if(u>=0) oadj[o][c++]=u;} adj[v]=oadj[o]; deg[v]=c;}
  // symmetrize check not needed (group-invariant relation is symmetric); but enforce
  fprintf(stderr,"admissible V=%d E(dir)=%lld totalweight=%lld (%.1fs)\n",V,E,totw,now()-t0);
  if(V==0){printf("RESULT 0\n");return 0;}
  inS=calloc(V,1); tight=calloc(V,4); nw=calloc(V,8); QN=V+1; Q=malloc(QN*4); inQ=calloc(V,1); L=malloc(V*4); tmpm=calloc(V,4);
  char *best=calloc(V,1); long long bestw=0; cur=0;
  int *perm=malloc(V*4); for(int i=0;i<V;i++)perm[i]=i; for(int i=V-1;i>0;i--){int j=xr()%(i+1);int t=perm[i];perm[i]=perm[j];perm[j]=t;}
  for(int i=0;i<V;i++) push(perm[i]); localsearch();
  bestw=cur; memcpy(best,inS,V); double tb=now()-t0; fprintf(stderr,"init %lld\n",cur);
  long long it=0, lastimp=0; double tstart=now();
  while(1){ it++;
    if((it&255)==0 && now()-tstart>tl) break;
    if(cur==totw) break; int k = (xr()%8==0)? 2 : 1;
    for(int t=0;t<k;t++){ int v; do{v=xr()%V;}while(inS[v]); force(v); for(int j=0;j<deg[v];j++) push(adj[v][j]); }
    localsearch();
    if(cur>bestw){bestw=cur;memcpy(best,inS,V);lastimp=it;tb=now()-t0; fprintf(stderr,"it %lld best %lld (%.1fs)\n",it,bestw,tb);} 
    else if(it-lastimp> 4*(long long)V + 20000 && cur<bestw){ // restart from best
      for(int v=0;v<V;v++) if(inS[v]) del(v); for(int v=0;v<V;v++) if(best[v]) ins(v); lastimp=it; }
  }
  // verify best solution independence & write words
  long long chk=0; for(int v=0;v<V;v++) if(best[v]){chk+=vw[v]; for(int i=0;i<deg[v];i++) if(best[adj[v][i]]){fprintf(stderr,"BUG not independent\n");return 2;}}
  FILE*of=fopen(argv[7],"w"); fprintf(of,"[");
  int first=1;
  for(u64 r=0;r<N;r++){int o=oid[r]; int v=o2v[o]; if(v>=0&&best[v]){u32 m=unrnk(r); fprintf(of,first?"\n[":",\n["); first=0; int c=0; for(int b=0;b<n;b++) if(m>>b&1){fprintf(of,c?",%d":"%d",b);c++;} fprintf(of,"]");}}
  fprintf(of,"\n]\n"); fclose(of);
  printf("RESULT n=%d d=%d w=%d orbits=%d V=%d best=%lld iters=%lld time_best=%.1f total=%.1f\n",n,d,w,norb,V,bestw,it,tb,now()-t0);
  return 0;
}
