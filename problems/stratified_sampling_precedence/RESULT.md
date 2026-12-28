# Result: Stratified against simple random sampling in the stochastic precedence order

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

X is the number of items found by stratified sampling, Y the number found by simple random sampling with the arithmetic mean of the rates. The rates are counted once for each sampled item.

- **Written proof, waiting for a review by a different model** (PROOF.md, Theorem 1): if the greatest rate + 2 times the mean rate is at most 3/2, then P(X > Y) >= P(X < Y), with equality only if all rates are equal. If the least rate + 2 times the mean rate is at least 3/2, the reverse holds.
- **What follows** (corollary, same standing): the conjecture of the source holds whenever the mean rate is at most 1/4, whatever the single rates are, and whenever all rates are at most 1/2. Both numbers are the largest ones with this property.
- **Same standing** (Theorem 2): a condition of the form "greatest rate + 2 mean rate <= A" is not enough for any A > 3/2, and "mean rate <= B" is not enough for any B > 1/4.
- **Same standing, and mostly due to others** (Proposition 3 and section 6): for small rates, namely greatest rate + mean rate <= 1/2, the conjecture has a short proof from Darroch's theorem of 1964 and an identity in I. Kleiner, arXiv:2610.10664 (October 2026). Kleiner's own theorem gives a slightly weaker condition. So Theorem 1 goes further from there up to the border 3/2.

Every claim is at novelty level `none`: a chapter of 2006 by two authors of the source was not read (STATEMENT.md).

**Changed on 2026-12-28:** Theorem 1 now has the condition greatest + 2 mean <= 3/2, which the version of 2026-12-27 knew only numerically. It contains the earlier condition greatest + mean <= 1, so the earlier proof was taken out; it is in the history of this folder at commit cefc866. The numbers of Theorem 1, Theorem 2 and Proposition 3 are the same. The earlier Lemmas 4 and 5 are gone, the earlier Lemma 6 is now Lemma 10, and the formulas are numbered afresh.

## How it was checked

Python 3.13 on a cloud machine, 2026-12-28.

| What | Command | Time |
| --- | --- | --- |
| Theorem 1 on seven grids; five examples just above 3/2; all with integers | `uv run python problems/stratified_sampling_precedence/verify.py` | 1 s |
| Every numbered formula and lemma of the proof, from the definitions | `uv run python problems/stratified_sampling_precedence/check_lemmas.py` | 3 s |
| Fourteen wrong variants, all noticed | `... check_lemmas.py --self-test` | 2 s |
| Controls: 3 good, 23 bad | `uv run conjecture-lab check` | |

In check_lemmas.py the integrals and the functions with arctan are computed with floating-point numbers, the rest with fractions. The proof was written by account A and read line by line again on the same model when it was put into this folder. That reading corrected two rounded constants (1.4327 in case I and 1.2049 in case II of the proof of Lemma 9); the inequalities they serve have room to spare.

## Review

None yet by a different model.

## Dead ends

- An earlier note for this folder said that Kleiner's theorem gives the conjecture when the least and the greatest rate add up to at most 1/2. That does not follow: averaging the least and the greatest rate can raise this sum (rates 0, 1/2, 1/2, 1/2). The condition that is kept is greatest rate + mean rate <= 1/2, and the text now says this.
- The averaging step does not prove Theorem 1, because it can make P(X > Y) - P(X < Y) larger: this happens for six rates 1/5 and one rate 9/10.
