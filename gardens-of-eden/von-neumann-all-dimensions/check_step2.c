// Brute force: sum over all 2^26 configurations of prod_{t in T*} g_t, T* = {(+-1,+-1),(+-2,+-1)}, von Neumann 2D.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int cx[26],cy[26],nc=0;int idx(int x,int y){for(int i=0;i<nc;i++)if(cx[i]==x&&cy[i]==y)return i;cx[nc]=x;cy[nc]=y;return nc++;}
int main(int c,char**v){int T[8][2],n=0;int A[4]={1,-1,2,-2},B[2]={1,-1};for(int i=0;i<4;i++)for(int j=0;j<2;j++){T[n][0]=A[i];T[n][1]=B[j];n++;}
 int ce[8],nb[8][4];int dx[4]={1,-1,0,0},dy[4]={0,0,1,-1};
 for(int i=0;i<8;i++){ce[i]=idx(T[i][0],T[i][1]);for(int d=0;d<4;d++)nb[i][d]=idx(T[i][0]+dx[d],T[i][1]+dy[d]);}
 if(nc!=26)return 1;
 for(int a=1;a<c;a++){ // rule as 10 chars f0f1
  long long S=0;const char*f=v[a];
  for(unsigned x=0;x<(1u<<26);x++){int p=0;for(int i=0;i<8;i++){int s=0;for(int d=0;d<4;d++)s+=x>>nb[i][d]&1;p^=f[(x>>ce[i]&1)*5+s]-'0';}S+=p?-1:1;}
  printf("%s %lld\n",f,S);fflush(stdout);}
}
