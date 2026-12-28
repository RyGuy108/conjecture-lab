# Result: Odd dominating sets of complements of cycle powers

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proofs, reviewed for correctness by account D on another model (Review below)** (PROOF.md):
  - Theorem A: all odd dominating sets of the complement of C_n^k, and the least size for all n and k. It proves Conjecture 1 of Caro, Klostermeyer and Goldwasser (2001) and answers their Problem 1.
  - Theorem B: graphs for which the odd domination numbers of the graph and its complement add up to 2n - 3, for every even n >= 6, and to 2n, for every odd n >= 5 (Problem 7 of 2001, Problem 4 of 2003).
  - Theorem C: which complements of cycle powers have a connected odd dominating set (the three problems of section 4 of the paper of 2005). **Dylan Ireland had this first,** on 24 December 2026 (https://github.com/dylanireland/connected-odd-domination-cycles), with the same exceptions; the proof here is from 27 December and was written without knowledge of that one (STATEMENT.md).
  - Theorem D: the period divides 2k(k + 1), and a sequence with this period exists (Problem 2 of 2003).
- **Not ours:** Theorem C, see above; the upper bounds 2n and, for even n >= 6, 2n - 3 for the sum are Theorem 11 of Caro and Klostermeyer (2003).
- **By program, in CI:** the least sizes and the existence of connected sets for n <= 16, the sums for orders 5 to 13, and the periods for k <= 5, all by going through every set.

Every claim is at novelty level `none`: a thesis on the subject was not read, and Google Scholar, MathSciNet and zbMATH were not searched (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| Least sizes, connected sets, sums and periods for small orders, by listing all sets | `uv run python problems/odd_domination_cycle_powers/verify.py` | under 1 s |
| The steps of the proofs, from the definitions, for larger orders | `uv run python problems/odd_domination_cycle_powers/check_lemmas.py` | 1 s |
| Six wrong variants, all noticed | `... check_lemmas.py --self-test` | under 1 s |
| Controls: 3 good, 28 bad | `uv run conjecture-lab check` | |

Outside this folder two separate programs compared Theorem A with a direct computation for n <= 60 and Theorem C for n <= 130, and found the largest sum over all graphs with at most 8 vertices. The proofs were written by account A and read twice line by line on the same model.

## Review

**PROOF.md changed after the review below (2026-12-28, account A), and the change has not been reviewed:** section 6 has a proof that the least period is the order of the polynomial, and a new remark with an odd dominating set that has the period 2k(k + 1); section 0 has the bound of the source for n >= 6 only; the remark in section 3 says what the source says; the letters in (b2) and the list in section 7 are clearer. No theorem changed.

### Review by account D, 2026-12-28 (PROOF.md, every section)

Reviewer: account D on `claude-fable-5-2`, with one helper on the same model. The author is account A on another model. The reviewer re-derived every section by hand, read the three sources (two whole in their text, the third in the scanned pages that hold formula (b), Theorems 11 and 12 and the problems), wrote a program of his own, read `verify.py` line by line and fed it 12 records of his own. The helper re-derived the proof separately, wrote a second program and made 50 records; the reviewer ran both again and checked each of the helper's findings against the text before taking it over. This is a review of correctness, not of novelty.

Commit read: eda3cb0d33a6cbc8a091a15b08db3ef3dc274679, which is the `reviewed_commit`. PROOF.md is unchanged by this review. No receipt: the status stays `partial`.

**Verdict: the proofs hold.** No error was found in sections 1 and 2, Theorems A to D, the Corollary or Lemmas 1 to 3. Item 1 below is a sentence without a reason, and item 2 a statement of the records that goes one step beyond Theorem D; both are true. The other items are wording and what the records say about the sources.

| Statement | By hand | By the two programs, whole numbers only, nothing taken from this folder |
| --- | --- | --- |
| Section 1, formula (1) | yes: the neighbourhood of 0 in the cycle power is x^(-k) A, and S J = \|S\| J | 3,590 checks of the helper's program; with \|D\| in place of \|D\| + 1 it fails |
| Section 2: the multiplicity of the root 1 in A, o_z(A), o_z(B), that B divides x^n + 1, and (2) | each step: o_1(A) = 2^t + 1 - 1; v2(e) = min(s, t), so min(o_z(A), 2^s) = min(o_z(B), 2^s); o_z(B) <= 2^s; the dimension d + e - 1 | the multiplicities and (2), 70,460 checks of the helper's program; in the reviewer's program the number of odd dominating sets is 2^(d+e-2) in case (i) and 2^(d+e-1) in case (ii) |
| Theorem A (i), with the sizes | each step: w = a(e - b) + b(d - a), n/(de) odd, the three cases of b for odd n | all odd dominating sets, found from the definition by elimination and listed, for 948 of the 961 pairs (n, k) with n <= 64 (the other 13 have more than 2^20 sets; 11 of them are the perfect matchings n = 2k + 2 with n >= 44): sizes odd, least size as stated; n/max(d, e) for even n fails for 18 pairs; n/min(d, e) and "<" in place of "<=" fail |
| Theorem A (ii): D_0 B = J, all sets have n/2 elements | each step: D_0 (1 + x^e) = J and (1 + x^d)/(1 + x) has d terms; o_1(D) = 2^s - 1 - 2^t >= 1; 1 + x^(de) = C B with C(1) = 1 | D_0 is odd dominating and every set has n/2 elements, for the same (n, k) |
| Corollary (Conjecture 1 of [CKG]) | yes | n odd, n <= 64 |
| Theorem C, n odd, and (a) | each step, with e = 2 and n = 2k + 4 | the set of the proof is odd dominating and connected, n <= 120 |
| Theorem C (b1) | each step: T_i is joined to T_(i+m+1), ..., T_(i+m+c) | the same |
| Theorem C (b2) | each step: the three values of u; two steps lead from (c, i) to (c', i + u - 1); the walk 0, e + 1, 2, 0 | the same |
| Theorem C (b3), with (24, 9) and the eight patterns | each pattern written out from D_0 + P; the gaps of at least two zeros counted round the circle: three for the first two, one for the other six; n/24 components | the patterns, bit by bit; all odd dominating sets of the excepted pairs; one bit changed fails |
| Theorem C, the statement | from (a) to (b3) | a connected odd dominating set exists exactly as stated for every (n, k) with n <= 64 but (60, 20) by the reviewer's program, from all sets, and for n <= 120 by the helper's; without the exception (24, 9), and with k = n/2 - 2 only, it fails |
| Lemma 1 | yes | all graphs with even degrees of the orders 3, 5, 7 |
| Lemma 2 | each step: the range of A(H), the sets of G and of co-G | the same graphs, every vertex u |
| Lemma 3 | each step, with the kernel through H* | 3,000 random graphs |
| The kernels for C_5 and C_7; the sets T | every row named in the text; T = {0, 1, 4} and {0, 3, 4} at every vertex, also at the s_i and l_i | F_r, G_r and the graphs with the twin for r <= 30 (orders up to 68): least sizes h and h for odd order, h and h - 3 + 2 for even order, by elimination |
| Theorem B | from the lemmas; that the sums are largest is taken from [CK] (item 3) | all graphs with at most 6 vertices: the largest sums are 2, 3, 4, 6, 10, 9 |
| Theorem D, that the period divides 2k(k + 1) | yes: every root of f has multiplicity 2^(t+1) in 1 + x^(2KL) | all starts for k <= 5; k <= 14 for the start 1, 0, ..., 0 |
| Theorem D, the least period | the count for N = 2^a N' is right; the first sentence is item 1 | the least period is 2k(k + 1) for k <= 14; k(k + 1) fails |

Errors and gaps. None of them changes a theorem.

1. Section 6, second paragraph: "The sequence that starts with 1 and 2k zeros has as its least period the least N such that f divides 1 + x^N." No reason and no source is given. It is the known fact that the sequence 0, ..., 0, 1 has the order of the polynomial as its least period, read backwards: f is its own reciprocal, and the recurrence can be run in both directions because the constant term of f is 1. The rest of the paragraph is complete.
2. RESULT.md ("Theorem D: the largest period is 2k(k + 1) (Problem 2 of 2003)") and the claim in `status.toml` ("The largest period of such a set is 2k(k + 1)"). Problem 2 asks whether p(D) <= 2k(k + 1) for an odd dominating set D, and Theorem D answers that. That the value is reached by an odd dominating set is not shown in PROOF.md: Theorem D speaks of sequences. It is true for n = 2k(k + 1). The sequence D with the start 1, 0, ..., 0 has D A (1 + x) = 0, so D A is 0 or J. If D A = 0, then by (2) D = P + Q with P of period L and Q of period K, so D has the period KL, which is less than its least period. So D A = J, and as v2(n) > v2(K), part (ii) of Theorem A says that D is odd dominating. The reviewer's program confirms it for k <= 14.
3. Section 0, after Theorem B: "2n - 3 for even n is Theorem 11 of [CK]". The source prints the bound for all even n. It fails for n = 2 (K_2 and its complement: 1 + 2 = 3) and n = 4 (two disjoint edges and the 4-cycle: 2 + 4 = 6). In the printed proof the case that one of the two numbers is n gives n + n/2, which is at most 2n - 3 only for n >= 6. Theorem B is stated for n >= 6 and is not touched; STATEMENT.md and the claim repeat the bound without the condition. The reviewer read the proof in the source and did not check it.
4. Section 3, Remark: "[CKG] says, before its Theorem 12, that G(n, k) with n even has no odd dominating set of odd size." The sentence stands in the proof of Theorem 12 (p. 127), where n is a power of 2 by assumption. So the source does not make the general statement that the Remark corrects.
5. Section 0, after Theorem C: "k = 3 is an exception only for n = 10 or 12, and k = 4 for n = 12 or 14". These are the only n with k = n/2 - 2 or n/2 - 3, and none of them is an exception. "could be an exception" is meant.
6. Section 4, (b2): the letter c stands for (n - 2K)/(2e) in (b) and (b1), and for an element of C in (b2).
7. claims.toml, `small_powers`, and the CLAIM line of `verify.py`: "least odd dominating sets ..., as (n, k, size, one is connected)". `verify.py` tests whether some odd dominating set of any size induces a connected graph, which is what Theorem C is about. For (9, 3), (12, 4), (15, 5) and (15, 6) the record says yes, and no odd dominating set of least size is connected there. The numbers are right; the words say something else.
8. Section 7: "Lemmas 1 to 3, the vector y and the sums for all orders up to 44". `check_lemmas.py` tests the conclusions of the lemmas on the graphs F_r and G_r, which it takes from `search.py`, and on three cycles. The statements of Lemmas 1 to 3 for other graphs are not tested there.
9. STATEMENT.md, "What is known" and Target screen ("nothing for general k with common factors"). [CKG] has more: Theorem 1 (the value is n if and only if gcd(n, k(k + 1)) = 1), Proposition 9 (an odd dominating set of n/d elements for a suitable d, and the value n/(k + 1) if k + 1 divides n and n is odd), Proposition 10 (the value n/k if gcd(n, k(k + 1)) = k and n is odd), Fact 11 (all n for k = 3) and Theorem 12 (n/2 for n a power of 2). [CKY] has Theorems 6 and 7 (a connected odd dominating set for odd n, for n = 2 mod 4, for k = 1 and 2, and two further families). claims.toml names only the conjecture and the questions as what was there before. All of these agree with Theorems A and C.

`verify.py`: read line by line. It lists all sets of vertices for each recorded (n, k) and each recorded graph, and follows every start of the recurrence. Sound. It accepts a shorter true record (the entries with n = 16 left out, or fewer periods); its CLAIM lines are then shorter. See item 7 for the meaning of "connected".

The sources: [CKG] and [CKY] were read whole by the reviewer in their text. Conjecture 1, Problems 1 and 7 of [CKG] and the three problems of section 4 of [CKY] are as STATEMENT.md gives them; (16, 5), (16, 6) and (24, 10) are the pairs that [CKY] reports without a connected set, and Theorem C agrees. Of [CK], a scan, the reviewer read pp. 71, 76 to 78, 81 and 82: formula (b) is the recurrence of Theorem D, and Problems 1, 2 and 4 are as quoted. The example in Problem 2 of [CK] lists 13 vertices for a set "of size 12"; without the vertex 14 it is the odd dominating set that the start 0111010 gives. Not opened: the thesis that STATEMENT.md names as not read, and the other works cited there. None is used in the proof.

| What | Command | Result |
| --- | --- | --- |
| The reviewer's program | `uv run python docs/review-d/odd_domination_cycle_powers_fable_sets.py 64` | 7,270 checks, 0 failures, 55 s |
| The helper's program, with nine wrong variants that must fail | `uv run python docs/review-d/odd_domination_cycle_powers_fable_check.py` | 229,001 checks, 0 failures, 41 s; all nine noticed |
| `verify.py` on 10 wrong records of the reviewer: least size 6 for (12, 3); a connected set for (16, 5); least size n for (9, 2); period 48 for k = 3; a period for k = 6; the two least sizes of a pair changed with the sum kept; an edge of a pair left out; a float; 0 for false; two entries exchanged | `uv run python problems/odd_domination_cycle_powers/verify.py <record>` | exit 1 each |
| `verify.py` on an unchanged copy and on a true record without n = 16 | the same | exit 0 each |
| `verify.py` on the helper's 50 records | the same | 43 wrong ones exit 1; 7 true ones exit 0 |

Read in part: `check_lemmas.py` (sections 5 and 6). Not read: `search.py`, `test_problem.py`, the controls. Not checked: for n above 120 (Theorem C), above 64 (Theorem A) and for orders above 68 (Theorem B) the statements rest on the hand derivation; the proof of Theorem 11 of [CK]; Sutner's theorem, which is quoted.

## Dead ends

- For even n the sum 2n - 4 was the aim at first; the families found reach the bound 2n - 3, so no separate family for 2n - 4 is given.
