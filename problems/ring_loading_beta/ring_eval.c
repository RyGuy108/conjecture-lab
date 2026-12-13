/* Float evaluator for lp_ascent.py (search heuristic only; verify.py rechecks exactly).
   x = (u_0..u_{m-1}, v_0..v_{m-1}). For every mask in [0, 2^m): z_i = -u_i if bit i set,
   else v_i; out[mask] = max_{k=1..m} |2 P_k - S|. Built as a shared library, loaded by ctypes. */
#include <math.h>

void fz_all(int m, const double *x, double *out) {
    const double *u = x, *v = x + m;
    long n = 1L << m;
    double z[32];
    for (long mask = 0; mask < n; mask++) {
        double s = 0;
        for (int i = 0; i < m; i++) { z[i] = (mask >> i & 1) ? -u[i] : v[i]; s += z[i]; }
        double p = 0, w = 0;
        for (int k = 0; k < m; k++) {
            p += z[k];
            double a = fabs(2 * p - s);
            if (a > w) w = a;
        }
        out[mask] = w;
    }
}
