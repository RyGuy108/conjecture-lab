# Result: Sun's primitive-root cycles in finite fields, finite check

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

**Counterexample to Sun's Conjecture 3.10** (arXiv:1309.1679; Conjecture 3.8 in v9, 2 Mar 2020,
published in Nanjing Univ. J. Math. Biquarterly 36 (2019)): for q = 11 and a_0 = 2 there is no
circular permutation of F_11^* with every a_0 + a_i a_{i+1} primitive.
Proof by hand: the primitive roots mod 11 are 2, 6, 7, 8, so x ~ y iff x != y and
xy is in {4, 5, 6}. Then N(2) = N(9) = {3, 8}. A Hamilton cycle must use both edges at each of
2 and 9, so it contains the 4-cycle 2-3-9-8-2, impossible with 10 vertices. (Also checked by
brute force over all 9! orderings in test_problem.py and by exhaustive search in verify.py.)

Finite checks (exact lists of failures; every other instance has an explicit cycle):

| Family | Statement | verify.py range | C search range | No cycle |
| --- | --- | --- | --- | --- |
| F | Conj 3.10, every prime power q, every a_0 in F_q | 4 <= q <= 500 | 4 <= q <= 5000 (1,599,608 instances) | q = 4 (all a_0), q = 5, 7 (all a_0 != 0), and (11, 2) |
| S | Conj 3.8 sums | 7 <= p <= 10^4 | p <= 2 * 10^5 | p = 7, 11, 13, 19 |
| D | Conj 3.8 differences | 7 <= p <= 10^4 | p <= 2 * 10^5 | p = 7, 11, 13 |
| H | Conj 3.7(ii) sums | 7 <= p <= 10^4 | p <= 10^5 | p = 7, 11, 13, 19 |
| K | Conj 3.7(ii) differences | 7 <= p <= 10^4 | p <= 10^5 | p = 7, 13 (p = 11 works) |

So: Conj 3.10 fails only at (11, 2) for 8 <= q <= 5000 (q <= 500 re-verified); it holds for
a_0 = 0 there, consistent with Luo–She. Conj 3.8 (both parts) and 3.7(ii) (both parts) hold on
the ranges above. All four thresholds (p > 19 sums, p > 13 differences) are sharp: p = 19,
resp. p = 13, fails; for 3.7(ii) differences p = 11 also works. For 3.7(ii) this reproduces
Sun's check (p < 545) and extends it to p <= 10^5.

**Luo–She exceptional set.** Their lemmas (arXiv:2610.06289, read as extracted text) carry no
size hypothesis, so their argument gives Conj 3.10 for every prime power q with
phi(q-1) >= 3 W(q-1) sqrt(q) + 2. This inequality fails for exactly 2,693 prime powers
8 <= q <= 18,888,871 (list in luo_she_exceptions.json; the largest is 18,888,871 itself, the
smallest above 5000 is 5011). 2,170 of them exceed 5000; checking all a_0 there needs about
sum q^2 = 2.2 * 10^15 vertex-instances, far beyond reach. **Completion of the Luo–She theorem by
computation is not feasible**, and in any case the conjecture is false as stated.

## Research value

The q = 11, a_0 = 2 counterexample is a reproduction, not new: it was posted with the same
neighbourhood argument on 2026-10-08 in the Omega Institute tracker (GitHub issue
the-omega-institute/trureturing#14536, unreviewed), which our first literature search missed.
It shows the Luo–She theorem cannot be extended to all q > 7 for every a_0. S. B. Sai Smaran
(arXiv:2612.16111, Nov 2026, unrefereed) proves the shifts a_0 = -1 and +1 for all q > 7.
What this folder adds: an exact check that (11, 2) is the only failure among all a_0 for
8 <= q <= 500 (C evidence to 5000), which no source states. For Conj 3.8 no verification was published; this gives the first one (p <= 2 * 10^5)
and confirms its thresholds are sharp. This is a short note, not a paper: the infinite ranges
still rest on two unrefereed preprints, and Conj 3.8 has no proof for large p.

## How it was checked

- `python3 problems/sun_primitive_root_cycles/verify.py` (64 s, one core): rebuilds each field
  (irreducible polynomial and generator found and checked by trial factorisation of q - 1),
  finds every cycle with its own deterministic search (rotation-extension, insertion for the
  directed families), checks permutation and primitivity of every adjacent value, proves every
  listed exception by exhaustive search, and the counterexample by the neighbourhood argument.
  Controls: controls/verify/good (2) and bad (11, near misses: dropped or extra exception,
  duplicate, float, truncated, wrong counterexample, range starting too low).
- `python3 problems/sun_primitive_root_cycles/search.py` (721 s total: F 235 s, S 161 s,
  D 233 s, H 38 s, K 54 s; gcc -O2, one core): runs cycles.c over the evidence ranges (each
  cycle checked in C; unresolved instances: none) and computes luo_she_exceptions.json (numpy
  sieve, integer test (phi - 2)^2 >= 9 W^2 q).
- `python3 -m pytest -q problems/sun_primitive_root_cycles`: brute-force counterexample,
  Sun's own q = 11 example, field axioms for q in {8, 9, 16, 25, 27, 32, 49, 64, 81}, heuristic
  vs exhaustive, C search vs verify.py on small ranges, controls.

## Review

None yet. A reviewer should re-read Sun's statement (quantifier "any a_0", bound q > 7) and the
counterexample proof; the disproof needs a review receipt before `disproved`.

## Dead ends

- Completing Luo–She for a_0 != 0 by computation: exceptional set too large (above). Using W - 1
  for W in their Lemma 2.2 barely changes the set (not pursued).
- She's Conj 3.7(ii) sums theorem (p > 562,582,021) also rests on an explicit Pólya–Vinogradov
  constant valid for p > 1200 and a lemma that looks misprinted in the extracted text; closing
  545 < p <= 5.6 * 10^8 needs cycles on up to 2.8 * 10^8 vertices for each exceptional p; not attempted.
- First C insertion search failed on bipartite graphs (a_0 = 0: x ~ y iff log x + log y odd has
  no triangles); replaced by rotation-extension for undirected families.
