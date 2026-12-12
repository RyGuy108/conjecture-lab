#include <stdio.h>
#include <stdlib.h>
typedef long long L;
int main(int argc,char**argv){ L n=1,e=3, N=atoll(argv[1]); L maxe=0;
 for(L it=0;it<N;it++){
  L A,E;
  if(n%2==0){A=1+n/2;E=e;} else if(e>=1){A=(n-1)/2;E=e-1;} else {n++; e=4*((n-2)/2)+5; continue;}
  L j=A/3<E/2?A/3:E/2; A-=3*j;E-=2*j;
  if(A==0){ if(E==0){printf("HALT at n=%lld it=%lld\n",n,it);return 0;} e=E-1;}
  else if(A==1) e=E+3; else if(A==2) e=(E==0?7:E); else e=(E==0?4*A-1:4*A-7);
  n++; if(e>maxe)maxe=e;
  if((it&((1LL<<30)-1))==0) {printf("it %lld n %lld e %lld maxe %lld\n",it,n,e,maxe);fflush(stdout);}
 }
 printf("RUN n=%lld e=%lld maxe=%lld\n",n,e,maxe); return 0;}
