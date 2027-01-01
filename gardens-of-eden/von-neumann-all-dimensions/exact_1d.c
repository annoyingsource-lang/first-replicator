// Exact surjectivity test for one outer-totalistic rule on the line with arbitrary neighbourhood.
// usage: ex1d r "offsets(comma, positive and negative)" f0string f1string
// Not surjective iff two distinct configurations that differ in finitely many cells share an image (Moore-Myhill).
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
int main(int c,char**v){int r=atoi(v[1]);int w=2*r;uint32_t Nn=1u<<w;uint32_t mask=0;int k=0;
 char*p=strtok(v[2],",");while(p){int o=atoi(p);mask|=1u<<(r+o);k++;p=strtok(0,",");}
 // window bits: bit i = cell (i - r) relative to centre... newest cell is bit 0 after shift; define window u of 2r+1 bits, bit j = cell at position (r - j)?? use symmetric mask so orientation irrelevant
 uint8_t*out=malloc(2*(size_t)Nn);
 for(uint32_t u=0;u<2*Nn;u++){int ce=(u>>r)&1;int s=__builtin_popcount(u&mask);out[u]=(ce?v[4]:v[3])[s]-'0';}
 size_t tot=(size_t)Nn*Nn;uint8_t*vis=calloc(tot/8+1,1);uint32_t*st=malloc(sizeof(uint32_t)*(tot/2+16));size_t sp=0;
 #define GET(q) (vis[(q)>>3]>>((q)&7)&1)
 #define SET(q) (vis[(q)>>3]|=1<<((q)&7))
 for(uint32_t pfx=0;pfx<Nn;pfx++){uint32_t a=pfx<<1,b=a|1;if(out[a]==out[b]){size_t q=(size_t)(a&(Nn-1))*Nn+(b&(Nn-1));if(!GET(q)){SET(q);st[sp++]=q;}}}
 size_t seen=sp;
 while(sp){size_t q=st[--sp];uint32_t x=q/Nn,y=q%Nn;for(int i=0;i<2;i++)for(int j=0;j<2;j++){uint32_t a=x<<1|i,b=y<<1|j;if(out[a]!=out[b])continue;uint32_t X=a&(Nn-1),Y=b&(Nn-1);if(X==Y){printf("NOT surjective (twins exist), pairs explored %zu\n",seen);return 0;}
   if(X>Y){uint32_t t=X;X=Y;Y=t;} size_t t=(size_t)X*Nn+Y;if(!GET(t)){SET(t);st[sp++]=t;seen++;}}}
 printf("SURJECTIVE, pairs explored %zu\n",seen);return 0;}
