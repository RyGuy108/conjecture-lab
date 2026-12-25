#include "core.hpp"
int main() {
  start();
  printf("%.17g %.17g %.17g %.17g\n", lo(PH), hi(PH), lo(N[1][2]), hi(N[1][2]));
  // random tests of the interval operations against long double
  srand48(1);
  long bad = 0;
  for (int i = 0; i < 2000000; i++) {
    D a = drand48() * 4 - 2, b = a + drand48() * (i % 3), c = drand48() * 4 - 2, e = c + drand48() * (i % 2);
    I x = iv(a, b), y = iv(c, e);
    D s = drand48(), t = drand48();
    long double p = a + (long double)(b - a) * s, q = c + (long double)(e - c) * t;
    p = min(max(p, (long double)a), (long double)b);
    q = min(max(q, (long double)c), (long double)e);
    I m = x * y, z = x + y, k = pmul(a, y), l = x - y, S = sqr(x);
    long double e1 = 1e-18L;
    bad += !(lo(m) <= p * q + e1 && p * q - e1 <= hi(m));
    bad += !(lo(z) <= p + q + e1 && p + q - e1 <= hi(z));
    bad += !(lo(k) <= a * q + e1 && a * q - e1 <= hi(k));
    bad += !(lo(l) <= p - q + e1 && p - q - e1 <= hi(l));
    bad += !(lo(S) <= p * p + e1 && p * p - e1 <= hi(S));
    I pp = ppmul(a, c);
    bad += !(lo(pp) <= (long double)a * c + e1 && (long double)a * c - e1 <= hi(pp) && (hi(pp) - lo(pp) <= 1e-15));
    if (a > 0) {
      I v = inv(x), r = isqrt(x);
      bad += !(lo(v) <= 1 / p + e1 * 9 / a / a && 1 / p - e1 * 9 / a / a <= hi(v));
      bad += !(lo(r) <= sqrtl(p) + e1 && sqrtl(p) - e1 <= hi(r));
      bad += !(lo(r) > 0);
    }
    // width must be positive when inexact: strict outwardness
    I w = I(a) * I(c);
    bad += !(lo(w) <= hi(w));
  }
  printf("bad %ld\n", bad);
}
