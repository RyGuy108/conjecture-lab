# Result: Two-colour Rado numbers of x1 + a x2 - x3 = c and x1 + ... + x(m-2) + a x(m-1) - xm = c for c <= 0 (Dwivedi-Tripathi conjectures)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Two claims from the same authors with the same method, kept separate (claims.toml):

- **(A) Written proof, waiting for a review by a different model** (PROOF.md, Theorem 1): for every a ≥ 1 and c ≤ 0
  with ν2(a) ≤ ν2(c), Rad_2(1, a, −1; c) = (a + 3)(a − c) + 1. This is Conjecture 1 of Dwivedi and Tripathi,
  INTEGERS 20 (2020) #A36, p. 10, still Open Problem 1 in their INTEGERS 25 (2025) #A108; with their Theorem 1 (no
  Rado number when ν2(a) > ν2(c)) the value is settled for every c ≤ 0. The proof shifts to [0, L], takes the least
  blue n ≥ 1, shows that each class mod a is red and then blue, that the least element of a class decides its type,
  and that adding T = a − c flips the type; the classes of kT form a cycle of odd length a/gcd(a, T).
- **(B) Written proof, waiting for a review by a different model** (PROOF.md, Theorem 2 and Corollary 5.1): for every
  m ≥ 4, a ≥ 1 and c ≤ 0, R(a, c; m) exists iff c(a + m) is even, and then R(a, c; m) = (a + m)(a + m − c − 3) + 1.
  This is Conjecture 1 of Dwivedi and Tripathi, INTEGERS 22 (2022) #A90, p. 11, stated there for 4 ≤ m ≤ a; the
  condition m ≤ a is not needed. The proof goes through x + y + Bw + d = z (B = a + m − 4), whose Rado number is
  (B + 4)(B + 1 + d) + 1 unless B and d are both odd: where the cycle of (A) has even length, the colouring is
  antiperiodic with antiperiod g = gcd(b, T) on [0, H3], and a solution x + y + T = z with w = 0 breaks it.
- **(B') The existence question of #A90, p. 8** ("R(a, c; m) exists if and only if c(a + m) is even"): settled for
  every m ≥ 4, a ≥ 1 and every integer c (PROOF.md, Theorem 6.8), with no cited result. For a + m odd and c even:
  c ≤ 0 by (B), c > a + m − 3 by Corollary 6.3 (bound (c − a − m + 3)(a + m − 2)/2 + 1), and
  0 < c ≤ a + m − 5 by Remark 6.4 (a base case found by a second reader on the same model, checked here and by a
  further reader on the same model). For a + m even and every c: Corollary 6.7, from two bases for B = a + m − 4 even
  (Lemmas 6.5 and 6.6, found by the further reader, checked here line by line and by program, not read by anyone
  else yet), with R(a, a + m − 3 + λ; m) ≤ 2Bλ + 1 and R(a, a + m − 3 − λ; m) ≤ (2B + 4)λ + 1. #A90's own
  existence result for a + m even (Theorem 2, summarised in Theorem 4(ii)) assumes 4 ≤ m ≤ a, so an earlier version
  of this folder, which cited it for every m, left a < m open; the further reader found that gap.
- **Corollaries** (PROOF.md, Corollary 5.2): (S + 2)(S − 1 + d) + 1 for Σ a_i x_i + d = x_0 when some a_i = 1 and
  ν2(S − 1) ≤ ν2(d), and when two a_i equal 1 (k ≥ 3) and S or d is even: the row "c < S − 1, no restriction" of
  Arora, Dwivedi and Tripathi's Table 1 for these sets, where only a lower bound was given.
- **By program, in CI** (verify.py, no solver): (A) for all 40 pairs with 1 ≤ a ≤ 6, −8 ≤ c ≤ 0, ν2(a) ≤ ν2(c);
  (B) for all 59 cases with 4 ≤ m ≤ 6, 1 ≤ a ≤ 5, −4 ≤ c ≤ 0, c(a + m) even, and for (a, m, c) = (7, 4, −2),
  (3, 4, −6), (7, 4, −6), (6, 5, −2), (4, 7, −2). Each value both ways: the colouring of [1, N − 1] and a complete
  search of [1, N]. For example Rad_2(1, 2, −1; −2) = 21, Rad_2(1, 6, −1; −6) = 109, R(3, −2; 4) = 43,
  R(7, −2; 4) = 111, R(7, −6; 4) = 155, R(6, −2; 5) = 111, R(4, −2; 7) = 111. For c > 0 and a < m, the exact value
  in all 51 cases with 4 ≤ m ≤ 6, 1 ≤ a ≤ m − 1, 1 ≤ c ≤ 6, c(a + m) even, each within the bounds of PROOF.md,
  section 6 (for example R(2, 1; 4) = 13, R(2, 4; 4) = 5, R(4, 1; 6) = 61, R(5, 2; 6) = 67). Where the number does
  not exist in the boxes, verify.py checks the periodic colouring of [1, 400].
- **Side findings** (remarks, PROOF.md section 7): the odd-a upper bound of #A36 Theorem 1 is false at a = 1 (not used
  anywhere); Arora, Dwivedi and Tripathi's existence sentence (arXiv:2410.16051v1, p. 6) fails for x + 4y + 2 = z;
  the printed proof of their EJC Theorem 13(iii) starts from a base case that needs S even; #A108 misquotes #A90's
  Theorem 6.

Every claim is at novelty level `none`: Google Scholar, MathSciNet, zbMATH and Zenodo were not searched, and the files
of facebookresearch/atlas-lean's pull requests on these papers (#30242: #A90 Theorem 6; #10771, #11083: #A108) were not
opened (STATEMENT.md). Klawitter and Gasarch's survey (22 September 2026, p. 14) still calls the case of (A) elusive.

**Credit.** The conjectures, the lower-bound colourings (#A36 Theorem 2, #A90 Theorem 5), the nonexistence results
(#A36 Theorem 1, #A90 Theorem 1), the chain of Step 1 (#A36, proof of Theorem 3) and the statement of the scaling
lemma (Arora, Dwivedi and Tripathi, arXiv:2410.16051v1 Theorem 10) are Dwivedi and Tripathi's (and Arora's). In this
repository on 2027-01-01: the proof of (A) (Steps 0 to 6), its corollaries and the side findings 7.1 and 7.2 were
worked out first; a second reader on the same model checked that proof line by line, found the citation slips fixed
here (#A90 Theorem 6, not 5, with c < −(a − 2)(a + m − 3) and 4 ≤ m ≤ a; EJC Theorem 13(ii), not arXiv Theorem
11(ii)), side findings 7.3 and 7.4, and that (A) already settles most of #A90's conjecture; the remaining case of (B)
(Step 7 and Theorem 2) and Corollary 6.3 were worked out next; a second reader on the same model checked them line
by line and added Remark 6.4; a further reader on the same model checked Remark 6.4 and Lemma 6.1 again, found that
the citation of #A90 Theorem 4(ii) did not reach a < m, and supplied Lemmas 6.5 and 6.6, which close it. All worked
on the same model as this folder's author, so none of this is a review.

## How it was checked

Python 3.13.18 with python-sat (search.py only) on a cloud machine, 2027-01-01, in a scratch copy of the repository
(commit eecacc5 of main with this folder added).

| What | Command | Time |
| --- | --- | --- |
| Both formulas on the boxes, and the values for c > 0, a < m: the recorded colouring of [1, N − 1], a complete search of [1, N]; periodic colourings of [1, 400] where no number exists | `uv run python problems/rado_numbers_dwivedi_tripathi/verify.py` | 8 s |
| The shift, the lower bound (22 vectors), Steps 0–5 and 7 on 562 colourings, Step 6 by search, the group and antiperiod lemmas, the ranges, the bases and scaling of section 6, both even-B chains for every B ≤ 400, the remarks | `uv run python problems/rado_numbers_dwivedi_tripathi/check_lemmas.py` | 3 s |
| Nineteen wrong variants, all noticed | `... check_lemmas.py --self-test` | 5 s |
| The record from scratch, each value confirmed by CaDiCaL (evidence only) | `uv run python problems/rado_numbers_dwivedi_tripathi/search.py` | 1 s |
| Tests: record, 1 good and 35 bad controls, search.py writes the record, verify's colouring check sees both extensions of each lower colouring fail, three searches agree, and two agree for c > 0 | `uv run pytest problems/rado_numbers_dwivedi_tripathi -q` | 18 s |

verify.py, search.py and check_lemmas.py share no code: verify.py colours 1, 2, ..., N in order and refuses a colour
exactly when it completes a solution with largest entry v (sumsets per colour class as bit masks), and for c > 0,
where x_m need not be the largest entry, refuses a colour when the class would hold any solution; check_lemmas.py
propagates over the triples of the shifted equation X + bY + T = Z on [0, L], and over explicit solution tuples for
section 6; search.py encodes sums with auxiliary variables for CaDiCaL. The SAT answers are evidence only.

Outside this folder (the round's working files, not repeated here): SAT searches gave the formula of (A) in all 288
pairs with 1 ≤ a ≤ 20, 0 ≤ −c ≤ 20, ν2(a) ≤ ν2(c) (every other pair colourable at R), and the second reader's own SAT
and C backtracking searches agreed in 530 cases up to a ≤ 24; for (B) 205 cases of x + y + Bw + d = z (B ≤ 31, d ≤ 20), 80
cases of the m-variable equation with 4 ≤ m ≤ a ≤ 15 in the case that needs Step 7, 413 cases with a < m, and, by the
second reader's C search on the m-variable equation itself, 153 cases with 4 ≤ m ≤ a ≤ 9, −8 ≤ c ≤ 0 and 164 more in
the case that needs Step 7 (R up to 783). No mismatch.

## Scratch-copy run

In /home/claude/scratch6-D, a detached copy of main at eecacc5, with this folder in problems/ and its entry in
status.toml, on 2027-01-01:

- `uv run pytest problems/rado_numbers_dwivedi_tripathi -q`: 43 passed in 21 s.
- `uv run python problems/rado_numbers_dwivedi_tripathi/check_lemmas.py --self-test`: all 19 wrong variants noticed.
- `uv run conjecture-lab status --write` (README tables, docs/results.md, COLLAB.md board) and
  `uv run conjecture-lab time-checks rado_numbers_dwivedi_tripathi` (verify.py: 7.9 s).
- `uv run conjecture-lab check --part 149/149` (all structural, claim-file and control checks for every problem, with
  the claim probes; the verify scripts of this problem only): exit 0, "checked 149 problem(s), 0 settled: ok". The full
  `check` without `--part` was not run.
- The check reported 11 folders waiting for a review by a different model with this one added, one over the limit
  of 10: the folder waits for a place in the queue.

## Review

None yet by a different model.

## Dead ends

- Setting x_2 = ... = x_(m−1) (the three-variable reduction) reaches only a ≡ m (mod 2), or a + m odd with
  ν2(a + m − 3) ≤ ν2(c): in the other cases the periodic colourings of #A36 Theorem 1 avoid the reduced equation; the
  second coefficient-1 variable is what rules them out (Step 7b).
- For a x + b y + d = z with 2 ≤ a ≤ b and d ≥ 0, a formula (a + b − 1 + d)(a(a + b + 1) + 1) + 1 and a 2-adic
  criterion for infinity (some j ≥ 1 with {a, b} ≡ {0, 1} mod 2^j and d ≡ 2^(j−1) mod 2^j) fit SAT data for
  a ≤ b ≤ 10, d ≤ 12; not proved, no printed question found for it, not part of this folder.
- #A90's p. 8 question for 0 < c < a + m − 3 was left after Corollary 6.3; Remark 6.4 closes it for a + m odd, and
  Lemmas 6.5 and 6.6 the case a + m even with a < m, pending a reading by someone other than their finders.
- An early version of search.py let w and the k-fold sums run past n when c > 0, which gave wrong values (for
  example 4 in place of R(1, 4; 5) = 5); verify.py's own search caught it, and a test now compares two searches.
