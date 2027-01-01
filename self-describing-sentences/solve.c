/* Exhaustive solver. For each opening vector b, find every count vector c with
       c_x = b_x + sum_y W[c_y][x]      (W[v] = letters used by writing the count v, plural mark included)
   Method, meet in the middle: letters split into A (common, first LA) and B (rare, last LB<=10).
   All multisets of counts 1..BM for the B letters are tabulated once, keyed by how many of each A letter
   they use plus one scalar. Then every feasible assignment of A is enumerated (1..M each, interval pruning)
   and the matching B multisets are looked up and verified exactly.
   Completeness: all solutions with c<=M on A and c<=BM on B (BM = argv[2], default 20).
   stdin:  LA LB M ; M rows W ; K ; K rows b (every b_x>=0).  stdout per row: nsol tried | solutions.
   argv[3]=1: word-list mode. A letter may be absent (count 0); a listed letter adds one to its own count;
   b is then only the text outside the list.
   argv[1] = worker processes (forked after the table is built). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <unistd.h>
#include <sys/wait.h>
typedef uint64_t u64;
#define ML 32
static int LA,LB,L,M,W[128][ML],mxW[ML];
typedef struct{u64 key,r;}Ent;  /* r: rare letters used by this multiset, 5 bits each */       /* r: rare letters used by this multiset */
static Ent*T;static long nT,capT;static int radix[ML];  /* radix[x]=1+max of A-letter x over table */
static uint32_t*H;static u64 hmask;static uint8_t*bloom;
static int sumS[ML],cntv[32];
static inline u64 mix(u64 k){k*=0x9E3779B97F4A7C15ull;return k^(k>>29);}
static int Z; /* Z=1: word-list mode, a letter may be left out (count 0) */
static void gen(int v,int left,int sumv){
  if(!left||v==0){ if(left&&!Z)return;
    Ent*e=&T[nT++];u64 k=0,r=0;int q=sumv;
    for(int x=0;x<LA;x++)k=k*64+sumS[x];
    for(int y=0;y<LB;y++){r|=(u64)sumS[LA+y]<<(5*y);q-=sumS[LA+y];}
    e->key=k*512+(q+256);e->r=r;return;}
  gen(v-1,left,sumv);
  for(int x=0;x<L;x++)sumS[x]+=W[v][x];
  gen(v,left-1,sumv+(Z?v-1:v));
  for(int x=0;x<L;x++)sumS[x]-=W[v][x];}
static int cmp(const void*a,const void*b){u64 x=((Ent*)a)->key,y=((Ent*)b)->key;return x<y?-1:x>y;}
static int b[ML],lo[ML],hi[ML],mnr[ML][ML],mxr[ML][ML],c[ML],BM;static long nsol,tried;static FILE*fo;static int solbuf[10000][ML];
#define TG(v) (Z?((v)?(v)-1:0):(v))   /* letters that the rest of the text must supply for a count v */
static void leaf(const int*s){ /* s[x]: letters so far = b + A words */
  u64 k=0;for(int x=0;x<LA;x++){int r=TG(c[x])-s[x];if(r<0||r>=radix[x])return;k=k*64+r;}
  int q=0;for(int y=LA;y<L;y++)q+=s[y];
  if(q<-256||q>=256)return;
  k=k*512+(q+256);tried++;
  u64 h=mix(k);if(!(bloom[(h>>3)&0x7ffffff]>>(h&7)&1))return;
  for(u64 i=(h>>7)&hmask;H[i];i=(i+1)&hmask){long j=H[i]-1;if(T[j].key!=k)continue;
    for(;j<nT&&T[j].key==k;j++){int ok=1,zs[ML],nz=0;
      for(int y=0;y<LB;y++){int v=s[LA+y]+(int)(T[j].r>>(5*y)&31);
        if(Z){if(v==0)zs[nz++]=LA+y;v=v+1;}
        if(v<1||v>BM){ok=0;break;}c[LA+y]=v;}
      if(!ok)continue;
      for(int m=0;m<(1<<nz);m++){ /* a letter nothing else uses may be listed once or left out */
        for(int i2=0;i2<nz;i2++)c[zs[i2]]=(m>>i2)&1;
        ok=1; /* exact check from the definition; two table entries can propose the same c, so skip repeats */
        for(int x=0;x<L&&ok;x++){int t=b[x]+(Z&&c[x]>0);for(int y=0;y<L;y++)t+=W[c[y]][x];if(t!=c[x])ok=0;}
        for(long i2=0;ok&&i2<nsol&&i2<10000;i2++)if(!memcmp(solbuf[i2],c,sizeof(int)*L))ok=0;
        if(ok){if(nsol<10000)memcpy(solbuf[nsol],c,sizeof(int)*L);nsol++;}}}
    return;}}
static void rec(int d,const int*s){
  if(d==LA){leaf(s);return;}
  for(int v=lo[d];v<=hi[d];v++){int t[ML];for(int x=0;x<L;x++)t[x]=s[x]+W[v][x];c[d]=v;
    int ok=1;for(int x=0;x<=d;x++){int r=TG(c[x])-t[x];if(r<mnr[d][x]||r>mxr[d][x]){ok=0;break;}}
    if(ok)for(int x=d+1;x<LA;x++)if(t[x]+mnr[d][x]>TG(hi[x])||t[x]+mxr[d][x]<TG(lo[x])){ok=0;break;}
    if(ok)for(int y=LA;y<L;y++)if(t[y]>TG(BM)){ok=0;break;}
    if(ok)rec(d+1,t);}}
static void solve(void){nsol=tried=0;
  for(int x=0;x<L;x++){lo[x]=Z?0:1;hi[x]=x<LA?M:BM;}
  for(int ch=1;ch;){ch=0;for(int x=0;x<L;x++){int a=b[x],z=b[x];
      for(int y=0;y<L;y++){int mn=99,mx=0;for(int v=lo[y];v<=hi[y];v++){if(W[v][x]<mn)mn=W[v][x];if(W[v][x]>mx)mx=W[v][x];}a+=mn;z+=mx;}
      if(Z){a=a>0?a+1:0;z=z+1;}
      if(a>lo[x]){lo[x]=a;ch=1;}if(z<hi[x]){hi[x]=z;ch=1;}if(lo[x]>hi[x])return;}}
  /* what the letters after depth d can still add */
  for(int d=0;d<LA;d++)for(int x=0;x<L;x++){int a=0,z=x<LA?radix[x]-1:0;
    for(int y=d+1;y<LA;y++){int mn=99,mx=0;for(int v=lo[y];v<=hi[y];v++){if(W[v][x]<mn)mn=W[v][x];if(W[v][x]>mx)mx=W[v][x];}a+=mn;z+=mx;}
    mnr[d][x]=a;mxr[d][x]=z;}
  rec(0,b);}
int main(int ac,char**av){int P=ac>1?atoi(av[1]):4,K;BM=ac>2?atoi(av[2]):20;if(BM>32)return 2;Z=ac>3&&atoi(av[3]);
  if(scanf("%d %d %d",&LA,&LB,&M)!=3)return 1;L=LA+LB;if(LB>12||LA>9||M>99)return 2;
  for(int v=1;v<=M;v++)for(int x=0;x<L;x++)if(scanf("%d",&W[v][x])!=1)return 1;
  double n=1;for(int i=1;i<=LB;i++)n=n*(BM-1+Z+i)/i;capT=(long)(n+1.5);T=malloc(capT*sizeof(Ent));
  gen(BM,LB,0);
  for(int x=0;x<LA;x++){radix[x]=0;for(int v=1;v<=BM;v++)if(W[v][x]*LB+1>radix[x])radix[x]=W[v][x]*LB+1;if(radix[x]>64)return 4;}
  for(int y=LA;y<L;y++)for(int v=1;v<=BM;v++)if(W[v][y]*LB>31)return 4;
  qsort(T,nT,sizeof(Ent),cmp);
  hmask=1;while(hmask<2*(u64)nT)hmask*=2;H=calloc(hmask,4);hmask--;bloom=calloc(1<<27,1);
  for(long j=0;j<nT;j++)if(!j||T[j].key!=T[j-1].key){u64 h=mix(T[j].key);bloom[(h>>3)&0x7ffffff]|=1<<(h&7);u64 i=(h>>7)&hmask;while(H[i])i=(i+1)&hmask;H[i]=j+1;}
  if(scanf("%d",&K)!=1)return 1;int*bb=malloc(sizeof(int)*K*L);for(int i=0;i<K*L;i++)if(scanf("%d",bb+i)!=1)return 1;
  FILE*tf[64];fflush(stdout);
  for(int p=0;p<P;p++){tf[p]=tmpfile();if(!fork()){for(int k=p;k<K;k+=P){memcpy(b,bb+k*L,L*sizeof(int));solve();
      fprintf(tf[p],"%ld %ld",nsol,tried);for(int i=0;i<nsol&&i<10000;i++){fprintf(tf[p]," |");for(int x=0;x<L;x++)fprintf(tf[p]," %d",solbuf[i][x]);}fprintf(tf[p],"\n");}
      fflush(tf[p]);_exit(0);}}
  for(int p=0,st;p<P;p++){wait(&st);if(st)return 5;}
  for(int p=0;p<P;p++)rewind(tf[p]);
  char*ln=0;size_t z=0;for(int k=0;k<K;k++){if(getline(&ln,&z,tf[k%P])<0)return 6;fputs(ln,stdout);}return 0;}
