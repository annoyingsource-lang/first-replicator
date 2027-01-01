// The ladder: how many single programs, tested alone against uniform random food, are
//   L1 "copier": R + food -> the food half equals R at >=8 of 64 positions, >=3 distinct byte values
//   L2 "heritable": the child also passes the same test against new food (>=8 positions equal to the child)
// Usage: ladder seed n source file out [foods]
//   source U / H / P as in appear.c: n random programs are drawn, one food each.
//   source S: every program in `file` is tested against `foods` different foods (n ignored).
// L2 programs are written to `out` (hex, then a dummy field so confirm.py can read it).
#include <stdio.h>
#include <stdlib.h>
#include "bff.h"
static int match(const uint8_t*a,const uint8_t*b,int*distinct){ int m=0; uint8_t seen[256]={0}; int d=0; for(int i=0;i<L;i++) if(a[i]==b[i]){ m++; if(!seen[a[i]]){seen[a[i]]=1;d++;} } if(distinct)*distinct=d; return m; }
int main(int c,char**v){
  if(c<6){ fprintf(stderr,"usage\n"); return 1; }
  seedrng(strtoull(v[1],0,10)); long n=atol(v[2]); char src=v[3][0]; FILE*out=fopen(v[5],"w"); int foods=c>6?atoi(v[6]):1;
  uint8_t*pool=0; size_t M=0; static uint8_t tab[64][65536];
  if(src!='U'){ FILE*f=fopen(v[4],"rb"); if(!f) return 1; fseek(f,0,SEEK_END); M=ftell(f)/L; rewind(f); pool=malloc(M*L); if(fread(pool,L,M,f)!=M) return 1; fclose(f);
    if(src=='H'||src=='P'){ for(int pos=0;pos<64;pos++){ double cnt[256]={0}; double tot=0;
        for(size_t p=0;p<M;p++){ if(src=='H'){ for(int i=0;i<L;i++) cnt[pool[p*L+i]]++; } else cnt[pool[p*L+pos]]++; }
        for(int b=0;b<256;b++) tot+=cnt[b]; double acc=0; int k=0;
        for(int b=0;b<256;b++){ acc+=cnt[b]; int end=(int)(acc/tot*65536+0.5); while(k<end&&k<65536) tab[pos][k++]=b; } while(k<65536) tab[pos][k++]=255;
        if(src=='H'){ for(int q=1;q<64;q++) memcpy(tab[q],tab[0],65536); break; } } } }
  uint8_t R[L],g[2*L],g2[2*L]; long tests=0,loopy=0,l1=0,l2=0,progs_l1=0,progs_l2=0; double steps=0;
  long total = src=='S' ? (long)M : n; if(src!='S') foods=1;
  for(long i=0;i<total;i++){
    if(src=='U'){ for(int k=0;k<L;k+=8){ uint64_t r=rnd(); memcpy(R+k,&r,8);} }
    else if(src=='S') memcpy(R,pool+i*L,L);
    else { for(int k=0;k<L;k+=4){ uint64_t r=rnd(); for(int q=0;q<4;q++) R[k+q]=tab[k+q][(r>>(16*q))&0xffff]; } }
    { int o=0,cl=0,cp=0; for(int k=0;k<L;k++){ o|=R[k]=='['; cl|=R[k]==']'; cp|=(R[k]=='.'||R[k]==','); } if(!(o&&cl&&cp)) { tests+=foods; continue; } } loopy++;
    int any1=0,any2=0;
    for(int fd=0;fd<foods;fd++){ tests++;
      memcpy(g,R,L); for(int k=0;k<L;k+=8){ uint64_t r=rnd(); memcpy(g+L+k,&r,8);} steps+=run_fast(g);
      int d; int m1=match(g+L,R,&d); if(m1<8||d<3) continue; l1++; any1=1;
      memcpy(g2,g+L,L); for(int k=0;k<L;k+=8){ uint64_t r=rnd(); memcpy(g2+L+k,&r,8);} run_fast(g2);
      if(match(g2+L,g+L,0)<8) continue; l2++; any2=1; }
    progs_l1+=any1; progs_l2+=any2;
    if(any2){ for(int k=0;k<L;k++) fprintf(out,"%02x",R[k]); fprintf(out," x\n"); fflush(out); }
  }
  printf("source %c programs %ld foods %d with_loop_and_copy %ld tests %ld L1_tests %ld L2_tests %ld L1_programs %ld L2_programs %ld\n",src,total,foods,loopy,tests,l1,l2,progs_l1,progs_l2); fclose(out); return 0; }
