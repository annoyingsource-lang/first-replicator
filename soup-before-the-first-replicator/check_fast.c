// Verifier: run_fast and run_plain must leave identical tapes. Usage: check_fast seed npairs [poolfile]
#include <stdio.h>
#include <stdlib.h>
#include "bff.h"
int main(int c,char**v){ seedrng(strtoull(v[1],0,10)); long n=atol(v[2]); uint8_t*pool=0; size_t M=0;
  if(c>3){ FILE*f=fopen(v[3],"rb"); fseek(f,0,SEEK_END); M=ftell(f)/L; rewind(f); pool=malloc(M*L); if(fread(pool,L,M,f)!=M) return 1; fclose(f);} 
  uint8_t a[2*L],b[2*L]; long bad=0; double sp=0,sf=0;
  for(long i=0;i<n;i++){ if(pool){ memcpy(a,pool+rbelow(M)*L,L); memcpy(a+L,pool+rbelow(M)*L,L);} else for(int k=0;k<2*L;k++) a[k]=rnd()>>56;
    memcpy(b,a,2*L); sp+=run_plain(a); sf+=run_fast(b); if(memcmp(a,b,2*L)) bad++; }
  printf("pairs %ld mismatches %ld mean steps plain %.1f fast %.1f\n",n,bad,sp/n,sf/n); return bad!=0; }
