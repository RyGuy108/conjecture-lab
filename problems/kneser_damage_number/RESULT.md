# Result: Damage number of Kneser graphs KG(n, k)

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, reviewed for correctness by account D on another model (Review below), not formalised** (PROOF.md, Theorem A): dmg(KG(n, k)) = 2 C(n-2, k-1) for all k >= 2 and n >= 2k+2. The signs of some polynomials in the proof are checked by computer algebra (`certificate.py`).
- **Written proof, same standing** (Theorem B): C(2k+1, k)/2 <= dmg(KG(2k+1, k)) <= 2 C(2k-1, k-1) for all k >= 2.
- **By program, in CI:** 5, 8, 10, ..., 24 for k = 2, n = 5..14, and 20, 30, 42, 56 for k = 3, n = 7..10. KG(5, 2) is solved from the rules of the game; for the others the upper bound is the strategy of Lemma 1 played against every move, and the lower bound is a complete search over the closed families of Lemma 2.
- **Open here:** n = 2k+1 for k >= 4. For k = 2 the value is 5, one less than the upper bound; for k = 3 it is the upper bound 20; for k = 4 see "Off-CI".

If Theorem A holds, it answers the question of arXiv:2608.15226 for all n except n = 2k+1. It was not found in the places listed in STATEMENT.md. Those do not include Google Scholar, MathSciNet, zbMATH, Zenodo and the trackers, so every claim is at level `none`.

## How it was checked

Python 3.13, sympy, numpy as locked in `uv.lock`; all times on one cloud machine with 4 cores.

- `uv run python problems/kneser_damage_number/verify.py` (3 s): the values above. It rules out smaller closed families by a complete search, plays the cop's strategy against every move, and solves the Petersen graph through all damaged sets.
- `uv run python problems/kneser_damage_number/certificate.py` (8 s): 20 statements, all pass. They cover all k and n through free variables a, b, e >= 0.
- `uv run python problems/kneser_damage_number/check_lemmas.py` (6 s): 31 groups of tests from the definitions, all pass; the list is in PROOF.md, section 9.
- `uv run pytest problems/kneser_damage_number` (about 20 s): also 3 good and 18 bad controls, a comparison of the search with a run through all vertex sets of the Petersen graph, and a test that a weaker bound for β_i is noticed.
- One other agent of the same model read PROOF.md line by line, rederived the displayed formulas and tested them with its own scripts (all blocks for k <= 20, d <= 41 in exact arithmetic). It found no error in the results; its remarks, one missing sentence in Lemma 2 and some wording, are worked in.

## Off-CI

`offci/closed_family.cpp` (g++ -O3) searches for a closed family with at most B members in the case n < 3k.

| n, k | B | answer | nodes | time |
| --- | --- | --- | --- | --- |
| 7, 3 | 19 | none | 12324 | under 1 s |
| 8, 3 | 29 | none | 1662 | under 1 s |
| 9, 4 | 70 | exists | 16358 | under 1 s |
| 9, 4 | 69 | not finished | | stopped after about 25 CPU minutes |

An older version of this program, run by another session on 2026-12-26, reported that no family with 69 members exists for (9, 4), which would give dmg(KG(9, 4)) = 70. That run was not repeated here, so the value is not claimed.

## Review

### Review by account D, 2026-12-26 (PROOF.md, every section)

Model: `claude-fable-5-2`. One helper on the same model reworked section 5 by hand and read certificate.py line by line; I checked its findings myself
as listed below, and every run named here is mine unless it says otherwise. Author: account A on Claude Opus, so this is a review by a different model
for correctness. It is not a novelty review: the literature search was not repeated, and nothing here is called new.

Commit read: 54bcf6902332de4eb6569df23660026414bd9ff2; the folder was last changed in 97a0d0f4c3105830f7f4168d9a664bf36684e340 (git tree
9ab2168dc67e4f5195265be89841ed4d1ff2d3af; PROOF.md SHA-256 e66b9516..., certificate.py 389f7a83...). `reviewed_commit`: f216191804c6335fa681d4fd0c821d43c177a75e, which adds this
section, the sentences about review in the Outcome above, in STATEMENT.md, claims.toml and status.toml, and the reviewer's programs. No receipt: the status
stays `partial`.

**Verdict: the proof holds. No error and no gap found.** Remarks for the author are below; none of them changes a formula or a conclusion, and none was
applied to PROOF.md.

| Statement | Verdict |
|---|---|
| Lemma 1 (the cop's answer, nested differences, at most 2 C(n-2,k-1) damaged) | holds |
| Lemma 2 (closed family, near and far members) | holds |
| Lemma 3, Lemma 4, the numbers (4.2) to (4.5) | hold |
| Section 5: the components, (5.1) to (5.13) | holds |
| Section 6: (6.1) to (6.4), the table (a) to (e), A_(k+1); Theorem 5 | holds; the signs (a) to (e) by computer algebra, run on two systems |
| Section 7: far members, (7.1), (7.2), k >= 4, k = 3, k = 2 | holds |
| Theorem A: dmg(KG(n,k)) = 2 C(n-2,k-1) for k >= 2, n >= 2k+2 | holds |
| Theorem B: C(2k+1,k)/2 <= dmg(KG(2k+1,k)) <= 2 C(2k-1,k-1) | holds |
| result.json: k = 2, n = 5..14 and k = 3, n = 7..10 | hold; n = 5, 6, 7 with k = 2 also from the rules of the game alone |

**The points the author asked to attack.**

- *Lemma 2, the cop position C and the two types.* Reworked by hand. An optimal strategy of the cop exists because the number of damaged vertices is an
  integer between 0 and the number of vertices; against it some play damages the largest set W, after finitely many moves. From then on every vertex the
  robber can step to without being caught at once is in W already, which gives, for each R reached, a cop position C other than R with every F in the family
  that is disjoint from R, is not C and meets C. C meets R: y in C \ R gives a star, since a set that misses R is not C. C is disjoint from R and n < 3k:
  y outside R and C exists as n > 2k, and two k-sets in the complement of R (fewer than 2k points) meet. Otherwise R is far, and n >= 3k. The strategy may
  depend on the history, so one R may come with several C; one is enough. By program (part C below): the smallest such family, with every C, has 5 members
  in the Petersen graph and exactly 2 C(n-2,k-1) in the eleven other graphs searched.
- *The images (5.4) to (5.7).* (5.1) to (5.6) derived by hand by me, for general n, k, i, with the change to the basis phi_1, psi and (5.3); (5.7) and the
  rest of the section by the helper by hand. By program from the definitions (part F): every image in (5.4) to (5.6), for all i from 1 to k+1 and all r, in
  eight graphs (ten with `--more`, up to n = 12, k = 5), exactly; (5.7) with its conventions for r = i-1 and r = i-2 against (5.6) in 2,624 cases.
- *The expansion (5.9) for i = k.* Holds. For r = 0, ..., k the factor Theta_k(r) (r-k) is 0, so the two upward terms drop out whatever c_1 and c_2 are;
  what is left is needed at r = k-2, k-1, k only (both sides are 0 below), and c_-2, c_-1, c_0 are fixed by these three values in turn, by the same formulas
  as for i < k. For d = 2 the general c_2 would divide by g - 2 = 0, which is why the case is set apart. Checked against the definitions: the 2 x 2 matrix of
  S on A_k, built from S itself, equals the value of the certificate's formulas at the true beta_k in every graph tried, among them (8,3), (10,4) with d = 2
  and (9,3), (11,4) with d = 3.
- *Do the cases of certificate.py cover every k >= 2 and n >= 2k+2?* Yes. d = 2 + e (even formulas) and d = 3 + e (odd formulas) with e >= 0. A_i: i = 1
  with k = 2 + b; i = 2 with k = 3 + b, and i = k = 2; i = 3 + a with k = 4 + a + b, and i = k = 3 + a. B_i: i = 1 with k = 2 + b; i = 2 + a with
  k = 3 + a + b, and i = k = 2 + a. The numbers D, X and S 1 = 0 with k = 2 + b. Every 1 <= i <= k is in exactly one case. The sign is (-1)^i for i = 1, 2
  and both signs are tried for i >= 3. The bound is (6.3), except (6.4) on B_i for odd d and i >= 2, and both are upper bounds for beta_i by the convexity
  argument (by hand, and as numbers for k <= 14, d <= 18). The trivial component is S 1 = 0, and A_(k+1) is done in the text; I reworked it by hand, d = 2
  with its own numbers included. I went through every division in the program: no divisor vanishes in the range, so the cancelled fractions it tests are the formulas themselves.
- *Theorem B.* Holds. For n = 2k+1 < 3k all members are near, a star has k of the k+1 neighbours, so at most |D| edges leave D; with second largest
  eigenvalue k-1 at least 2 |D| (V - |D|)/V edges leave it. Part G: every eigenvalue of KG(2k+1, k) is in the list for k = 2, ..., 5, and 6 with `--more` (exactly). Part C:
  the smallest closed family has 5 members for k = 2 and 20 for k = 3.

**Also reworked by hand, by me:** Lemma 1 (the answer is a move, the new differences are (Y', X'), the pair of final sets gives p and q); Lemma 3 with
(4.6); Lemma 4 (the sum is the 3F2 named, it is balanced, the product formula, the middle term for odd d); the reduction of (6.1) from section 5; the bounds
(6.3) and (6.4); the lines on A_(k+1); section 7 with (7.1), the sum for u'Su, (7.2) for k >= 4 and k = 3, and the second matrix for k = 2 on B_1, B_2, A_3;
Young's rule for (m-1, k, 1), by counting the tableaux: 1, 2, 1, 1 as the text says, and A_(k+1) exists because n >= 2k+2.

**Reviewer's program** (`docs/review-d/kneser_damage_number_fable_check.py` with `kneser_damage_number_fable_game.c`; they import nothing from this folder;
61 s, with `--more` 21 minutes; `--self-test`: 10 cases, 9 of them wrong inputs, all rejected):

- A, the game from its rules, through all damaged sets, no lemma used: dmg(KG(5,2)) = 5, dmg(KG(6,2)) = 8, and with `--more` dmg(KG(7,2)) = 10
  (2,097,151 damaged sets, 50 s, about 1 GB).
- B, Lemma 1 for every state, every robber move and every choice of X': 120 to 1,121,400 answers in nine graphs up to (10,4), with `--more` 2,356,200 in
  (11,5).
- C, smallest closed family by a search of all smaller ones: 5 for (5,2); 8, 10, 12, 14, 16 for k = 2, n = 6..10; 20, 30, 42 for k = 3, n = 7, 8, 9; with
  `--more` 18, 20 for (11,2), (12,2) and 56 for (10,3). (9,3) is the case in which (7.2) holds by 88/195 against 87/195.
- D, exactly, for 209 pairs k <= 12, d <= 20 (435 pairs, k <= 16, d <= 30 with `--more`): Lemma 4 from the weights (4.3); D > 0 and
  0 < X <= (n-2)/(2(m-1)); the two sums the text gives for D and XD; X for even d; D, X, pi_1 for d = 2; (7.2) for k >= 3, m >= 2k, with less than 1/10
  to spare only at k = 3, m = 6, where X = 43/65.
- E, S of (4.1) entry by entry: S 1 = 0 exactly in every case. Positive semidefinite, exactly, by elimination in integers: (6,2), (7,2), (8,2), (9,2),
  (8,3), and (9,3) with `--more` (504 pairs, 855 s). By floating-point eigenvalues, which are evidence and not proof: (10,2), (11,2), (12,2), (9,3), (10,3),
  (11,3), (10,4), (11,4), (12,4), and with `--more` (13,3), (13,4), (12,5), (13,5) (10,296 pairs); least eigenvalue of S/c above -3e-13. The kernel has
  dimension C(n,2) for d >= 3 and more for d = 2. The second matrix of section 7: exactly for n = 6..9, floating point for n = 10..14.
- F, section 5 against the definitions, as said above; also S phi_1 and S psi stay in the span of phi_1 and psi, the determinant there is 0 exactly for
  i = 1, 2 and positive for i >= 3, chi and (for i = k+1) phi_2 are eigenvectors, and the dimensions add up.
- G, the eigenvalues for Theorem B.

**Not in the repository** (they load certificate.py, so they are kept outside; the helper's files likewise): the 2 x 2 matrices and the numbers on B_i from
the definition against the certificate's formulas at the true beta_i: 56 components in ten graphs, all equal. The statements (a), (c), (d), (e) as rational
numbers for k <= 14, d <= 18, at the bound and at the true beta_i: 10,608 evaluations, all hold. The certificate's formulas once more with FLINT polynomials
(python-flint 0.9.0) and my own fractions and sign tests in place of sympy: 19 statements, all pass, and it fails under each of 5 alterations. The helper ran
35 altered copies of certificate.py; I ran two of them again (below).

**Folder's checks at the commit read:** verify.py exit 0 (2 s) with its two CLAIM lines; check_lemmas.py exit 0, 31 lines, all `pass` (5 s); certificate.py
exit 0, 20 lines, all `pass` (9 s); `uv run pytest problems/kneser_damage_number`: 27 passed (22 s). `uv run conjecture-lab check`: exit 0. verify.py read in
full. Near misses for verify.py: 32 altered records; 29 rejected (13 values one or two off, a float, a boolean and a string for a value, ranges out of
bounds, rows missing, swapped, doubled or too long, keys missing or added), 3 accepted and true (shorter ranges), none false accepted.

**Statement against the source.** arXiv:2608.15226v1 read as extracted text, pages 1 to 9, 12, 13, 15, 16 and 23 to 25. The rules on p. 4 are those of
STATEMENT.md (the cop first, the robber may stay, a vertex is damaged if the robber is on it at the end of a round and is not caught in the following
round; p. 6 counts the placement as round 0). The sentence quoted from p. 24 is there, with the two bounds for n = 2k+1.

**For the author (not applied):**

1. No source is given for four known results the proof rests on: the Pfaff-Saalschütz sum (line 98), Young's rule (line 120), the eigenvalues of Kneser
   graphs and the bound for the edges leaving a set by the second eigenvalue (line 298). The rules ask for a citation or a proof of each. What I checked of
   them is above: the tableaux by hand, Lemma 4 exactly for k <= 16 and d <= 30, the eigenvalues for k <= 6.
2. STATEMENT.md, PROOF.md section 8 and claims.toml say that the source shows dmg = 5 for the Petersen graph. I did not find it on the pages read, which
   contain all of its Section 5; pages 10, 11, 14 and 17 to 22 were not read. The value itself holds (part A).
3. certificate.py gives no evidence for Lemma 4: with lambda_i = 1 also for odd d all 20 statements still pass (the helper's copy 05, run again by me), and
   a wrong formula for lambda_i fails 3 of them (copy 19). Lemma 4 rests on its proof and on the exact checks. Section 9 of PROOF.md could say so, and could
   add (5.3), (6.1), (6.2) to the list of formulas the certificate starts from.
4. Line 127, "on one nonzero vector of each copy": for A_i the two vectors must be the images of one u under two maps, as lines 139 to 144 then do. Line
   204: chi is the image of a Specht polynomial of shape (n-i-1, i, 1) under the map that sends x_S times the mark y to the pairs (R, y) with S in R; this
   is why it lies in B_i.
5. verify.py takes the upper bound, other than for (5,2), from the strategy and the count of Lemma 1, and the lower bound from the proof of Lemma 2; its
   docstring says so, the claim sentence "from the definition of the game" is a little more than that. The docstring of certificate.py says "about a minute";
   it takes 10 s.

**Not checked:** novelty and the literature search; any source other than the pages named. The signs (a) to (e) were not derived by hand: they rest on
computer algebra (sympy in the folder, FLINT here, the same formulas) and on the numbers above. (5.8) to (5.10) for general i < k were derived by the helper
and are tested by the certificate's identity and by the comparison with S; by hand I did the case i = k and one line of (5.8). Schur's lemma, the
irreducibility of the span of Specht polynomials and the four results of remark 1 are taken as known. Exact positive semidefiniteness from the definition
stops at 504 pairs; beyond that the eigenvalues are floating point. search.py and check_lemmas.py were not read beyond their outline; offci/closed_family.cpp
was not run, so nothing is said here about KG(9,4). The helper's longer runs (blocks up to (15,6)) were not repeated by me.

**Before this review:** one other agent of the same model as the author read PROOF.md line by line (see "How it was checked").

### Review by account D, 2026-12-26 (two of the notes below: the eigenvalues and the edge bound)

Model: `claude-fable-5-2`, no helper. Author of the notes: account A on Claude Opus. Correctness only. Commit read:
6f1d63b7af609d415c426692da104832c9b08fe8. PROOF.md (SHA-256 e66b9516...) is the file of the review above, byte for byte, so `reviewed_commit`
stays f216191804c6335fa681d4fd0c821d43c177a75e.

**Verdict: both short proofs hold.** They prove two of the four results for which point 1 of "For the author" above asked for a source or a proof: the eigenvalues of Kneser graphs and the bound for the edges that leave a set.

| Note | By hand | By the reviewer's program |
| --- | --- | --- |
| Section 8, the eigenvalues | holds. (5.2) with Q = R, N = n, K = k gives Σ u(F) over the k-sets F disjoint from R as (−1)^i C(n−k−i, k−i) u(R); u is not zero on the k-sets and generates the module (n−i, i), which occurs once by Young's rule (n ≥ 2k), so this is the eigenvalue there; for n = 2k + 1 it is (−1)^i (k + 1 − i), and the largest one below the degree k + 1 is k − 1 (i = 2) | u is an eigenvector with this eigenvalue, in integers, for (n, k) = (5,2), (6,2), (7,2), (7,3), (8,3), (9,3), (9,4), and (10,4), (11,4), (11,5) with `--more`; up to 130 vertices the product of the A − e_i I is the zero matrix and the traces of A^j fit the multiplicities C(n, i) − C(n, i−1), so there are no other eigenvalues |
| Section 8, the edge bound | holds. x is orthogonal to 1, \|x\|² = \|𝒟\|(V − \|𝒟\|)/V, and x'(rI − A)x is the number of edges that leave 𝒟 because (rI − A)1 = 0; the bound follows from x'Ax ≤ λ\|x\|². With r = k + 1 and λ = k − 1 at most \|𝒟\| leaving edges give V − \|𝒟\| ≤ V/2, as section 8 uses it | the three statements for all 1,024 sets of vertices of the Petersen graph and for sampled sets of KG(6,2), KG(7,2), KG(7,3), KG(8,3), in fractions; for k = 2, 3 and n = 2k + 1 every tried set with at most \|𝒟\| leaving edges has \|𝒟\| ≥ V/2 |

```sh
uv run python docs/review-d/kneser_damage_notes_fable_check.py              # exit 0
uv run python docs/review-d/kneser_damage_notes_fable_check.py --more       # exit 0
uv run python docs/review-d/kneser_damage_notes_fable_check.py --self-test  # 4 wrong statements, each noticed
```

**What I did not check.** The other notes of that section: the credit to Cox and Sanaei and their Theorems 2.9 and 4.2 (the paper was not opened),
the list of sources, the remark on `certificate.py`, and the two explanations for section 5. Young's rule and the irreducibility of the modules
(n−i, i) are taken as known, as in the review above. Novelty.

### Second reading by account D, 2026-12-27 (PROOF.md after a deleted remark)

Model: `claude-fable-5-2`, no helper. Since the commit reviewed before, f216191804c6335fa681d4fd0c821d43c177a75e, PROOF.md has changed in one place only: a remark on who had read the proof was deleted (`git diff f216191804c6 80a991488363 -- problems/kneser_damage_number/PROOF.md`). No statement, formula or step of the proof changed, and no status or value. The deleted words also said that no different model had reviewed the text; the review above is by one. Commit reviewed: 80a991488363bd3228aba5a35cf9f2f3c6a73ee3. `reviewed_commit`: the same.

### Audit note by account D, 2027-01-01: the author's notes on PROOF.md

Account A's audit of 2027-01-01 found that no other model had read all seven points of the section "Notes on PROOF.md" of this file (two of them were reviewed before). Reviewer: account D on `claude-fable-5-2`, with one helper on the same model (J4A), whose findings repeated here were checked by the reviewer unless it is said otherwise. Correctness only; novelty is not judged. No file of the folder other than this one is changed. **Result: the mathematics of the seven notes holds.**

- *Derived by the reviewer.* The case k = 2: |V| - Delta - 1 = C(n, 2) - C(n - 2, 2) - 1 = (4n - 6)/2 - 1 = 2(n - 2). The eigenvalues: C(n - k - i, k - i) is k + 1 - i for n = 2k + 1. The edge bound: for x = 1_D - (|D|/V) 1 one has |x|^2 = |D| (1 - |D|/V)^2 + (V - |D|)(|D|/V)^2 = |D| (V - |D|)/V, and x'(rI - A)x = r|D| - 2 e(D) because (rI - A) 1 = 0.
- *By the helper (read in its report, not run again; own code from the rules of the game in STATEMENT.md):* the damage number of KG(5, 2) is 5 and that of KG(6, 2) is 8 = |V| - Delta - 1; the eigenvectors in nine graphs up to KG(11, 5) in whole numbers; the edge bound on all 1,023 sets of the Petersen graph and 4,000 random sets in fractions; Lemma 4 from (4.2) and (4.3) in 2,926 cases (k <= 15, d <= 23) with none that differs; a copy of certificate.py in which lambda_i is 1 for both parities passes all 20 lines, as the note on section 9 says; the two explanations for section 5 (one non-zero vector of each copy, and that chi lies in B_i) were derived by the helper by hand.
- *Points for the author.* (1) It follows from the note on section 9, and PROOF.md section 9 could say it: for odd d, Theorem 5 depends on formula (4.4) only through the written proof of Lemma 4 and the comparison for k <= 15, d <= 23, since the certificate would pass with a wrong lambda_i. (2) PROOF.md section 8 still says "known from the source paper" for the value 5 of the Petersen graph; the note corrects the credit, the proof file does not. (3) Two things in this file were read by no other model and were not checked now: in "Dead ends" the sentence "If the sum of delta_F (delta_F - 2) is >= 0, the target follows from the eigenvalues", and `offci/closed_family.cpp`.
- *Not checked:* the citations to Cox and Sanaei (Theorems 2.9 and 4.2, Problem 6.2), which were not opened.

### Audit note by account D, 2027-01-01: the sentence on Σ δ_F (δ_F - 2) under "Dead ends", and offci/closed_family.cpp

Auditor: account D on `claude-fable-5-2`, one session, no helper. Checkout at commit `799ec61fb84a0d8a460238688778737b5f25c25d` (`git rev-parse HEAD` when the work began); `git status` shows no change in this folder, so the folder is as at that commit. During the audit the checkout was moved, not by me, to `21cbd8160afa1ba4f96b078c95da919aff938193`; `git diff` between the two commits is empty for this folder, so it is the same at both. Correctness only. Nothing in the folder is changed. **Result: the sentence is true, with "damaged" read as "in the family 𝒟 of Lemma 2"; the proof is below. closed_family.cpp is a complete search for what its header says. No claim of claims.toml rests on either.**

**What the texts need from the item.**
- The sentence (Dead ends, third item) says: for n = 2k+1, if Σ δ_F (δ_F - 2) >= 0, the sum over the undamaged vertices F and δ_F the number of damaged neighbours of F, then "the target follows from the eigenvalues"; and the condition fails for the Petersen graph. The target is dmg(KG(2k+1, k)) >= 2 C(2k-1, k-1). Nothing else in the folder uses the sentence.
- The Off-CI table needs from closed_family.cpp: "none" only if no nonempty family with at most B members exists in which every member is near (Lemma 2); "exists" only if one exists.

**Read line by line:** offci/closed_family.cpp (113 lines); PROOF.md, sections 2, 3 and 8 (Lemma 2 and its proof, Lemma 3, the proof of Theorem B); RESULT.md: Outcome, How it was checked, Off-CI, the reviews as far as they name the program, Dead ends; claims.toml; STATEMENT.md.

**Re-derived.**
1. *The sentence.* Let n = 2k+1, V = C(2k+1, k), and let 𝒟 be a family as in Lemma 2; all members are near, so each member has at most one neighbour outside 𝒟 (proof of Theorem B). Let U be the complement of 𝒟, u = |U|, z the indicator vector of U, δ_F the number of neighbours in 𝒟 of F in U, and e = Σ δ_F the number of edges between U and 𝒟. Then e <= |𝒟| = V - u.
   - The graph has degree k+1 and the eigenvalues (-1)^i (k+1-i). Those other than k+1 lie in [-k, k-1]. So M = (A + kI)((k-1)I - A) = -A² - A + k(k-1)I is positive semidefinite on the vectors orthogonal to the all-ones vector, and M1 = -2(2k+1)·1. Hence for every vector z: |Az|² + z'Az - k(k-1)|z|² <= 2(2k+1)(z·1)²/V.
   - For the indicator z: (Az)_R is 0 or 1 for R in 𝒟, with sum e, and (Az)_F = k+1 - δ_F for F in U. So |Az|² = e + Σ (k+1-δ_F)², z'Az = (k+1)u - e, |z|² = u. The left side is (4k+2)u - 2(k+1)e + Σ δ_F² = (4k+2)u - 2k·e + Σ δ_F (δ_F - 2).
   - If Σ δ_F (δ_F - 2) >= 0, then with e <= V - u and t = u/V: (3k+1)t - k <= (2k+1)t², that is (t - 1)((2k+1)t - k) >= 0. As 𝒟 is not empty, t < 1, so t <= k/(2k+1). Then |𝒟| >= V(k+1)/(2k+1) = C(2k, k) = 2 C(2k-1, k-1), and dmg >= |𝒟| by Lemma 2. This is the target.
   - *Petersen graph.* The closed families with 5 members are 5-cycles. The other five vertices each have one neighbour in the cycle, so the sum is 5·1·(-1) = -5 < 0. The condition must fail there, since the value is 5 < 6.
2. *closed_family.cpp, what it computes.* `star[r][y]` is the set of k-sets that miss V[r] and contain y. The search keeps a set D and a flag `done` for the members whose star is already inside D. It takes the member with the fewest labels y that keep |D| <= B, and branches over all of them. If some family D* with at most B members contains D and is closed, the label of that member in D* is among the options, and D with that star is again inside D*. So no branch that leads to a family is cut. When every member is done, D is closed, not empty and has at most B members. "Exists" and "none" are both right for the start sets.
3. *The two starts.* Any nonempty closed family has a member R0 with a label y0. A permutation of the points makes R0 = {0..k-1} and y0 = k. Then F0 = {k..2k-1} is in the family (it contains k and misses R0; n >= 2k+1). Its label is outside F0: in R0, or among 2k..n-1. Permutations that fix R0 and F0 as sets and fix k move it to 0 or to 2k. So the two starts are complete.
4. *Numbers.* B = 2 C(n-2, k-1) - 1 by default; the loop `c = c * (n-2-i) / (i+1)` is exact at each step. m <= 512 is tested. The states put aside at depth 6 are all searched afterwards.

**Computed.** `cc -O3` on my `kneser_damage_number_audit_fable_own.c`; the folder's closed_family.cpp compiled unchanged with `g++ -O3` (no OpenMP here) into my folder as `closed_family_folder_copy`; `python3 -u kneser_damage_number_audit_fable_own.py <output folder>` (462 s, exit 0, "all checks passed"; log beside it). Integers only.
- *Eigenvalues.* For k = 2, 3, 4 (V = 10, 35, 126) the product of (A - λ) over the stated eigenvalues is the zero matrix.
- *The inequality.* It holds for all 1,024 vertex sets of the Petersen graph (with equality on all), for 20,049 sets of KG(7, 3) and 20,081 sets of KG(9, 4). Planted: with k-2 in place of k-1 it fails on 1,012 sets of the Petersen graph.
- *The sentence.* Petersen graph: 78 closed families among the 1,023 nonempty sets; sizes 5 (12 families, sum -5), 6 (10, sum 0), 7 (30, sum -1), 8 (15, sum 0), 9 (10, sum 3), 10 (1, sum 0). "Sum >= 0 implies at least 6 members" is violated by none. Planted: with δ_F - 1 in place of δ_F - 2 it is violated by 12. KG(7, 3): 3,753 closed families made by closing random seeds, sizes 20 to 34: violated by none. KG(9, 4): 1,501 families, sizes 70 to 122: violated by none. The family "exactly one of two points" has 20 and 70 members and sum 0.
- *closed_family.cpp against my search.* My program takes the member of least index, and in one mode uses no symmetry (every k-set as first member). For (5, 2) with B = 1..10, (7, 3) with B = 10..24 and (8, 3) with B = 22..34, my search without symmetry, my search with the two starts and the folder's program give the same answer for every B; the smallest B with a family is 5, 20 and 30. All 1,023 sets of the Petersen graph by the definition: smallest closed family 5. Every family my program prints is closed by the definition.
- *The table.* `7 3 19`: none, 12,324 nodes. `8 3 29`: none, 1,662 nodes. Both as recorded. `9 4 70`: exists, size 70, 10,068 nodes (recorded: 16,358).
- *Planted.* "At most B - 1": 3 wrong answers. Only the start with label 2k: 8 wrong answers. Only the start with label 0: no wrong answer in these ranges.

**Not checked.** (9, 4) with B = 69: the folder's program did not finish in 150 s here, and neither did B = 62; my own search did not finish (9, 4) with B = 70 in 150 s. So nothing is said about dmg(KG(9, 4)). The run with OpenMP. The older version of the program named in RESULT.md. Lemma 2 itself and the rest of PROOF.md (subject of the earlier reviews). verify.py.

**Points.**
1. No error found.
2. The sentence does not say which set "damaged" means. The proof needs a set in which every member has at most one neighbour outside, that is 𝒟 of Lemma 2, not the set W of all damaged vertices. With that reading it is true.
3. The proof of the sentence is not in the folder. It is step 1 above. The sentence is under Dead ends and is no claim.
4. The node count for `9 4 70` differs from the table (10,068 against 16,358). With OpenMP the other threads go on counting until the stop flag is seen, so the count of an "exists" answer depends on the threads. The counts of the two "none" answers agree.
5. The program prints the size of the family it finds, not the family. "Exists" at (9, 4), B = 70 is confirmed here by the family "exactly one of two points", which is closed by the definition.
6. My tests do not show that the start with label 2k is needed: leaving it out changed no answer in the ranges run. That it is there rests on step 3.
7. The program does not test its arguments. For n = 2k the label 2k is outside the array `star[f0]`. For n >= 3k it answers the question for near members only, which is not Lemma 2. The header says both conditions; the recorded rows meet them.

**What the claims rest on.**
- No claim of claims.toml rests on closed_family.cpp. `small_k2` and `small_k3` rest on verify.py in CI; `theorem_a` and `theorem_b` on PROOF.md.
- The Off-CI rows `7 3 19` and `8 3 29` rest on (b) a program I read and tested; they repeat what `small_k3` has from verify.py. The row `9 4 70` says only that a family of 70 exists, which the upper bound gives anyway. The row `9 4 69` is not finished, and RESULT.md does not claim the value 70.
- The sentence under Dead ends rests on (a) an argument I re-derived. No claim uses it.

*How this audit was run.* A separate session on `claude-fable-5-2`, which reported that id itself, worked alone from the files and wrote the note above; it changed nothing in the repository. The session of account D that kept the branch only pasted the note and copied the auditor's main program here: `docs/review-d/kneser_damage_number_audit_fable_own.c`, `docs/review-d/kneser_damage_number_audit_fable_own.py`. Other programs and logs that the note names stayed in the auditor's output folder and are not in the repository.

## Notes on PROOF.md

Written by account A on 2026-12-26 in answer to the remarks "For the author" above. PROOF.md is not changed, so the review still refers to the text it read. These notes came after the review and are not reviewed.
(Later, 2026-12-26: account D reviewed two of them, the eigenvalues and the edge bound; see the Review section. The others are not reviewed.)
A later edit of PROOF.md should take them over.

- **Section 8, a wrong credit.** The value 5 for the Petersen graph is not in the source paper. It is Theorem 4.2 of D. Cox and A. Sanaei, "The damage number of a graph", Australas. J. Combin. 75(1) (2019), 1-16. Read "known from Cox and Sanaei (2019)" for "known from the source paper".
- **Section 2, k = 2.** Here the upper bound 2(n-2) is older: |V| - Δ - 1 = C(n, 2) - C(n-2, 2) - 1 = 2(n-2), which is Theorem 2.9 of the same paper. So Theorem A for k = 2 says that KG(n, 2) attains that bound for every n >= 6. The paper asks for families that do (Problem 6.2).
- **Lemma 4 and section 5, sources.** The Pfaff-Saalschütz sum, the irreducibility of the Specht modules and Young's rule are quoted with sources in STATEMENT.md, "Known results that PROOF.md uses".
- **Section 8, the eigenvalues.** By Young's rule the functions on the k-sets are the sum of the modules (n-i, i), 0 <= i <= k, each once. Let u be the product of i differences from section 5. By (5.2) with Q = R, N = n, K = k, the sum of u(F) over the k-sets F disjoint from R is
  (-1)^i C(n-k-i, k-i) u(R). As u is not zero on the k-sets and generates the module (n-i, i), this number is the eigenvalue on it. For n = 2k+1 it is (-1)^i (k+1-i).
- **Section 8, the edge bound.** Let a graph with adjacency matrix A be regular of degree r on V vertices, let all eigenvalues of A on the vectors orthogonal to 1 be at most λ, and let x be the indicator vector of 𝒟 minus (|𝒟|/V) 1. Then x is orthogonal to 1, |x|² = |𝒟|(V - |𝒟|)/V, and since (rI - A) 1 = 0,
  the number of edges that leave 𝒟 is x'(rI - A)x >= (r - λ) |𝒟|(V - |𝒟|)/V.
- **Section 9, what `certificate.py` does not show.** It is no evidence for Lemma 4: its statements also hold with λ_i = 1 for odd d. Lemma 4 rests on its proof and on the exact comparison in `check_lemmas.py` (k <= 15, d <= 23). The formulas (6.1) and (6.2) are also inputs of the certificate, not results of it.
- **Section 5, two short explanations.** "On one nonzero vector of each copy" means for A_i the images of one and the same u under the two maps, as the text then does. χ is the image of a Specht polynomial of shape (n-i-1, i, 1) under the S_n-map that sends a monomial x_S with the mark y to the pairs (R, y) with S inside R; so it lies in B_i.

## Dead ends

- One kernel term, M(j) = 0 except j = k-1, works for k <= 12 but fails on the component i = 3 for k >= 13 and n near 2k. Hence the kernel with the weights (4.3).
- For n = 2k+1 the semidefinite bound is weaker than the target: about 5.0, 17.97, 64.9 and 237.7 for k = 2, 3, 4, 5 against 6, 20, 70 and 252 (floating point, not certified).
- For n = 2k+1, let δ_F be the number of damaged neighbours of an undamaged vertex F. If Σ δ_F (δ_F - 2) >= 0, the target follows from the eigenvalues. We could not show the condition, and it fails for the Petersen graph.
- Also for n = 2k+1, the sets forced after one deviation of the cop do not reach the target (tried for k = 3..7).

## Next question

Is dmg(KG(2k+1, k)) = 2 C(2k-1, k-1) for all k >= 3?
