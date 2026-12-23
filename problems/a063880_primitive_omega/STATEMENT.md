# OEIS A063880: no other primitive term with few distinct primes

- **Field:** number theory (divisor functions, unitary divisors, exhaustive enumeration)
- **Source:** OEIS A063880, https://oeis.org/A063880 (comment of Amiram Eldar, Aug 31 2024);
  formal-conjectures `FormalConjectures/OEIS/63880.lean`, theorem `unique_primitive_108`
  (`@[category research open]`)
- **Added:** 2026-12-21

## Statement

For a positive integer n let sigma(n) be the sum of its divisors and usigma(n) the sum of its
unitary divisors (divisors d with gcd(d, n/d) = 1). A063880 is the set of n >= 1 with
sigma(n) = 2 usigma(n). A term is *primitive* if no proper divisor of it is a term.
Conjecture (OEIS, Eldar 2024; formal-conjectures `unique_primitive_108`): 108 = 2^2 3^3 is the
only primitive term.

Working form. Both functions are multiplicative, with sigma(p^e) = (p^(e+1)-1)/(p-1) and
usigma(p^e) = p^e + 1, so n = prod p^e is a term iff

    F(n) := prod_{p^e || n} f(p, e) = 2,   f(p, e) = sigma(p^e)/(p^e + 1).

Facts used (each proved in RESULT.md, "Pruning argument", and checked by verify.py):

1. f(p, 1) = 1 (a prime that does not divide n contributes no factor), and for e >= 1,
   f(p, e) is strictly increasing in e with limit
   L(p) = p/(p-1); f(p, e) = L(p) - (p+1)/((p-1)(p^e+1)).
2. Hence the primitive terms are exactly the *powerful* terms (every exponent >= 2): a term
   with p || n has the term n/p as a proper divisor (formal-conjectures proves this half as
   `powerful_of_isPrimitiveTerm`); and every proper divisor of a powerful term lowers some
   exponent e >= 2, which lowers F strictly, so no proper divisor is a term.

The target is the special case by number k of distinct primes:

**Claim(k, class):** every powerful n with exactly k distinct prime factors in the stated
class and F(n) = 2 equals 108 (so for k != 2 there is none).

Classes recorded: all odd n (v_2(n) = 0), and all n with 2 <= v_2(n) <= A for an explicit A,
every other exponent unrestricted (any e >= 2). For k = 4 the case v_2(n) > A is not covered:
it is the limit configuration 2^infinity (L(2) = 2), where the pruning argument does not bound
the remaining primes (Plan, RESULT.md).

No Lean challenge: the claims are finite enumerations checked by programs.

## Literature check

- **Searches (2026-12-21):**
  - OEIS A063880 page through a fetch tool (curl to oeis.org is blocked here): name, data,
    comments of Stephan (2003), Eldar (2019, 2024).
  - Web search "OEIS A063880 sigma(n) = 2*usigma(n)": the OEIS page, related entries
    (A097702, A063845, A064212), and the formal-conjectures page for A063880.
  - formal-conjectures `FormalConjectures/OEIS/63880.lean` (raw file read through a fetch
    tool): `unique_primitive_108` and `mod_216_of_a` are `research open`;
    `powerful_of_isPrimitiveTerm` is proved; `exists_primitive_of_a` is `research solved`
    with a formal proof in anatoliiohorodnyk/lean-fc-proofs.
  - GitHub Math-Eray/001: README, `docs/A063880.md`, `docs/A063880-literature.md` (through a
    fetch tool; its code was not run or audited here).
  - GitHub Kuberwastaken/c5-k4 README (through a fetch tool, stored copy of 2026-12-07).
  - Web search "unitary nonunitary divisors equal sum 108 powerful numbers sigma(n)=2
    usigma(n) proof": general unitary-divisor papers only (Ligh-Wall area, Yamada, Wikipedia);
    nothing on this equation.
  - DataCite `https://api.datacite.org/dois?query=A063880`: 0 records.
  - `gh api` on formal-conjectures was refused here (repository not attached); the raw file
    was read instead.
  - Recheck 2026-12-21 (round 8, before raising the bound to v_2 <= 16): OEIS A063880 page
    through a fetch tool (no new comment; Eldar's 10^18 bound still the latest); the
    formal-conjectures page for OEIS/63880 (rendered docs; no new solved declaration seen);
    web searches "A063880 primitive term 108 sigma(n)=2*usigma(n) four distinct primes" and
    "\"A063880\" unitary divisors 108 only primitive proof even powerful core" (only the OEIS,
    formal-conjectures and unrelated unitary-divisor pages); Math-Eray/001 README and
    `docs/A063880.md` (raw file): still no claim for even cores with four primes beyond
    exponents <= 6 ("evidence, not proof"); it states a 2-adic identity for all members, which
    is the lemma T2 of RESULT.md.
- **Sources:**
  - OEIS A063880, https://oeis.org/A063880 (read 2026-12-21). Eldar, Aug 31 2024: primitive
    terms are powerful; other terms are m*s with m primitive, s squarefree coprime to m;
    "The only primitive term below 10^18 is 108."
  - google-deepmind/formal-conjectures, `FormalConjectures/OEIS/63880.lean`,
    https://github.com/google-deepmind/formal-conjectures (read 2026-12-21).
  - Eric Zuo (GitHub Math-Eray/001), "Math-Eray 001 — Math Conjecture Research",
    https://github.com/Math-Eray/001, `docs/A063880.md`, README last updated 2026-12-01 (read
    2026-12-21; claims not checked here). Claims: Lean proofs (no sorry) that 108 is the only
    core with at most 3 distinct primes (two-prime case, no odd three-prime core, no even
    three-prime core for any exponent of 2); computer-assisted exact searches without an
    exponent cap showing no odd core with 4 primes and with at most 5 primes; for even k = 4
    only "numerical evidence (cap EMAX = 6)", explicitly not proved. Its literature notes find
    no paper that studies this equation.
  - Kuberwastaken/c5-k4, https://github.com/Kuberwastaken/c5-k4 (README; result path dated
    2026-08-14; read 2026-12-21): a meet-in-the-middle search of "three frozen powerful-core
    domains" between 10^18 and 10^36 with zero matches; the domains are not described there,
    and the repo calls it a "finite DEVELOPMENT bounded zero".
- **What is known:** 108 is the only primitive term below 10^18 (Eldar 2024, OEIS). Claimed
  and unreviewed (Math-Eray/001): only 108 among cores with <= 3 primes (Lean); no odd core
  with <= 5 primes (computer); even cores with 4 primes checked only with exponents <= 6.
  Nothing in a journal or on arXiv was found.
- **Verdict:** open (rechecked 2026-12-21, round 8). The even four-prime case is the first case nobody claims. This problem
  adds an independent exact enumeration with an explicit pruning argument: k = 3 for
  v_2 = 0 and 2 <= v_2 <= A (a check of part of the Math-Eray claim), odd k = 4 (independent
  check of the Math-Eray claim), and even k = 4 with 2 <= v_2 <= A and every other exponent
  unbounded (new as far as found).

### Recheck by account D, 2026-12-23

Opened by the reviewer (GitHub API, 2026-12-23): Math-Eray/001,
`docs/A063880-k3-small-a-and-233.md` (one commit, 2026-12-01), "Theorem 1 (No k = 3 Even Core with
a <= 15)": no n = 2^a q_1^e_1 q_2^e_2 q_3^e_3 with 3 not dividing n, a in 2..15, any exponents. That
repository counts the odd primes, so this is the four-prime even case, and for a >= 3 no four-prime
term is divisible by 3. The 2026-12-21 recheck above ("still no claim for even cores with four primes
beyond exponents <= 6") missed it. Same repository, `docs/A063880.md`: at most three primes for
every exponent of 2, stated as formalized in Lean (not built here). chy4pro/automath,
`notes/proofs/a63880_v2.md` and `a63880_v3.md` (one commit, 2026-09-25), not cited before: Theorem A
(two primes), a search for at most three primes and v_2 <= 21, Lemma Z4 (3p + 4 > 2^(a+1)),
Theorem F and Corollary F1 (6 | n, at most 5 primes). All unrefereed; none of their code was run.
Not searched: MathSciNet, zbMATH, Google Scholar.

Verdict: open. Not found elsewhere: four primes with v_2 = 16; five primes with 3 not dividing n and
v_2 <= 7. Everything else in this record reproduces earlier public claims.

## Target screen

- **Why this target:** a named open conjecture (formal-conjectures `unique_primitive_108`);
  the split by number of distinct primes is the natural finite sub-case, and the even
  four-prime case is the first one nobody claims.
- **Best known and the gap:** k <= 3 (Lean, Math-Eray, unreviewed), odd k <= 5 (computer,
  Math-Eray, unreviewed), all n < 10^18 (Eldar). Even k = 4 open beyond exponents <= 6.
- **What would count:** full: Claim(4, all n). Partial and still worth recording: the even
  case with 2 <= v_2(n) <= A for an explicit A and all other exponents unbounded; the odd
  case as an independent check.
- **First attack:** a depth-first search over primes in increasing order with exact rational
  interval bounds; exponents not yet bounded are kept as symbolic cells [E, infinity) and
  refined only as far as the bounds need (Dickson's finiteness argument made effective). The
  last prime is pinned to a window of width 2 because f(p, e) - 1 lies in (1/(p+1), 1/(p-1)).

## Plan

Search (search.py, exact Python integers): primes p_1 < ... < p_k; a node holds the exact
factors chosen so far and cells (p, [E, infinity)); it bounds the partial product in
[P_lo, P_sup); it prunes, bounds the next prime, or refines a cell as in RESULT.md "Pruning
argument". A node where P_sup = 2 exactly while primes remain is a *closure* (a limit
configuration reaching 2); the search stops with an error if it meets one, so no case is
dropped silently. The class v_2 <= A is enforced by never giving the prime 2 a cell.

verify.py (independent code, no import from this folder): checks facts 1 and 2 and each
pruning inequality exactly on a parameter grid, re-runs the k <= 3 classes and a small even
k = 4 class with a separate, simpler enumeration that fixes exponents one at a time with its
own bounds, and compares with the recorded solutions (only 108) and recorded parameters.
