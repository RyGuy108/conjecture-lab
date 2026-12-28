# Result: Pairs of points joined by monotone sequences

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, reviewed for correctness by account D on another model (Review below)** (PROOF.md): both conjectures of Nakamigawa and Watanabe (2004) hold. A set of n points in the plane has at least t(n, k) pairs that are the ends of a monotone sequence of k + 1 points, and this is best possible; and for n = mk + 1 some point is in at least m - k + 1 such pairs, and if the x-coordinates are different, with that many partners on its right.
- **A stronger statement behind it** (Theorem 1): at most k points are enough so that every right end of a k-linked pair is k-linked to one of them.
- **By program, in CI:** the least number of pairs, and the statement on k points, for all sets of at most 7 points and k <= 3.

Every claim is at novelty level `none`: Google Scholar, MathSciNet and zbMATH were not searched (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| Least numbers of linked pairs for 2 to 7 points and k <= 3, by listing all permutations | `uv run python problems/monotone_linked_pairs/verify.py` | under 1 s |
| Lemma A on random patterns with a + b <= 3; the greedy choice, the sets R_t and the corollaries on all sets of up to 6 points for k = 1 and 2, and on 1,500 random sets for k = 2, 3 and 4 | `uv run python problems/monotone_linked_pairs/check_lemmas.py` | 5 s |
| Four wrong variants, all noticed | `... check_lemmas.py --self-test` | under 1 s |
| Controls: 3 good, 18 bad | `uv run conjecture-lab check` | |

Outside this folder a separate program tested all permutations of up to 8 points with k <= 3 and about 300,000 random sets with k <= 5: no exception. The proof was written by account A and read twice line by line on the same model.

## Review

**PROOF.md changed after the reviews below (2026-12-28, account A), and the change was reviewed by account D on the same day (next paragraph):** the start has the reason why points with equal coordinates can be moved, section 1 has the induction for Conjecture 1 written out, and section 3 has the reason for (3), for the existence of rho_a and gamma_b, and for a step of case 1. No statement changed.

**Review of this change by account D, 2026-12-28.** Reviewer: account D, on the model Claude Fable 5.2 (`claude-fable-5-2`), which is not the author's model. The review is for correctness only and does not judge novelty. Commit read: `56af54f0d0ceb0ea22092b483c827ab4cb53f03b`, which is the `reviewed_commit` again. Read: the difference between PROOF.md at that commit and the PROOF.md of the review below, and the text around each changed place; the rest of the file was not read a second time. **The change holds.** The start: a move that keeps every strict inequality between two coordinates makes no new linked pair and gives no point a new partner, because a sequence that is strictly monotone after the move was weakly monotone before; so both conjectures for sets with different coordinates give them for all sets, with "on its right" read after the move. Derived by hand. Section 1, the induction for Conjecture 1: for mk + 1 <= n <= (m+1)k with m >= k we have n > k^2 + k(m - k), Corollary 2 with D = m - k gives a point with at least m - k + 1 partners, the pairs without this point are linked pairs of the smaller set, and t(n, k) - t(n-1, k) = m - k + 1 because exactly one part grows from m to m + 1; by hand, and by program for the 432 pairs (k, n) with k <= 8 and k <= m <= k + 11. Section 3: (3) is the choice of y_(i+1) and of Y; rho_1, ..., rho_a exist, because y is in Y and is inc-linked to no earlier rho, so the choice cannot have stopped; in case 1, x was among the points to choose from when gamma_b was chosen, so its level sequence starts to the right of gamma_b; all three by hand. The new sentence of section 4 on check_lemmas.py agrees with the program (all orders of up to 6 points with k = 1 and 2, and 1,500 random sets with k = 2, 3 or 4). Program: `docs/review-d/proof_wording_fable_checks.py`, which imports nothing from this folder (`uv run python docs/review-d/proof_wording_fable_checks.py`, exit 0).

### Review by account D, 2026-12-28 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`, with one helper session on the same model. The author is account A on another model. The lead reviewer re-derived sections 1 to 3 by hand, opened the source, read `verify.py`, fed it wrong records of their own, and re-ran the helper's program. The helper re-derived the same sections separately, wrote the program, and opened the source. This is a review of correctness, not of novelty.

Commit read: eda3cb0d33a6cbc8a091a15b08db3ef3dc274679, which is the `reviewed_commit`. PROOF.md is unchanged by this review. No receipt: the status stays `partial`.

**Verdict: the proof holds.** No error was found in Theorem 1, Corollaries 2 and 3, Lemma A, Fact 1, Fact 2 or the cases of section 3. The points below are wording and two small steps that are not written out.

| Statement | By hand (lead reviewer and helper, separately) | By the helper's program, whole numbers, run again by the lead reviewer |
| --- | --- | --- |
| Section 1: at most kD right ends, at most k^2 other points; n = mk + 1 and D = m - k; t(n, k) - t(n-1, k) = m - k + 1 for mk + 1 <= n <= (m+1)k | each step | f(n, k) = t(n, k), Conjecture 2 and Theorem 1 for all permutations of up to 9 points (9 points: k = 2 and 3 only); the example of the source has t(n, k) pairs for n <= 60, k <= 7 |
| Lemma A, the cases a = b = 0 and b = 0: the k + 1 points o, c_1^2, c_2^3, ..., c_(k-1)^k, y fall | each step | all 36,000 placements for a = b = 1, of which 6,074 satisfy (3); samples up to a + b = 5 |
| Lemma A, the step with o' = d_1^2: o' is to the left of the new rows and of y; c_1^2 and c_1^3 are right-below o' (the second by (3) with the k + 1 points o, d_1^2, c_1^3, ..., c_1^(k+1)); d_2^2 and d_2^3 are right-above o', which uses k >= 3; the rest of (1) and (2) with the indices moved by one; (3) by one more point in front; b = 1, where no condition (2) is left | each step, with the indices written out | as above |
| The greedy choice: every x in Y has a level sequence, beta(x) is not o, the points rho go right and down | each step | every choice of rows and level sequences for all permutations of up to 9 points with k = 2, 3, and for 7,900 random sets with k = 2, ..., 5 |
| Fact 1 | the induction on j: the next point is right-below c_i^j, and for j < k to the right of c_i^(j+1) because both have the same value of inc | as above; without its hypothesis it fails in the program, as it should |
| Fact 2 | Lemma A with a = k - 1, b = 0 and y = y_k, where y_k is right-below c_(k-1)^k by Fact 1 | as above |
| The sets R_t and the choice of t: x_(k-1) is not of type I, x_0 not of type D, so some t has x_(t-1) of type I and x_t of type D; rho_a and gamma_b exist; reflection exchanges x and y | each step | some R_t works, 835,032 times; never a point of type I missed by R_(t-1) together with one of type D missed by R_t |
| Case 1, with x = y: x is not dec-linked to gamma_b; beta of x is to the right of gamma_b; x and then y are right-above d_b^k; Lemma A with a - 1 and b rows | each step | Lemma A with the greedy rows for every point y in the position that is needed, 1,082,934 times |
| Case 2a | as case 1 | as above |
| Case 2b, the row e in place of d_b: e^j and e^(j+1) are right-above d^j by induction, where "to the right of d^(j+1)" uses dec(d^(j+1)) = j + 1; (3) for the new row; b = 1; y is right-above e^k | each step | the claim 12,874 times for b >= 2 and 1,307,217 times for b = 1; Lemma A with the replaced row 906,742 times |

Errors and gaps. None of them changes a theorem.

1. Section 3, "y is k-linked to none of o, rho_1, ..., rho_(a-1), gamma_1, ..., gamma_b" (and the same for x): the choice of x_t gives only that it is linked to none of these points on its left. Every later use is a link from a point on the left, so nothing is lost.
2. Section 3, "Applied to x = y_(i+1), Fact 1 gives (1) and (3) for neighbouring rows": Fact 1 gives (1). Condition (3) is the greedy choice itself (y_(i+1) is not inc-linked to rho_i) and, for the first row, that y_1 is in Y.
3. Section 3, "so rho_a exists": this also needs rho_1, ..., rho_(a-1) to exist. They do, because otherwise the greedy choice would have stopped while y was still left.
4. Case 1, "So a level sequence of x with rightmost first point starts to the right of gamma_b": this uses that x was one of the points to choose from at step b (it is of type D, not linked to o, and not dec-linked to gamma_1, ..., gamma_(b-1)), and that its first point is not gamma_b itself. Not said.
5. Lemma A does not say in which set the sequences of (3) and the links are taken. The proof builds every sequence from the points of the pattern, so any set that holds them will do. The step with o' uses k >= 3, which holds when a, b >= 1.
6. Start of PROOF.md: "Points with equal coordinates can be moved slightly without a new linked pair (source, p. 225)". The source says "we may slightly change a position of some point without increasing the number of k-linked pairs", and it works with weakly monotone sequences. Corollary 2 and Conjecture 2 need the stronger form, that no pair becomes linked. It is true (a sequence that is strictly monotone after a small move was weakly monotone before), and the helper's program found no failure on 29,682 sets with equal coordinates, but it is argued nowhere. Theorem 1 itself and "taken on its right" in Corollary 3 are stated for different coordinates only.
7. Section 1 takes the step from Conjecture 2 to Conjecture 1 from the source. For mk + 1 < n <= (m+1)k that step needs Conjecture 2 for a subset of mk + 1 points (the source passes over this too); Corollary 2 of PROOF.md gives it directly.
8. Section 4 and RESULT.md: "all permutations of up to 6 points" in `check_lemmas.py` are run with k = 1 and 2 only (lines 140 to 142).
9. The claim in status.toml: "The source proves this for k <= 3". For k = 2 the source quotes Alon, Füredi and Katchalski; it proves k = 3 and m >= (k-1)^2. STATEMENT.md has it right.

`verify.py`: read line by line by the lead reviewer and by the helper. For each entry it checks that the recorded permutation has exactly the recorded number of linked pairs, by listing all sets of k + 1 points; that no permutation of n points has fewer; and that in every permutation some k points are linked from the left to every right end. Sound. It does not ask for all 15 entries: a shorter true record is accepted with a shorter CLAIM line.

The source (Nakamigawa and Watanabe) was opened by the lead reviewer and by the helper. Conjectures 1 and 2 are quoted word for word; the definitions of k-linked, n_k(v), n_i and t(n, k) agree, with "weakly monotone" in the source. Not opened: Alon, Füredi and Katchalski.

| What | Command | Result |
| --- | --- | --- |
| The helper's program (nothing from this folder) | `uv run python docs/review-d/monotone_linked_pairs_fable_check.py` | 26,512,169 checks, 0 failures, 154 s (helper) and 150 s (lead reviewer), the same count |
| Its wrong variants: Lemma A without (3), and without the position of y; Fact 1 without its hypothesis; R_0 and R_(k-1) alone | part of the same run | each fails, as it should; for k >= 3 there are sets where only a mixed R_t works |
| `verify.py` on 14 wrong records of the lead reviewer: the number for (7, 2) one less; that for (7, 3) changed; a set for (6, 2) with its true number 8, which is not the least; two heights of (7, 2) exchanged; a float; a height twice; a height missing; entries out of order; an entry twice; a truth value; k = n; no heights; a cut file; an empty list | `uv run python problems/monotone_linked_pairs/verify.py <record>` | exit 1 each |
| `verify.py` on an unchanged copy | the same | exit 0 |
| `verify.py` on 16 wrong and 5 right records of the helper | (helper only; the records were not kept) | exit 1 and exit 0 as expected |

Only read: `check_lemmas.py` and `search.py`. Not checked: the steps of section 3 with rows of both kinds have no instance in the program for k >= 5 and few for k = 4 (76 and 285 points), so there they rest on the hand derivation and on the samples for Lemma A; Lemma A for a + b >= 4 only on samples (none for a = 1, b = 4); the "separate program outside this folder" of RESULT.md.

## Dead ends

- Taking the k points greedily on one side only does not work: the leftmost point with k - 1 points for rising sequences can miss right ends of falling ones. The proof needs the mixed sets R_t.
