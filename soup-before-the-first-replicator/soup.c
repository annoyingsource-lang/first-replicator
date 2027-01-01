// BFF primordial soup (after Aguera y Arcas et al. 2024, arXiv 2406.19108, section 2).
// Usage: soup seed logN max_epochs mut_ppm [in_soup|-] [out_soup|-] [mode] [save_at] [ko_byte]
//   env MUTRB=<p>: a mutation writes ']' with probability p instead of a uniform byte
//   ko_byte: decimal byte value treated as a no-op (knockout), default none
//   mode: 0 plain, 1 shuffle all bytes of the input soup first (keeps byte counts, destroys order),
//         2 shuffle whole programs only (control: changes nothing statistically)
//         3 shuffle bytes inside each program (keeps each program's byte counts)
//   save_at: write out_soup at this epoch (if no takeoff before) and continue; 0 = write at end
// Prints one line every CHECK epochs: epoch zratio meansteps opfrac zerofrac copies
// Stops at takeoff (zratio < THRESH) and prints "TAKEOFF epoch".
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <zlib.h>
#include "bff.h"
#define CHECK 16
#define THRESH 0.80
int main(int argc,char**argv){
  if(argc<5){fprintf(stderr,"usage\n");return 1;}
  uint64_t seed=strtoull(argv[1],0,10); int logN=atoi(argv[2]); long maxep=atol(argv[3]); double mut=atof(argv[4])*1e-6;
  const char*in=argc>5?argv[5]:"-"; const char*out=argc>6?argv[6]:"-"; int mode=argc>7?atoi(argv[7]):0; long save_at=argc>8?atol(argv[8]):0; if(argc>9) KO=atoi(argv[9]);
  double mutrb=getenv("MUTRB")?atof(getenv("MUTRB")):0; // share of mutations that write a ']'
  size_t N=(size_t)1<<logN, B=N*L; seedrng(seed);
  uint8_t*soup=malloc(B); uint32_t*perm=malloc(N*4); uLongf zcap=compressBound(B); uint8_t*zbuf=malloc(zcap);
  if(strcmp(in,"-")){ FILE*f=fopen(in,"rb"); if(!f||fread(soup,1,B,f)!=B){fprintf(stderr,"bad input\n");return 1;} fclose(f);} 
  else for(size_t i=0;i<B;i++) soup[i]=(uint8_t)(rnd()>>56);
  if(mode==1){ for(size_t i=B-1;i>0;i--){ size_t j=rbelow(i+1); uint8_t x=soup[i]; soup[i]=soup[j]; soup[j]=x; } }
  if(mode==2){ uint8_t tmp[L]; for(size_t i=N-1;i>0;i--){ size_t j=rbelow(i+1); memcpy(tmp,soup+i*L,L); memcpy(soup+i*L,soup+j*L,L); memcpy(soup+j*L,tmp,L);} }
  if(mode==3){ for(size_t p=0;p<N;p++){ uint8_t*q=soup+p*L; for(int i=L-1;i>0;i--){ int j=rbelow(i+1); uint8_t x=q[i]; q[i]=q[j]; q[j]=x; } } }
  int isop[256]={0}; const char*ops="<>{}-+.,[]"; for(int i=0;i<10;i++) isop[(uint8_t)ops[i]]=1;
  uint8_t t[2*L]; long took=-1; uint64_t steps=0; copies=0;
  for(long ep=0; ep<=maxep; ep++){
    if(ep%CHECK==0){
      uLongf zl=zcap; compress2(zbuf,&zl,soup,B,1); double zr=(double)zl/B;
      size_t nop=0,nz=0; for(size_t i=0;i<B;i++){ nop+=isop[soup[i]]; nz+=(soup[i]==0); }
      printf("%ld %.4f %.1f %.5f %.5f %.2f\n",ep,zr,ep?(double)steps/(CHECK*(N/2)):0.0,(double)nop/B,(double)nz/B,ep?(double)copies/(CHECK*(N/2)):0.0);
      steps=0; copies=0;
      if(zr<THRESH){ took=ep; break; }
    }
    if(save_at && ep==save_at && strcmp(out,"-")){ FILE*f=fopen(out,"wb"); fwrite(soup,1,B,f); fclose(f); }
    if(ep==maxep) break;
    for(size_t i=0;i<N;i++) perm[i]=i;
    for(size_t i=N-1;i>0;i--){ size_t j=rbelow(i+1); uint32_t x=perm[i]; perm[i]=perm[j]; perm[j]=x; }
    for(size_t k=0;k<N;k+=2){ uint8_t*a=soup+(size_t)perm[k]*L,*b=soup+(size_t)perm[k+1]*L;
      memcpy(t,a,L); memcpy(t+L,b,L); steps+=run_fast(t); memcpy(a,t,L); memcpy(b,t+L,L); }
    if(mut>0){ // number of mutated bytes ~ Poisson(B*mut), drawn by geometric gaps would be exact; binomial approx via per-epoch count
      double lam=B*mut; long k=(long)lam; if((double)(rnd()>>11)/9007199254740992.0 < lam-k) k++;
      for(long m=0;m<k;m++){ uint8_t nb=(uint8_t)(rnd()>>56); if(mutrb>0 && (double)(rnd()>>11)/9007199254740992.0<mutrb) nb=']'; soup[rbelow(B)]=nb; }
    }
  }
  if(took>=0) printf("TAKEOFF %ld\n",took); else printf("NONE %ld\n",maxep);
  if(!save_at && strcmp(out,"-")){ FILE*f=fopen(out,"wb"); fwrite(soup,1,B,f); fclose(f); }
  return 0;
}
