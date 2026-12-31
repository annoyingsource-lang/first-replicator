// Stage A of the five-site classification (after Fuks and Skelton, arXiv:1208.0771).
// For one five-site neighbourhood inside the 3x3 window, go through all 2^32
// binary rules (truth table = 32-bit word, bit number = sum of 2^i over the
// sites i that are alive) and keep the ones that are
//   balanced, truly dependent on all five sites, not slice permutive,
//   balanced on every pair of cells (see below),
//   and without a "single flip" twin (see below).
// Only rules with f(0) = 0 are enumerated: complementing the output changes nothing.
// usage: ./stage_a "r0,c0 r1,c1 r2,c2 r3,c3 r4,c4" out.bin
// Output file: the surviving truth tables as raw uint32.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <omp.h>
static int R[5], C[5], slice[5];
static uint32_t Mz[5];                 // indices with bit i clear
static int npair, pc[32]; static uint32_t pm0[32][32], pm1[32][32];   // pair tests
static int nctx; static uint8_t ctxidx[1 << 12][5];
int main(int argc, char **argv) {
  sscanf(argv[1], "%d,%d %d,%d %d,%d %d,%d %d,%d", &R[0], &C[0], &R[1], &C[1], &R[2], &C[2], &R[3], &C[3], &R[4], &C[4]);
  for (int i = 0; i < 5; i++) {                       // sliceable = a vertex of the convex hull
    slice[i] = 0;
    for (int a = -4; a <= 4 && !slice[i]; a++) for (int b = -4; b <= 4; b++) {
      int ok = 1;
      for (int j = 0; j < 5; j++) if (j != i && a * (R[j] - R[i]) + b * (C[j] - C[i]) >= 0) ok = 0;
      if (ok) { slice[i] = 1; break; }
    }
    Mz[i] = 0; for (uint32_t x = 0; x < 32; x++) if (!(x >> i & 1)) Mz[i] |= 1u << x;
  }
  // single-flip twins: X is arbitrary on the cells -n_i (and the origin), dead elsewhere;
  // Y = X with the origin flipped. The images can only differ at the cells -n_i.
  int cr[8], cc[8], nc = 0;
  for (int i = 0; i < 5; i++) { int r = -R[i], c = -C[i], seen = 0;
    for (int j = 0; j < nc; j++) if (cr[j] == r && cc[j] == c) seen = 1;
    if (!seen && !(r == 0 && c == 0)) { cr[nc] = r; cc[nc] = c; nc++; } }
  nctx = 1 << nc;
  for (int b = 0; b < nctx; b++) for (int i = 0; i < 5; i++) {
    int idx = 0;                                      // window of the cell -n_i, origin taken dead
    for (int j = 0; j < 5; j++) { int r = R[j] - R[i], c = C[j] - C[i];
      for (int t = 0; t < nc; t++) if (cr[t] == r && cc[t] == c && (b >> t & 1)) idx |= 1 << j; }
    ctxidx[b][i] = idx & ~(1 << i);
  }
  // pair balance: for a displacement d = n_i - n_j the windows of the cells 0 and d share cells.
  // Outputs (1,1) at the two cells must occur for exactly a quarter of the inputs.
  for (int i = 0; i < 5; i++) for (int j = 0; j < 5; j++) if (i != j) {
    int dr = R[i] - R[j], dc = C[i] - C[j];
    if (dr < 0 || (dr == 0 && dc < 0)) continue;       // d and -d give the same test
    int dup = 0, sh0[5], sh1[5], c = 0;
    for (int a = 0; a < 5; a++) for (int b = 0; b < 5; b++)
      if (R[a] == dr + R[b] && C[a] == dc + C[b]) { sh0[c] = a; sh1[c] = b; c++; }
    if (!(sh0[0] == i && sh1[0] == j)) dup = 1;        // each d once: when (i, j) is its first shared pair
    if (dup) continue;
    pc[npair] = c;
    for (int sg = 0; sg < (1 << c); sg++) { uint32_t m0 = 0, m1 = 0;
      for (uint32_t x = 0; x < 32; x++) { int ok0 = 1, ok1 = 1;
        for (int t = 0; t < c; t++) { if ((x >> sh0[t] & 1) != (sg >> t & 1)) ok0 = 0; if ((x >> sh1[t] & 1) != (sg >> t & 1)) ok1 = 0; }
        if (ok0) m0 |= 1u << x; if (ok1) m1 |= 1u << x; }
      pm0[npair][sg] = m0; pm1[npair][sg] = m1; }
    npair++;
  }
  static uint16_t *bypop[17]; static int npop[17];
  for (int p = 0; p <= 16; p++) { bypop[p] = malloc(65536 * 2); npop[p] = 0; }
  for (uint32_t l = 0; l < 65536; l++) { int p = __builtin_popcount(l); bypop[p][npop[p]++] = l; }
  long nsp = 0, nsurv = 0, ntruly = 0;
  FILE *out = fopen(argv[2], "wb");
  #pragma omp parallel for schedule(dynamic, 64) reduction(+:nsp,nsurv,ntruly)
  for (uint32_t h = 0; h < 65536; h++) {
    int need = 16 - __builtin_popcount(h); if (need < 0 || need > 16) continue;
    uint32_t buf[4096]; int nb = 0;
    for (int t = 0; t < npop[need]; t++) {
      uint32_t l = bypop[need][t]; if (l & 1) continue;          // f(0) = 0
      uint32_t f = h << 16 | l, e[5]; int dep = 1, sp = 0;
      for (int i = 0; i < 5; i++) { e[i] = (f ^ (f >> (1 << i))) & Mz[i];
        if (!e[i]) dep = 0; if (slice[i] && e[i] == Mz[i]) sp = 1; }
      if (!dep) continue; ntruly++;
      if (sp) { nsp++; continue; }
      int bal = 1;
      for (int q = 0; q < npair && bal; q++) { int cnt = 0;
        for (int sg = 0; sg < (1 << pc[q]); sg++) cnt += __builtin_popcount(f & pm0[q][sg]) * __builtin_popcount(f & pm1[q][sg]);
        if (cnt != (1 << (8 - pc[q]))) bal = 0; }
      if (!bal) continue;
      int twin = 0;
      for (int b = 0; b < nctx && !twin; b++) { int ok = 1;
        for (int i = 0; i < 5; i++) if (e[i] >> ctxidx[b][i] & 1) { ok = 0; break; }
        twin = ok; }
      if (twin) continue;
      nsurv++; buf[nb++] = f;
      if (nb == 4096) {
        #pragma omp critical
        fwrite(buf, 4, nb, out);
        nb = 0; }
    }
    #pragma omp critical
    fwrite(buf, 4, nb, out);
  }
  fclose(out);
  printf("pair tests %d; ", npair);
  printf("sliceable sites: %d%d%d%d%d\n", slice[0], slice[1], slice[2], slice[3], slice[4]);
  printf("with f(0)=0: balanced and truly five-site %ld, slice permutive %ld (x2 = %ld), survivors %ld\n", ntruly, nsp, 2 * nsp, nsurv);
  return 0;
}
