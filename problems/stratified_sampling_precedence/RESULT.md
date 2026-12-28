# Result: Stratified against simple random sampling in the stochastic precedence order

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

X is the number of items found by stratified sampling, Y the number found by simple random sampling with the arithmetic mean of the rates. The rates are counted once for each sampled item.

- **Written proof, waiting for a review by a different model** (PROOF.md, Theorem 1): if no rate exceeds 1 minus the mean rate, then P(X > Y) >= P(X < Y), with equality only if all rates are equal. If no rate is below 1 minus the mean rate, the reverse holds. So the conjecture of the source holds whenever all rates are at most 1/2, and 1/2 is the largest constant with this property.
- **Same standing** (Theorem 2): a condition of the form "greatest rate + 2 mean rate <= A" cannot be enough for A > 3/2, and "mean rate <= B" cannot be enough for B > 1/4.
- **Same standing, and mostly due to others** (Proposition 3 and section 5): for small rates, namely greatest rate + mean rate <= 1/2, the conjecture has a short proof from Darroch's theorem of 1964 and an identity in I. Kleiner, arXiv:2610.10664 (October 2026). Kleiner's own theorem gives a slightly weaker condition. So the part of Theorem 1 that goes further is the range up to 1, with the best constant 1/2.
- **Only numerical, not proved:** "greatest rate + 2 mean rate <= 3/2" was enough in every case computed. In CI these are all rates on seven grids with 2 to 8 rates.

Every claim is at novelty level `none`: a chapter of 2006 by two authors of the source was not read (STATEMENT.md).

## How it was checked

Python 3.13 on a cloud machine, 2026-12-27.

| What | Command | Time |
| --- | --- | --- |
| Theorem 1 and the numerical condition on seven grids; five examples just above 3/2; all with integers | `uv run python problems/stratified_sampling_precedence/verify.py` | 1 s |
| Every numbered formula of the proof, from the definitions | `uv run python problems/stratified_sampling_precedence/check_lemmas.py` | 3 s |
| Nine wrong variants, all noticed | `... check_lemmas.py --self-test` | 3 s |
| Controls: 3 good, 23 bad | `uv run conjecture-lab check` | |

Outside CI, and with no file here: the condition greatest + 2 mean <= 3/2 held in 233,046 further cases with 2 to 20 rates that are multiples of 1/24 and take only a low value, a high value and 0. The proof was written by account A and read line by line again on the same model when this folder was made.

## Review

None yet by a different model.

## Dead ends

- An earlier note for this folder said that Kleiner's theorem gives the conjecture when the least and the greatest rate add up to at most 1/2. That does not follow: averaging the least and the greatest rate can raise this sum (rates 0, 1/2, 1/2, 1/2). The condition that is kept is greatest rate + mean rate <= 1/2, and the text now says this.
- The averaging step does not prove the condition greatest + 2 mean <= 3/2, because it can make P(X > Y) - P(X < Y) larger when the least and the greatest rate add up to more than 1.
