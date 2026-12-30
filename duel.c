// What happens to one replicator R when it meets one program X from a given background?
// Usage: duel seed n source poolfile [ko_byte]     source U (uniform) or S (programs from poolfile)
// R = the hand-written palindrome replicator. Reports, for R first and for R second:
// how often R is still intact afterwards, and how often X has become a copy of R.
// Second line: the same survival split by whether X contains a ']' anywhere.
#include <stdio.h>
#include <stdlib.h>
#include "bff.h"
int main(int c,char**v){ seedrng(strtoull(v[1],0,10)); long n=atol(v[2]); char src=v[3][0]; uint8_t*pool=0; size_t M=0; if(c>5) KO=atoi(v[5]);
  if(src=='S'){ FILE*f=fopen(v[4],"rb"); fseek(f,0,SEEK_END); M=ftell(f)/L; rewind(f); pool=malloc(M*L); if(fread(pool,L,M,f)!=M) return 1; fclose(f);} 
  uint8_t R[L]; memset(R,' ',L); memcpy(R,"[[{.>]-]",8); memcpy(R+56,"]-]>.{[[",8);
  uint8_t X[L],t[2*L]; long f_keep=0,f_gain=0,s_keep=0,s_gain=0,has=0,keep_has=0,keep_no=0;
  for(long i=0;i<n;i++){ if(src=='S') memcpy(X,pool+rbelow(M)*L,L); else for(int k=0;k<L;k++) X[k]=rnd()>>56;
    memcpy(t,R,L); memcpy(t+L,X,L); run_fast(t); f_keep+=!memcmp(t,R,L); f_gain+=!memcmp(t+L,R,L);
    memcpy(t,X,L); memcpy(t+L,R,L); run_fast(t); int k2=!memcmp(t+L,R,L); s_keep+=k2; s_gain+=!memcmp(t,R,L);
    int h=0; for(int k=0;k<L;k++) h|=(X[k]==']'&&KO!=']'); has+=h; if(h) keep_has+=k2; else keep_no+=k2; }
  printf("source %c ko %d n %ld | R first: R intact %.3f, partner became R %.3f | R second: R intact %.3f, partner became R %.3f | net copies per meeting %.3f\n",
    src,KO,n,(double)f_keep/n,(double)f_gain/n,(double)s_keep/n,(double)s_gain/n,((double)(f_keep+f_gain+s_keep+s_gain)/n-2)/2); printf("   partner contains a ']': %.3f of partners; R second stays intact in %.3f of those and %.4f of the rest\n",(double)has/n,has?(double)keep_has/has:0,(double)keep_no/(n-has)); return 0; }
