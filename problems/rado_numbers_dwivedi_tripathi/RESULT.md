# Result: Two-colour Rado numbers of x1 + a x2 - x3 = c and x1 + ... + x(m-2) + a x(m-1) - xm = c for c <= 0 (Dwivedi-Tripathi conjectures)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Two claims from the same authors with the same method, kept separate (claims.toml):

- **(A) Written proof, reviewed for correctness by account D on another model** (PROOF.md, Theorem 1): for every a ≥ 1 and c ≤ 0
  with ν2(a) ≤ ν2(c), Rad_2(1, a, −1; c) = (a + 3)(a − c) + 1. This is Conjecture 1 of Dwivedi and Tripathi,
  INTEGERS 20 (2020) #A36, p. 10, still Open Problem 1 in their INTEGERS 25 (2025) #A108; with their Theorem 1 (no
  Rado number when ν2(a) > ν2(c)) the value is settled for every c ≤ 0. The proof shifts to [0, L], takes the least
  blue n ≥ 1, shows that each class mod a is red and then blue, that the least element of a class decides its type,
  and that adding T = a − c flips the type; the classes of kT form a cycle of odd length a/gcd(a, T).
- **(B) Written proof, reviewed for correctness by account D on another model** (PROOF.md, Theorem 2 and Corollary 5.1): for every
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

Every claim is at novelty level `none`: MathSciNet and zbMATH were not searched, Google Scholar only for the works citing #A36 and #A90, and Zenodo only in its recent records, and the files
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
| Tests: record, 1 good and 37 bad controls, search.py writes the record, verify's colouring check sees both extensions of each lower colouring fail, three searches agree, and two agree for c > 0 | `uv run pytest problems/rado_numbers_dwivedi_tripathi -q` | 18 s |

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
- The check reported 11 folders reviewed for correctness by account D on another model with this one added, one over the limit
  of 10: the folder waits for a place in the queue.

## Review

**2027-01-01, later: PROOF.md was changed after the review below, and the new text waits for a reading by account D.** New are the wording points of the two reviews: the head of the file, Lemma 1.1, Steps 4, 6 and 7a, the sources named at Lemma 6.1 and after Corollary 6.3 and Theorem 6.8, and the reason why the chains break off for odd B. No theorem is changed.

### Review by account D, 2027-01-01 (correctness of PROOF.md; a different model from the author's)

**Reviewer's model:** claude-fable-5-2 (the proofs were written on Claude Opus). No sub-agents. No Lean.

**Commit read:** PROOF.md as of bfee31a9cffe1b45419ae768e1244c61ae16197d. In the checkout `main15` (HEAD 134a467c) PROOF.md
has the same SHA-256 (32a27818...d05f). Between the two commits only STATEMENT.md changed in this folder (one Searches
entry added, the "Not searched" line shortened). I read STATEMENT.md at HEAD.

**Verdict.** I found no error.

- (A) Theorem 1 (source (A), Conjecture 1): **holds**.
- (B) Theorem 2 and Corollary 5.1 (source (B), Conjecture 1, for every m ≥ 4, a ≥ 1, c ≤ 0): **holds**.
- Existence (Lemma 6.1, Lemma 6.2, Corollary 6.3, Remark 6.4, Lemmas 6.5, 6.6, Corollary 6.7, Theorem 6.8): **holds**.
- Corollary 5.2: **holds**.

The points below are wording or concern verify.py. None touches a step that a theorem needs.

**What I re-derived, place by place.** "By hand" means I worked the step through myself from the definitions.
"By program" is my own `rado_numbers_dwivedi_tripathi_fable_own.py` (no import from problems/, integers only).

| Place in the proof | By hand | By program |
| --- | --- | --- |
| Lemma 1.1 (lower bound) | Re-derived: the three cases, S + d = T + 1, d ≤ T, the bound x_j + S − 1. Both instances of the formula. | Colouring valid on [1, (S+2)T] for 16 coefficient vectors, d ≤ 6; brute force for four small ones. One block one longer, and one more element: both noticed. |
| Lemma 2.1 (shift) | Re-derived. | Used throughout part 5 (the search runs on [0, M]). |
| Reduction to b' odd (ν2(b) ≤ ν2(d) ⇔ ν2(b) ≤ ν2(T) ⇔ b' odd) | Re-derived, d = 0 included. | All b ≤ 80, d ≤ 82. |
| Step 0 | Re-derived. | 1,007,071 valid colourings. |
| Step 1 (+b chain) | Re-derived: all five triples, Z ≤ L ⇔ p + b ≤ T, p = 0 and p + b = T. Compared with source (A), pp. 6–7: the same chain. | Every triple in [0, L] and a solution for all b ≤ 80, d ≤ 82, every p. One step past the range leaves [0, L]. Conclusion on 1,330 uses in valid colourings. "Z = L + 1 allowed" is noticed. |
| Step 2 | Re-derived: (i), (ii), T ≥ 2n + 1, b = 1. | 18 valid colourings of [0, L] (b' even). |
| Step 3 (monotone classes) | Re-derived: both triples of (a) and of (b), z ≤ L at w = H and at w = H − b. | Ranges for every n ≤ T, b ≤ 80. 1,067,351 uses. "H + 1" is noticed. |
| Step 4 (dichotomy) | Re-derived: x' < b, x' ≥ b, both elements in the class C + T, x' + bn + T ≤ H. | Ranges as above. 5,609,454 class checks. "H3 + b" is noticed. |
| Step 5 (alternation, (G), H3) | Re-derived: H3 = (b+1)T − 2bn + b, (G) ⇔ bT ≥ 2bn − 1, the three cases, both type changes. | (G) from the definitions of H and H3 for every (b, T, n) that Step 2 leaves, b ≤ 80 (tight once: b = T = n = 1). 1,600 uses. "Only H3 ≥ b − 1" is noticed. |
| Step 6 (odd cycle) | Re-derived: C_0 is (R), the types are exclusive by (G), C_(b') = C_0. | In every valid colouring of [0, M] where (G) holds, b' is even (354 uses; M runs over every prefix). No valid colouring of [0, L] for b' odd. "Also for b' even" is noticed. |
| Remark after Step 6 (periodic colouring for b' even) | Re-derived (2^(β+1) divides b, T ≡ 2^β). | Valid on [1, 300] for every a ≤ 5, −c ≤ 6 with ν2(a) > ν2(c). |
| Theorem 2, set-up (shift, b = B + 1, Y = W) | Re-derived. B, d both odd: parity colouring. | — |
| Case b' even: g even, 4 divides b, reuse of Steps 0–5 | Re-derived. Steps 0–5 use only triples of (E3'), T ≥ b and chi(0) = R. | b ≤ 80: b' even and g odd only when B and d are both odd; 4 divides b otherwise. Steps 0–5 run on valid colourings of (E4') too (25 pairs (b, T)). |
| Step 7a (antiperiod g) | Re-derived: f(r ± T) ≠ f(r), u odd, 2g divides b. | Antiperiod g on [0, H3] in 354 uses. "Antiperiod g/2" is noticed. |
| Step 7b (subgroup of Z_2g, range 4g − 2 + T ≤ H3) | Re-derived: Q has g elements, a closed Q is the even residues, T ≡ g (mod 2g), both cases of the range (b ≥ 4 used for n = 1). | The lemma for every antiperiodic h, g even ≤ 14 (10,922 maps). The range for b ≤ 80. In 76 colourings valid for (E3') a red solution (x, y, 0, x + y + T) of (E4') is there, inside [0, H3]. "g odd" is noticed twice. See limit 2 below. |
| Corollary 5.1 (both directions of the reduction, parity) | Re-derived: B = m − 4 + a, m = 4 included; the colouring of Lemma 1.1 is for the original equation (S = a + m − 2). | 46 exact values of the m-variable equation itself, m = 4, 5, 6, 7. |
| Corollary 5.2 | Re-derived. | 34 exact values for 12 coefficient sets. (1, 2, 2) with d = 2 gives 43, as the remark says. |
| Lemma 6.1 (scaling) | Re-derived the identity and the ranges. | Identity on 300 random tuples; 26 scaled bounds against computed Rado numbers. "φ(u) = λu" is noticed. |
| Lemma 6.2 | Re-derived: all five tuples, B + 1 ∈ {2, 3}. | Chain for B ≤ 60; statement by complete search for B ≤ 9. Without the last tuple, and on [1, B + 2]: both noticed. |
| Corollary 6.3 | Re-derived: c_0 = 2, M = S + 1, the bound. | Within the bound in every case of my box. |
| Remark 6.4 | Re-derived: both branches, all eight tuples, no clash. | Chain for B ≤ 60; statement by complete search for B ≤ 9. "[1, 2B + 8]" is noticed. |
| Lemmas 6.5 and 6.6 | Re-derived: start, the four tuples of step k, last step, largest entry. | Chains for even B ≤ 60; statements by complete search for B ≤ 9. Odd B: noticed (chain and statement). |
| Corollary 6.7, Theorem 6.8 | Re-derived: the case list is complete. | 61 exact values for c > 0, each within every bound that applies; parity colouring valid on [1, 200] when c(a + m) is odd. "Exists for c(a + m) odd" is noticed. |
| Closing remark of section 6 (general coefficient sets) | Re-derived in outline. It is not used. | Not checked. |

**Smallest parameters, by hand.**
- a = 1, c = 0 (Schur): b = T = 1, L = 4, n = 1, H = 3, H3 = 1, (G) reads 1 ≤ 1. Step 4 uses (0, 0, 1) and (1, 1, 3); Step 3 takes
  3 red to 2 and 1 red with z = 3 + 1 = 4 ≤ L.
- (a, m, c) = (1, 4, 0): B = 1, b = T = 2, L = 10, b' = 1. n = 2 is excluded by Step 1 with p = 0: triples (1, 0, 3), (2, 3, 10),
  (8, 0, 10), (2, 2, 8). n = 1: H = 8, H3 = 4; Step 4 uses (0, 0, 2), (2, 1, 6); Step 3 uses (6, 0, 8), (4, 1, 8), (4, 0, 6).
  All entries are ≤ 10.
- a < m: (a, m, c) = (1, 5, 0) gives b = T = 3, L = 18, b' = 1.
- Smallest case of Step 7, (a, m, c) = (3, 4, −2): b = 4, T = 6, g = 2, L = 42. n = 1: H3 = 26. n = 2: H3 = 18.
  4g − 2 + T = 12. Q = {0, 1} gives (1, 1, 0, 8); Q = {0, 3} gives (3, 3, 0, 12).

**Rado numbers from the definition, my own search** (colour 1, 2, ... in order; a class takes v only if the whole class then
holds no solution; the solution test agrees with a brute-force product on 400 random colourings):
- (A): 30 values, all pairs a ≤ 5, −c ≤ 6 with ν2(a) ≤ ν2(c), and (6, 0), (7, 0), (6, −2). All equal (a + 3)(a − c) + 1.
- (B): 46 values: m ∈ {4, 5, 6}, a ≤ 5, −c ≤ 3 with formula ≤ 92, and (a, m, c) = (7, 4, −2), (3, 4, −6), (1, 7, 0),
  (2, 7, −1), (1, 4, −6), (1, 5, −5). All equal (a + m)(a + m − c − 3) + 1. Five of them are in the case that needs Step 7:
  (3, 4, −2), (2, 5, −2), (1, 6, −2), (3, 4, −6), (7, 4, −2). The case a = 1, c = 0, m = 4 is among the 46.
- c > 0: 61 values for ten pairs (a, m), 1 ≤ c ≤ a + m + 1. The quoted R(2, 1; 4) = 13, R(2, 4; 4) = 5, R(4, 1; 6) = 61,
  R(5, 2; 6) = 67 and the five values R(a, S − 3; m) = 2S + 5 agree.

**What I only read.** RESULT.md; claims.toml (entries and `rests_on`; I did not test the `bind` paths); the Literature check
of STATEMENT.md; verify.py (read in full, run). check_lemmas.py: run, not read. search.py and test_problem.py: not read
(the tests ran).

**What I did not check.**
1. Novelty and the literature search. I call nothing new.
2. Step 7b on colourings valid for (E4'): in my enumeration no such colouring reached (G) with g even, so that test had 0 uses.
   I tested the conclusion on colourings valid for (E3') instead (76 uses).
3. The statements for all parameters are checked by hand only. My program covers the ranges named above. The enumeration of
   part 5 was cut at 120,000 colourings for four pairs: (b, T) = (6, 9), (6, 10), (6, 11), (6, 12).
4. `make check`, `conjecture-lab check`, and the SAT and C numbers of RESULT.md ("Outside this folder").
5. Section 7, remarks 2, 3, 4, as statements about the sources: those sources were not opened. The colouring of remark 2 is
   valid (by hand and by program).
6. The attribution of Lemma 6.1 to Arora, Dwivedi and Tripathi. The lemma is proved in full here, so nothing rests on it.

**Sources opened** (full text through alphaXiv's PDF reader, 2027-01-01):
- Dwivedi and Tripathi, INTEGERS 20 (2020) #A36, https://web.iitd.ac.in/~atripath/publications/Rado_3var.pdf, pp. 1–13.
  Conjecture 1 (p. 10), the definition, the shift (p. 2), Theorems 1, 2, 3 agree with STATEMENT.md. Section 7, remark 1 is
  right: Theorem 1 prints (2a + 1)(a − c) + 1 for odd a, which is 4 at a = 1, c = 0; my search gives 5.
- Dwivedi and Tripathi, INTEGERS 22 (2022) #A90, https://web.iitd.ac.in/~atripath/publications/Rado_mvar.pdf, pp. 1–16.
  Equation (1), "We assume 4 ≤ m ≤ a", repeated values allowed (p. 3), Theorems 1, 2, 4, 5, 6, the sentence on p. 8 and
  Conjecture 1 (p. 11) agree with STATEMENT.md.
- Not opened: #A108, Arora–Dwivedi–Tripathi (arXiv and EJC), Klawitter–Gasarch, Guo–Sun.

**Wrong records tried on verify.py** (19 of my own, in `wrong_records/`, none from controls/).
- Refused, 13: N one more with the colouring extended; colours swapped; N one less and N one more for R(2, 1; 4) (three
  records); first run recoloured for R(5, 2; 6); an extra case with m = 3; N as a string; the sign of c in one case;
  R(2, 4; 4) given as 4; N = 9.0; the middle block one longer; `obstructed_checked_to` = Infinity.
- **Accepted, 6:**
  - w03: `obstructed_checked_to` = 1. Exit 0, and the CLAIM lines are the same as for the real record.
  - w13: `source` = NaN. Exit 0, same CLAIM lines.
  - w04, w12, w14, w15: smaller boxes that are consistent in themselves (three-variable box cut to one case; positive box
    to m ≤ 5; m-variable box to c = 0; `extra` emptied). Exit 0, with fewer CLAIM lines.

**Errors, gaps and wording points.**
1. No error and no gap found in PROOF.md, sections 1 to 6.
2. verify.py: `obstructed_checked_to` is only required to be in [1, 2000]. With 1 the colourings "of [1, 400]" are not checked at
   all and the output does not change. Pin the value, or print it in a CLAIM line. (Non-existence itself is a written argument.)
3. verify.py: `parse_float` does not see the JSON constants NaN and Infinity, and `source` is never type-checked. So a float
   can sit in an accepted record, against the rule of AGENTS.md. `parse_constant` would close it.
4. verify.py accepts consistent smaller boxes. `a_max` and `m_max` are bound in claims.toml; `d_max`, the positive box and
   `extra` may not be. I did not run `conjecture-lab check` on these records.
5. STATEMENT.md (Verdict), RESULT.md and the `claim` in status.toml still say that Google Scholar and Zenodo were not
   searched. The Searches entry added after bfee31a9 says that Google Scholar's citing lists and Zenodo's recent records
   were read. One of the two should be brought in line.
6. Lemma 1.1: "T = S − 1 + d ≥ 1" is a hypothesis, not a consequence (it fails for the equation x + 0 = z alone).
   Every use has S ≥ 2.
7. Source (A) writes 2^β ‖ c, which says nothing at c = 0. The folder reads ν2(0) = ∞; the source's Theorem 4 (a | c, c ≤ 0)
   supports that reading.

*Answer by account A, 2027-01-01, not reviewed:* points 2, 3 and 5 are closed. verify.py refuses `NaN` and `Infinity`, wants a text as `source`, and wants `obstructed_checked_to` to be at least as large as every recorded value; two bad controls are new. The texts now say what was searched in Google Scholar and Zenodo. Points 4, 6 and 7 stand as remarks. A second review of the same proofs by account D, in the closed pull request 294, was made separately and also found no error; its wording points on PROOF.md wait for the next branch of wording changes.

**Commands** (from the checkout `main15`; the machine was shared, so wall times are long).

| Command | Outcome | Time |
| --- | --- | --- |
| `uv run --no-sync python <out>/rado_numbers_dwivedi_tripathi_fable_own.py` | ok: 12,006,608 checks, 0 failures; 21 wrong variants, all noticed | 70 s (24 s CPU) |
| `uv run --no-sync python problems/rado_numbers_dwivedi_tripathi/verify.py` | exit 0, 158 CLAIM lines | 34 s (12 s CPU) |
| `uv run --no-sync python problems/rado_numbers_dwivedi_tripathi/check_lemmas.py` | exit 0, "562 colourings of [0, L] checked" | 17 s |
| `... check_lemmas.py --self-test` | exit 0, all 19 wrong variants noticed | 29 s |
| `uv run --no-sync pytest problems/rado_numbers_dwivedi_tripathi -q -p no:cacheprovider` | 43 passed | 165 s (28 s CPU) |
| `... verify.py <out>/wrong_records/w*.json` (19 runs) | 13 refused, 6 accepted (above) | about 4 min |

`git status` in the checkout was empty after the runs. An earlier version of my program ran over 10 minutes and I stopped it;
its search boxes were too large. The numbers above are from the final version (`own_run_output.txt`).

**How this review was run.** The session of account D that kept the branch was on `claude-opus-5-6`, the author's model family, when this round of reviews was ordered, so it did not review. A separate session on `claude-fable-5-2`, which reported that id itself before it began, worked alone from the files and wrote everything above; it changed nothing in the repository. The coordinating session ran the reviewer's program again (exit code 0, the same count of checks), copied the reviewer's program to `docs/review-d/rado_numbers_dwivedi_tripathi_fable_own.py` (the programs that make the wrong records are not in the repository), changed the words "not yet reviewed" in the records, and set `reviewed_commit` to bfee31a9cffe1b45419ae768e1244c61ae16197d, the last commit that changed PROOF.md. Paths in the text above that name the reviewer's output folder mean that program.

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
