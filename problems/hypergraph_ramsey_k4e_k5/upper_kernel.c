// The two slow inner loops of upper_search.py. Nothing here has to be trusted: the certificate
// that comes out is checked by verify_upper.py in exact integers.
// gcc -O3 -march=native -fopenmp -shared -fPIC -o upper_kernel.so upper_kernel.c -lm
#include <math.h>
#include <stdlib.h>
#include <string.h>

// H[u][v] += <A_v, sym(X A_u S)> for v >= u, where S is the inverse slack matrix and A_u is the
// sparse symmetric d x d matrix with entries ptr[u] .. ptr[u+1]-1. w holds the value once for
// (i,j) and (j,i) together as one entry; w2 is w, doubled off the diagonal. H has N columns.
void schur(int U, int d, const long *ptr, const int *I, const int *J, const double *w,
           const double *w2, const double *S, const double *X, double *H, long N) {
#pragma omp parallel
  {
    double *T = malloc(sizeof(double) * d * d), *Y = malloc(sizeof(double) * d * d);
    int *rows = malloc(sizeof(int) * d), *at = malloc(sizeof(int) * d);
#pragma omp for schedule(dynamic, 8)
    for (int u = 0; u < U; u++) {
      if (ptr[u] == ptr[u + 1]) continue;
      int nr = 0;
      for (int a = 0; a < d; a++) at[a] = -1;
      // T = the nonzero rows of A_u S
      for (long q = ptr[u]; q < ptr[u + 1]; q++)
        for (int side = 0; side < (I[q] == J[q] ? 1 : 2); side++) {
          int i = side ? J[q] : I[q], j = side ? I[q] : J[q];
          if (at[i] < 0) {
            rows[nr] = i;
            memset(T + (long)nr * d, 0, sizeof(double) * d);
            at[i] = nr++;
          }
          double *t = T + (long)at[i] * d;
          const double *s = S + (long)j * d;
          for (int k = 0; k < d; k++) t[k] += w[q] * s[k];
        }
      memset(Y, 0, sizeof(double) * d * d);
      for (int a = 0; a < d; a++) {
        double *y = Y + (long)a * d;
        for (int r = 0; r < nr; r++) {
          double c = X[(long)a * d + rows[r]];
          const double *t = T + (long)r * d;
          for (int k = 0; k < d; k++) y[k] += c * t[k];
        }
      }
      for (int a = 0; a < d; a++)
        for (int k = 0; k < a; k++) {
          double m = (Y[(long)a * d + k] + Y[(long)k * d + a]) / 2;
          Y[(long)a * d + k] = Y[(long)k * d + a] = m;
        }
      for (int v = u; v < U; v++) {
        double a = 0;
        for (long q = ptr[v]; q < ptr[v + 1]; q++) a += w2[q] * Y[(long)I[q] * d + J[q]];
        H[(long)u * N + v] += a;
      }
    }
    free(T), free(Y), free(rows), free(at);
  }
}

static double value(double second, double first) {
  double q = floor(first + 1e-12);
  return second - (2 * q + 1) * first + q * (q + 1);
}

// Local search for vectors a in {-1,0,1}^d with a'Ga - (2q+1) a.m + q(q+1) < limit for
// q = floor(a.m). Keeps the `most` lowest values found; returns how many.
int cuts(int d, const double *G, const double *m, int trials, unsigned long long seed, int most,
         signed char *out, double *vals, double limit) {
  static const double density[6] = {.02, .05, .1, .2, .4, .6};
  int found = 0;
#pragma omp parallel
  {
    double *Ga = malloc(sizeof(double) * d);
    signed char *a = malloc(d);
    int *order = malloc(sizeof(int) * d);
#pragma omp for schedule(dynamic, 4)
    for (int t = 0; t < trials; t++) {
      unsigned long long s = seed * 0x9E3779B97F4A7C15ULL + t * 0xBF58476D1CE4E5B9ULL + 1;
#define RANDOM() (s ^= s << 13, s ^= s >> 7, s ^= s << 17, (double)(s >> 11) * 0x1p-53)
      for (int i = 0; i < 8; i++) RANDOM();
      double p = density[t % 6], second = 0, first = 0;
      int negative = t / 6 % 3 == 0;
      memset(Ga, 0, sizeof(double) * d);
      for (int i = 0; i < d; i++) {
        a[i] = RANDOM() < p ? (negative && RANDOM() < .5 ? -1 : 1) : 0;
        if (!a[i]) continue;
        for (int j = 0; j < d; j++) Ga[j] += a[i] * G[(long)i * d + j];
        first += a[i] * m[i];
      }
      for (int i = 0; i < d; i++) second += a[i] * Ga[i];
      double now = value(second, first);
      for (int pass = 0, better = 1; better && pass < 40; pass++) {
        better = 0;
        for (int i = 0; i < d; i++) order[i] = i;
        for (int i = d - 1; i > 0; i--) {
          int j = (int)(RANDOM() * (i + 1)), x = order[i];
          order[i] = order[j], order[j] = x;
        }
        for (int z = 0; z < d; z++)
          for (int i = order[z], to = -1; to <= 1; to++) {
            int step = to - a[i];
            if (!step) continue;
            double s2 = second + 2 * step * Ga[i] + step * step * G[(long)i * d + i];
            double s1 = first + step * m[i], v = value(s2, s1);
            if (v >= now - 1e-10) continue;
            for (int j = 0; j < d; j++) Ga[j] += step * G[(long)i * d + j];
            a[i] = to, second = s2, first = s1, now = v, better = 1;
          }
      }
      if (now >= limit) continue;
#pragma omp critical
      {
        int k = 0, worst = 0;
        while (k < found && fabs(vals[k] - now) >= 1e-9) k++;
        if (k < found) {
          k = -1;  // the same value: most likely the same cut again
        } else if (found < most) {
          k = found++;
        } else {
          for (int j = 1; j < most; j++) worst = vals[j] > vals[worst] ? j : worst;
          k = now < vals[worst] ? worst : -1;
        }
        if (k >= 0) memcpy(out + (long)k * d, a, d), vals[k] = now;
      }
    }
    free(Ga), free(a), free(order);
  }
  return found;
}
