# Session: projective-line-4-uniform (2026-12-14)

Problem: [Small hypergraph Ramsey numbers: new lower bounds](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** Is there a PGL(2,q)-invariant red/blue colouring of the 4-subsets of the
  projective line PG(1,q) (q+1 points; colour a function of the cross-ratio class) with no
  red K_s^(4) and no blue K_t^(4), for (s,t) = (6,6) with q+1 > 600 (q = 601, 607, 613, 617,
  619, 625 = 5^4, ...), for (5,5) with q+1 > 48 (q = 49 = 7^2, 53, 59, ...), or for (5,6)
  with q+1 > 200 at prime powers q = 243, 256, 289 (the primes up to 331 are reported UNSAT
  by arXiv:2611.25143)? Any such colouring raises the published lower bound by >= 1.
- **Hypotheses:** q a prime power; colour c(A) = tau(class of the cross-ratio of A), where
  the class of lambda is its orbit {l, 1/l, 1-l, 1/(1-l), l/(l-1), (l-1)/l} in F_q \ {0,1}.
  Then c is PGL(2,q)-invariant, and PGL(2,q) is 3-transitive on PG(1,q), so every m-subset
  (m >= 3) is the image of one containing {inf, 0, 1}: it suffices to check m-subsets
  {inf,0,1} u T. For q a prime power p^e also the Frobenius x -> x^p maps classes to
  classes (used only as an optional search restriction, a heuristic).
- **Why it matters:** the record bounds R(6,6;4) >= 601 and R(5,6;4) >= 201
  (arXiv:2611.25143) and R(5,5;4) >= 49 (Ozdemir, Zenodo 2026) all come from this family on
  prime q; prime powers and primes just above the record were not reported tried, except
  q = 701 for (6,6;4) (no answer in time).
- **First experiment:** sanity: reproduce PGL colourings for (5,5;4) at q = 47 and (6,6;4)
  at q = 499 (both reported SAT); then q = 49 and 53 for (5,5;4), then 601..631 and 625
  for (6,6;4), CaDiCaL via python-sat with a per-instance time cap, local search second.
- **Falsified if:** every new instance is UNSAT (computational evidence only, family-only,
  no upper bound) or times out; or the reproductions fail (encoding bug).
- **Stop when:** a colouring is found and verified exactly, or about 90 minutes of compute
  without one.
- **Changed since earlier attempts:** first attempt in this repo; extends the published
  prime-q searches to prime powers and to primes just above the record.

## Outcome

- Encoding checks: CaDiCaL reproduces the published PGL (5,5;4) list (SAT exactly at
  q = 7, 13, 17, 23, 47 among primes < 50), PSL(2,199) for (5,6;4) with 43 classes (SAT),
  PSL(2,211), PSL(2,223) UNSAT, and PGL(2,499) for (6,6;4) (SAT, 71 s).
- (5,5;4) and (5,6;4): no colouring in the new families (prime powers and PSL; lists in
  RESULT.md, Dead ends). (6,6;4) PGL(2,625) with Frobenius invariance: UNSAT.
- (6,6;4) above the record: CaDiCaL did not answer PGL(2,601) in about 2 CPU minutes;
  probSAT (200,000 flips) failed even on the known q = 599. A clause-weighting tabu search
  (`probsat.c`, CB = -10) then found PGL(2,q) colourings for q = 599, 601, 607, 613, 619
  (57,196 to 728,576 flips) and 631 (seed 2, 931,671 flips; seed 1 failed in 10^6). All
  verified by verify.py and by `crosscheck_r664.c`. **New: R(6,6;4) >= 633** (q = 631,
  632 points), above the published 601.
- PGL(2,641): tabu seeds 1 and 2, 2,000,000 flips each: no model (best 1 unsatisfied
  clause both times). Stopped there (time limit).
- Commands: `search.py --s 6 --t 6 --q 631 --cnf F`, `probsat F 2 2000000 -10 M`,
  `search.py --s 6 --t 6 --q 631 --from-model M --out R`, `verify.py R`.

## Next question

Does the tabu search, with tuned tenure and more seeds, find PGL(2,q) (6,6;4)-colourings
for q = 641 and beyond (643, 647, 653, 661, ...), and is PGL(2,625) (no Frobenius restriction)
or the PSL(2,q) class family on q = 3 mod 4 easier there?
