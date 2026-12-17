# Result: Small hypergraph Ramsey numbers: new lower bounds

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

**R(6,6;4) >= 633 (computer-found, verified exactly), but not a record.** It comes from a
PGL(2,631)-invariant 2-colouring of the 4-subsets of the projective line PG(1,631) (632
points) with no monochromatic K_6^(4). It beats arXiv:2611.25143 (Nov 2026, R(6,6;4) >= 601,
the PGL(2,599) colouring E_600), but K. Hashimoto had already posted R(6,6;4) >= 685 from a
PSL(2,683)-invariant colouring (Zenodo concept doi:10.5281/zenodo.24462206, Nov 2026; repo
github.com/ramuza0113-sketch/ramsey-r664-621, commit c3fddbe, 29 Nov 2026), together with
colourings on 620, 632, 648 and 660 points. We missed it in the first literature search. On the way our search
found PGL(2,q)-invariant colourings for q = 601, 607, 613 and 619 (R(6,6;4) >= 603, 609,
615, 621); they are not recorded.

### Check of the 685 colouring

`crosscheck_hashimoto685.c` (written from scratch; only the colour rule was taken from the
witness file) checks `R664_684_points_rule.json` (its `table`, SHA-256 0c9e37be...f482).
The colour of a sorted 4-set a < b < c < d of PG(1,683) (683 = inf) is table[x], where
x = k = (c-a)/(c-b) if d = inf, else x = k(d-b)/(d-a), and x is replaced by 1/x when
(b-a)(c-a)(c-b) is a non-square. This defines a colouring of every 4-set.

1. `inv`: for all C(684,4) = 9,040,595,751 4-sets S, colour(gS) = colour(S) for g = x+1 and
   g = -1/x, which generate PSL(2,683): 0 failures (about 4 min on 3 cores).
2. `six`: PSL(2,q) is 2-transitive on PG(1,q), so every 6-set maps to one containing
   {0, inf}. All 6-sets {0, inf} u T, T a 4-subset of F_683 \ {0}, both colours: 0
   monochromatic (12 s on 3 cores).
3. Controls: an all-zero table at q = 19 gives exactly C(18,4) = 3060 monochromatic 6-sets;
   flipping one table entry gives invariance failures and 6,835 monochromatic 6-sets.

So R(6,6;4) >= 685 holds.

```
gcc -O2 -o /tmp/pslcheck crosscheck_hashimoto685.c
# t683.txt: the witness file's "table" string on one line
for r in 0 1 2; do /tmp/pslcheck inv 683 t683.txt $r 3; done
for c in 0 1; do for r in 0 1 2; do /tmp/pslcheck six 683 t683.txt $c $r 3; done; done
```

### Third check of the 633 colouring

`check_2transitive.c` was written without reading verify.py or crosscheck_r664.c. It uses
only 2-transitivity (all 6-sets {inf, 0} u T, cross-ratios computed directly from points),
and finds 0 monochromatic 6-sets in either colour (3.6 s on 3 cores). Flipping one
cross-ratio orbit finds monochromatic 6-sets, and the reduced count matches a brute force
with no symmetry on 960 random small cases. Usage is in the file's header comment.

Reproductions (not new) of current records, checked by the same verify.py:
R(6,6;4) >= 601 (a PGL(2,599) colouring; arXiv:2611.25143 has its own), R(5,5;4) >= 49 (a
PGL(2,47) colouring; arXiv:2611.25143 lists one, and Özdemir, Zenodo 2026, has a
PSL(2,47) one), R(4,5;3) >= 38 (a G(37,10)-invariant colouring of the triples of Z_37 with
78 orbits, the group of arXiv:2611.25143's C_37).

`result.json` holds four records under "colourings": the 37-point R(4,5;3) colouring
(explicit colour-0 triples), and the R(5,5;4) q = 47, R(6,6;4) q = 599 and R(6,6;4)
q = 631 colourings (each as the set Z of colour-0 cross-ratios in F_q). Lower bounds only;
no upper bound is claimed anywhere here.

## How it was checked

The record format and the colour rule are in the docstring of `verify.py`. For the
projective-line records (k = 4):

1. **The colouring is well defined and PGL(2,q)-invariant.** The colour of a 4-set
   {a,b,c,d} is 0 iff its cross-ratio (a-c)(b-d)/((a-d)(b-c)) (factors with inf dropped)
   lies in Z. verify.py checks that Z is closed under lambda -> 1/lambda and
   lambda -> 1-lambda. These generate the six maps lambda, 1/lambda, 1-lambda,
   1/(1-lambda), lambda/(lambda-1), (lambda-1)/lambda, which give exactly the values the
   cross-ratio takes over the 24 orderings of {a,b,c,d}; so the colour does not depend on
   the ordering. The cross-ratio is invariant under every map
   x -> (alpha x + beta)/(gamma x + delta) with alpha delta - beta gamma != 0 (standard), so
   the colouring is PGL(2,q)-invariant.
2. **Reduction.** PGL(2,q) is sharply 3-transitive on PG(1,q) (standard). If an m-set M
   (m >= 3) is monochromatic, take three of its points and the g in PGL(2,q) sending them
   to inf, 0, 1: g(M) is monochromatic and contains {inf, 0, 1}. So it suffices to check
   the m-sets {inf,0,1} u T. verify.py enumerates them exhaustively (T in increasing order;
   a branch is cut only when a 4-subset containing the newest point has the wrong colour,
   so no monochromatic set is missed), for m = s in colour 0 and m = t in colour 1.
3. **Exact arithmetic.** F_q arithmetic on integers (for q = p^e, polynomials mod p and mod
   a reduction polynomial whose irreducibility verify.py checks by trial division);
   inverses as a^(q-2), each checked by a * a^(q-2) = 1.
4. **Brute force where possible.** When C(q+1, max(s,t)) <= 300,000, verify.py checks every
   s- and t-subset of all q+1 points directly, with no reduction. A test compares the
   reduced and brute-force verdicts on small controls; an ad-hoc run compared them on 216
   random PGL-invariant colourings (q = 7, 8, 9, 11, 13, 16, 17, 19, 23; (s,t) = (4,5),
   (5,5), (5,6), (6,6)) and they agreed on all (40 valid, 176 invalid).
5. **Second, independent check of the 6-uniform records:** `crosscheck_r664.c` (C, written
   separately: extended-Euclid inverses, membership through the least member of each
   six-element class, no pruning: every triple x < y < z of F_q \ {0,1} is tried) counts
   monochromatic 6-sets through inf, 0, 1. It reports 0 and 0 for the q = 499, 599, 601,
   607, 613, 619 and 631 colourings, and 240, 300 and 540 such sets when one class of the
   q = 607 colouring is flipped (three different classes).

For the triple record (k = 3) verify.py uses no symmetry: it searches all 4-subsets for a
colour-0 K_4^(3) and all 5-subsets for a colour-1 K_5^(3) with an exact bitmask clique
search; an ad-hoc test against plain brute force (300 random colourings on 7 to 12
points) agreed on all.

Commands (from the repo root):

    uv run python problems/hypergraph_ramsey_lower/verify.py        # result.json, about 10 s
    uv run pytest problems/hypergraph_ramsey_lower                  # controls, reduction vs brute force, searches
    # how the new colouring was found (times on a shared, loaded 4-core machine):
    uv run python problems/hypergraph_ramsey_lower/search.py --s 6 --t 6 --q 631 --cnf q631.cnf   # about 90 s
    gcc -O2 -o probsat problems/hypergraph_ramsey_lower/probsat.c -lm
    ./probsat q631.cnf 2 2000000 -10 q631.model                     # tabu mode, seed 2: model after 931,671 flips, about 10 min
    uv run python problems/hypergraph_ramsey_lower/search.py --s 6 --t 6 --q 631 --from-model q631.model --out r.json
    gcc -O2 -o crosscheck problems/hypergraph_ramsey_lower/crosscheck_r664.c
    python3 -c "import json; r=json.load(open('problems/hypergraph_ramsey_lower/result.json'))['colourings'][3]; print(r['q'], r['s'], r['t'], len(r['colour0_cross_ratios']), *r['colour0_cross_ratios'])" | ./crosscheck

The tabu runs for q = 599, 601, 607, 613, 619 (seed 1) needed 57,196, 16,528, 203,889,
581,847 and 728,576 flips; for q = 631 seed 1 failed in 1,000,000 flips (best 1
unsatisfied clause) and seed 2 succeeded after 931,671. `probsat.c` is a heuristic over the CNF that search.py writes
(one variable per cross-ratio class, one clause per distinct class set met by a 6-set
through inf, 0, 1, and a unit clause fixing the class of -1 to break the colour swap):
CB < 0 is a clause-weighting tabu search, CB > 0 is probSAT.

Controls: `controls/verify/good/` (PGL colourings for (5,5;4) at q = 7, 13, 23, 47,
(5,6;4) at q = 16 and 49 = 7^2, (6,6;4) at q = 101, 128 = 2^7 and 599, and the 37-point
(4,5;3) colouring) and `controls/verify/bad/` (a flipped class, orbit or triple, including
one at q = 599; a set Z not closed under the six maps; a float; a reducible or a different
irreducible polynomial; records relabelled to another field; a wrong point count; a
missing key; a wrong (s,t); a 38th point added to the 37-point colouring).

Tools: Python 3.13, python-sat 1.9.dev27 (CaDiCaL 1.9.5) in the search venv, gcc 13.3.

## Review

None yet.

## Dead ends

All UNSAT answers below are CaDiCaL runs without certificates: computational evidence
about the named invariant families only, never upper bounds on R.

- **R(5,5;4), PGL(2,q), all prime powers q <= 128:** SAT only for q = 7, 13, 17, 23, 47
  (matching arXiv:2611.25143 Appendix C on the primes); UNSAT for q = 8, 9, 11, 16, 19, 25,
  27, 29, 31, 32, 37, 41, 43, 49, 53, 59, 61, 64, 67, 71, 73, 79, 81, 83, 89, 97, 101,
  103, 107, 109, 113, 121, 125, 127, 128. **PSL(2,q), primes q = 3 mod 4 from 7 to 83:**
  SAT only for 7, 23, 47. So no R(5,5;4) improvement in these families.
- **R(5,6;4):** PGL(2,q) UNSAT for q = 243, 256, 289, 343; PSL(2,q) UNSAT for q = 211, 223
  (as the paper reports), 243 and 343.
- **R(6,6;4):** PGL(2,625) with the extra restriction of Frobenius (x -> x^5) invariance:
  UNSAT. probSAT (polynomial break, CB = 2.5, 200,000 flips, one seed) found nothing for
  q = 599 (best 4 unsatisfied clauses), 601 (4), 607 (3), 613 (4), 625 (6), nor for the
  PSL(2,q) classes on 607 (4) and 619 (7); the tabu mode then solved q = 599, 601, 607, 613, 619
  and 631, so those probSAT failures say nothing. A tabu run on PGL(2,625) (no Frobenius
  restriction) was stopped after about two minutes with no answer, and q = 617 was skipped. CaDiCaL on PGL(2,601) gave no answer in about 2 CPU
  minutes (stopped). PGL(2,641): the tabu mode found nothing in 2,000,000 flips for
  each of seeds 1 and 2 (best 1 unsatisfied clause each time).
- **R(4,5;3), 38 points:** UNSAT for Z_37 + 1 fixed point with G(37,6) (order-4
  multipliers) and G(37,36) (x -> -x); Z_38 with G(38,3), G(38,5), G(38,27) (multiplier
  groups of order 18, 9, 6). Z_38 with G(38,7) (order 3): no answer in 60 s. With
  arXiv:2611.25143's G(37,10) + fixed point UNSAT, every multiplier group of Z_37 that
  contains an element of order 3 is ruled out too (a colouring invariant under the larger
  group is invariant under the smaller one). The rest of the planned sweep (Z_38 with
  smaller groups, Z_39 to Z_41) was not run: the core went to the R(6,6;4) runs.
- python-sat's `interrupt` did not stop CaDiCaL 1.9.5 here (a 60 s cap hung), so
  search.py runs the solver in a child process that is killed at the time limit.
