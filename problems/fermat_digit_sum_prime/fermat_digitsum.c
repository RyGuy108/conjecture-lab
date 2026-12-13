/* Digit sum of F_n = 2^(2^n)+1 with GMP's mpz_get_str (independent of CPython's int -> str).
   No gmp.h on this machine, so the few GMP entry points used are declared here (GMP 6 ABI).
   Build: gcc -O2 -o fermat_digitsum fermat_digitsum.c -l:libgmp.so.10
   Usage: ./fermat_digitsum LO HI   -> prints "n digits digitsum" per line. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef struct { int alloc; int size; unsigned long *d; } mpz_struct;
typedef mpz_struct mpz_t[1];
void __gmpz_init(mpz_struct *);
void __gmpz_clear(mpz_struct *);
void __gmpz_setbit(mpz_struct *, unsigned long);
void __gmpz_add_ui(mpz_struct *, const mpz_struct *, unsigned long);
void __gmpz_set_ui(mpz_struct *, unsigned long);
char *__gmpz_get_str(char *, int, const mpz_struct *);
size_t __gmpz_sizeinbase(const mpz_struct *, int);
int main(int argc, char **argv) {
  if (argc < 3) return 2;
  int lo = atoi(argv[1]), hi = atoi(argv[2]);
  for (int n = lo; n <= hi; n++) {
    mpz_t x; __gmpz_init(x); __gmpz_set_ui(x, 0);
    __gmpz_setbit(x, 1UL << n); __gmpz_add_ui(x, x, 1);
    size_t cap = __gmpz_sizeinbase(x, 10) + 2;
    char *s = malloc(cap);
    if (!s) return 3;
    __gmpz_get_str(s, 10, x);
    unsigned long long sum = 0; size_t len = strlen(s);
    for (size_t i = 0; i < len; i++) sum += (unsigned)(s[i] - '0');
    printf("%d %zu %llu\n", n, len, sum); fflush(stdout);
    free(s); __gmpz_clear(x);
  }
  return 0;
}
