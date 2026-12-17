/* ordered.c: second, independent exhaustive search. Can {1..n} be split into k B_h sets?
   Numbers placed in order 1, 2, ..., n; each goes into a non-empty class or the first empty one.
   Per class keeps explicit lists of the sums of all j-multisets (j = 0..h-1) and a 0/1 table of
   h-multiset sums. Adding y: the h-multisets that contain y have sums y + (sums of (h-1)-multisets
   of class+{y}); they must be pairwise distinct and absent from the table. Same method as verify.py. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define MAXL 4096
int h,n,k; long long nodes=0;
typedef struct { int len[8]; int *L[8]; unsigned char *tab; int size; } cls;
cls C[16];
int maxsum;
static int place(int y);
static int try_add(int c,int y){
  cls *P=&C[c];
  /* build new lists for j=0..h-1 */
  int *NL[8]; int nlen[8];
  NL[0]=malloc(sizeof(int)); NL[0][0]=0; nlen[0]=1;
  for(int j=1;j<h;j++){ nlen[j]=P->len[j]+nlen[j-1]; NL[j]=malloc(sizeof(int)*nlen[j]); memcpy(NL[j],P->L[j],sizeof(int)*P->len[j]); for(int i=0;i<nlen[j-1];i++) NL[j][P->len[j]+i]=y+NL[j-1][i]; }
  int nf=nlen[h-1]; int ok=1;
  int *fresh=malloc(sizeof(int)*nf);
  /* tab: 1 = old h-sum, 2 = fresh h-sum marked so far. Any hit means a repeated sum. */
  int marked=0;
  for(int i=0;i<nf;i++){ int s=y+NL[h-1][i]; fresh[i]=s; if(P->tab[s]){ok=0;break;} P->tab[s]=2; marked++; }
  if(!ok){ for(int i=0;i<marked;i++) P->tab[fresh[i]]=0; for(int j=0;j<h;j++)free(NL[j]); free(fresh); return 0; }
  for(int i=0;i<nf;i++) P->tab[fresh[i]]=1;
  int *OL[8]; int olen[8]; for(int j=0;j<h;j++){OL[j]=P->L[j];olen[j]=P->len[j];P->L[j]=NL[j];P->len[j]=nlen[j];}
  P->size++;
  int r=place(y+1);
  P->size--;
  for(int i=0;i<nf;i++) P->tab[fresh[i]]=0;
  for(int j=0;j<h;j++){free(P->L[j]);P->L[j]=OL[j];P->len[j]=olen[j];}
  free(fresh);
  return r;
}
static int place(int y){
  nodes++;
  if(y>n) return 1;
  for(int c=0;c<k;c++){
    if(C[c].size==0 && c>0 && C[c-1].size==0) break;
    if(try_add(c,y)) return 1;
  }
  return 0;
}
int main(int argc,char**argv){
  h=atoi(argv[1]);n=atoi(argv[2]);k=atoi(argv[3]); maxsum=h*n+1;
  for(int c=0;c<k;c++){ for(int j=0;j<h;j++){C[c].len[j]=(j==0);C[c].L[j]=malloc(sizeof(int));C[c].L[j][0]=0;} C[c].tab=calloc(maxsum+1,1); C[c].size=0; }
  int r=place(1);
  printf("%s h=%d n=%d k=%d nodes=%lld\n", r?"SPLITS":"NO_SPLIT", h,n,k,nodes);
  return 0;
}
