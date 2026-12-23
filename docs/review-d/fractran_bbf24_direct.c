/* Separate check for problems/fractran_bbf24 (review by account D).  Own code.

   Program [14/15, 1/66, 9/2, 121/3, 5/7, 10/11] on exponents (a,b,c,d,e) of (2,3,5,7,11).

   mode "direct STEPS": plain first-applicable-rule simulation from the start state 2 for at
     most STEPS steps.  At every firing of 10/11 the state must be S(n,e) = (1,0,n,0,e), and
     (n, e, steps since the last firing) must equal my closed form applied to the previous
     S(n,e).  Prints the state at the 300th and the 20000th firing and at the last one.
   mode "macro ITERATIONS": iterates the closed form from S(1,3) and reports a halt or the
     final (n, e) and the total number of program steps (128-bit).
   The closed form here is written from my own derivation (see the review), not copied.

   cc -O2 -o fractran_bbf24_direct fractran_bbf24_direct.c
   ./fractran_bbf24_direct direct 200000000000
   ./fractran_bbf24_direct macro 100000000000
   Exit 0 = ran to the end without a mismatch and without a halt; 2 = halt; 1 = mismatch. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef long long L;
typedef unsigned __int128 U;

/* e' and the step count of one macro step from S(n,e); returns 0 on halt (steps still set) */
static int macro_step(L n, L e, L *e2, L *steps) {
    L m = n / 2, a0, e0;
    if (n % 2 == 0) { a0 = m + 1; e0 = e; }
    else if (e >= 1) { a0 = m; e0 = e - 1; }
    else { *e2 = 4 * m + 5; *steps = 3 * m + 2 + (m + 1) + (2 * m + 3) + n + 1; return 1; }
    L r = a0 / 3 < e0 / 2 ? a0 / 3 : e0 / 2;
    L a = a0 - 3 * r, s = e0 - 2 * r;
    L t = 3 * m + (n % 2 ? 3 : 0) + 3 * r;
    if (a == 0) { if (s == 0) { *steps = t + n; return 0; } *e2 = s - 1; *steps = t + n + 1; }
    else if (a == 1) { *e2 = s + 3; *steps = t + 3 + n + 1; }
    else if (a == 2) { if (s == 0) { *e2 = 7; *steps = t + 6 + n + 1; } else { *e2 = s; *steps = t + 3 + n + 1; } }
    else if (s == 0) { *e2 = 4 * a - 1; *steps = t + 3 * a + n + 1; }
    else { *e2 = 4 * a - 7; *steps = t + 2 + (a - 2) + (2 * a - 3) + n + 1; }
    return 1;
}

static void print_u(U x) {
    char buf[64]; int i = 63; buf[i] = 0;
    if (x == 0) buf[--i] = '0';
    while (x) { buf[--i] = (char)('0' + (int)(x % 10)); x /= 10; }
    fputs(buf + i, stdout);
}

int main(int argc, char **argv) {
    if (argc != 3) { fprintf(stderr, "usage: %s direct STEPS | macro ITERATIONS\n", argv[0]); return 1; }
    L limit = atoll(argv[2]);
    if (!strcmp(argv[1], "direct")) {
        L a = 1, b = 0, c = 0, d = 0, e = 0, t = 0, fired = 0;
        L pn = -1, pe = -1, pt = 0;
        while (t < limit) {
            int r;
            if (b >= 1 && c >= 1) { r = 0; a++; d++; b--; c--; }
            else if (a >= 1 && b >= 1 && e >= 1) { r = 1; a--; b--; e--; }
            else if (a >= 1) { r = 2; a--; b += 2; }
            else if (b >= 1) { r = 3; b--; e += 2; }
            else if (d >= 1) { r = 4; d--; c++; }
            else if (e >= 1) { r = 5; e--; a++; c++; }
            else { printf("HALT after %lld steps at (%lld,%lld,%lld,%lld,%lld)\n", t, a, b, c, d, e); return 2; }
            t++;
            if (r != 5) continue;
            fired++;
            if (a != 1 || b != 0 || d != 0) { printf("MISMATCH: state after 10/11 is not S(n,e) at step %lld\n", t); return 1; }
            if (pn >= 0) {
                L e2, st;
                if (!macro_step(pn, pe, &e2, &st) || c != pn + 1 || e != e2 || t - pt != st) {
                    printf("MISMATCH at S(%lld,%lld): simulation S(%lld,%lld) in %lld steps\n", pn, pe, c, e, t - pt);
                    return 1;
                }
            } else if (!(c == 1 && e == 3 && t == 4)) { printf("MISMATCH: first macro state\n"); return 1; }
            pn = c; pe = e; pt = t;
            if (fired == 300 || fired == 20001 || (fired & (fired - 1)) == 0)
                printf("firing %lld: S(%lld,%lld) at step %lld\n", fired, c, e, t);
        }
        printf("DIRECT OK: %lld steps, %lld firings of 10/11, last S(%lld,%lld) at step %lld, every macro step equals the closed form, no halt\n",
               t, fired, pn, pe, pt);
        return 0;
    }
    if (!strcmp(argv[1], "macro")) {
        L n = 1, e = 3, maxe = 3, near = 0;
        U total = 4;
        for (L it = 0; it < limit; it++) {
            L e2, st;
            if (it == 20000 || it == 4367 || it == 2000000) { printf("after %lld iterations: S(%lld,%lld), steps ", it, n, e); print_u(total); printf("\n"); }
            if ((e - (n % 7) * ((n + 2) % 7)) % 7 != 0) { printf("MISMATCH: e != n(n+2) mod 7 at S(%lld,%lld)\n", n, e); return 1; }
            L g = 3 * e - n - 2; if (g >= -6 && g <= 6) near++;
            if (!macro_step(n, e, &e2, &st)) {
                printf("HALT in the macro step from S(%lld,%lld), iteration %lld, total steps ", n, e, it); print_u(total + (U)st); printf("\n");
                return 2;
            }
            total += (U)st; n++; e = e2; if (e > maxe) maxe = e;
        }
        printf("MACRO OK: %lld iterations from S(1,3), no halt, now S(%lld,%lld), max e %lld, points with |3e-n-2| <= 6: %lld, total steps ",
               limit, n, e, maxe, near);
        print_u(total); printf("\n");
        return 0;
    }
    fprintf(stderr, "unknown mode\n");
    return 1;
}
