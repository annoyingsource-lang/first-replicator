/* Balance test on blocks (Maruoka-Kimura): a surjective rule gives every
   image block of a given size the same number of preimage blocks.  One block
   with a different count proves that the rule is not surjective.

   For an image block w cells wide and k rows high, preimages are counted by a
   transfer over rows: state = the last H-1 preimage rows (H = height of the
   shape), each c = w + (width of shape) - 1 bits.  Depth-first over image
   rows; stops at the first unbalanced block.

   usage: balance "r,c r,c ..." w kmax rules.txt   (rules as hex, one per line)
   prints per rule: rule, then either  UNBALANCED w k image count expected
   or  balanced.  The image is given as k rows of w bits, top row first. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef unsigned long long u64;
int ns, sr[8], sc[8], H = 0, Wd = 0, w, kmax, c;
uint32_t f;
unsigned nstate, nrow;
unsigned char *out;            /* out[state * nrow + newrow] = image row */
u64 *vec[16];
int img[16], found, fk; u64 fcount;

static void build(void) {
  for (unsigned s = 0; s < nstate; s++)
    for (unsigned r = 0; r < nrow; r++) {
      unsigned rows[4];
      for (int i = 0; i < H - 1; i++) rows[i] = (s >> (c * i)) & (nrow - 1);  /* oldest first */
      rows[H - 1] = r;
      unsigned o = 0;
      for (int j = 0; j < w; j++) {
        unsigned idx = 0;
        for (int t = 0; t < ns; t++) if ((rows[sr[t]] >> (j + sc[t])) & 1) idx |= 1u << t;
        o |= ((f >> idx) & 1u) << j;
      }
      out[(size_t)s * nrow + r] = (unsigned char)o;
    }
}
static void dfs(int k) {           /* vec[k] = counts after k image rows */
  if (found || k == kmax) return;
  u64 *v = vec[k], *n = vec[k + 1];
  /* expected number of preimages of any k+1 row prefix */
  int bits = c * (H + k) - w * (k + 1);
  for (int o = 0; o < (1 << w) && !found; o++) {
    memset(n, 0, nstate * sizeof(u64));
    u64 tot = 0;
    for (unsigned s = 0; s < nstate; s++) if (v[s]) {
      unsigned base = (H > 2) ? (s >> c) : 0;
      for (unsigned r = 0; r < nrow; r++) if (out[(size_t)s * nrow + r] == o) {
        unsigned s2 = (H > 1) ? (base | (r << (c * (H - 2)))) : 0;
        n[s2] += v[s]; tot += v[s];
      }
    }
    img[k] = o;
    if (tot != (1ULL << bits)) { found = 1; fk = k + 1; fcount = tot; return; }
    dfs(k + 1);
  }
}
int main(int argc, char **argv) {
  char *s = strdup(argv[1]), *p = strtok(s, " ");
  while (p) { sscanf(p, "%d,%d", &sr[ns], &sc[ns]); if (sr[ns] + 1 > H) H = sr[ns] + 1; if (sc[ns] + 1 > Wd) Wd = sc[ns] + 1; ns++; p = strtok(NULL, " "); }
  w = atoi(argv[2]); kmax = atoi(argv[3]); c = w + Wd - 1;
  nrow = 1u << c; nstate = 1u << (c * (H - 1));
  out = malloc((size_t)nstate * nrow);
  for (int i = 0; i <= kmax; i++) vec[i] = malloc(nstate * sizeof(u64));
  FILE *fp = fopen(argv[4], "r"); char line[64]; int nb = 0, nu = 0;
  while (fgets(line, sizeof line, fp)) {
    f = (uint32_t)strtoul(line, NULL, 16); build(); found = 0;
    for (unsigned i = 0; i < nstate; i++) vec[0][i] = 1;
    dfs(0);
    if (found) { nu++; printf("%08x UNBALANCED %d %d", f, w, fk); for (int i = 0; i < fk; i++) printf(" %d", img[i]); printf(" count %llu expected %llu\n", fcount, 1ULL << (c * (H - 1 + fk) - w * fk)); }
    else { nb++; printf("%08x balanced\n", f); }
    fflush(stdout);
  }
  fprintf(stderr, "unbalanced %d, balanced up to %dx%d: %d\n", nu, w, kmax, nb);
  return 0;
}
