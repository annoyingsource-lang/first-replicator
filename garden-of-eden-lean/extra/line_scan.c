// Exact test of the general guess on the line (not part of the Lean proof).
// For every non-empty set N of cells within distance r of the centre and every
// outer-totalistic two-state rule on N: decide surjectivity exactly and compare
// with the guess "one of the six, or N on one side and f(1,s) != f(0,s) for all s".
// A one-dimensional rule is not surjective iff two configurations that differ in
// finitely many cells have the same image (Moore-Myhill); that is a reachability
// question in the graph of pairs of words of length 2r.
// usage: ./line_scan r        (r = 1..4)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
static int r, w; static uint32_t Nn;
static uint8_t out[1 << 9], *vis; static uint32_t *st;
static int surjective(void) {
  memset(vis, 0, ((size_t)Nn * Nn) / 8 + 1);
  size_t sp = 0;
  for (uint32_t pfx = 0; pfx < Nn; pfx++) {
    uint32_t a = pfx << 1, b = a | 1;
    if (out[a] == out[b]) { size_t q = (size_t)(a & (Nn - 1)) * Nn + (b & (Nn - 1));
      if (!(vis[q >> 3] >> (q & 7) & 1)) { vis[q >> 3] |= 1 << (q & 7); st[sp++] = q; } }
  }
  while (sp) {
    size_t q = st[--sp]; uint32_t x = q / Nn, y = q % Nn;
    for (int i = 0; i < 2; i++) for (int j = 0; j < 2; j++) {
      uint32_t a = x << 1 | i, b = y << 1 | j;
      if (out[a] != out[b]) continue;
      uint32_t X = a & (Nn - 1), Y = b & (Nn - 1);
      if (X == Y) return 0;
      size_t t = (size_t)X * Nn + Y;
      if (!(vis[t >> 3] >> (t & 7) & 1)) { vis[t >> 3] |= 1 << (t & 7); st[sp++] = t; }
    }
  }
  return 1;
}
int main(int c, char **v) {
  r = atoi(v[1]); w = 2 * r; Nn = 1u << w;
  vis = malloc(((size_t)Nn * Nn) / 8 + 1); st = malloc(sizeof(uint32_t) * ((size_t)Nn * Nn + 16));
  long rules = 0, surj = 0, bad = 0;
  for (uint32_t m = 1; m < (1u << w); m++) {          // bit i of m: offset i - r (i < r) or i - r + 1
    uint32_t mask = 0; int k = 0, left = 0, right = 0;
    for (int i = 0; i < w; i++) if (m >> i & 1) { int o = i < r ? i - r : i - r + 1;
      mask |= 1u << (r + o); k++; if (o < 0) left = 1; else right = 1; }
    int corner = !(left && right);
    for (uint32_t f = 0; f < (1u << (2 * k + 2)); f++) {
      uint32_t f0 = f & ((1u << (k + 1)) - 1), f1 = f >> (k + 1);
      for (uint32_t u = 0; u < 2 * Nn; u++) { int s = __builtin_popcount(u & mask);
        out[u] = ((u >> r & 1) ? f1 : f0) >> s & 1; }
      uint32_t all = (1u << (k + 1)) - 1, alt = 0;
      for (int s = 1; s <= k; s += 2) alt |= 1u << s;
      int six = (f0 == 0 && f1 == all) || (f0 == all && f1 == 0) ||
                (f0 == f1 && (f0 == alt || f0 == (all ^ alt))) ||
                (f1 == (all ^ f0) && (f0 == alt || f0 == (all ^ alt)));
      int guess = six || (corner && f1 == (all ^ f0));
      int s = surjective(); rules++; surj += s;
      if (s != guess) { bad++; if (bad <= 20) printf("MISMATCH mask %x k %d f0 %x f1 %x exact %d guess %d\n", m, k, f0, f1, s, guess); }
    }
  }
  printf("r=%d: %ld rules on %u shapes, %ld surjective, %ld disagree with the guess\n", r, rules, (1u << w) - 1, surj, bad);
  return 0;
}
