// Small CDCL SAT solver for ordered-Ramsey colouring instances (search code, evidence only;
// it writes no proof, so its UNSAT answers are not certificates). Built for the 2026-12-21
// G6 n = 26 search (RESULT.md, Dead ends).
// usage: cdcl_ordered n "1-2,1-3,..." k fixfile|- conflict_limit seed [phasefile|-]
// fixfile: n, then rows i = 1..n-1 with the values of {i,j}, j > i: 0 blue, 1 red, 2 free.
// Variables: pair (i,j), true = red. Clauses: per k-subset, not all pattern edges red, not all blue.
// Prints SAT and the colouring (same row layout), UNSAT, or UNKNOWN (conflict limit reached).
// Variables: edge (i,j) true = red(1). Clauses: for each k-subset, not all pattern edges red, not all blue.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef struct {int *d; int n,cap;} vec;
static void push(vec*v,int x){if(v->n==v->cap){v->cap=v->cap?v->cap*2:4;v->d=realloc(v->d,sizeof(int)*v->cap);}v->d[v->n++]=x;}
static int nv; static int *cl; static long cln,clcap; // clause store: [size, lbd|flags, act(as int), lits...]
static vec *wat; static signed char *val; static int *lev,*rsn,*trail,ntr,qh; static int *tlim,nlev;
static double *act,inc=1; static int *heap,hn,*hpos; static signed char *phase; static char *seen;
static vec learnts; static double cinc=1; static float *cact; 
#define LIT(v,s) (2*(v)+(s))
#define VAR(l) ((l)>>1)
#define NEG(l) ((l)^1)
static inline int lval(int l){int x=val[VAR(l)]; if(x<0)return -1; return x^(l&1);} // 1 true 0 false
static unsigned long long rs=0x1234567ULL; static unsigned long long rnd(){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return rs;}
static void hup(int i){int x=heap[i];while(i>0){int p=(i-1)/2;if(act[heap[p]]>=act[x])break;heap[i]=heap[p];hpos[heap[i]]=i;i=p;}heap[i]=x;hpos[x]=i;}
static void hdown(int i){int x=heap[i];for(;;){int c=2*i+1;if(c>=hn)break;if(c+1<hn&&act[heap[c+1]]>act[heap[c]])c++;if(act[heap[c]]<=act[x])break;heap[i]=heap[c];hpos[heap[i]]=i;i=c;}heap[i]=x;hpos[x]=i;}
static void hins(int v){if(hpos[v]>=0)return;heap[hn]=v;hpos[v]=hn;hn++;hup(hn-1);}
static int hpop(){int x=heap[0];hn--;hpos[x]=-1;if(hn){heap[0]=heap[hn];hpos[heap[0]]=0;hdown(0);}return x;}
static void bump(int v){act[v]+=inc;if(act[v]>1e100){for(int i=0;i<nv;i++)act[i]*=1e-100;inc*=1e-100;}if(hpos[v]>=0)hup(hpos[v]);}
static long addcl(int*l,int sz,int learnt,int lbd){
  if(cln+sz+3>clcap){clcap=(cln+sz+3)*2;cl=realloc(cl,sizeof(int)*clcap);}
  long c=cln; cl[c]=sz; cl[c+1]=learnt?lbd:-1; cl[c+2]=0; memcpy(cl+c+3,l,sizeof(int)*sz); cln+=sz+3;
  push(&wat[NEG(l[0])],(int)c); push(&wat[NEG(l[1])],(int)c); return c;}
static void assign(int l,int r){int v=VAR(l);val[v]=!(l&1);lev[v]=nlev;rsn[v]=r;trail[ntr++]=l;}
// watches: wat[lit] holds clauses watching NEG(lit) => when lit becomes true, check them.
static int propagate(){
  while(qh<ntr){int p=trail[qh++]; vec*w=&wat[p]; int i=0,j=0;
    while(i<w->n){int c=w->d[i++]; if(cl[c]<0)continue; int*L=cl+c+3; int sz=cl[c]; int fl=NEG(p);
      if(L[0]==fl){L[0]=L[1];L[1]=fl;}
      if(lval(L[0])==1){w->d[j++]=c;continue;}
      int found=0; for(int t=2;t<sz;t++)if(lval(L[t])!=0){L[1]=L[t];L[t]=fl;push(&wat[NEG(L[1])],c);found=1;break;}
      if(found)continue;
      w->d[j++]=c;
      if(lval(L[0])==0){while(i<w->n)w->d[j++]=w->d[i++];w->n=j;return c;}
      assign(L[0],c);
    }
    w->n=j;}
  return -1;}
static void backtrack(int L){if(nlev<=L)return; for(int t=ntr-1;t>=tlim[L];t--){int v=VAR(trail[t]);phase[v]=val[v];val[v]=-1;hins(v);} ntr=qh=tlim[L]; nlev=L;}
static int *lbuf; static int *stk;
static int redundant(int l, unsigned abst){ // simple recursive minimization
  int top=0; stk[top++]=l; int start_n=0; static int *clr=0; static int clrn=0; if(!clr)clr=malloc(sizeof(int)*nv);
  clrn=0;
  while(top){int x=stk[--top]; int c=rsn[VAR(x)]; int*L=cl+c+3;
    for(int t=1;t<cl[c];t++){int q=L[t];int v=VAR(q); if(!seen[v]&&lev[v]>0){
        if(rsn[v]>=0 && ((1u<<(lev[v]&31))&abst)){seen[v]=1;stk[top++]=q;clr[clrn++]=v;}
        else {for(int z=0;z<clrn;z++)seen[clr[z]]=0;return 0;}}}}
  (void)start_n; return 1;}
static int analyze(int confl,int*out,int*olev){
  int pathc=0,p=-1,idx=ntr-1,n=1; 
  do{ int*L=cl+confl+3; int sz=cl[confl]; if(cl[confl+1]>=0){cact[0]=0;}
      for(int t=(p==-1?0:1);t<sz;t++){int q=L[t];int v=VAR(q); if(!seen[v]&&lev[v]>0){seen[v]=1;bump(v); if(lev[v]>=nlev)pathc++; else out[n++]=q;}}
      while(!seen[VAR(trail[idx])])idx--; p=trail[idx]; confl=rsn[VAR(p)]; seen[VAR(p)]=0; pathc--; idx--;
  }while(pathc>0);
  out[0]=NEG(p);
  unsigned abst=0; for(int t=1;t<n;t++)abst|=1u<<(lev[VAR(out[t])]&31);
  int j=1; for(int t=1;t<n;t++){int v=VAR(out[t]); if(rsn[v]<0||!redundant(out[t],abst))out[j++]=out[t];}
  // clear seen
  for(int t=0;t<ntr;t++)seen[VAR(trail[t])]=0;
  n=j; int bl=0,bi=1; for(int t=1;t<n;t++)if(lev[VAR(out[t])]>bl){bl=lev[VAR(out[t])];bi=t;}
  if(n>1){int x=out[1];out[1]=out[bi];out[bi]=x;}
  *olev=bl; return n;}
static int luby(int i){int k=1;while((1<<k)-1<i+1)k++; while((1<<k)-1!=i+1){ i=i-((1<<(k-1))-1); k=1; while((1<<k)-1<i+1)k++;} return 1<<(k-1);}
int N,K,M,pe[32][2],eid[64][64];
int main(int argc,char**argv){
  N=atoi(argv[1]); char*ps=argv[2]; K=atoi(argv[3]); long long conflim=atoll(argv[5]); rs^=atoll(argv[6])*0x9E3779B97F4A7C15ULL;
  M=0;{char*p=ps;while(*p){int a=strtol(p,&p,10);p++;int b=strtol(p,&p,10);pe[M][0]=a-1;pe[M][1]=b-1;M++;if(*p==',')p++;}}
  nv=0; for(int i=0;i<N;i++)for(int j=i+1;j<N;j++)eid[i][j]=nv++;
  int *fix=malloc(sizeof(int)*nv); for(int e=0;e<nv;e++)fix[e]=2;
  if(strcmp(argv[4],"-")){FILE*f=fopen(argv[4],"r");int nn;if(fscanf(f,"%d",&nn)!=1||nn!=N){fprintf(stderr,"fix n\n");return 3;}for(int e=0;e<nv;e++)if(fscanf(f,"%d",&fix[e])!=1)return 3;fclose(f);}
  wat=calloc(2*nv,sizeof(vec)); val=malloc(nv); memset(val,-1,nv); lev=calloc(nv,sizeof(int)); rsn=malloc(sizeof(int)*nv); trail=malloc(sizeof(int)*nv); tlim=malloc(sizeof(int)*(nv+1));
  act=calloc(nv,sizeof(double)); heap=malloc(sizeof(int)*nv); hpos=malloc(sizeof(int)*nv); phase=malloc(nv); seen=calloc(nv,1); lbuf=malloc(sizeof(int)*(nv+1)); stk=malloc(sizeof(int)*(nv+1)); cact=calloc(1,sizeof(float));
  for(int v=0;v<nv;v++){hpos[v]=-1;phase[v]=rnd()&1;act[v]=(rnd()%1000)*1e-6;}
  if(argc>7&&strcmp(argv[7],"-")){FILE*f=fopen(argv[7],"r");int nn;fscanf(f,"%d",&nn);for(int e=0;e<nv;e++){int x;fscanf(f,"%d",&x);phase[e]=x;}fclose(f);}
  for(int v=0;v<nv;v++)hins(v);
  // build clauses with fixed simplification
  int idx[8]; for(int i=0;i<K;i++)idx[i]=i; long ncl=0; int units=0; int lits[32];
  int nfree=0; for(int e=0;e<nv;e++)if(fix[e]==2)nfree++;
  while(1){
    int ed[32]; for(int t=0;t<M;t++)ed[t]=eid[idx[pe[t][0]]][idx[pe[t][1]]];
    for(int c=0;c<2;c++){ // clause: some edge has colour !c  i.e. forbid all == c ; literal "edge != c"
      int sz=0,sat=0; for(int t=0;t<M;t++){int e=ed[t]; if(fix[e]==2){lits[sz++]=LIT(e,c);} else if(fix[e]!=c){sat=1;break;}}
      // LIT(e,0) = positive (red); clause literal for "edge != c": c==1 -> NOT red = LIT(e,1); c==0 -> red = LIT(e,0). 
      if(sat)continue;
      for(int t=0;t<sz;t++){int e=VAR(lits[t]); lits[t]=LIT(e,c==1?1:0);}
      // dedupe
      int s2=0; for(int t=0;t<sz;t++){int d=0;for(int u=0;u<s2;u++)if(lits[u]==lits[t])d=1; if(!d)lits[s2++]=lits[t];} sz=s2;
      if(sz==0){printf("UNSAT (fixed part already has mono copy)\n");return 20;}
      if(sz==1){int l=lits[0]; if(lval(l)==0){printf("UNSAT\n");return 20;} if(lval(l)<0){assign(l,-1);units++;} continue;}
      addcl(lits,sz,0,0); ncl++;
    }
    int i=K-1; while(i>=0&&idx[i]==N-K+i)i--; if(i<0)break; idx[i]++; for(int j=i+1;j<K;j++)idx[j]=idx[j-1]+1;
  }
  for(int e=0;e<nv;e++)if(fix[e]!=2 && val[e]<0){assign(LIT(e,fix[e]?0:1),-1);} // fixed vars set (no clauses reference them)
  fprintf(stderr,"vars %d free %d clauses %ld units %d\n",nv,nfree,ncl,units);
  if(propagate()>=0){printf("UNSAT\n");return 20;}
  long long confl=0; int rstn=0; long long nextr=100*luby(0); long long nextred=4000; int res=0;
  while(1){
    int c=propagate();
    if(c>=0){confl++; if(nlev==0){res=20;break;}
      int bl; int n=analyze(c,lbuf,&bl); backtrack(bl);
      if(n==1){assign(lbuf[0],-1);} else {
        // lbd
        int lb=0; static int *mark=0; static int stamp=0; if(!mark)mark=calloc(nv+2,sizeof(int)); stamp++; for(int t=0;t<n;t++){int L=lev[VAR(lbuf[t])]; if(mark[L]!=stamp){mark[L]=stamp;lb++;}}
        long cc=addcl(lbuf,n,1,lb); push(&learnts,(int)cc); assign(lbuf[0],(int)cc);}
      inc*=1.0/0.95;
      if(confl>=conflim){res=0;break;}
      if(confl>=nextred){ nextred=confl+4000+300*(learnts.n/1000);
        // delete half of learnts with lbd>2 (older first, by lbd)
        int j=0; int half=learnts.n/2; int del=0;
        for(int t=0;t<learnts.n;t++){int cc=learnts.d[t]; if(cl[cc]<0)continue; int locked=0; int l0=cl[cc+3]; if(lval(l0)==1&&rsn[VAR(l0)]==cc)locked=1;
          if(!locked && cl[cc+1]>3 && del<half && t<learnts.n*3/4){cl[cc]=-cl[cc];del++;} else learnts.d[j++]=cc;}
        learnts.n=j;
      }
    } else {
      if(confl>=nextr){rstn++; nextr=confl+100*luby(rstn); backtrack(0);}
      int v=-1; while(hn){int x=hpop(); if(val[x]<0){v=x;break;}}
      if(v<0){res=10;break;}
      tlim[nlev++]=ntr; assign(LIT(v,phase[v]?0:1),-1);
    }
  }
  fprintf(stderr,"conflicts %lld result %d\n",confl,res);
  if(res==10){ // verify model directly
    printf("SAT\n%d\n",N); for(int i=0;i<N;i++){for(int j=i+1;j<N;j++)printf("%d ",val[eid[i][j]]); if(i<N-1)printf("\n");} printf("\n");
    return 10;}
  if(res==20){printf("UNSAT\n");return 20;}
  printf("UNKNOWN\n"); return 0;
}
