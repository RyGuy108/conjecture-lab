# OEIS A182510: zeros and sign balance of a(n) = (a(n-1) XOR n) - a(n-2)

- **Field:** number theory (elementary, computation)
- **Source:** OEIS A182510 (Alex Ratushnyak, May 2012), comment "Conjecture: the sequence contains
  8 zeros. More positive terms than negative"; formalized in google-deepmind/formal-conjectures,
  file `FormalConjectures/OEIS/182510.lean`, `OeisA182510.conjecture1` and `conjecture2`, both
  `@[category research open, AMS 11]`.
- **Added:** 2026-12-21

## Statement

a(0) = 0, a(1) = 1, a(n) = (a(n-1) XOR n) - a(n-2) for n >= 2, where XOR is the bitwise exclusive or
of two's complement integers (2-adic: -1 = ...111). This is OEIS's definition (offset 0; PARI
`bitxor` and Python `^` agree) and the Lean one (`Int.xor (a (n+1)) (n+2) - a n`; Mathlib's
`Int.xor` is two's complement). Data: 0, 1, 3, -1, -8, -2, 0, 9, 1, -1, -12, 0, ...

For m >= 0 let pos(m) = #{0 <= k <= m : a(k) > 0}, neg(m) = #{0 <= k <= m : a(k) < 0} and
D(m) = pos(m) - neg(m).

The formal statements are

```lean
theorem conjecture1 : Set.ncard {n : ℕ | a n = 0} = 8
theorem conjecture2 : ∀ᶠ n in Filter.atTop,
    ((Finset.range n).filter (fun k => a k < 0)).card < ((Finset.range n).filter (fun k => 0 < a k)).card
```

so `conjecture2` at n says D(n-1) > 0. The eight zeros are n = 0, 6, 11, 23, 36, 42, 48, 54.

Targets of this problem (finite, computational; neither settles a conjecture):

1. **Zeros:** a(n) != 0 for every 54 < n <= N.
2. **Sign balance:** the exact values pos(m), neg(m) at checkpoints m <= N, and L(N) = the largest
   m <= N with D(m) <= 0. Then `conjecture2` fails at n = L(N) + 1, so any threshold beyond which it
   holds exceeds L(N) + 1.

## Literature check

- **Searches:**
  - 2026-12-21, WebSearch `OEIS A182510 a(n) = (a(n-1) XOR n) - a(n-2)` -> OEIS A182510 and neighbours only.
  - 2026-12-21, WebSearch `"A182510" XOR zeros conjecture` -> OEIS; arXiv 2608.11941 (OEIS Open benchmark; opened, A182510 not named) and 2607.24832 (further OEIS proofs; opened, not mentioned in the first 100000 characters); nothing else on this sequence.
  - 2026-12-21, WebSearch `A182510 "more positive terms than negative" OR "8 zeros" xor recurrence` -> nothing relevant.
  - 2026-12-21, WebSearch `A182510 site:isitsolved.com OR site:lefttosolve.com OR site:beatarxiv.org` -> nothing; isitsolved.com search page fetched, no A182510.
  - 2026-12-21, `gh search code "A182510"` -> joeis, loda, Radcliffe/OEIS-Python (programs), formal-conjectures, epoch-research/LeanOpenProblems (density version) and LeanOpenProblems-results (three model runs on the density version; scores show `sorryAx`, so no accepted proof or disproof), ArtificialZeng/AI-Has-Taste note BW2-B33-P07 (below), COLLAB.md of this repo. `gh search repos` and issue search are not available from this session (GraphQL 403).
  - 2026-12-21, DataCite `https://api.datacite.org/dois?query=A182510` -> 2 records, both Yi Yu, Zenodo 10.5281/zenodo.24702383 / .24702384 (below).
- **Sources (opened 2026-12-21):**
  - OEIS A182510 (WebFetch, stored copy): name, data, PARI program (C. R. Greathouse IV), b-file n = 0..10000, the conjecture comment. No search bound stated.
  - formal-conjectures `FormalConjectures/OEIS/182510.lean` (raw GitHub copy in the screen scratch): statements above; docstring notes conjecture2 "fails for n = 100".
  - epoch-research/LeanOpenProblems `apn/data/oeis/Isolated/oeis_a182510_conjecture_density.lean`: variant "the positive and negative index sets have natural densities d_pos > d_neg". Not our target.
  - ArtificialZeng/AI-Has-Taste, `reproducible_source_code/BigWIN2/BW2-B33-P07/source/conjecture-note/main.tex` (raw GitHub, AI-generated, unreviewed; read through a summarising fetch): exactly the eight zeros for n <= 5*10^10 by direct recurrence (two implementations); a(n + 3*2^k) = a(n) (mod 2^k); a(n) = 0 iff a(n-2) XOR a(n-1) = n; parity word (0,1,1,1,0,0) of period 6, so a zero has n = 0, 4, 5 (mod 6); |a(n)| <= n(n+1)/2; a conjecture on binary-kernel matrices. No sign counts.
  - Yi Yu, "OEIS A182510: Uniform Multiplicity Bounds and a 1/8 Upper Bound on Zero Density", Zenodo preprint, 10.5281/zenodo.24702384, issued 2026-12-01 (record page and DataCite metadata opened; PDF not read): claims, AI-reviewed and not peer reviewed, that the zero set has upper density <= 1/8 and multiplicity bounds per class mod 3. No computation range given.
- **What is known:** the eight zeros n <= 54; unreviewed claims: no other zero for n <= 5*10^10 (AI-Has-Taste) and zero density <= 1/8 (Yu). Nothing on the sign balance beyond the formal-conjectures remark that it fails at n = 100.
- **Verdict:** both conjectures open. This problem adds (a) a zero-free range past 5*10^10, recomputed rather than assumed, and (b) exact sign counts with the last failure point of `conjecture2` below N, for which no earlier source was found (searches of 2026-12-21; the PDF of Yu's
  preprint, Zenodo 24702384, not read).

## Target screen

- **Why this target:** an obscure `research open` OEIS pair (formal-conjectures) where a finite range is cheap and exactly checkable; an easy variant, recorded as such.
- **Best known and the gap:** unreviewed, no zero for 54 < n <= 5*10^10; no published sign data. Gap: n > 5*10^10, and any sign data at all.
- **What would count:** full: a proof of either conjecture, a zero beyond 54 (disproves conjecture1), or a proof that D(m) <= 0 infinitely often (disproves conjecture2). Partial: "no zero for 54 < n <= N" with N > 5*10^10; the exact L(N); any proved structural lemma.
- **First attack:** direct recurrence in C with 128-bit integers (an a priori bound |a(n)| < n^2 rules out overflow), with checkpoint states every 10^9 so any segment can be re-run, and a pure-Python verify from scratch on a smaller range plus windows after each checkpoint.

## Plan

`a182510_scan.c` runs the recurrence from a given state, printing the state (n, a(n-1), a(n),
pos, neg, zeros, L, min D, max D) at every multiple of 10^9 and 10^5 steps after each (window
states), and every zero met. `search.py` builds it, runs it and writes `result.json`. `verify.py`
(stdlib ints, no import from this folder) recomputes the sequence from a(0), a(1) up to the first
recorded checkpoint, compares every recorded number there, then for every checkpoint re-runs the
window from its state to the window state and compares the counts; with `--segment K` it re-runs
a whole 10^9 segment (minutes, for reviewers). No Lean statement is added; the formal-conjectures
statements are quoted above for matching only.
