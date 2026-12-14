/* list (perm, translation) in Aut(Q_8) mapping edge set (file) to itself */
#include <stdio.h>
#include <stdlib.h>
int E[256][256];int eu[2000],ev[2000],m;
int main(int c,char**v){FILE*f=fopen(v[1],"r");while(fscanf(f,"%d %d",&eu[m],&ev[m])==2){E[eu[m]][ev[m]]=E[ev[m]][eu[m]]=1;m++;}
 int p[8]={0,1,2,3,4,5,6,7};int cnt=0;int img[256];
 /* iterate permutations via Heap's algorithm */
 int cc[8]={0};int i=0;
 for(;;){
  for(int x=0;x<256;x++){int y=0;for(int k=0;k<8;k++)if(x>>k&1)y|=1<<p[k];img[x]=y;}
  for(int t=0;t<256;t++){int ok=1;for(int k=0;k<m&&ok;k++)if(!E[img[eu[k]]^t][img[ev[k]]^t])ok=0;
    if(ok){cnt++;printf("%d%d%d%d%d%d%d%d %d\n",p[0],p[1],p[2],p[3],p[4],p[5],p[6],p[7],t);}}
  while(i<8&&cc[i]>=i){cc[i]=0;i++;} if(i>=8)break;
  if(i%2==0){int tt=p[0];p[0]=p[i];p[i]=tt;}else{int tt=p[cc[i]];p[cc[i]]=p[i];p[i]=tt;}
  cc[i]++;i=0;}
 fprintf(stderr,"stabilizer order %d\n",cnt);}
