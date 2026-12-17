/* Independent check of PSL(2,q)-invariant 4-set colourings of PG(1,q), q = 3 mod 4.
   Colour of sorted a<b<c<d (labels 0..q, q = infinity), as defined by the witness files:
     k = (c-a)/(c-b); x = k if d==inf else k(d-b)/(d-a); if (b-a)(c-a)(c-b) nonsquare, x = 1/x; colour = table[x].
   modes: inv  q tablefile rem mod   -> checks colour(g S) == colour(S) for all 4-sets S, g in {x+1, -1/x}
          six  q tablefile colour rem mod -> counts monochromatic 6-sets {0,inf} u T (T 4-subset of 1..q-1)  */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static int Q, INF; static int *INV; static unsigned char *SQ; static char *T;
static long pw(long b,long e,long m){long r=1;b%=m;while(e){if(e&1)r=r*b%m;b=b*b%m;e>>=1;}return r;}
static inline long md(long x){x%=Q; return x<0?x+Q:x;}
static void sort4(int *p){for(int i=1;i<4;i++){int v=p[i],j=i-1;while(j>=0&&p[j]>v){p[j+1]=p[j];j--;}p[j+1]=v;}}
static inline int col(int a,int b,int c,int d){ /* sorted */
  long k=md(c-a)*INV[md(c-b)]%Q; long x = (d==INF)? k : k*md(d-b)%Q*INV[md(d-a)]%Q;
  if(!SQ[md((long)md(b-a)*md(c-a)%Q*md(c-b))]) x=INV[x];
  if(x==0||x==1){fprintf(stderr,"degenerate\n");exit(2);} return T[x]-'0'; }
static inline int cols(int *p){int s[4];memcpy(s,p,sizeof s);sort4(s);return col(s[0],s[1],s[2],s[3]);}
static inline int g1(int x){return x==INF?INF:(x+1)%Q;}
static inline int g2(int x){if(x==INF)return 0; if(x==0)return INF; return (int)md(-(long)INV[x]);}
int main(int argc,char**argv){
  const char*mode=argv[1]; Q=atoi(argv[2]); INF=Q;
  for(int d=2;d*d<=Q;d++) if(Q%d==0){puts("not prime");return 2;}
  if(Q%4!=3){puts("q not 3 mod 4");return 2;}
  INV=calloc(Q,sizeof(int)); SQ=calloc(Q,1);
  for(int a=1;a<Q;a++){INV[a]=(int)pw(a,Q-2,Q); if((long)a*INV[a]%Q!=1){puts("inv");return 2;} SQ[(long)a*a%Q]=1;}
  T=malloc(Q+2); FILE*f=fopen(argv[3],"r"); if(fscanf(f,"%s",T)!=1||(int)strlen(T)!=Q){puts("table length");return 2;}
  if(!strcmp(mode,"inv")){
    int rem=atoi(argv[4]),mod=atoi(argv[5]); long n=0,bad=0;
    for(int a=0;a<=Q;a++){ if(a%mod!=rem) continue;
     for(int b=a+1;b<=Q;b++) for(int c=b+1;c<=Q;c++) for(int d=c+1;d<=Q;d++){
      int co=col(a,b,c,d); int p1[4]={g1(a),g1(b),g1(c),g1(d)}, p2[4]={g2(a),g2(b),g2(c),g2(d)};
      if(cols(p1)!=co) bad++;
      if(cols(p2)!=co) bad++;
      n++; }}
    printf("inv q=%d rem=%d: 4-sets=%ld failures=%ld\n",Q,rem,n,bad); return 0;
  }
  int want=atoi(argv[4]),rem=atoi(argv[5]),mod=atoi(argv[6]); long cnt=0;
  int p[6]; p[0]=0;
  for(int t1=1;t1<Q;t1++){ if(t1%mod!=rem) continue;
   for(int t2=t1+1;t2<Q;t2++){
    if(col(0,t1,t2,INF)!=want) continue;
    for(int t3=t2+1;t3<Q;t3++){
     if(col(0,t1,t2,t3)!=want||col(0,t1,t3,INF)!=want||col(0,t2,t3,INF)!=want||col(t1,t2,t3,INF)!=want) continue;
     for(int t4=t3+1;t4<Q;t4++){
      int pts[6]={0,t1,t2,t3,t4,INF}; int ok=1;
      /* all 4-subsets containing t4 */
      for(int i=0;i<6&&ok;i++)for(int j=i+1;j<6&&ok;j++)for(int k=j+1;k<6&&ok;k++){
        int I[3]={i,j,k}; int has4=0; for(int z=0;z<3;z++) if(I[z]==4) has4=1; if(has4) continue;
        int s[4]={pts[i],pts[j],pts[k],t4}; if(cols(s)!=want) ok=0; }
      if(ok) cnt++; }}}}
  printf("six q=%d colour=%d rem=%d: monochromatic=%ld\n",Q,want,rem,cnt); return 0;
}
