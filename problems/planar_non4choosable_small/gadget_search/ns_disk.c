// Nullstellensatz certificates that a forcing disk cannot exist, for ANY list assignment.
//
// Setting (apex scheme, general lists): G is a sphere triangulation, z a vertex of G (the apex),
// Q = G - z the disk. In the scenario "z has colour c", z is precoloured (list {c}) and every other
// vertex keeps a 4-list (boundary vertices that contain c lose it). Q is a forcing disk for some
// list assignment iff G has no proper colouring for some lists with |L(z)| = 1, |L(v)| = 4.
// Combinatorial Nullstellensatz (Alon): if the graph polynomial P = prod_{u<v, uv in E} (x_u - x_v)
// has a nonzero coefficient on a monomial x^t with t_z = 0, t_v <= 3, sum t = |E|, then G is
// colourable from every such list assignment, so Q is not a forcing disk for any lists.
// Here sum (3 - t_v) over v != z is 3 (since |E| = 3|V| - 6), so t lowers three units below 3.
// Coefficient formula (Lason; Karasev-Petrov): coef_t = sum over x in A_z x prod A_v of
// P(x) / prod_v phi_v'(x_v), |A_v| = t_v + 1. With A_z = {4}, A_v = {0..t_v}, P(x) != 0 only on
// proper 4-colourings of Q, so coef_t is a signed weighted sum over the 4-colourings of Q.
// We compute it modulo the prime p = 2^61 - 1: a nonzero residue proves the integer coefficient
// is nonzero (a certificate). A zero residue certifies nothing ("uncertified").
//
// Input: plantri planar code on stdin. Mode (argv[1]): "m4" (default) tests every vertex z of
// each graph (use plantri -m4); "deg3" tests only vertices z of degree 3 whose graph has all other
// degrees >= 4 (use plantri with default -m3; covers boundary length 3).
// Output: one UNCERTIFIED line per (graph, z) with no certificate; SUMMARY on stderr with counts by
// the kind of exponent pattern that certified each instance.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define MAXN 64
typedef unsigned long long u64;
static const u64 P = (1ULL<<61) - 1;
static inline u64 mulm(u64 a,u64 b){ unsigned __int128 r=(unsigned __int128)a*b; u64 lo=(u64)(r&P), hi=(u64)(r>>61); u64 s=lo+hi; if(s>=P) s-=P; return s; }
static inline u64 addm(u64 a,u64 b){ u64 s=a+b; if(s>=P) s-=P; return s; }
static inline u64 fromll(long long x){ long long r = x % (long long)P; if(r<0) r+= (long long)P; return (u64)r; }
static u64 powm(u64 a,u64 e){ u64 r=1; while(e){ if(e&1) r=mulm(r,a); a=mulm(a,a); e>>=1;} return r; }
static inline u64 invm(u64 a){ return powm(a,P-2); }

static int N, nbr[MAXN][MAXN], deg[MAXN];
static int n; static uint64_t qadj[MAXN]; static int ord[MAXN], col[MAXN];
static unsigned char *C; static long nC, capC;   // canonical colourings of Q (n bytes each)

static void enumcol(int i,int maxused){
  if(i==n){ if(nC==capC){capC=capC?capC*2:4096; C=realloc(C,capC*MAXN);} for(int v=0;v<n;v++) C[nC*MAXN+v]=(unsigned char)col[v]; nC++; return; }
  int v=ord[i]; uint64_t a=qadj[v]; int lim=maxused+1<3?maxused+1:3;
  for(int c=0;c<=lim;c++){ int ok=1; for(int j=0;j<i;j++){int u=ord[j]; if(((a>>u)&1)&&col[u]==c){ok=0;break;}}
    if(!ok) continue; col[v]=c; enumcol(i+1,c>maxused?c:maxused); }
}
static int perms[24][4];
static void mkperms(void){ int k=0; for(int a=0;a<4;a++)for(int b=0;b<4;b++)for(int c=0;c<4;c++)for(int d=0;d<4;d++){
  if(a==b||a==c||a==d||b==c||b==d||c==d) continue; perms[k][0]=a;perms[k][1]=b;perms[k][2]=c;perms[k][3]=d;k++;} }

static int readgraph(FILE*fp){
  int c=getc(fp); if(c==EOF) return 0; N=c; if(N==0){fprintf(stderr,"big format unsupported\n");exit(1);}
  for(int v=0;v<N;v++){ deg[v]=0; while((c=getc(fp))!=0){ if(c==EOF){fprintf(stderr,"truncated\n");exit(1);} nbr[v][deg[v]++]=c-1; } }
  return 1;
}

// g_t(a) = phi3'(a) / phit'(a) for a <= t (A = {0..t}), 0 for a > t.
static u64 G[4][4];
static void mkg(void){
  for(int t=0;t<4;t++) for(int a=0;a<4;a++){
    if(a>t){G[t][a]=0; continue;}
    long long p3=1, pt=1; for(int b=0;b<4;b++) if(b!=a) p3*= (a-b); for(int b=0;b<=t;b++) if(b!=a) pt*=(a-b);
    G[t][a]=mulm(fromll(p3), invm(fromll(pt)));
  }
}

int main(int argc,char**argv){
  int deg3mode = argc>1 && strcmp(argv[1],"deg3")==0;
  mkperms(); mkg();
  u64 inv3[4]; for(int a=0;a<4;a++){ long long p3=1; for(int b=0;b<4;b++) if(b!=a) p3*=(a-b); inv3[a]=invm(fromll(p3)); }
  char hdr[16]; if(fread(hdr,1,15,stdin)!=15||memcmp(hdr,">>planar_code<<",15)){fprintf(stderr,"bad header\n");return 1;}
  long graphs=0, inst=0, uncert=0, byk[4]={0,0,0,0}; long maxcol=0;
  u64 *B=NULL; long capB=0; unsigned char *F=NULL; long capF=0;
  while(readgraph(stdin)){
    graphs++;
    for(int z=0;z<N;z++){
      if(deg3mode){ if(deg[z]!=3) continue; int ok=1; for(int v=0;v<N;v++) if(v!=z&&deg[v]<4){ok=0;break;} if(!ok) continue; }
      n=N-1; int loc[MAXN], glob[MAXN]; int k=0;
      for(int v=0;v<N;v++){ if(v==z){loc[v]=-1; continue;} loc[v]=k; glob[k]=v; k++; }
      for(int i=0;i<n;i++){ qadj[i]=0; int g=glob[i]; for(int j=0;j<deg[g];j++){int u=nbr[g][j]; if(u!=z) qadj[i]|=1ULL<<loc[u];} }
      int isb[MAXN]; for(int i=0;i<n;i++) isb[i]=0; for(int j=0;j<deg[z];j++) isb[loc[nbr[z][j]]]=1;
      uint64_t done=0; for(int i=0;i<n;i++){ int best=-1,bs=-1; for(int v=0;v<n;v++) if(!((done>>v)&1)){int s=__builtin_popcountll(qadj[v]&done); if(s>bs){bs=s;best=v;}} ord[i]=best; done|=1ULL<<best; }
      nC=0; enumcol(0,-1);
      long nf=nC*24; if(nf>maxcol) maxcol=nf;
      if(nf>capB){capB=nf; B=realloc(B,capB*sizeof(u64));}
      if(nf*MAXN>capF){capF=nf*MAXN; F=realloc(F,capF);}
      // full colourings and their base weights B(c) = P(c) / prod phi3'(c_v)   (z has value 4)
      long f=0;
      for(long j=0;j<nC;j++) for(int p=0;p<24;p++){
        unsigned char *c=F+f*MAXN; for(int v=0;v<n;v++) c[v]=(unsigned char)perms[p][C[j*MAXN+v]];
        u64 w=1;
        for(int u=0;u<n;u++){ uint64_t a=qadj[u]>>(u+1); while(a){ int v=u+1+__builtin_ctzll(a); a&=a-1; w=mulm(w,fromll((long long)c[u]-c[v])); } }
        // every edge gets one fixed orientation (Q's edges by local label, z's edges by z last), so
        // this is P up to a global sign, which does not change whether a coefficient is zero
        for(int u=0;u<n;u++) if(isb[u]){ long long d = (long long)c[u]-4; w=mulm(w,fromll(d)); }
        for(int v=0;v<n;v++) w=mulm(w,inv3[c[v]]);
        B[f]=w; f++;
      }
      int cert=0;
      // (a) one vertex with t = 0
      if(!cert){ for(int v=0;v<n && !cert;v++){ u64 s=0; for(long j=0;j<f;j++) if(F[j*MAXN+v]==0) s=addm(s,B[j]); s=mulm(s,G[0][0]); if(s){cert=1; byk[0]++;} } }
      // (c) three vertices with t = 2
      if(!cert){ for(int a=0;a<n&&!cert;a++) for(int b=a+1;b<n&&!cert;b++) for(int d=b+1;d<n&&!cert;d++){
          u64 s=0; for(long j=0;j<f;j++){ unsigned char *c=F+j*MAXN; if(c[a]==3||c[b]==3||c[d]==3) continue;
            s=addm(s, mulm(B[j], mulm(G[2][c[a]], mulm(G[2][c[b]],G[2][c[d]])))); }
          if(s){cert=1; byk[2]++;} } }
      // (b) one vertex with t = 1 and another with t = 2
      if(!cert){ for(int a=0;a<n&&!cert;a++) for(int b=0;b<n&&!cert;b++){ if(a==b) continue;
          u64 s=0; for(long j=0;j<f;j++){ unsigned char *c=F+j*MAXN; if(c[a]>1||c[b]>2) continue; s=addm(s, mulm(B[j], mulm(G[1][c[a]],G[2][c[b]]))); }
          if(s){cert=1; byk[1]++;} } }
      inst++;
      if(!cert){ uncert++; byk[3]++;
        printf("UNCERTIFIED graph=%ld N=%d z=%d m=%d colourings=%ld edges=",graphs,N,z,deg[z],f);
        for(int i=0;i<n;i++) for(int j=i+1;j<n;j++) if((qadj[i]>>j)&1) printf("%d-%d,",i,j);
        printf(" boundary="); for(int i=0;i<n;i++) if(isb[i]) printf("%d,",i); printf("\n"); fflush(stdout); }
    }
  }
  fprintf(stderr,"SUMMARY graphs=%ld instances=%ld certified_t0=%ld certified_t1t2=%ld certified_t222=%ld uncertified=%ld maxcolourings=%ld\n",
    graphs,inst,byk[0],byk[1],byk[2],uncert,maxcol);
  return 0;
}
