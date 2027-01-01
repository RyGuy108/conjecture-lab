# Result: Cycles of 1..n with every 2ab-1 (or 2ab+1) prime, finite check

Status, claim, checks, and review live in `status.toml` at the repo root, not here.

## Outcome

For every 2 <= n <= 10^6 there is a cyclic order of 1..n with every adjacent 2ab - 1 prime, and for
every 1 <= n <= 10^6, n != 4, one with every 2ab + 1 prime (n = 4 has none: 4's only neighbour is 2).
So the 2ab -/+ 1 part of Sun's Conjecture 3.18 (`OeisA229232.conjecture_2/3`) holds up to 10^6. No earlier source was
found for a range past n <= 16 (open-math-agents, unreviewed; searches of 2026-12-13, DataCite and the
oeis.org search pages not searched). The conjecture stays open.

**Structure found.** Almost every n is handled by one move: take the cycle for n - 1 and insert n
between neighbours a, b with 2an -/+ 1 and 2bn -/+ 1 prime (take the least such a). Starting from
(1, 2), this greedy chain never gets stuck for the minus version up to 10^6. For the plus version it
gets stuck only at n = 5 (after the impossible n = 4), 12, 13 and 22; a Posa rotation search gives
fresh cycles there and the chain runs on from 23 to 10^6. Median insertion point a: 39 (minus) and
53 (plus) over n <= 10^6; maximum 1502 and 5774.

**Heuristic, checked against the data.** Call an edge ab of the cycle for n - 1 a *slot* if n can go
between a and b. Weight an odd m by w(m) = 0 if a prime 3 <= p <= 47 divides m, else
(2 / ln m) * prod_{3<=p<=47} p/(p-1). The predicted slot count sum_{ab} w(2an+s) w(2bn+s) matches
the actual count to within 10% (most within 3%), while the naive deg(n)^2 / n is off by up to 27%,
because mod-3 structure correlates neighbours (minus: no edge joins classes 1 and 2 mod 3 except 1-2; plus:
classes 1 and 2 are each independent sets). Rows (n, actual / predicted):

| n | minus slots | ratio | plus slots | ratio |
| --- | --- | --- | --- | --- |
| 10^3 | 39 | 1.014 | 26 | 0.969 |
| 10^4 | 241 | 1.005 | 139 | 0.939 |
| 10^5 | 1442 | 0.976 | 907 | 0.988 |
| 3*10^5 | 6815 | 0.992 | 6800 | 0.987 |

The slot count grows like c n / (log n)^2 (least over n in [2^13, 2^14): 106 minus, 61 plus; over
the samples every 10^4 up to 10^6: 241 and 139). If slots behave like a Poisson count, the chance the
chain stops at n is about exp(-c n / (log n)^2), summable with a negligible tail past 10^3. This is
a heuristic for the conjecture, not a proof.

**Why a proof is out of reach.** For n >= 3 the conjecture needs vertex n to have two neighbours
j < n, i.e. two primes p = -1 (mod 2n) (minus) or p = 1 (mod 2n) (plus) below 2n^2. With q = 2n
that is a prime in a residue class mod q below q^2 / 2 for every even q >= 6, a least-prime-in-
progression bound not known unconditionally (Linnik's theorem gives exponent 5, Xylouris 2011) or,
as far as we know, under GRH (about (phi(q) log q)^2). We did not open these sources this session.

**Research value.** Modest. The verified range (10^6 vs 16) and the insertion-chain certificate have no
earlier source found (searches of 2026-12-13, DataCite and the oeis.org search pages not searched); the weighted heuristic explains the slot counts well and
makes the conjecture very plausible. But nothing here proves it for all n, and the remark above
says a proof would need progress on least primes in progressions. Publishable only as a short note
or an OEIS-style comment (data plus heuristic), not as a theorem.

## How it was checked

- `python3 problems/sun_2ab_prime_cycles/search.py 1000000` (gcc 13.3 -O2 helper `cycles.c`,
  CPython 3.13): 92 s, writes `result.json.gz` (2.4 MB; per version a list with a full cycle or the
  insertion point a for each n).
- `python3 problems/sun_2ab_prime_cycles/verify.py` (78 s, single core): replays both chains
  (checks 2an +/- 1 and 2nb +/- 1 prime at each insertion, full check of listed cycles and of the
  final cycle for n = 10^6), confirms n = 4 (plus) impossible over all 24 orders. Primality:
  strong tests to the first k prime bases with k chosen from the published least strong
  pseudoprimes psi_k (deterministic below psi_13 = 3.3 * 10^24; inputs here are < 2.1 * 10^12).
- Controls: good `chains_n40` (both versions), `full_cycles_minus_n7`; 13 bad near misses (wrong
  insertion point, n = 4 claimed, n = 4 skipped in minus, n = 6 skipped in plus, range from 1 for
  minus, range from 3, truncated, overclaimed hi, non-permutation cycle, insertion after the skipped
  n, insertion point >= n, bool sign, float step).
- `PYTHONPATH=src python3 -m pytest -q problems/sun_2ab_prime_cycles` (~75 s): primality agrees with
  a sieve below 2 * 10^5; brute force: cycles exist for n <= 8 except n = 4 (plus); fresh C chains to
  n = 400 re-verify; recorded result and controls.
- Heuristic table: `python3 problems/sun_2ab_prime_cycles/search.py heuristic 1000 10000 100000
  300000` (6 s; floats, evidence only). Least slot counts by dyadic range: `/tmp/sun_2ab_cycles s 1
  20000 1 1` for s = -1, 1 after `search.py` built it (S lines: n, slots, deg; ~1 min each).

## Review

None yet.

**Second check, 2026-12-23 (account D, `claude-opus-5-6`).** The claims were checked again by
separately written code, `docs/review-d/sun_2ab_prime_cycles_check.py` (with its C program). It
replays every step of both chains up to 10^6, tests each new pair with its own primality test, walks
the last ring, and tries all cycles for n = 4 (20 s). It also refuses a damaged copy of each. This
is not a review of the statement or of the literature check.

### Audit note by account D, 2027-01-01: the argument inside verify.py

Account A's audit of 2027-01-01 found that no other model had read the short argument in verify.py that turns its record into the claims. Reviewer: account D on `claude-fable-5-2`, with one helper on the same model (J4C), whose findings repeated here were checked by the reviewer unless it is said otherwise. Correctness only; novelty is not judged. No file of the folder other than this one is changed. **Result: no error found.**

- *The argument, derived by the reviewer too:* a valid cycle for n - 1 stays valid when n is put between two neighbours a and b with 2an + s and 2nb + s prime, because only the pair (a, b) is replaced by (a, n) and (n, b); so one insertion for each n, with full cycles where a chain starts, gives a cycle for every n of the range. For s = +1 and n = 4 there is none: 2 * 4 * b + 1 is 9, 17, 25 for b = 1, 2, 3, so 4 has one possible neighbour only.
- *By the helper (read in its report):* both chains replayed on a ring of its own for n up to 10^6 with another test of primality (sympy, deterministic below 2^64; the largest number tested is 1,999,973,999,999), the whole ring walked at 303 values of n, and existence for n <= 11 decided by its own search. Of 20 wrong records verify.py refused 17; accepted are a key given twice, an extra key at the top level, and the skip of 4 listed twice, none with a false claim.
- *Points for the author.* Wording: the top level of the record is not checked for extra keys, and a record with one version, or two of the same sign, is accepted although claims.toml names both versions.
- *Not checked:* the statement against Sun's Conjecture 3.18 and against the Lean statements; the table of strong pseudoprimes; the heuristic in this file, on which no claim rests.

## Dead ends

- None needed: insertion with the least a never failed beyond n = 22. Posa rotation search
  (`posa` in `cycles.c`) was only needed at n = 2 (minus) and 1, 5, 12, 13, 22 (plus).
- Not tried: n > 10^6 (C would take ~10 min per version to 10^7, but the certificate would be ~25 MB
  and verify ~15 min); Sun's first sentence (ij - 1, A229232), a different statement.
- Ranges: chains computed for n <= 10^6 in both versions; slot counts for every n <= 20000 and every
  10^4-th n up to 10^6.
