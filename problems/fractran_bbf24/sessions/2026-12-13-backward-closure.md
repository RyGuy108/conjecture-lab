# Session: backward-closure (2026-12-13)

Problem: [Fractran busy beaver BBf(24): deciding holdouts](../STATEMENT.md). One bounded session, about 30 to 60 minutes. Keep the
last quarter for checking results and writing the outcome and next question below.

## Contract

Fill in every field before the first search or proof attempt (METHOD.md, "Work in sessions").

- **Question:** For P = [14/15, 1/66, 9/2, 121/3, 5/7, 10/11] with macro map f (S(n,e) -> S(n+1, f(n,e)), halt iff n = 1 mod 3 and 3e = n+2): (a) do the 15 macro cases cover every (n, e) in N^2 (checked by code, not prose)? (b) is there a set of macro states defined by congruences mod m (and, if needed, the sign of d = 3e - n) that contains the orbit of (1,3), is closed under f, and misses the halting line? (c) if not, is f Collatz-like?
- **Hypotheses:** Fractran semantics of STATEMENT.md; the macro lemma cases as checked by verify.py (symbolic trace check). n, e range over all nonnegative integers. Nothing unreviewed is assumed beyond what verify.py checks.
- **Why it matters:** (a) removes one of the two prose steps of the macro lemma. (b) would decide P (non-halting). (c) would say plainly that P is a Collatz-like holdout, out of reach here.
- **First experiment:** Rewrite f in (n, d) with d = 3e - n; for M = 6k (k <= 30) build the residue graph of f on (n mod M, e mod M) with every case allowed whose congruence conditions match, and test reachability of halting-compatible residues from (1,3); also record which residues the actual orbit visits.
- **Falsified if:** (b) The actual orbit visits a residue class mod M that contains halting points, for every M tried (then no congruence-only invariant mod M exists).
- **Stop when:** coverage is checked by verify.py and (b) is either found and verified or ruled out for the moduli tried; or about 60 minutes.
- **Changed since earlier attempts:** The macro-lemma session proved the per-case traces but left coverage in prose and looked for no invariant. This session adds a code-checked coverage split and a systematic modular-invariant search.

## Outcome

- (a) Done: `verify.py` now checks coverage of N^2 by the 15 cases symbolically (an
  exhaustive split tree with 29 leaves, each placed inside a case by a nonnegative
  substitution), and that the halting cases are exactly the line 3e = n+2.
- (b) No closed set found. New checked invariant: e ≡ n(n+2) (mod 7) is preserved by f, so
  a halt from 2 needs n ≡ 19 (mod 21). Residue-class sets alone cannot work for any
  M <= 1000 (checked: the orbit meets 3e - n ≡ 2 mod M). Mixed congruence-and-inequality
  sets were not built.
- (c) Yes: in d = 3e - n every case is d' = d - n + k or d' = -6d - n + 8 (checked), an
  expanding slope -6 map in d/n with the exact target d = 2. Collatz-like; stopped here.
- P is still undecided. Reproduce: `python3 problems/fractran_bbf24/verify.py` (1.8 s).

## Next question

Is there a set defined by d/n intervals plus congruences on (n, d) mod 21·2^k that
contains the orbit and avoids d = 2, or does the slope -6 branch make every such set
reach the line (a check one could run on the residue graph with interval labels)?
