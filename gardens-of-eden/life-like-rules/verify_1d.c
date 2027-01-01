// Exact check of all outer-totalistic rules of radius r on the line (independent of the proof).
// A rule is surjective iff no two distinct configurations that differ in finitely many cells share an image.
// Build and run:  gcc -O2 -o verify_1d verify_1d.c && ./verify_1d 3
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int r,w,k;unsigned N;static unsigned char *loc,*F,*B;static unsigned *st;
int main(int c,char**v){r=atoi(v[1]);w=2*r;k=2*r;N=1u<<w;loc=malloc(2*N);F=malloc((size_t)N*N);B=malloc((size_t)N*N);st=malloc(sizeof(unsigned)*(size_t)N*N);
 for(unsigned u=0;u<2*N;u++){int ce=(u>>r)&1;loc[u]=ce*(k+1)+__builtin_popcount(u)-ce;}
 int bin[20]={1};for(int i=1;i<=k;i++)bin[i]=(long)bin[i-1]*(k-i+1)/i;
 long tot=0,sur=0;
 for(unsigned long R=0;R<1ul<<(2*k+2);R++){int s=0;for(int i=0;i<2*k+2;i++)if(R>>i&1)s+=bin[i%(k+1)];if(s!=1<<k)continue;tot++;
  // from diagonal: reach off-diagonal pairs, then return to diagonal => two asymptotic configs with same image
  memset(F,0,(size_t)N*N);unsigned sp=0;int bad=0;
  for(unsigned p=0;p<N;p++){unsigned a=p<<1,b=a|1;if((R>>loc[a]&1)==(R>>loc[b]&1)){unsigned q=(a&(N-1))*N+(b&(N-1));if(!F[q]){F[q]=1;st[sp++]=q;}}}
  while(sp&&!bad){unsigned q=st[--sp],x=q/N,y=q%N;for(int i=0;i<2&&!bad;i++)for(int j=0;j<2;j++){unsigned a=x<<1|i,b=y<<1|j;if((R>>loc[a]&1)!=(R>>loc[b]&1))continue;unsigned X=a&(N-1),Y=b&(N-1);if(X==Y){bad=1;break;}unsigned t=X*N+Y;if(!F[t]){F[t]=1;st[sp++]=t;}}}
  if(!bad){sur++;printf("surjective: f(0,s)=");for(int i=0;i<=k;i++)putchar('0'+(R>>i&1));printf(" f(1,s)=");for(int i=0;i<=k;i++)putchar('0'+(R>>(i+k+1)&1));puts("");}}
 printf("radius %d: %ld balanced rules tested, %ld surjective\n",r,tot,sur);}
