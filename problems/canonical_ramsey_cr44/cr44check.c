/* Count 4-sets of a complete-graph edge colouring that are orderable (some vertex whose
   3 edges share a colour and whose opposite triangle is not rainbow) or rainbow (6 distinct).
   Input (stdin): n, then n*n integers (symmetric colour matrix, diagonal ignored).
   Output: number of bad 4-sets; with -v prints each bad 4-set. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static int C[64][64];
static int tri_rainbow(int a,int b,int c){int x=C[a][b],y=C[a][c],z=C[b][c];return x!=y&&x!=z&&y!=z;}
int main(int argc,char**argv){
  int verbose = argc>1 && !strcmp(argv[1],"-v");
  int n; if(scanf("%d",&n)!=1||n<1||n>64){fprintf(stderr,"bad n\n");return 2;}
  for(int i=0;i<n;i++)for(int j=0;j<n;j++) if(scanf("%d",&C[i][j])!=1){fprintf(stderr,"short\n");return 2;}
  for(int i=0;i<n;i++)for(int j=0;j<n;j++) if(i!=j&&C[i][j]!=C[j][i]){fprintf(stderr,"asym\n");return 2;}
  long bad=0,orb=0,rb=0;
  for(int a=0;a<n;a++)for(int b=a+1;b<n;b++)for(int c=b+1;c<n;c++)for(int d=c+1;d<n;d++){
    int v[4]={a,b,c,d}; int e[6]={C[a][b],C[a][c],C[a][d],C[b][c],C[b][d],C[c][d]};
    int rain=1; for(int i=0;i<6&&rain;i++)for(int j=i+1;j<6;j++) if(e[i]==e[j]){rain=0;break;}
    int ord=0;
    for(int k=0;k<4&&!ord;k++){
      int p=v[k],o[3],t=0; for(int m=0;m<4;m++) if(m!=k) o[t++]=v[m];
      if(C[p][o[0]]==C[p][o[1]]&&C[p][o[0]]==C[p][o[2]] && !tri_rainbow(o[0],o[1],o[2])) ord=1;
    }
    if(rain||ord){bad++; if(rain)rb++; if(ord)orb++; if(verbose)printf("%d %d %d %d %s\n",a,b,c,d,rain?"rainbow":"orderable");}
  }
  printf("bad %ld orderable %ld rainbow %ld\n",bad,orb,rb);
  return bad?1:0;
}
