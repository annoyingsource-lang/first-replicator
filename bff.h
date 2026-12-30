// Shared BFF interpreter (paper section 2): 128-byte tape = two 64-byte programs, ip=head0=head1=0.
#include <stdint.h>
#include <string.h>
#define L 64
#define STEPLIM 8192
static uint64_t s[4];
static inline uint64_t rotl(uint64_t x,int k){return (x<<k)|(x>>(64-k));}
static inline uint64_t rnd(void){ uint64_t r=rotl(s[1]*5,7)*9,t=s[1]<<17; s[2]^=s[0]; s[3]^=s[1]; s[1]^=s[2]; s[0]^=s[3]; s[2]^=t; s[3]=rotl(s[3],45); return r;}
static void seedrng(uint64_t x){ for(int i=0;i<4;i++){ x+=0x9e3779b97f4a7c15ULL; uint64_t z=x; z=(z^(z>>30))*0xbf58476d1ce4e5b9ULL; z=(z^(z>>27))*0x94d049bb133111ebULL; s[i]=z^(z>>31);} }
static inline uint64_t rbelow(uint64_t n){ return (uint64_t)(((__uint128_t)rnd()*n)>>64); }
static int KO=-1;        // byte value treated as a no-op (knockout experiments); -1 = none
static uint64_t copies;  // '.' and ',' executions
// Reference interpreter: runs until end of tape, unmatched bracket, or STEPLIM instructions read.
static int run_plain(uint8_t *t){
  int ip=0,h0=0,h1=0,n=0;
  while(ip<2*L && n<STEPLIM){
    uint8_t c=t[ip]; n++;
    if(c==KO){ ip++; continue; }
    switch(c){
      case '<': h0=(h0-1)&127; break;
      case '>': h0=(h0+1)&127; break;
      case '{': h1=(h1-1)&127; break;
      case '}': h1=(h1+1)&127; break;
      case '-': t[h0]--; break;
      case '+': t[h0]++; break;
      case '.': t[h1]=t[h0]; copies++; break;
      case ',': t[h0]=t[h1]; copies++; break;
      case '[': if(t[h0]==0){ int d=1,j=ip+1; for(;j<2*L;j++){ if(t[j]=='[')d++; else if(t[j]==']'){ if(--d==0)break; } } if(j>=2*L) return n; ip=j; } break;
      case ']': if(t[h0]!=0){ int d=1,j=ip-1; for(;j>=0;j--){ if(t[j]==']')d++; else if(t[j]=='['){ if(--d==0)break; } } if(j<0) return n; ip=j; } break;
      default: break;
    }
    ip++;
  }
  return n;
}
// Same final tape, but stops early when a loop is provably endless and can no longer change the tape:
// a taken ']' is reached twice with the same heads and no byte changed in between. From there the
// machine repeats that cycle until STEPLIM with the tape as it is now, so stopping gives the same tape.
static int run_fast(uint8_t *t){
  int ip=0,h0=0,h1=0,n=0; uint32_t wc=1; // wc = count of writes that changed a byte
  uint32_t rwc[2*L]; uint8_t rh0[2*L],rh1[2*L]; int used=0;
  while(ip<2*L && n<STEPLIM){
    uint8_t c=t[ip]; n++;
    if(c==KO){ ip++; continue; }
    switch(c){
      case '<': h0=(h0-1)&127; break;
      case '>': h0=(h0+1)&127; break;
      case '{': h1=(h1-1)&127; break;
      case '}': h1=(h1+1)&127; break;
      case '-': t[h0]--; wc++; break;
      case '+': t[h0]++; wc++; break;
      case '.': if(t[h1]!=t[h0]){ t[h1]=t[h0]; wc++; } copies++; break;
      case ',': if(t[h0]!=t[h1]){ t[h0]=t[h1]; wc++; } copies++; break;
      case '[': if(t[h0]==0){ int d=1,j=ip+1; for(;j<2*L;j++){ if(t[j]=='[')d++; else if(t[j]==']'){ if(--d==0)break; } } if(j>=2*L) return n; ip=j; } break;
      case ']': if(t[h0]!=0){
          if(!used){ memset(rwc,0,sizeof rwc); used=1; }
          if(rwc[ip]==wc){ if(rh0[ip]==h0 && rh1[ip]==h1) return n; }
          else { rwc[ip]=wc; rh0[ip]=h0; rh1[ip]=h1; }
          int d=1,j=ip-1; for(;j>=0;j--){ if(t[j]==']')d++; else if(t[j]=='['){ if(--d==0)break; } } if(j<0) return n; ip=j; } break;
      default: break;
    }
    ip++;
  }
  return n;
}
