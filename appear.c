// How often does ONE interaction of two programs leave behind something that copies itself?
// Usage: appear seed npairs source file out
//   source U: uniform random bytes (file ignored, pass -)
//          H: bytes i.i.d. from the byte histogram of the soup file(s) concatenated in `file`
//          P: bytes independent, each position 0..63 with its own histogram from `file`
//          S: real programs drawn at random from `file` (a concatenation of aged soups)
// Stage 1: run the pair. For each half R that changed:
// Stage 2 (heredity screen): run R + uniform random food F -> second half G1 must equal R at >=8 of 64
//          positions with >=3 distinct byte values among them; then run G1 + new food -> G2 must equal
//          G1 at >=8 positions. Chance agreement of two unrelated halves is 0.25 positions.
// Survivors are written to `out` (hex R, hex A, hex B, which half, m1, m2) for stage 3 (confirm.py),
// which seeds each into small soups and asks whether it takes over.
#include <stdio.h>
#include <stdlib.h>
#include "bff.h"
static int match(const uint8_t*a,const uint8_t*b,int*distinct){ int m=0; uint8_t seen[256]={0}; int d=0; for(int i=0;i<L;i++) if(a[i]==b[i]){ m++; if(!seen[a[i]]){seen[a[i]]=1;d++;} } if(distinct)*distinct=d; return m; }
static void hex(FILE*f,const uint8_t*p){ for(int i=0;i<L;i++) fprintf(f,"%02x",p[i]); }
int main(int c,char**v){
  if(c<6){ fprintf(stderr,"usage\n"); return 1; }
  seedrng(strtoull(v[1],0,10)); long n=atol(v[2]); char src=v[3][0]; FILE*out=fopen(v[5],"w");
  uint8_t*pool=0; size_t M=0; static uint8_t tab[64][65536];
  if(src!='U'){ FILE*f=fopen(v[4],"rb"); if(!f) return 1; fseek(f,0,SEEK_END); M=ftell(f)/L; rewind(f); pool=malloc(M*L); if(fread(pool,L,M,f)!=M) return 1; fclose(f);
    if(src=='H'||src=='P'){ for(int pos=0;pos<64;pos++){ double cnt[256]={0}; double tot=0;
        for(size_t p=0;p<M;p++){ if(src=='H'){ for(int i=0;i<L;i++) cnt[pool[p*L+i]]++; } else cnt[pool[p*L+pos]]++; }
        for(int b=0;b<256;b++) tot+=cnt[b]; double acc=0; int k=0;
        for(int b=0;b<256;b++){ acc+=cnt[b]; int end=(int)(acc/tot*65536+0.5); while(k<end&&k<65536) tab[pos][k++]=b; } while(k<65536) tab[pos][k++]=255;
        if(src=='H'){ for(int q=1;q<64;q++) memcpy(tab[q],tab[0],65536); break; } } } }
  uint8_t t[2*L],A[L],B[L],g[2*L],g2[2*L]; long changed=0,tested=0,pass=0,l1=0;
  for(long i=0;i<n;i++){
    if(src=='U'){ for(int k=0;k<2*L;k+=8){ uint64_t r=rnd(); memcpy(t+k,&r,8);} }
    else if(src=='S'){ size_t x=rbelow(M),y=rbelow(M-1); if(y>=x) y++; memcpy(t,pool+x*L,L); memcpy(t+L,pool+y*L,L); }
    else { for(int k=0;k<2*L;k+=4){ uint64_t r=rnd(); for(int q=0;q<4;q++) t[k+q]=tab[(k+q)&63][(r>>(16*q))&0xffff]; } }
    memcpy(A,t,L); memcpy(B,t+L,L); run_fast(t);
    int ca=memcmp(A,t,L)!=0, cb=memcmp(B,t+L,L)!=0; if(!(ca||cb)) continue; changed++;
    for(int h=0;h<2;h++){ if(!(h?cb:ca)) continue; const uint8_t*R=t+h*L;
      { int o=0,cl=0,cp=0; for(int k=0;k<L;k++){ o|=R[k]=='['; cl|=R[k]==']'; cp|=(R[k]=='.'||R[k]==','); } if(!(o&&cl&&cp)) continue; } // no loop or no copy instruction: cannot copy itself
      tested++;
      memcpy(g,R,L); for(int k=0;k<L;k+=8){ uint64_t r=rnd(); memcpy(g+L+k,&r,8);} run_fast(g);
      int d; int m1=match(g+L,R,&d); if(m1<8||d<3) continue; l1++;
      memcpy(g2,g+L,L); for(int k=0;k<L;k+=8){ uint64_t r=rnd(); memcpy(g2+L+k,&r,8);} run_fast(g2);
      int m2=match(g2+L,g2,0); // g2 first half may have changed; compare child with the parent as it was
      m2=match(g2+L,g+L,0); if(m2<8) continue;
      pass++; hex(out,R); fputc(' ',out); hex(out,A); fputc(' ',out); hex(out,B); fprintf(out," %d %d %d\n",h,m1,m2); fflush(out);
    } }
  printf("source %c pairs %ld changed %ld halves_with_loop_and_copy %ld L1 %ld L2_passed_screen %ld\n",src,n,changed,tested,l1,pass); fclose(out); return 0; }
