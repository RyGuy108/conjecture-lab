/* Brute force: self-avoiding polygons on Z^2 counted up to translation, rooted at the
   lowest, then leftmost vertex and traversed counterclockwise (first step east).
   A polygon is valid on the half-Manhattan lattice iff every east step lies on a row
   of even height above the polygon's bottom row and every west step on an odd row.
   Prints, for 2n <= 2N: n, all SAP (square lattice, A002931), valid (A336742). */
#include <stdio.h>
#include <stdlib.h>
#define S 64
static int N2; static unsigned char vis[S][S];
static long long all[200], good[200];
static int ox=S/2, oy=4;
static void dfs(int x,int y,int len,int bad){
  static const int dx[4]={1,0,-1,0}, dy[4]={0,1,0,-1};
  for(int d=0;d<4;d++){
    int nx=x+dx[d], ny=y+dy[d];
    if(ny<oy || (ny==oy && nx<ox)) continue;
    int nb=bad;
    if(d==0 && ((y-oy)&1)) nb=1;
    if(d==2 && !((y-oy)&1)) nb=1;
    if(nx==ox && ny==oy){ if(len+1>=4){ all[len+1]++; if(!nb) good[len+1]++; } continue; }
    if(vis[nx][ny]) continue;
    /* distance-to-origin prune */
    int rem=N2-len-1; if(abs(nx-ox)+abs(ny-oy)>rem) continue;
    vis[nx][ny]=1; dfs(nx,ny,len+1,nb); vis[nx][ny]=0;
  }
}
int main(int argc,char**argv){
  int N=atoi(argv[1]); N2=2*N;
  vis[ox][oy]=1; vis[ox+1][oy]=1;   /* first step east */
  dfs(ox+1,oy,1,0);
  for(int k=4;k<=N2;k+=2) printf("%d %lld %lld\n",k/2,all[k]/1,good[k]);
  return 0;
}
