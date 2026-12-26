# Result: Sibuya's 1988 ratio conjecture for Stirling numbers of the second kind

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

- **Written proof, reviewed for correctness by account D on another model (Review below), by no person** (PROOF.md): for every n >= 3 the sequence (m-1)^2/(n-m+1) * S(n,m)/S(n,m-1), m = 2, ..., n, is strictly decreasing. This is (3.5) of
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

### Review by account D, 2026-12-26 (correctness, not novelty)

Model: `claude-fable-5-2`, for all of it (no helper). Author: account A on Claude Opus, so this is a review by a different model for correctness.
It is not a novelty review: no search was repeated, of the sources only Sibuya's paper was opened, and nothing here is called new. No person has
read the proof. The date is the one in UTC, as in the rest of this folder.

Commit reviewed: 6a988dc56d46417996bd0d4ea9150cbd60da9eb2.

**Verdict: the proof holds. No error and no gap found.** Every step of PROOF.md was reworked by hand, every displayed formula and table was
computed again by a separate program, and the statement was compared with the source.

| Step of PROOF.md | Verdict | How |
|---|---|---|
| (1) is Sibuya's statement that a_m is strictly decreasing | holds | by hand; a_m - a_(m+1) computed as a fraction for all 2 <= m < n <= 400 |
| Lemma 1 (Gy's inequality (2)), with the proof by prefix sums | holds | by hand: (3), the two differences, (4), Q_d as a mean with the positive weights j H_d(j), the monotony of such means, and the reading of Q_d(m-1) >= Q_d(m); by program for d, k <= 40, and (2) for all 2 <= m <= n < 400 |
| Lemma 2, (5) | holds | by hand; (5) minus (2) with (0) put in is the zero polynomial |
| Lemma 3 | holds | by hand; the condition is 2 m^2 (d+1) (R - f) > 0 as an identity. It does not need m(m-1) - 2R >= 0 |
| Lemma 4, d = 0, (6) and the row m = 4 | holds | by hand; the five fractions and their decimals recomputed |
| Lemma 4, rows m >= 5 | holds | by hand, see below; (7) as an identity of rational functions; both brackets have only positive coefficients in t = m - 4 |
| Section 4, m >= 4 and the twelve finite cases for m = 2, 3 | holds | both printed tables recomputed; R > f fails for d >= 1 exactly at (m, d) = (2, 1), ..., (2, 7), (3, 1), (3, 2) for n <= 400 |
| Section 5, remarks (not used in the proof) | hold | the quotient 3n(n-2)/((n-1)(3n-5)) at m = n-1 for n <= 400; (1) against (3.2) |

**The three steps the author asked to attack first.**

- *The order of the two replacements in Lemma 4.* (6) reads R(m, d+1) = x (m - 1 + y)/(m + x) with x = R(m, d) > 0 and y = R(m-1, d+1) > 0.
  The text first lowers x to r = f(m, d), which is allowed because x/(m + x) increases in x and the other factor m - 1 + y is positive, and
  only then lowers y to r' = f(m-1, d+1), which is allowed because the factor r/(m + r) is positive; this needs r > 0, which holds because the
  case f(m, d+1) <= 0 was set aside and f(m, d) - f(m, d+1) = (m-1)(m^3 + m^2 - m - 1)/(2 m^2 (d+1)(d+2)) > 0. In the other order the first
  step could fail, since m - 1 + r' need not be positive a priori; in the order of the text the sign of r' plays no part. The double induction is
  well founded: row m uses row m-1 for all d and the pair (m, d), and starts from R(m, 0) = f(m, 0) and from the row m = 4. The strict inequality
  comes from (7) > 0. The whole chain R(m, d+1) >= r(m-1+y)/(m+r) >= r(m-1+r')/(m+r) > f(m, d+1) was also evaluated on numbers at all 40,185
  pairs with f(m, d+1) > 0 and m + d < 400.
- *The identity (7).* Confirmed with sympy as an identity of rational functions in m and d. With m = t + 4 the first bracket is
  a polynomial in t with positive coefficients only, and so is the second, so both are positive for all real m >= 4, not only by the three
  estimates of the text (which are also right: 2m^4 > 4m^2, 3m^3 > m, m^2(m-1)(m-3) >= 48).
- *The prefix sums in Lemma 1.* F_d(0) = H_(d+1)(0) = 0 for d >= 1, so F_d(k) and H_(d+1)(k) are the sums of their first k differences, the
  differences of H_(d+1) are k H_d(k) > 0, and Q_d(k) is the mean of the quotients (4) with these weights. A mean of the first k terms of a weakly
  decreasing sequence with positive weights is weakly decreasing in k, because the k-th term is at most the mean of the earlier ones. (4) is
  weakly decreasing as the product of the two positive weakly decreasing factors 1 + 1/k and Q_(d-1)(k), plus 1. The base Q_0 = 1 and the case
  d = n - m = 0 are covered. The proof of Lemma 1 is complete in PROOF.md, so the theorem does not rest on Gy's papers, which this review did
  not open.

**The statement against the source.** Sibuya's paper was opened as extracted text (ism.ac.jp, 2026-12-26). Page 699 reads "Numerically, it is
suggested that the sequence (3.4) [...] is strictly decreasing [...] and that (3.5) [...] m = 2, 3, ..., n, is strictly decreasing", as STATEMENT.md
quotes, and (3.2) with its example 9 > 6 for n = 3, m = 2 is as STATEMENT.md gives it. The factor of (3.5) is damaged in this copy too
("{m~)2"). Of the readings (m-1)^2, m^2 and (m+1)^2 only the first is not already implied by Theorem 3.1 of the paper: (1) is (3.2) with the
constant multiplied by m^2/(m^2-1), while the other two have a smaller constant than (3.2) (checked as identities). The page also says that Lieb
showed the sequence with the factor m and that (A2), with m(m-1), "slightly improves this result", which fits a next step to (m-1)^2. So the
reading of STATEMENT.md is the only sensible one, but **nobody here has seen the formula undamaged**; a look at the printed page would settle it.

**A separate program** (`docs/review-d/sibuya_stirling_second_kind_fable_check.py`; it loads nothing from this folder and reads no record).
S(n, m) is computed in three ways that agree: by listing set partitions (n <= 10), as the complete homogeneous symmetric polynomial
h_(n-m)(1, ..., m) (n <= 401), and by inclusion and exclusion (n <= 60). `... 400`: exit 0 in 12 s; (1) holds at all 79,401 pairs
2 <= m < n <= 400, with least quotient of the two sides 1.001667 at (400, 399); parts A to G as in the table above. `--self-test`: 14 of 14 as
expected: each of eight wrong inputs is refused (a Stirling number changed by 1 or by one part in a thousand, the constant (m-1)^2 lowered by 1,
f one percent too large in Lemma 4 and in the induction step), and the unchanged input passes each part.

**The folder's checks, run at the commit reviewed** (Apple M1 Pro, Python 3.13). verify.py exit 0 (0.2 s) with its CLAIM line for n <= 300;
check_lemmas.py exit 0; `python3 offci/second_program.py 350`: 60726 pairs, 0 failures, least ratio 1.0019 at (350, 349), as recorded; the
controls, 2 good accepted and 15 bad rejected, through `uv run conjecture-lab check`; `uv run pytest problems/sibuya_stirling_second_kind`: 22
passed. verify.py (90 lines) was read in full: it builds the rows by the recurrence, tests (1) at every pair, and compares the two recorded lists
with its own as JSON text, so a float, a boolean or a string in place of an integer is refused. check_lemmas.py was read as far as its
definitions: its numbers come from listed set partitions and from surjections, not from the recurrence.

**Near misses** (37 altered records, given to verify.py). Rejected, 33: n_to 1001, 8, -9, 10^30, "300", null, NaN and 3e2; n_from "3" and 2; a
side of a finite case raised by 1, given as an integer, with a leading zero, with a decimal point or with a space; a pair with 2.0 or true;
the finite cases reversed, one missing, one more added; a failing pair added, missing, as a float, the list empty or an
object; a key missing, twice with the same value, twice with another value; a list at the top; trailing text; a file cut short; an empty file.
Accepted and true, 4: n_to 9, 301 and 1000, and other white space. No false record was accepted.

**What this review changed in the folder.** The sentences that say who reviewed the proof, in RESULT.md, STATEMENT.md and claims.toml. Nothing
in PROOF.md, no program, record, control or test.

**For the author** (wording only, not applied). PROOF.md, second line, puts "numerically suggested" in quotation marks; Sibuya's words are
"Numerically, it is suggested that". The dates in this folder are in UTC, one day ahead of the owner's local date when it was added, so
`uv run conjecture-lab check` run locally before midnight UTC-6 fails with "novelty.toml theorem: `date` is in the future"; with `TZ=UTC` it
passes, as in CI.

**Not checked.** Novelty, novelty.toml and every search of the Literature check; every source other than Sibuya's paper (Gy's two papers, the
repository with the other proof of Gy's inequality, Pluzhnik's pages, Canfield and Pomerance, Lieb, Neuman); the undamaged formula (3.5);
search.py and offci/second_program.py line by line (the second was run); check_lemmas.py line by line beyond its definitions. There is no Lean
statement and no formal proof.

### Before this review

A second agent of the author's model read PROOF.md line by line and recomputed (7) and all tables (see "How it was checked"). That is no review in
the sense of METHOD.md, section 7. The author named these steps to attack first: the order of the two replacements in Lemma 4 when
f(m-1, d+1) < 0, the identity (7), and the prefix-sum argument in Lemma 1; the Review above takes them up one by one.

## Dead ends

- Gy's own bound, S(n,m) > S(n,m+1) (2m-n)(m+1)/(2(n-m)), which suffices for (3.2), is below f by (m + 2d - d/m^2)/(2(d+1))
  (d = n-m, for the ratio R(m,d) of PROOF.md), so it does not give (3.5) from his (2.4).
- R > f with (5) alone cannot give all of (3.5): it fails at (n,m) = (3,2), (4,2), ..., (9,2), (4,3), (5,3).

## Possible continuations (nothing done)

- The largest c(n,m) for which S(n,m)^2 >= c S(n,m-1) S(n,m+1) has a proof of this kind; the q-analogue, since Gy states his inequality for q-Stirling numbers; the same for h_{n-m} of other log-concave sequences.
