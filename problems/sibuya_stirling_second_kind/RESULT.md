# Result: Sibuya's 1988 ratio conjecture for Stirling numbers of the second kind

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, not reviewed by a different model or a person** (PROOF.md): for every n >= 3 the sequence (m-1)^2/(n-m+1) * S(n,m)/S(n,m-1), m = 2, ..., n, is strictly decreasing. This is (3.5) of
  Sibuya (1988), for all n.
- **By program, in CI:** the same for 3 <= n <= 300, and the twelve finite cases that the proof leaves over.

It is not claimed as new. The proof rests on an inequality of Gy (2026), for which PROOF.md includes a short proof taken from a public repository; what is added is Lemma 4 and the reduction to it.
The statement sharpens Sibuya's own (3.2) by the factor m^2/(m^2-1).

## How it was checked

- `uv run python problems/sibuya_stirling_second_kind/verify.py` (0.1 s): recurrence for S(n,m), all 2 <= m < n <= 300, the finite cases with both sides, and the list of the nine pairs (n,m) where the ratio bound of the proof fails.
  Controls: 2 good, 15 bad. search.py, which wrote the record, computes S(n,m) from differences of powers instead.
- `uv run python problems/sibuya_stirling_second_kind/check_lemmas.py` (0.2 s): every displayed formula of PROOF.md, with S(n,m) from set partitions listed one by one (n <= 9) and from inclusion and exclusion (n <= 72). A test shows that
  it notices f being one percent too large.
- `python3 offci/second_program.py 350` (4 s, 2026-12-26): a program written from the statement alone by a second agent of the same model before it opened the proof: 60726 pairs, no failure. The least quotient of the two sides there is
  1.0019..., at (n, m) = (350, 349).
- The same agent then read PROOF.md line by line and recomputed (7) and all tables: no error found, twelve remarks on wording, all taken up. An agent of the same model is no review in the sense of METHOD.md, section 7.

## Review

None yet. It needs a different model or a person. Steps to attack first: the order of the two replacements in Lemma 4 when f(m-1, d+1) < 0, the identity (7), and the prefix-sum argument in Lemma 1.

## Dead ends

- Gy's own bound, S(n,m) > S(n,m+1) (2m-n)(m+1)/(2(n-m)), which suffices for (3.2), is below f by (m + 2d - d/m^2)/(2(d+1))
  (d = n-m, for the ratio R(m,d) of PROOF.md), so it does not give (3.5) from his (2.4).
- R > f with (5) alone cannot give all of (3.5): it fails at (n,m) = (3,2), (4,2), ..., (9,2), (4,3), (5,3).

## Possible continuations (nothing done)

- The largest c(n,m) for which S(n,m)^2 >= c S(n,m-1) S(n,m+1) has a proof of this kind; the q-analogue, since Gy states his inequality for q-Stirling numbers; the same for h_{n-m} of other log-concave sequences.
