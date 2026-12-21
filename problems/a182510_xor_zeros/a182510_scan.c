/* Scan OEIS A182510: a(0) = 0, a(1) = 1, a(n) = (a(n-1) XOR n) - a(n-2) (two's complement XOR).
   Usage: a182510_scan N0 A0 A1 POS NEG ZEROS LASTBAD MIND MAXD N STEP W
     Start state: a(N0-1) = A0, a(N0) = A1, and counts over 0..N0: POS (a > 0), NEG (a < 0),
     ZEROS (a = 0); LASTBAD = largest m <= N0 with D(m) = pos(m) - neg(m) <= 0 (counts over 0..m),
     MIND/MAXD = min/max of D(m) over the scanned range so far.
     From the default start use: 1 0 1 1 0 1 0 0 1 (a(0) = 0, a(1) = 1; D(0) = 0, D(1) = 1).
   Runs n = N0+1 .. N. Prints, for every n that is a multiple of STEP, and for n = c + W after each
   such c (window states for verify.py), and at n = N:
     state n a(n-1) a(n) pos neg zeros lastbad minD maxD
   and "zero n" for every zero met. Values are __int128; |a(n)| <= |a(n-3)| + 2n - 1 (e(n) = n - 2(a(n-1) AND n)
   lies in [-n, n]), so |a(n)| < n^2 for n >= 3 and no overflow for n < 2^63; checked anyway. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef __int128 i128;
static i128 parse(const char *s) { int neg = 0; i128 v = 0; if (*s == '-') { neg = 1; s++; } while (*s) v = v * 10 + (*s++ - '0'); return neg ? -v : v; }
static void pr(i128 v) { char b[64]; int i = 63; b[i] = 0; int neg = v < 0; unsigned __int128 u = neg ? -(unsigned __int128)v : (unsigned __int128)v;
  do { b[--i] = '0' + (int)(u % 10); u /= 10; } while (u); if (neg) b[--i] = '-'; fputs(b + i, stdout); }
int main(int argc, char **argv) {
  if (argc != 13) { fprintf(stderr, "usage: N0 A0 A1 POS NEG ZEROS LASTBAD MIND MAXD N STEP W\n"); return 2; }
  long long n0 = atoll(argv[1]); i128 a0 = parse(argv[2]), a1 = parse(argv[3]);
  long long pos = atoll(argv[4]), neg = atoll(argv[5]), zer = atoll(argv[6]), lastbad = atoll(argv[7]);
  long long mind = atoll(argv[8]), maxd = atoll(argv[9]), N = atoll(argv[10]), step = atoll(argv[11]), W = atoll(argv[12]);
  const i128 LIM = ((i128)1) << 120;
  long long nextc = (n0 / step + 1) * step, nextw = -1;
  if (n0 % step == 0) nextw = n0 + W;
  for (long long n = n0 + 1; n <= N; n++) {
    i128 a = (a1 ^ (i128)n) - a0; a0 = a1; a1 = a;
    if (a > 0) pos++; else if (a < 0) neg++; else { zer++; printf("zero %lld\n", n); }
    long long d = pos - neg;
    if (d <= 0) lastbad = n;
    if (d < mind) mind = d;
    if (d > maxd) maxd = d;
    if (n == nextc || n == nextw || n == N) {
      if (a > LIM || a < -LIM) { fprintf(stderr, "magnitude bound exceeded at %lld\n", n); return 3; }
      printf("state %lld ", n); pr(a0); putchar(' '); pr(a1);
      printf(" %lld %lld %lld %lld %lld %lld\n", pos, neg, zer, lastbad, mind, maxd); fflush(stdout);
      if (n == nextc) { nextc += step; nextw = n + W; }
    }
  }
  return 0;
}
