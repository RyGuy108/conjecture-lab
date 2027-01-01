# Result: Which consecutive-type systems preserve an increasing failure rate

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Let N_i be the number of sets of i failed parts with which the system still works, and d the largest i with N_i > 0. The parts have independent lives with the same law, on continuous time.

- **Written proof, waiting for a review by a different model** (PROOF.md, Theorems 1 and 2): for all n >= k >= 2, in a line and in a circle, the consecutive-k-out-of-n:F system preserves IFR if and only if N_(d-1) <= d N_d. This gives an explicit list of all pairs (n, k). The rule is Conjecture 5 of Cui, Hawkes and Jalali (1995), and the credit for it is theirs. That IFR is lost if N_(d-1) > d N_d was known. The proof of the converse is given here.
- **Same standing** (Corollary 1): the largest n with IFR preserved. In a line it is 8 for k = 2, 3k for 3 <= k <= 14, and 3.0543...k + O(1) for large k; in a circle 11 for k = 2, 4k + 1 for 3 <= k <= 12, and 3.1835...k + O(1) for large k.
- **Same standing** (Corollary 3): the five conjectures on p. 225 of the paper of 1995. Numbers 1, 3, 4 and 5 are true. Number 2 is true in its first half. Its second half is false as printed: for every k >= 13 the circle with n = 3k + 1 parts preserves IFR. The smallest example has n = 40 and k = 13. With 5 in place of 4 the second half is true.
- **Same standing** (Theorem 3, Corollary 2): the same rule holds for the 2-within-consecutive-k-out-of-n:F system. If the parts have exponential lives, its failure rate increases for ever or has exactly one turn, from increasing to decreasing. The largest n with IFR preserved is k log_2 k + O(k).
- **By program, in CI:** the answer for all 3,840 systems with 2 <= k <= 16 and k <= n <= 8k, from the definition of the systems. IFR is preserved for 1,099 of them. For each of the other 2,741 the record holds a point at which the failure rate falls when the parts are exponential. The circles with n = 3k + 1 for k = 13 to 16 are among the 1,099.

**What could change this picture.** The full texts of the papers of 1990, 2002 and 2011 and the book of Chang, Cui and Hwang (2000) were not read (STATEMENT.md). One of them may hold an earlier proof. Every claim is at novelty level `none`.

## How it was checked

Python 3.13 on a cloud machine, 2026-12-28, and check_lemmas.py again on 2026-12-31 with Corollary 3.

| What | Command | Time |
| --- | --- | --- |
| All systems with k <= 16 and n <= 8k: numbers N_i by reading the parts one by one, for n <= 10 also from all 2^n sets; then an exact test of the failure rate | `uv run python problems/consecutive_k_ifr_preservation/verify.py` | 1 s |
| Formulas (1) to (15), every lemma, the Proposition, the theorems and the corollaries on small cases, from the definitions | `uv run python problems/consecutive_k_ifr_preservation/check_lemmas.py` | 8 s |
| Nineteen wrong variants, all noticed; one of them is Conjecture 2 as printed | `... check_lemmas.py --self-test` | 2 s |
| Controls: 4 good, 35 bad | `uv run conjecture-lab check` | |

search.py writes the record from the lists of Theorems 2 and 3 and from binomial formulas for N_i. verify.py uses neither.

Before the folder was made, two sets of programs that are not in this folder were run, the second one written separately from the first:

- All sets of failed parts for k <= 7 and n <= 13 (n <= 15 for k = 6 and 7): the numbers b_i and the list of Theorem 2. Exact values of b_i for 3,546 more systems with k <= 30. For the second family, 12,844 systems with k < 40 and n <= 9k + 4. No mismatch.
- All sets for 200 systems with n <= 13 of all four kinds, with the exact sign of the derivative of the failure rate, and 1,556 pairs (n, k) with k <= 25 in a line and in a circle. No mismatch.

The proof was written by account A and read again line by line twice, by the same model. All small results quoted from the papers of 1990 and 2002 agree with the list, and so do the complete lists for k = 4 and 5 in the paper of 1995. Corollary 3 was added on 2026-12-31, after that paper had been read in full.

## Observations without a proof

- For the consecutive-k-out-of-n:F system the mean number b_i of critical parts (PROOF.md, section 3) first rises and then falls, or only rises, for all k <= 13 and n <= 8k, in a line and in a circle. If this is always so, the argument in section 11 of PROOF.md shows that the failure rate with exponential parts has at most one turn.
- In the notation of section 4 of PROOF.md, 1/pi_m(v) is convex in m, as long as pi_m(v) > 0, in the same range (`search.py --shape`, 1 s).

## Review

None yet by a different model.

## Dead ends

- The short proof for the second family (the numbers g_i = (i + 1) N_(i+1)/N_i are convex) does not work for the first one: there g_i = n - i for i < k - 1, and then it drops.
