/* Random search for 6-regular Cayley graphs of girth >= G on SL(2,p), PSL(2,p), PGL(2,p), p prime.
   Usage: cayley_search TYPE p ninv trials seed G
     TYPE: 0=SL, 1=PSL, 2=PGL ; ninv = number of involution generators (0,2,4,6; rest come as x,x^-1 pairs)
     G: 9 or 10 (target girth lower bound)
   Prints each passing generating set with the size of the component (subgroup generated) and its girth. */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

static int P, TYPE, ZM=1, BIP=0;
typedef struct { int a,b,c,d,z; } M;
static uint64_t rs;
static inline uint64_t rnd(void){ rs ^= rs<<13; rs ^= rs>>7; rs ^= rs<<17; return rs; }
static int inv_mod(int x){ int r=1,e=P-2,b=x%P; while(e){ if(e&1) r=(int)((long)r*b%P); b=(int)((long)b*b%P); e>>=1;} return r; }
static inline M norm(M x){
  if(TYPE==1){ int na=(P-x.a)%P, nb=(P-x.b)%P, nc=(P-x.c)%P, nd=(P-x.d)%P;
    if(na<x.a || (na==x.a && (nb<x.b || (nb==x.b && (nc<x.c || (nc==x.c && nd<x.d)))))){ x.a=na; x.b=nb; x.c=nc; x.d=nd; } }
  else if(TYPE==2){ int f = x.a? x.a : x.b; int fi=inv_mod(f); x.a=(int)((long)x.a*fi%P); x.b=(int)((long)x.b*fi%P); x.c=(int)((long)x.c*fi%P); x.d=(int)((long)x.d*fi%P); }
  return x;
}
static inline M mul(M x, M y){ M z; z.a=(x.a*y.a+x.b*y.c)%P; z.b=(x.a*y.b+x.b*y.d)%P; z.c=(x.c*y.a+x.d*y.c)%P; z.d=(x.c*y.b+x.d*y.d)%P; z.z=(x.z+y.z)%ZM; return norm(z); }
static inline uint32_t key(M x){ return (((x.a*P+x.b)*P+x.c)*P+x.d)*ZM+x.z; }
static M ident(void){ M e={1,0,0,1,0}; return e; }
static int eq(M x, M y){ return key(x)==key(y); }
static long inv_gen(long a){ long t=0,nt=1,r=P,nr=a%P; while(nr){ long q=r/nr, tmp=t-q*nt; t=nt; nt=tmp; tmp=r-q*nr; r=nr; nr=tmp; } if(t<0) t+=P; return t; }
static M inverse(M x){
  if(TYPE==3){ long det=((long)x.a*x.d-(long)x.b*x.c)%P; if(det<0) det+=P; long di=inv_gen(det); M y={(int)(x.d*di%P),(int)((P-x.b)%P*di%P),(int)((P-x.c)%P*di%P),(int)(x.a*di%P),(ZM-x.z)%ZM}; return y; } /* adj; for SL det=1; PSL/PGL normalized anyway */ M y={x.d,(P-x.b)%P,(P-x.c)%P,x.a,(ZM-x.z)%ZM};
  if(TYPE==2){ int det=((long)x.a*x.d - (long)x.b*x.c)%P; if(det<0)det+=P; int di=inv_mod(det); y.a=(int)((long)y.a*di%P);y.b=(int)((long)y.b*di%P);y.c=(int)((long)y.c*di%P);y.d=(int)((long)y.d*di%P);} return norm(y); }
static M randel(void){
  for(;;){ M x; x.z=rnd()%ZM; x.a=rnd()%P; x.b=rnd()%P; x.c=rnd()%P;
    if(TYPE==2){ x.d=rnd()%P; long det=((long)x.a*x.d-(long)x.b*x.c)%P; if(det==0) continue; return norm(x); }
    x.d=rnd()%P; long det=((long)x.a*x.d-(long)x.b*x.c)%P; if(det<0) det+=P;
    if(TYPE==3){ long g=det,h=P; while(h){ long t=g%h; g=h; h=t; } if(g!=1) continue; return x; }
    if(det!=1) continue; return norm(x); }
}
static int is_inv(M x){ M e=ident(); return !eq(x,e) && eq(mul(x,x),e); }
static M randinvol(void){ for(;;){ M x=randel(); if(is_inv(x)) return x; /* try making: random conj of a fixed involution */ } }

static uint32_t *stamp; static uint32_t cur=0;
static M gens[6]; static int ginv[6]; static int NG=6;
static M lev[7][20000]; static unsigned char lastg[7][20000]; static int levn[7];

/* returns 1 if ball radius R is a tree (girth >= 2R+1); if even10, also checks no edge inside level R (girth>=2R+2) */
static int tree_test(int R, int even){
  cur++; if(cur==0){ memset(stamp,0,sizeof(uint32_t)*(size_t)P*P*P*P*ZM); cur=1; }
  lev[0][0]=ident(); lastg[0][0]=255; levn[0]=1; stamp[key(lev[0][0])]=cur;
  for(int r=1;r<=R+even;r++){
    int n=0;
    for(int i=0;i<levn[r-1];i++){
      M x=lev[r-1][i]; int l=lastg[r-1][i];
      for(int j=0;j<NG;j++){
        if(l!=255 && j==ginv[l]) continue;
        M y=mul(x,gens[j]); uint32_t k=key(y);
        if(stamp[k]==cur) return 0;
        if(r<=R){ stamp[k]=cur; lev[r][n]=y; lastg[r][n]=j; n++; }
      }
    }
    levn[r]=n;
  }
  return 1;
}
/* BFS whole component: size and girth (vertex transitive) */
static int *distv; 
static void component(long *size, int *girth){
  static M *q=NULL; static int *qd=NULL; size_t cap=(size_t)P*P*P*P*ZM;
  if(!q){ q=malloc(sizeof(M)*2000000); qd=malloc(sizeof(int)*2000000); }
  cur++; long h=0,t=0; q[t]=ident(); qd[t]=0; t++; stamp[key(ident())]=cur; distv[key(ident())]=0;
  int g=1<<30;
  while(h<t){ M x=q[h]; int dx=qd[h]; h++;
    for(int j=0;j<NG;j++){ M y=mul(x,gens[j]); uint32_t k=key(y);
      if(stamp[k]==cur){ int dy=distv[k]; if(dy>=dx){ int c=dx+dy+1; if(c<g) g=c; } }
      else { stamp[k]=cur; distv[k]=dx+1; q[t]=y; qd[t]=dx+1; t++; }
    }
  }
  (void)cap; *size=t; *girth=g;
}
int main(int argc,char**argv){
  if(argc<7){fprintf(stderr,"usage\n");return 1;}
  TYPE=atoi(argv[1]); P=atoi(argv[2]); int ninv=atoi(argv[3]); long trials=atol(argv[4]); rs=strtoull(argv[5],0,10)*2654435761ULL+12345; int G=atoi(argv[6]); if(argc>7) ZM=atoi(argv[7]); if(argc>8) BIP=atoi(argv[8]);
  int R=(G-1)/2, even=(G%2==0);
  stamp=calloc((size_t)P*P*P*P*ZM,sizeof(uint32_t)); distv=malloc(sizeof(int)*(size_t)P*P*P*P*ZM);
  long found=0;
  for(long t=0;t<trials;t++){
    int i=0;
    for(int k=0;k<ninv;k++){ do gens[i]=randinvol(); while(BIP && gens[i].z%2==0); ginv[i]=i; i++; }
    while(i<6){ M x=randel(); if(BIP && x.z%2==0) continue; if(is_inv(x)||eq(x,ident())) continue; M y=inverse(x); gens[i]=x; gens[i+1]=y; ginv[i]=i+1; ginv[i+1]=i; i+=2; }
    /* distinctness */
    int ok=1; for(int a=0;a<6;a++) for(int b=a+1;b<6;b++) if(eq(gens[a],gens[b])) ok=0;
    if(!ok) continue;
    if(!tree_test(R,even)) continue;
    long sz; int g; component(&sz,&g);
    found++;
    printf("FOUND type=%d p=%d zm=%d ninv=%d size=%ld girth=%d gens:",TYPE,P,ZM,ninv,sz,g);
    for(int a=0;a<6;a+= (a<ninv?1:2)) printf(" [%d,%d,%d,%d,%d]",gens[a].a,gens[a].b,gens[a].c,gens[a].d,gens[a].z);
    printf("\n"); fflush(stdout);
    if(found>=20) break;
  }
  fprintf(stderr,"done trials=%ld found=%ld\n",trials,found);
  return 0;
}
