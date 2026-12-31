// Stage B: block balance. Reads truth tables (raw uint32) and keeps those for
// which every pattern on the five cells of the neighbourhood N has the same
// number of preimages on N + N (the second test of Fuks and Skelton).
// usage: ./stage_b "r0,c0 ... r4,c4" in.bin out.bin
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <omp.h>
int main(int argc, char **argv) {
  int R[5], C[5];
  sscanf(argv[1], "%d,%d %d,%d %d,%d %d,%d %d,%d", &R[0], &C[0], &R[1], &C[1], &R[2], &C[2], &R[3], &C[3], &R[4], &C[4]);
  int ur[25], uc[25], nu = 0, pos[5][5];
  for (int i = 0; i < 5; i++) for (int j = 0; j < 5; j++) { int r = R[i] + R[j], c = C[i] + C[j], t;
    for (t = 0; t < nu; t++) if (ur[t] == r && uc[t] == c) break;
    if (t == nu) { ur[nu] = r; uc[nu] = c; nu++; }
    pos[i][j] = t; }
  int half = nu / 2, hi = nu - half;
  uint8_t (*lo_t)[5] = malloc((1 << half) * 5), (*hi_t)[5] = malloc((1 << hi) * 5);
  for (int a = 0; a < (1 << half); a++) for (int i = 0; i < 5; i++) { int x = 0;
    for (int j = 0; j < 5; j++) if (pos[i][j] < half && (a >> pos[i][j] & 1)) x |= 1 << j; lo_t[a][i] = x; }
  for (int a = 0; a < (1 << hi); a++) for (int i = 0; i < 5; i++) { int x = 0;
    for (int j = 0; j < 5; j++) if (pos[i][j] >= half && (a >> (pos[i][j] - half) & 1)) x |= 1 << j; hi_t[a][i] = x; }
  FILE *in = fopen(argv[2], "rb"); fseek(in, 0, SEEK_END); long n = ftell(in) / 4; rewind(in);
  uint32_t *fs = malloc(n * 4); if (fread(fs, 4, n, in) != (size_t)n) return 1; fclose(in);
  uint8_t *keep = calloc(n, 1); long kept = 0;
  #pragma omp parallel for schedule(dynamic, 256) reduction(+:kept)
  for (long q = 0; q < n; q++) { uint32_t f = fs[q]; int hist[32] = {0};
    for (int b = 0; b < (1 << hi); b++) for (int a = 0; a < (1 << half); a++) { int o = 0;
      for (int i = 0; i < 5; i++) o |= (f >> (lo_t[a][i] | hi_t[b][i]) & 1) << i;
      hist[o]++; }
    int ok = 1; for (int o = 0; o < 32; o++) if (hist[o] != (1 << (nu - 5))) ok = 0;
    keep[q] = ok; kept += ok; }
  FILE *out = fopen(argv[3], "wb");
  for (long q = 0; q < n; q++) if (keep[q]) fwrite(&fs[q], 4, 1, out);
  fclose(out);
  printf("cells in N+N: %d; read %ld, kept %ld\n", nu, n, kept);
  return 0;
}
