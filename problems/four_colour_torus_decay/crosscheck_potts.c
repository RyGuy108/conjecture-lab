/* Every coefficient of the Potts polynomials, in exact integers (GMP), with no prime moduli.

   gcc -O3 -march=native -o crosscheck_potts problems/four_colour_torus_decay/crosscheck_potts.c -lgmp
   ./crosscheck_potts q m cyclic n1 [n2 ...]      one line "n c_0 c_1 ... c_d" for each even n

   The polynomial is the total weight, sum of w^(number of edges with equal ends), of the q-colourings
   of C_n x C_m (cyclic = 1; C_2 is a double edge) or C_n x P_m (cyclic = 0). It equals tr A^n for
   the matrix A(s,t) = w^(e(s)/2 + #{i: s_i = t_i} + e(t)/2), e(s) = equal neighbours in s. As A is
   symmetric, tr A^(2k) = sum over s, t of w^(e(s) + e(t)) y_s(t)^2, y_s = B (D B)^(k-1) 1_s.

   A polynomial in w is stored as its value at w = 2^(64 L). All polynomials here have coefficients >= 0
   whose sum is at most q^(n m), so with 2^(64 L) > q^(n m) no carry passes from one coefficient to the
   next, and multiplication by w moves L limbs. (q^(n m) = 2^(64 L) is allowed too: then no single
   coefficient reaches it unless the polynomial is a monomial, which is checked at the end.)
   One starting state per orbit of (colour permutations) x (rotations, reflections), found by filling
   orbits with a union of images; states are read with site 0 as the lowest digit. */
#include <gmp.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int q, m, cyclic, rounds, L, top;
static long states;
static long *place;
static int *equal;

static int digit(long s, int i) { return (int)(s / place[i] % q); }

static long image(long s, const int *colour, int turn, int flip) {
    long r = 0;
    for (int i = 0; i < m; i++) {
        int j = flip ? m - 1 - i : i;
        if (cyclic) j = (j + turn) % m;
        r += colour[digit(s, j)] * place[i];
    }
    return r;
}

static int next_permutation(int *p) {
    int i = q - 2;
    while (i >= 0 && p[i] > p[i + 1]) i--;
    if (i < 0) return 0;
    int j = q - 1;
    while (p[j] < p[i]) j--;
    int x = p[i]; p[i] = p[j]; p[j] = x;
    for (int a = i + 1, b = q - 1; a < b; a++, b--) { x = p[a]; p[a] = p[b]; p[b] = x; }
    return 1;
}

int main(int argc, char **argv) {
    if (argc < 5) return 2;
    q = atoi(argv[1]); m = atoi(argv[2]); cyclic = atoi(argv[3]);
    int wanted = argc - 4, longest = 0;
    for (int i = 0; i < wanted; i++) { int n = atoi(argv[4 + i]); if (n < 2 || n % 2) return 2; if (n > longest) longest = n; }
    rounds = longest / 2;
    place = malloc((m + 1) * sizeof *place);
    place[0] = 1;
    for (int i = 0; i < m; i++) place[i + 1] = place[i] * q;
    states = place[m];
    int bonds = cyclic ? m : m - 1;
    equal = calloc(states, sizeof *equal);
    for (long s = 0; s < states; s++)
        for (int i = 0; i < bonds; i++) equal[s] += digit(s, i) == digit(s, (i + 1) % m);
    mpz_t bound;
    mpz_init(bound);
    mpz_ui_pow_ui(bound, q, (unsigned long)longest * m);
    mpz_sub_ui(bound, bound, 1);
    L = (int)((mpz_sizeinbase(bound, 2) + 63) / 64);
    /* degree in w of an entry of y after round k: at most m k + bonds (k-1) */
    top = m * rounds + bonds * (rounds - 1);
    size_t limbs = (size_t)L * (top + 1);
    mp_limb_t *x = malloc(states * limbs * sizeof *x), *z = malloc(states * limbs * sizeof *z);
    mp_limb_t *sum = malloc(limbs * sizeof *sum), *square = malloc(2 * limbs * sizeof *square);
    if (!x || !z || !sum || !square) return 3;
    size_t whole = 2 * limbs + (size_t)L * (2 * bonds + 2);
    mp_limb_t *total = calloc(wanted * whole, sizeof *total), *part = malloc(whole * sizeof *part);
    char *seen = calloc(states, 1);
    long covered = 0, orbits = 0;
    int *colour = malloc(q * sizeof *colour);
    for (long start = 0; start < states; start++) {
        if (seen[start]) continue;
        long size = 0;
        for (int i = 0; i < q; i++) colour[i] = i;
        do
            for (int turn = 0; turn < (cyclic ? m : 1); turn++)
                for (int flip = 0; flip < 2; flip++) {
                    long t = image(start, colour, turn, flip);
                    if (!seen[t]) { seen[t] = 1; size++; }
                }
        while (next_permutation(colour));
        covered += size; orbits++;
        memset(x, 0, states * limbs * sizeof *x);
        x[start * limbs] = 1;
        int degree = 0; /* bound for the degree of every entry at the moment */
        for (int k = 1; k <= rounds; k++) {
            if (k > 1) { /* multiply by D */
                for (long s = 0; s < states; s++) {
                    size_t move = (size_t)L * equal[s], used = (size_t)L * (degree + 1);
                    mp_limb_t *p = x + s * limbs;
                    memmove(p + move, p, used * sizeof *p);
                    memset(p, 0, move * sizeof *p);
                    memset(p + move + used, 0, ((size_t)L * bonds - move) * sizeof *p);
                }
                degree += bonds;
            }
            for (int site = 0; site < m; site++) {
                long step = place[site];
                size_t used = (size_t)L * (degree + 1);
                for (long s = 0; s < states; s++) {
                    if (digit(s, site)) continue;
                    mpn_copyi(sum, x + s * limbs, used);
                    for (int c = 1; c < q; c++)
                        if (mpn_add_n(sum, sum, x + (s + c * step) * limbs, used)) return 4;
                    for (int c = 0; c < q; c++) { /* sum - old + w old */
                        mp_limb_t *old = x + (s + c * step) * limbs, *new = z + (s + c * step) * limbs;
                        if (mpn_sub_n(new, sum, old, used)) return 4;
                        memset(new + used, 0, L * sizeof *new);
                        if (mpn_add_n(new + L, new + L, old, used)) return 4;
                    }
                }
                degree++;
                mp_limb_t *swap = x; x = z; z = swap;
            }
            for (int i = 0; i < wanted; i++) {
                if (atoi(argv[4 + i]) != 2 * k) continue;
                memset(part, 0, whole * sizeof *part);
                size_t used = (size_t)L * (degree + 1);
                for (long t = 0; t < states; t++) {
                    mpn_sqr(square, x + t * limbs, used);
                    size_t at = (size_t)L * (equal[t] + equal[start]);
                    mp_limb_t carry = mpn_add_n(part + at, part + at, square, 2 * used);
                    if (carry && mpn_add_1(part + at + 2 * used, part + at + 2 * used, whole - at - 2 * used, carry)) return 4;
                }
                if (mpn_addmul_1(total + i * whole, part, whole, (mp_limb_t)size)) return 4;
            }
        }
    }
    if (covered != states) return 5;
    fprintf(stderr, "q = %d, m = %d, cyclic = %d: %ld states, %ld orbits\n", q, m, cyclic, states, orbits);
    for (int i = 0; i < wanted; i++) {
        int n = atoi(argv[4 + i]);
        int d = n * (m + bonds); /* one edge or bond each: the degree */
        mpz_t c, all;
        mpz_init(c); mpz_init(all);
        printf("%d", n);
        for (size_t e = 0; (e + 1) * L <= whole; e++) {
            mpz_import(c, L, -1, sizeof(mp_limb_t), 0, 0, total + i * whole + e * L);
            if ((int)e > d) { if (mpz_sgn(c)) return 6; continue; }
            mpz_add(all, all, c);
            printf(" ");
            mpz_out_str(stdout, 10, c);
        }
        printf("\n");
        mpz_ui_pow_ui(bound, q, (unsigned long)n * m);
        if (mpz_cmp(all, bound)) return 7; /* the value at w = 1 */
    }
    return 0;
}
