# Result: Sets of distances that come back after two steps

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, reviewed for correctness by account D on another model** (PROOF.md): an R(n)-fixed point contains no even number. This is the conjecture on p. 29 of Havel and Zelinka (2001).
- **By program, in CI:** all R(n)-fixed points for n <= 16; there are 170 for n = 15 and 96 for n = 16.

Every claim is at novelty level `none`: Google Scholar, MathSciNet and zbMATH were not searched (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| All fixed points for n <= 16 | `uv run python problems/two_periodic_distance_sets/verify.py` | under 1 s |
| The steps of the proof on small cases | `uv run python problems/two_periodic_distance_sets/check_lemmas.py` | under 1 s |
| Five wrong variants, all noticed | `... check_lemmas.py --self-test` | under 1 s |
| Controls: 3 good, 20 bad | `uv run conjecture-lab check` | |

Outside this folder all fixed points for n <= 24 were listed, and a SAT solver found no counterexample to the Proposition for n <= 34. The proof was written by account A and read twice line by line on the same model.

## Review

### Review by account D, 2027-01-01 (claude-fable-5-2; the proof was written on Claude Opus)

**Commit read.** Folder `problems/two_periodic_distance_sets` as of 0bf9b7896587b22c1cf96723c9891640b69461eb. The checkout (main15) stood at 8b65875f, later at 21fbcd06 and 4f16b601; `git diff 0bf9b789 HEAD -- problems/two_periodic_distance_sets` was empty each time. PROOF.md has SHA-256 4a067018ebb7...f7c3f9 in the commit and in the checkout. I changed nothing in the checkout.

**Verdict: the proof HOLDS.** I found no false or unproved step in the Theorem or the Proposition of PROOF.md. The Theorem is about sets with T(T(S)) = S. That this is what the source means by "R(n)-fixed point" is point 1 below: the copy of the source that I opened prints the definition differently, and I judge that a misprint. Correctness only; I did not judge novelty.

**What I re-derived, place by place.** "By hand" means I worked the step through myself from the line above it. "By program" means my own program `two_periodic_distance_sets_fable_own.py`, which imports nothing from `problems/`.

| Place in the proof | By hand | By program |
| --- | --- | --- |
| Section 1: a triple is good exactly when vectors with i and j ones add up to one with k ones; the bound i + j + k <= 2n (hand-off place 5) | re-derived: k = i + j - 2h, and the four conditions on h give the two triangle inequalities, k <= i + j, and the bound | against real vectors for n <= 16, all (i, j, k) |
| Section 1: T(X) = [n] \ (X ∪ X²) | re-derived (see point 3) | T from the graph on all 2^n vectors: every pair of vertices for n <= 7, from the zero vector for n <= 11, all X; equal to the formula |
| Section 1: T exchanges ∅ and [n]; no set has T(S) = S | re-derived | all subsets, n <= 26: no set of period 1 |
| Section 2, step (0): the Proposition applies to (R, S) and to (S, R) (hand-off place 4) | re-derived: in both orders the first set is nonempty, the second is T of the first, and the first lies in T of the second; the second order needs an even number in R, which the first order gives | Proposition for every nonempty R with n <= 26: 750867 cases meet its hypotheses, none fails |
| Steps (1), (2) | re-derived | all R, n <= 13 |
| Steps (3), (4) | re-derived | all R with R ⊆ T(T(R)), n <= 13 (1288 cases) |
| Steps (5), (6) | re-derived | all R, n <= 26, as statements "R has an even number" and "R has an odd number" |
| Step (7), small and large | re-derived | all R and every even x in T(R), n <= 13; on numbers n <= 40 |
| Step (8): the odd one of r₁, t is large; t >= y; the bound (hand-off place 1) | re-derived: if r₁ is small then r₁ <= a and t <= r₁ + c <= x < y | as a statement on R alone, all R with n <= 16 (104 cases); on numbers n <= 40 (2480 cases) |
| Step (9): c in [n], (x, b, c) good, r₁ not large (hand-off place 2) | re-derived: 1 <= c < n; each entry is at most n, so at most the sum of the other two; r₁ large gives sum >= 2n + y - x | as a statement on R alone, all R with n <= 16 (104 cases); on numbers n <= 40 (11116 cases) |
| Step (10) and (*) | re-derived | with (11) to (13) |
| Steps (11) to (13): the three cases are all there are (hand-off place 3) | re-derived: the fourth inequality a <= b + x holds since a < b; (12) gives 2a > y > x, (13) gives 2b < 2n - y | on numbers n <= 40 (553 cases): only b > a + x is left |
| Step (14): 2x < y < 2n - 2x, 2x < n | re-derived | on numbers n <= 40 (129 cases) |
| Step (14a): n - x is not in R and not in C; no good triple (t, t', n - x) (hand-off place 3) | re-derived, all three cases, t = t' included | all R and every even x in T(R) with 2x < n, n <= 13 (75 cases); on numbers n <= 40 |
| Step (14b) | re-derived: r > n - x/2 gives r > n - x and r > x | all R, n <= 13 (61 cases): such an r is not in T(S); on numbers n <= 40 |
| Fixed points for n <= 16 (result.json, claims.toml `small_n`) | not by hand | my lists equal the record for every n <= 16; counts 0, 0, 0, 0, 2, 2, 4, 0, 14, 12, 32, 16, 78, 68, 170, 96 |

Further counts from my program, for comparison with the author's run outside the folder: n = 17, ..., 26 have 376, 336, 798, 544, 1694, 1516, 3510, 2616, 7272, 6632 fixed points. None contains an even number.

No set R with S = T(R) and n <= 13 reaches the hypotheses of steps (8) and (9). So my program tests these two as statements on R alone (every number of R small or large for x, every even number of R above x, c in R²), and as inequalities on numbers. Steps (10) to (14) are tested on numbers only. This is the same limit as in PROOF.md section 4.

**Wrong variants in my program (each must be noticed, each was):** operator "distance more than 1"; good triples without the bound 2n; X² without a = b; "no odd number"; the Proposition without R ⊆ T(S) (fails at n = 3, R = {3}); the Proposition with "lies in S"; 13 fixed points for n = 9; step (7) for an odd x; step (14a) without 2x < n (sets and numbers); step (14b) with the other parity (sets and numbers); step (8) with the bound 2n - 2 (sets and numbers); step (8) with r₁ even; step (9) with r₁ large; step (14) when (x, x, y) may be good.

**What I only read.** check_lemmas.py, search.py, test_problem.py, claims.toml, the entry in status.toml, the controls' names. The source's section 1, the start of section 2 (Lemmas 1, 2, Theorem 1), section 3 from Definition 1 on (pp. 22 to 28) and section 4 (p. 29).

**What I did not check.** Novelty and prior art. `conjecture-lab check` and `make check` for the repository. The SAT run for n <= 34 that RESULT.md mentions. The author's list for n <= 24 outside the folder (no counts are given in the folder). Most of pages 17 to 21 of the source (the end of section 2). Any other copy of the source. Sets S for which the graph of T(T(S)) is only isomorphic to the graph of S (point 4).

**Sources opened.** I. Havel, B. Zelinka, Discuss. Math. Graph Theory 21 (2001) 13-30, the PDF at https://www.dmgt.uz.zgora.pl/publish/pdf.php?doi=1130 (18 pages; a re-set copy, footer "Powered by TCPDF"), opened 2027-01-01. The Conjecture on p. 29 is quoted correctly. The operator is as in the folder: Q_n(S) joins two 0-1 vectors whose Hamming distance is in S, S ⊆ [n] (so 0 is never in S, n may be); P₂(S) = S ∪ S^(n,2); C(S) = [n] \ S; R(n) = C P₂ C P₂, so R(n)(S) = T(T(S)). The printed S^(n,2) (p. 22) equals the folder's X² for all subsets with n <= 9 (program). Fixed means R(n)(S) = S, so period dividing 2; period 1 cannot occur.

**Wrong records tried on verify.py** (`wrong_records_fable.py`, 28 records, none from controls/): lists of n = 7 and n = 9 swapped; one set twice and the other missing; one set replaced by {1}; n = 16 said to have none; a set for n = 8; {2, 4} added for n = 6; only {2, 4} for n = 6; a number as a string; a set nested once more; a negative number; a number plus 2^64; n = 10 given the list of n = 9; last set missing; one set shortened; null for an n; a null set; sets in an object; shifted by one n; first n left out; null; a string; the record inside a list; NaN; 3e0; 3.0; cut JSON; empty file; 17 entries. All 28 were refused (exit 1). Two right records (the record itself, its first seven n) were accepted.

**Errors, gaps, wording points.** None of them breaks the proof.

1. *Source, Definition 2 (wording, STATEMENT.md).* The copy I opened prints: "We call S an R(n)-fixed point if ∅ ≠ S ≠ [n] and diam(G_n(S)) = 3 holds." STATEMENT.md gives T(T(S)) = S and does not mention this. I take the printed line for a misprint of "R(n)(S) = S holds", for these reasons, all in the same copy: p. 23 says the condition "is trivially fulfilled if S = ∅ or S = [n]", true for R(n)(S) = S and false for the diameter; the proof of Proposition 4 ends "R(n)(S) = ∅, a contradiction"; the proof of Proposition 6 ends "this already implies" R(A') = A'; p. 29 uses A = C(D). Read literally the Conjecture is false and the source contradicts itself: for n = 5 the set {1, 2} has diameter 3, and for n = 3 the set {1} has diameter 3 while p. 27 says there is no fixed point for n <= 4 (program: T(T({1})) = {1, 2}). STATEMENT.md should say which reading it takes and why.
2. *Source, Proposition 3 (for the record only).* It is printed with |n - 2k| >= 1. That fails for n = 7, k = 5: {5} is not a fixed point. With |n - 2k| <= 1 it agrees with my lists for n <= 16. The proof does not use it.
3. *PROOF.md section 1 (wording).* T(X) = [n] \ (X ∪ X²) uses that whether two vectors are within distance 2 depends only on the number of places in which they differ. The proof does not say why (adding a fixed vector and permuting coordinates are automorphisms of the graph). One sentence is missing. My program confirms it on every pair of vertices for n <= 7.
4. *Scope (wording).* The Theorem is about equality T(T(S)) = S, as the Conjecture is. The source calls a graph 2-periodic when it is isomorphic to its second image, and says on p. 23 that it is open whether equality is necessary. The titles ("no 2-periodic distance set contains an even number") could be read as the wider statement, which the proof does not cover.
5. *check_lemmas.py.* It takes `good`, `tables` and `far` from search.py and compares them with the graph only for n <= 5; the later parts use the formula up to n = 11 and n = 32. My program compared the formula with real vectors for n <= 16 and with the graph for n <= 11, with no difference.
6. *verify.py.* It accepts any correct beginning of the record (exit 0) and then names fewer n in its CLAIM line. That is intended (good controls `one.json`, `up_to_five.json`). A shortened result.json is therefore caught only by the comparison of the CLAIM line with claims.toml, which I did not run.
7. *RESULT.md.* The list for n <= 24 and the SAT run for n <= 34 are outside the folder and cannot be reproduced from it. "Read twice line by line on the same model" is not a review; the text says so.

**Commands** (from the checkout main15, 2027-01-01, Python 3.13.18, numpy 2.5.5, macOS, one core each):

| Command | Outcome | Time |
| --- | --- | --- |
| `uv run --no-sync python ../out/two_periodic_distance_sets/two_periodic_distance_sets_fable_own.py 24 problems/two_periodic_distance_sets/result.json` | 128434 checks, 0 failures, exit 0 | 14 s |
| the same with `26` | 128450 checks, 0 failures, exit 0 | 47 s |
| `uv run --no-sync python ../out/two_periodic_distance_sets/wrong_records_fable.py problems/two_periodic_distance_sets/result.json problems/two_periodic_distance_sets/verify.py ../out/two_periodic_distance_sets/wrong_records` | 28 wrong refused, 2 right accepted, exit 0 | 1 s |
| `uv run --no-sync python problems/two_periodic_distance_sets/verify.py` | prints the CLAIM line of claims.toml `small_n`, exit 0 | under 1 s |
| `uv run --no-sync python problems/two_periodic_distance_sets/check_lemmas.py` | three sections ok | under 1 s |
| `uv run --no-sync python problems/two_periodic_distance_sets/check_lemmas.py --self-test` | five wrong variants noticed | under 1 s |
| `uv run --no-sync python -m pytest -p no:cacheprovider -q problems/two_periodic_distance_sets` | 27 passed | 1 s |

**How this review was run.** The session of account D that kept the branch was on `claude-opus-5-6`, the author's model family, when this round of reviews was ordered, so it did not review. A separate session on `claude-fable-5-2`, which reported that id itself before it began, worked alone from the files and wrote everything above; it changed nothing in the repository. The coordinating session ran the reviewer's program again (exit code 0), copied the reviewer's program to `docs/review-d/two_periodic_distance_sets_fable_own.py` (the programs that make the wrong records are not in the repository), changed the words "not yet reviewed" in the records, and set `reviewed_commit` to 0bf9b7896587b22c1cf96723c9891640b69461eb, the last commit that changed PROOF.md. Paths in the text above that name the reviewer's output folder mean that program.

## Dead ends

None worth recording.
