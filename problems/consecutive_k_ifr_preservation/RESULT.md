# Result: Which consecutive-type systems preserve an increasing failure rate

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Let N_i be the number of sets of i failed parts with which the system still works, and d the largest i with N_i > 0. The parts have independent lives with the same law, on continuous time.

- **Written proof, reviewed for correctness by account D on another model** (PROOF.md, Theorems 1 and 2): for all n >= k >= 2, in a line and in a circle, the consecutive-k-out-of-n:F system preserves IFR if and only if N_(d-1) <= d N_d. This gives an explicit list of all pairs (n, k). The rule is Conjecture 5 of Cui, Hawkes and Jalali (1995), and the credit for it is theirs. That IFR is lost if N_(d-1) > d N_d was known. The proof of the converse is given here.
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

### Review by account D, 2027-01-01 (model claude-fable-5-2; the proofs were written on Claude Opus)

**Commit read:** 81f0c68d64715f06b74b13c8f17f68e95eaf2f4d. The folder in the checkout (HEAD 43246c66) is the same: `git diff` of the folder against that commit is empty, and PROOF.md has the same SHA-256 (c55d9355...).

**Verdict.** Correctness only; novelty was not judged.

| Result | Verdict |
| --- | --- |
| Theorem 1 (the rule N_(d-1) <= d N_d, all n >= k >= 2, line and circle) | HOLDS |
| Theorem 2 (the list of pairs) | HOLDS |
| Corollary 1 (largest n) | HOLDS, but one printed decimal is wrong (point 1) |
| Theorem 3 and Corollary 2 (2-within system; at most one turn) | HOLDS |
| Corollary 3 (the five conjectures of 1995) | HOLDS as mathematics, for the conjectures as STATEMENT.md quotes them. I could not open the paper, so I did not compare the quotes with it (point 3). |

I found no false or unproved step. I found one wrong number, which is also in `claim` of `status.toml`.

**What I re-derived, place by place.** "By hand" means I worked through every line myself. The program is `consecutive_k_ifr_preservation_fable_own.py`.

| Place in PROOF.md | By hand | By program |
| --- | --- | --- |
| 1. Definitions, 1 <= d <= n - 1 | re-derived | N_0 = 1, N_1 = n, d <= n - 1 on 840 systems |
| 2. Reduction to eta(p) = p h'(p)/h(p) | re-derived (both directions, also R with the value infinity) | not testable; the program uses it as the criterion |
| 3. (1), (2), (3), Lemma 1 | re-derived | (1) from counted critical parts; (3) coefficient by coefficient; Lemma 1 against the exact decision; all systems with n <= 21 |
| 4. Lemma 2, circle with n = k, pi_q(v) = 1, "good" | re-derived | b_i = (m + c) pi_m(v) for n <= 21; pi from listed compositions for k <= 4 |
| 5. (4), (5), (6), (7) | re-derived | k <= 16, v <= 7k + 2, every m |
| 6. Lemma 3 (a), (b), (c) | re-derived | same range |
| 7. Lemma 4, Lemma 5 | re-derived | same range; Lemma 4 with its hypotheses alone, also for v that are not good |
| 8. Lemma 6, G_q falls, the cases q = 1 to 6, the list of good v | re-derived, every polynomial | closed forms for k < 400; the list against the definition of "good" for k <= 16 |
| 9. Proposition, cases q = 1, 2, 3, 4, 5, >= 6 | re-derived, except the expansion of the numerator (11), where I checked only the four factors of the denominator and K_3, K_4 | (11) as an identity on a 40 x 40 grid of (u, w), which fixes it; (i) or (ii) at every step for good v, k <= 16; the Proposition itself in that range |
| 9. Theorems 1 and 2 | re-derived | against exact decisions: all 2^n sets for n <= 21 (420 systems); counts part by part for k <= 24, n <= 8k (4,232 systems) and for 25 <= k <= 40, n <= 5k + 1 (4,224 systems) |
| 10. Corollary 1 | re-derived: "3k iff k <= 14", and the argument for large k | largest n for k <= 24 (among n <= 8k) and k <= 40 (among n <= 5k + 1); k = 100 from the definition: L(305) and C(319) keep IFR, L(306) and C(320) lose it; formula values 305, 319, 3054, 3184; the two roots to six places |
| 10a. Corollary 3 | re-derived | conjectures 1 to 5 for k <= 24 and q <= 8; circles with q = 4, 5 for k <= 40; C(40,13), C(41,13), C(42,13) keep IFR, C(43,13) and C(53,13) lose it |
| 11. N_i, (12), (13), Lemma 7, Lemma 8, Theorem 3, the argument with Descartes' rule | re-derived | N_i formulas, g convex at the integers, b_i rises then falls, at most one turn (exact signs of Q between its roots): n <= 21; Theorem 3 in numbers for k <= 24, n <= 8k |
| 11. Corollary 2 | re-derived, also D = log_2 k + O(1) | largest n for k <= 24; the examples for k = 2, 3, 10, 100 from the formula |

How the program decides. For n <= 21 it takes all 2^n sets of failed parts and tests them window by window. It builds h(p) and Q = (h' + p h'')h - p h'^2 with integer coefficients. It decides "Q <= 0 on (0,1)" with a Sturm chain over the integers. For larger n it counts N_i with recurrences of its own; these agree with the counts from all sets for every n <= 21. There it decides in z = (1-p)/p: IFR is kept if every coefficient of W = (1+z)M'^2 - (M' + (1+z)M'')M is >= 0, and lost if W < 0 at some z = 2^e. This second test agrees with the Sturm chain on all 840 small systems. It decided every larger system. Twenty-three boundary cases with n up to 70 were also decided by the Sturm chain, among them L(42,14), L(43,14), L(46,15), L(47,15), C(49,12) (equality N_(d-1) = d N_d), C(50,12), C(40,13), C(43,13), C(53,13). No floats are used for any decision.

**The places of the hand-off note, in its order.**
1. Conjecture 5, all n >= k >= 2: the proof (sections 2 to 9) holds. Checked as above.
2. The list of all pairs: Theorem 2 and Corollary 1 hold. One decimal is wrong (point 1).
3. Conjectures 1, 3, 4 and the first half of 2: follow from Theorem 2, Lemma 5 and the monotone G_q. Hold.
4. Second half of 2: for every k >= 2, G_3(k-1) = 16k + 12/(k+2) <= 20k, so C(3k+1, k) keeps IFR. My program confirms it for 13 <= k <= 40, with counts part by part and an exact decision. Whether this contradicts the printed conjecture depends on the paper's wording (point 3).
5. The 2-within system: Theorem 3 and Corollary 2 hold.
6. "CI checks 3,840 systems": verify.py runs and prints the claim. My own table agrees with result.json on all 3,840 entries; 1,099 keep IFR.

**What I only read.** check_lemmas.py: lines 430 to 498 (Corollary 3), the rest not. search.py: not read. Both were run. verify.py: read in full. Its two tests are sound: null is accepted only if c_i/N_i does not decrease, a witness only if C'M - CM' < 0 there.

**What I did not check.**
- The text of the paper of 1995. The publisher's page gave me the abstract only. So I did not compare the five conjectures, the notation n = kq - r for a circle, the definition of q(k,r), or the lists for k = 4 and 5 with the source. No other source was opened either.
- Anything by program beyond k = 40, and beyond n = 8k or 5k + 1. For all k the results rest on the written proof.
- The statements O(1) by program, apart from bounded deviations for k up to 1600 from the formula.
- `make check`, `conjecture-lab check` and CI. I ran only the tests of this folder.
- Novelty and the literature record.

**Sources opened.** Cambridge Core, abstract page of doi:10.1017/S0269964800003818 (abstract only; the PDF link returns the same page). The OpenAlex and Crossref records of that DOI. Two web searches for an open copy found none.

**Wrong records tried** (`wrong_records.py`, 47 records, none from controls/). The two unchanged ones were accepted. All 45 wrong ones were refused. They were: nearest misses turned round, in the whole record and alone (C(43,13) kept, C(42,13) and C(40,13) lost, C(49,12) lost with z = 1 and z = 2^200, C(50,12) kept, L(47,15) kept, L(42,14) lost, L(9,2) and C(12,2) kept, C(11,2) lost, three for the 2-within system); witnesses at which the rate does not fall; witnesses as string, list, dict, float, NaN, Infinity, 1.6e1; null written as "", 0.0, [null], false; k as a string; unknown system or shape; a list moved by one place in either direction; the list of k = 3 under k = 4; a family given twice; families under the wrong system or shape; a list that is too long; one more null at the end; a dict or a string in place of the list; an empty file; a list read backwards; answers repeated with period k.

**Errors, gaps and wording points.**
1. Error in a printed number. sigma = 0.816567..., so 4 - sigma = 3.18343..., not "3.1835...". The wrong value is in PROOF.md (Corollary 1, line 44), in RESULT.md (line 10) and in `claim` of `status.toml`. In section 10a, "(1 - sigma)k = 0.1835...k" should be 0.1834.... STATEMENT.md says "about 3.184k"; rounded it is 3.183k. The formula (4 - sigma)k + O(1) is right, and so are the values 319 and 3184. No theorem depends on the decimal. check_lemmas.py (lines 401 to 404) tests each root only to within 0.0001, so it does not notice; its comment repeats 3.1835.
2. Wording. "tau = 0.9457..." is a rounding: tau = 0.945668.... The other decimals are cut off, not rounded. "3.0543..." is right.
3. Not compared with the source. Claim (2), "false as printed", needs two things from the paper: that a circle is written n = kq - r, and that q(k,r) means "lost for all q >= q(k,r)". With n = kq + r, or with "q > q(k,r)", the printed bound 4 for k >= 13 would be true. The folder's reading makes conjecture 1 and the first half of 2 sharp, which speaks for it. I could not confirm it. STATEMENT.md should quote the two defining sentences of the paper with their page.
4. Wording. (11) has no derivation in the text. It is an identity and my program confirms it. A line saying how it was obtained would help a reader.
5. Note, not a gap. "Largest n" in Corollaries 1 and 2 is confirmed by program only among n <= 8k. That no larger n keeps IFR rests on Lemma 5 and section 8, which I re-derived.

**Commands** (from the checkout, 2027-01-01, with other reviews running on the same machine).

| Command | Outcome | Time |
| --- | --- | --- |
| `uv run --no-sync python <out>/consecutive_k_ifr_preservation_fable_own.py problems/consecutive_k_ifr_preservation/result.json` | OK: 577,831 checks; 7 wrong variants all noticed; 3 findings on printed decimals (points 1, 2) | 31 s |
| `uv run --no-sync python <out>/wrong_records.py problems/consecutive_k_ifr_preservation <out>/wrong_records` | 47 records, 0 not as expected | 3 s |
| `uv run --no-sync python problems/consecutive_k_ifr_preservation/verify.py` | exit 0, prints the claim (3840 systems, 1099) | 1 s |
| `uv run --no-sync python problems/consecutive_k_ifr_preservation/check_lemmas.py` | exit 0, 12 lines "ok" | 6 s |
| `... check_lemmas.py --self-test` | 19 lines "noticed" | 2 s |
| `PYTHONDONTWRITEBYTECODE=1 uv run --no-sync pytest -p no:cacheprovider -q problems/consecutive_k_ifr_preservation` | 44 passed | 9 s |

The wrong variants in my program: the rule with < in place of <=; the line bound for q = 3 with +3 in place of +4 (noticed at L(46,15)); 4k + 1 up to k = 13 (noticed at C(53,13)); Theorem 3 for a line with the circle's product; Corollary 2 with D + 1; conjecture 2 as printed (noticed at k = 13); a circle counted like a line.

One observation of RESULT.md, also checked: for the consecutive-k system with k <= 13 and n <= 8k, b_i rises and then falls in all 1,284 systems. This is not a claim of the folder.

**How this review was run.** The session of account D that kept the branch was on `claude-opus-5-6`, the author's model family, when this round of reviews was ordered, so it did not review. A separate session on `claude-fable-5-2`, which reported that id itself before it began, worked alone from the files and wrote everything above; it changed nothing in the repository. The coordinating session ran the reviewer's program again with result.json (exit code 0, the same count of checks), and computed the root sigma of (1 + t)^4 = 20 t^3 again by bisection with fractions: sigma = 0.816567..., so 4 - sigma = 3.18343..., as the reviewer says, copied the reviewer's program to `docs/review-d/consecutive_k_ifr_preservation_fable_own.py` (the programs that make the wrong records are not in the repository), changed the words "not yet reviewed" in the records, and set `reviewed_commit` to 81f0c68d64715f06b74b13c8f17f68e95eaf2f4d, the last commit that changed PROOF.md. Paths in the text above that name the reviewer's output folder mean that program.

## Dead ends

- The short proof for the second family (the numbers g_i = (i + 1) N_(i+1)/N_i are convex) does not work for the first one: there g_i = n - i for i < k - 1, and then it drops.
