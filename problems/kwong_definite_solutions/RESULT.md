# Result: Kwong's constants for definite solutions of A^2 X + X A^2 + t A X A = B

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

Written proof with two certificates, waiting for a review (PROOF.md). s_n is the least positive zero of the polynomial A_n(-s) that counts the alternating sign matrices of order n by their entries -1.

- **Theorem 1:** t_n = 2 + s_n for every n >= 3, and s_n is strictly decreasing. For n <= 14 it rests on the certificate of verify.py, for n >= 15 on the one of verify_chain.py.
- **Theorem 2:** n^2 (t_n - 2) tends to pi^2. That t_n tends to 2 also follows from a result of Bhatia and Drissi (2005), as it is described to us.
- **Theorem 3:** for -2 < t <= t_n, X is positive definite if and only if no eigenvector of A is in the null space of B. Kwong and Dever (1990) call this open for t > 2 and n > 3. But a theorem that they cite from Kwong (1988) implies it as printed, and that paper was not read.
- **Theorem 4:** for c >= 1 and n >= 3 the kernel 1/(x^2 + 2c xy + y^2) is totally positive of order n if and only if 2c <= 2 + s_n. For |c| <= 1 the order was known (T. Simon 2014 and 2016).

| n | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- |
| t_n | 8 | 4 | 3.02048506 | 2.62120329 | 2.41771664 | 2.29972482 |

| n | 9 | 10 | 11 | 12 | 13 | 14 |
| --- | --- | --- | --- | --- | --- | --- |
| t_n | 2.22520692 | 2.17517232 | 2.13998364 | 2.11431831 | 2.09503984 | 2.08020232 |

From n = 5 on the last digit is cut off, not rounded. t_3 and t_4 are Kwong's and Dever's. Their upper bounds for n = 5 to 8 (1990), 3.02048507, 2.62120330, 2.41771665 and 2.29972483, are these values rounded up to eight decimals. So the upper bounds for n <= 8 were known, and this folder adds that they are sharp.

Every claim is at novelty level `none`: the usual review databases were searched only in part, and two papers that matter were not read (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2027-01-01.

| What | Command | Time |
| --- | --- | --- |
| The certificate for 3 <= n <= 14 from the alternating sign matrices, and the matrices for n <= 8 | `uv run python problems/kwong_definite_solutions/verify.py` | 15 s |
| The bounds for 15 <= n <= 99 and for all n >= 100 | `uv run python problems/kwong_definite_solutions/verify_chain.py` | 5 s |
| The lemmas against the definitions, with fractions or 80 digits (list in PROOF.md, section 14) | `uv run python problems/kwong_definite_solutions/check_lemmas.py` | 7 s |
| Ten wrong variants, all noticed | `... check_lemmas.py --self-test` | 3 s |
| Controls | `uv run conjecture-lab check` | |

Both verify scripts use whole numbers and fractions only, and both run in CI. search.py finds the same 12 zeros in another way, from determinants of derivatives and not from alternating sign matrices.

Outside CI, 2027-01-01: the certificate of section 5 also holds for n = 15 (71 s, with the functions of verify.py). So the two methods agree at one order where both work.

The proof was written by account A. On 2026-12-31 a second reader of the same account derived every step again and repeated both computations with own programs. This is not the review that the lab asks for.

The places to attack first: the indices in PROOF.md, sections 10 to 12 (which k are known at which stage); Lemma 3, where determinants for distinct points go over to merged points, and the exact form of Schoenberg's theorem (order 2l + 2 for cos^(2l)); the estimates in section 12 between the stages n + 6 and N + 6; and the step at t = t_n in section 13.

## Review

None yet.

## Dead ends

- To show that all polynomials e_(n,k) with k >= 1 are positive on [0, s_n] for every n: no proof found. The proof for n >= 15 does not use them.
- To show α_k <= (k+1)T and b_k <= k(k+1)/4 at every stage of the chain (PROOF.md, section 14), which would shorten section 11: true in all tests. It would follow if e_k and α_k did not decrease in k. That is open.
- The bounds of section 11 fail for n <= 14, and those of section 12 with η = 21/25 fail for N = 70 (they still work for N = 80).
